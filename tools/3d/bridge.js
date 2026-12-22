// ── 3D-мост: состояние игры → движок сцен (assets/kk3d.js). Нет WebGL или файлов — остаётся 2D ──
let G3on=0,g3Force=0,g3Slow=0,g3q=2,g3Fr=0,bgC=null,bgX=null,g3Bad=0,g3Wait=null;
const AV=/github\.io$|^localhost$/.test(location.hostname)?'__AV__':''; // версия файлов 3D для кэша
const GFXS=['auto','3d','2d'];let GFX=(()=>{try{return localStorage.getItem('kkgfx')||'auto'}catch(e){return'auto'}})();
const WP3={bat:'bat',katana:'katana',mech:'mech',kuvalda:'kuvalda',skovoroda:'skovoroda',klyushka:'klyushka',shoker:'shoker',knuck:'knuck'};
function g3Script(u){return new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
async function g3Boot(){if(GFX=='2d'||location.protocol=='file:')return 0;const force=g3Force=/[?&]g3=1/.test(location.search);
 try{if(!window.G3)await g3Script('assets/kk3d.js'+(AV?'?v='+AV:''));const mob=matchMedia('(pointer:coarse)').matches;g3q=mob?1:2;
  if(!G3.init({base:'assets/',v:AV,q:g3q,lost:()=>{G3on=0}}))return 0;if(GFX=='auto'&&!force&&/swiftshader|llvmpipe|software|basic render/i.test(G3.gpu()))return 0;
  await G3.boot();G3on=1;resize();return 1}catch(e){G3on=0;return 0}}
const g3ok=()=>G3on&&P&&E&&G3.has(P.s.look)&&G3.has(E.s.look);
function g3Act(f){const l=f.s.look,a=G3.actor(l);if(f._a!==a||a._g!==f){f._a=a;a._g=f;a.reset()}const pl=f.p;a.weapon(pl?WP3[eq('w')]||null:null,G3.sigOf(l));a.armor(pl?(eq('a')||null):null);a.pal(pl&&item('s').pal,pl&&eq('a')=='vatnik');return a}
function g3Tick(dt){if(!g3ok())return;const say=f=>f===P?introT>.15&&introT<1.75:introT>1.6&&introT<3.3;
 for(const f of doc?[P,E,doc.f]:[P,E]){if(!G3.has(f.s.look))continue;const a=g3Act(f);a.update(f,dt,{over,win:winF,fs:FS,say:f!==P&&f!==E?(doc&&doc.st=='wait'?'stand':null):!over&&introT<FST&&say(f)?G3.introOf(f.s.look):null})}}
// фон: рисуется в пониженном разрешении — мягкий фокус, как у камеры
function bg3(ar,at,AG){const s=LQ?.42:Math.min(.62,900/W),w=Math.ceil(W*s),h=Math.ceil(H*s);if(!bgC||bgC.width!=w||bgC.height!=h){bgC=document.createElement('canvas');bgC.width=w;bgC.height=h;bgX=bgC.getContext('2d');bgC.k=''}
 const k=ar+'|'+Math.round(AG);if(bgC.k!=k||!(g3Fr%(g3q>1?2:3))){bgC.k=k;const c0=ctx,g0=G;ctx=bgX;G=AG;ctx.setTransform(s,0,0,s,0,0);try{ARB[ar](at,arenaPo());ARF[ar](at)}finally{ctx=c0;G=g0}}
 ctx.imageSmoothingQuality='high';ctx.drawImage(bgC,-1,-1,W+2,H+2)}
function g3Arena(){if(G3on)G3.arena(arIdx())}
// свечение позади бойца
function fx3b(f){if(f.hp<=0)return;const t=performance.now(),x=f.x,y=G-f.y*FS,gl=(c,a,r)=>{const g=ctx.createRadialGradient(x,y-78*FS,6,x,y-78*FS,r*FS);g.addColorStop(0,'rgba('+c+','+a+')');g.addColorStop(1,'rgba('+c+',0)');ctx.fillStyle=g;ctx.fillRect(x-r*FS,y-(78+r)*FS,2*r*FS,2*r*FS)};ctx.save();ctx.globalCompositeOperation='lighter';
 if(f.en>=100)gl('255,190,63',.20+.12*Math.sin(t/160),105);if(f.p&&item('au').col)gl(item('au').col,.30+.12*Math.sin(t/260),110);ctx.restore()}
// шлейфы, частицы ауры и щит поверх бойца
function fx3f(f){const a=f._a;if(!a||!a.scr.hd)return;const S=a.scr,t=performance.now(),s=f.dir;ctx.save();
 if(f.p&&f.hp>0&&item('au').col){ctx.globalCompositeOperation='lighter';const c=item('au').col;for(let i=0;i<10;i++){const ph=((t/1400)+i/10)%1;ctx.fillStyle='rgba('+c+','+(.75*(1-ph))+')';ctx.beginPath();ctx.arc(f.x+Math.sin(i*2.4+t/700)*30*FS,G-(f.y+6+ph*140)*FS,(1.6+(i%3)*.7)*FS*.8,0,7);ctx.fill()}}
 const mir=f.dir<0,rl=mir?'l':'r',ll=mir?'r':'l';let k=null;if(f.atk>0){k=f.kick?(a.clip=='spink'?'f'+ll:'f'+rl):f.kne?'k'+(f.dk&&f.dj?ll:rl):f.elb?'e'+rl:(!f.sp&&!f.spin&&f.v==0)?'h'+ll:'h'+rl}
 f.tr=f.tr||[];if(k&&S[k]){const p=S[k];f.tr.push({x:p[0]+(f.sp||f.p&&eq('w')&&k[0]=='h'?s*14*FS:0),y:p[1],t})}f.tr=f.tr.filter(q=>t-q.t<150);
 if(f.tr.length>2){const F=f.p?item('fx'):{},col=F.rb?null:F.tr||(f.sp?'255,200,70':f.spin||f.dk?'255,150,60':'255,255,255'),A=F.id?.85:f.sp||f.spin||f.dk?.7:.30;ctx.globalCompositeOperation='lighter';ctx.lineCap='round';for(let i=1;i<f.tr.length;i++){const a_=f.tr[i-1],b=f.tr[i],q=i/f.tr.length;ctx.strokeStyle=col?'rgba('+col+','+A*q+')':'hsla('+((t/3+i*40)%360)+',100%,62%,'+A*q+')';ctx.lineWidth=(F.id||f.sp?17:10)*q*FS*.6;ctx.beginPath();ctx.moveTo(a_.x,a_.y);ctx.lineTo(b.x,b.y);ctx.stroke()}}
 if(f.sp&&f.atk>0&&S['h'+rl]){const [x,y]=S['h'+rl],gc=f.s.spt=='bolt'?(f.s.boltc||'#ffd23f'):'#ffcf5a',cc=rgbOf(gc)||[255,210,90],r=(28+30*(1-f.atk/f.tot))*FS;ctx.globalCompositeOperation='lighter';const g=ctx.createRadialGradient(x,y,2,x,y,r);g.addColorStop(0,'rgba('+cc+',.8)');g.addColorStop(1,'rgba('+cc+',0)');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,2*r,2*r)}
 ctx.restore();
 f.shA=Math.max(0,Math.min(1,(f.shA||0)+(f.blk&&f.hp>0?.22:-.16)));if(f.shH>0)f.shH=Math.max(0,f.shH-.05);
 }
// щит рисуется в свой холст, движок кладёт его на изогнутую пластину
function g3Shield(f){if(!(f.shA>0))return null;const k=1.75;let c=f.shC;if(!c){c=f.shC=document.createElement('canvas');c.width=90*k;c.height=130*k}const c0=ctx,s=f.dir;ctx=c.getContext('2d');ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';ctx.clearRect(0,0,c.width,c.height);ctx.setTransform(k*s,0,0,k,c.width/2,c.height/2);try{(SHD[f.s.look]||SHD.def)(performance.now(),s)}finally{ctx=c0}return{c,a:f.shA,h:f.shH||0,glow:f.s.look=='iskra'}}
function g3Draw(cx,cy){const z=camZ,dpr=cv.width/W,gy=cy+(G-cy)*z,pp=75*FS,L=[P,E];if(doc&&G3.has(doc.f.s.look)&&doc.f._a)L.unshift(doc.f);
 const m=ctx.getTransform();ctx.save();ctx.setTransform(dpr,0,0,dpr,0,0);const sx=(m.e/dpr-(W/2-cx*z)),sy=(m.f/dpr-(cy-cy*z));
 G3.fight(ctx,L.map(f=>({g:f,act:f._a,sh:g3Shield(f),X:(f.x-cx)/pp+sx/(pp*z),z:f===P?.03:f===E?-.03:-.35})),{W,H,ppm:pp*z,cx:0,gy:gy+sy,e:1.18,D:7.6,bk:-2.7,wx:cx-sx/z,wp:pp,wg:G},dpr);ctx.restore()}
