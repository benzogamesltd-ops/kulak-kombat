// ── 3D-мост: состояние игры → движок сцен (assets/kk3d.js). Нет WebGL или файлов — остаётся 2D ──
let G3on=0,g3Force=0,g3Slow=0,g3q=3,g3Fr=0,bgC=null,bgX=null,g3Bad=0,g3Wait=null;
const AV=/github\.io$|^localhost$/.test(location.hostname)?'__AV__':''; // версия файлов 3D для кэша
// графика: авто (сама подбирает чёткость), высокая, быстрая. Рисованный 2D-вид остаётся только там, где совсем нет WebGL
let g3Lost=0;let GFX=(()=>{try{const v=localStorage.getItem('kkgfx');return v=='2d'||v=='lo'?'lo':v=='hi'?'hi':'auto'}catch(e){return'auto'}})();
const mobG=()=>matchMedia('(pointer:coarse)').matches,qTop=()=>GFX=='lo'?0:mobG()?2:3;
function qStart(){if(GFX!='auto')return qTop();try{const o=JSON.parse(localStorage.getItem('kkq')||'null');if(o&&Date.now()-o.t<6048e5)return Math.min(qTop(),o.q)}catch(e){}return qTop()}
function qSave(){try{localStorage.setItem('kkq',JSON.stringify({q:g3q,t:Date.now()}))}catch(e){}}
// игра тормозит: снижаем чёткость, тени и частицы, но остаёмся в 3D
function qDown(){if(G3on&&GFX!='hi'&&g3q>-1){g3q--;G3.quality(g3q);qSave();if(g3q<1&&!LQ){LQ=1;resize()}}else if(!G3on&&!LQ){LQ=1;resize()}}
// решает раз в 2,6 с. Ровно 30 кадров, и снижение не помогло — значит, частоту держит сам телефон (экономия заряда): чёткость возвращаем
let qPr=null,qCap=0;
function qTune(){if(qCap||GFX=='hi')return;if(fA>1/37){if(qPr&&fA>1/33&&fA<1/27.5&&Math.abs(fA-qPr.a)<.0022){qCap=1;if(G3on){g3q=qPr.q;G3.quality(g3q);qSave()}LQ=qPr.l;qPr=null;resize();return}qPr=qPr||{q:g3q,l:LQ,a:fA};qPr.a=fA;qDown()}else qPr=null}
const WP3={bat:'bat',katana:'katana',mech:'mech',kuvalda:'kuvalda',skovoroda:'skovoroda',klyushka:'klyushka',shoker:'shoker',knuck:'knuck'};
function g3Script(u){return new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
const hasGL=()=>{try{const g=document.createElement('canvas').getContext('webgl2');if(!g)return 0;const e=g.getExtension('WEBGL_lose_context');if(e)e.loseContext();return 1}catch(e){return 0}};
let g3Pend=0,g3Soft=0;const again=async f=>{for(let a=0;;a++)try{return await f()}catch(e){if(a>40)throw e;await new Promise(r=>setTimeout(r,Math.min(6000,900+a*700)))}};
// видеокарта пропала насовсем: перезапускаем страницу один раз, и только если не помогло — простой вид
function g3Dead(){g3Lost=0;let ok=0;try{const t=+sessionStorage.getItem('kkrl')||0;if(Date.now()-t>12e4){sessionStorage.setItem('kkrl',Date.now());ok=1}}catch(e){}if(ok){save();location.reload();return}G3on=0;resize()}
async function g3Boot(){if(location.protocol=='file:'||!hasGL())return 0;const force=g3Force=/[?&]g3=1/.test(location.search);g3Pend=1;g3Soft=0;
 try{if(!window.G3)await again(()=>g3Script('assets/kk3d.js'+(AV?'?v='+AV:'')));g3q=qStart();if(g3q<1)LQ=1;
  if(!G3.init({base:'assets/',v:AV,q:g3q,lost:()=>{g3Lost=performance.now()},restored:()=>{g3Lost=0},dead:g3Dead}))return 0;if(GFX=='auto'&&!force&&/swiftshader|llvmpipe|software|basic render/i.test(G3.gpu())){g3Soft=1;return 0}
  await again(()=>G3.boot());G3on=1;resize();return 1}catch(e){G3on=0;return 0}finally{g3Pend=0}}
const g3ok=()=>G3on&&P&&E&&G3.has(P.s.look)&&G3.has(E.s.look);
function g3Act(f){const l=f.s.look,a=G3.actor(l);if(f._a!==a||a._g!==f){f._a=a;a._g=f;a.reset()}const pl=f.p;a.weapon(pl?WP3[eq('w')]||null:null,G3.sigOf(l));a.armor(pl?(eq('a')||null):null);a.pal(pl&&item('s').pal,pl&&eq('a')=='vatnik');return a}
function g3Tick(dt){if(!g3ok())return;const say=f=>f===P?introT>.15&&introT<1.75:introT>1.6&&introT<3.3;
 for(const f of doc?[P,E,doc.f]:[P,E]){if(!G3.has(f.s.look))continue;const a=g3Act(f);a.update(f,dt,{over,win:winF,fs:FS,say:f!==P&&f!==E?(doc&&doc.st=='wait'?'stand':null):!over&&introT<FST&&say(f)?G3.introOf(f.s.look):null})}}
// фотофон ещё не пришёл: тёмный зал вместо старой рисованной арены
function bg3(){const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#150a0b');g.addColorStop(.62,'#3a1216');g.addColorStop(1,'#12090a');ctx.fillStyle=g;ctx.fillRect(-40,-40,W+80,H+80)}
function g3Arena(){if(G3on)G3.arena(arIdx())}
// свечение позади бойца
function fx3b(f){if(f.hp<=0)return;const t=performance.now(),x=f.x,y=G-f.y*FS,gl=(c,a,r)=>{const g=ctx.createRadialGradient(x,y-78*FS,6,x,y-78*FS,r*FS);g.addColorStop(0,'rgba('+c+','+a+')');g.addColorStop(1,'rgba('+c+',0)');ctx.fillStyle=g;ctx.fillRect(x-r*FS,y-(78+r)*FS,2*r*FS,2*r*FS)};ctx.save();ctx.globalCompositeOperation='lighter';
 if(f.en>=100)gl('255,190,63',.20+.12*Math.sin(t/160),105);if(f.p&&item('au').col)gl(item('au').col,.20+.08*Math.sin(t/260),110);ctx.restore();aura3(f,0)}
// шлейфы, частицы ауры и щит поверх бойца
function fx3f(f){const a=f._a;if(!a||!a.scr.hd)return;const S=a.scr,t=performance.now(),s=f.dir;aura3(f,1);ctx.save();
 if(f.p&&f.hp>0&&item('au').col){ctx.globalCompositeOperation='lighter';const c=item('au').col;for(let i=0;i<10;i++){const ph=((t/1400)+i/10)%1;ctx.fillStyle='rgba('+c+','+(.75*(1-ph))+')';ctx.beginPath();ctx.arc(f.x+Math.sin(i*2.4+t/700)*30*FS,G-(f.y+6+ph*140)*FS,(1.6+(i%3)*.7)*FS*.8,0,7);ctx.fill()}}
 const mir=f.dir<0,rl=mir?'l':'r',ll=mir?'r':'l';let k=null;if(f.atk>0){k=f.kick?(a.clip=='spink'?'f'+ll:'f'+rl):f.kne?'k'+(f.dk&&f.dj?ll:rl):f.elb?'e'+rl:(!f.sp&&!f.spin&&f.v==0)?'h'+ll:'h'+rl}
 f.tr=f.tr||[];if(k&&S[k]){const p=S[k];f.tr.push({x:p[0]+(f.sp||f.p&&eq('w')&&k[0]=='h'?s*14*FS:0),y:p[1],t})}f.tr=f.tr.filter(q=>t-q.t<150);if(f.p&&item('fx').id&&k&&f.tr.length)swoosh(f,S[k],item('fx'));
 if(f.tr.length>2){const F=f.p?item('fx'):{},col=F.rb?null:F.tr||(f.sp?'255,200,70':f.spin||f.dk?'255,150,60':'255,255,255'),A=F.id?.55:f.sp||f.spin||f.dk?.7:.30;ctx.globalCompositeOperation='lighter';ctx.lineCap='round';for(let i=1;i<f.tr.length;i++){const a_=f.tr[i-1],b=f.tr[i],q=i/f.tr.length;ctx.strokeStyle=col?'rgba('+col+','+A*q+')':'hsla('+((t/3+i*40)%360)+',100%,62%,'+A*q+')';ctx.lineWidth=(F.id||f.sp?17:10)*q*FS*.6;ctx.beginPath();ctx.moveTo(a_.x,a_.y);ctx.lineTo(b.x,b.y);ctx.stroke()}}
 if(f.sp&&f.atk>0&&S['h'+rl]){const [x,y]=S['h'+rl],gc=f.s.spt=='bolt'?(f.s.boltc||'#ffd23f'):'#ffcf5a',cc=rgbOf(gc)||[255,210,90],r=(28+30*(1-f.atk/f.tot))*FS;ctx.globalCompositeOperation='lighter';const g=ctx.createRadialGradient(x,y,2,x,y,r);g.addColorStop(0,'rgba('+cc+',.8)');g.addColorStop(1,'rgba('+cc+',0)');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,2*r,2*r)}
 ctx.restore();
 f.shA=Math.max(0,Math.min(1,(f.shA||0)+(f.blk&&f.hp>0?.22:-.16)));if(f.shH>0)f.shH=Math.max(0,f.shH-.05);
 }
function g3Shield(f){return f.shA>0?{k:f.s.look,a:f.shA,h:f.shH||0}:null}
// фотофон готов — вернёт раскладку кадра, иначе null (тогда рисуется прежняя арена)
const g3Plate=()=>G3on&&G3.plate?G3.plate(W,H,G,75*FS):null;
function g3View(cx,cy,ph){const z=camZ,dpr=cv.width/W,pp=75*FS,m=ctx.getTransform(),sx=m.e/dpr-(W/2-cx*z),sy=m.f/dpr-(cy-cy*z);return{W,H,ppm:pp*z,cx:0,gy:cy+(G-cy)*z+sy,e:ph?ph.e:1.18,D:7.6,bk:-2.7,wx:cx-sx/z,wp:pp,wg:G,ph}}
const g3Scr=f=>{const d=cv.width/W;ctx.save();ctx.setTransform(d,0,0,d,0,0);try{f(d)}finally{ctx.restore()}};
// нужен ли слой позади бойцов: свечение ауры, полная энергия, врач
const g3Behind=()=>!!(doc||P.hp>0&&(P.en>=100||item('au').col)||E.hp>0&&E.en>=100);
function g3Back(cx,cy,ph){const v=g3View(cx,cy,ph);g3Scr(d=>G3.back(ctx,v,d))}
function g3Draw(cx,cy,ph,drawn){const v=g3View(cx,cy,ph),L=[P,E];v.drawn=drawn;if(doc&&G3.has(doc.f.s.look)&&doc.f._a)L.unshift(doc.f);
 const A=L.map(f=>({g:f,act:f._a,sh:g3Shield(f),X:(f.x-v.wx)/v.wp,z:(f===P?.03:f===E?-.03:-.35)+(f.zo||0)}));g3Scr(d=>G3.fight(ctx,A,v,d))}
// живые слои поверх фотофона: листья, лепестки, снег, дождь, пыль — мягкие спрайты на разной глубине
const SPR={};
function spr(k,w,f){let c=SPR[k];if(!c){c=SPR[k]=document.createElement('canvas');c.width=c.height=w;f(c.getContext('2d'),w)}return c}
const dotS=(k,c)=>spr(k,48,(x,w)=>{const g=x.createRadialGradient(24,24,0,24,24,24);g.addColorStop(0,'rgba('+c+',1)');g.addColorStop(.28,'rgba('+c+',.72)');g.addColorStop(1,'rgba('+c+',0)');x.fillStyle=g;x.fillRect(0,0,w,w)});
const LEAF=[['#f0a52e','#a8500f'],['#d8681c','#7a2a0c'],['#c9912c','#6e4712']];
// кленовый лист: пять лопастей, прожилки, черешок
const leafS=i=>spr('lf'+i,96,(x,w)=>{x.translate(w/2,w/2);const [a,b]=LEAF[i],g=x.createLinearGradient(-30,-34,24,34);g.addColorStop(0,a);g.addColorStop(1,b);x.beginPath();const L=[[-90,40],[-66,20],[-38,38],[-14,17],[18,31],[52,12],[90,15],[128,12],[162,31],[194,17],[218,38],[246,20]];L.forEach(([d,r],k)=>{const q=d*Math.PI/180;x.lineTo(Math.cos(q)*r,Math.sin(q)*r)});x.closePath();x.fillStyle=g;x.fill();x.strokeStyle='rgba(70,25,5,.45)';x.lineWidth=1.6;x.beginPath();for(const d of[-90,-38,18,162,218]){const q=d*Math.PI/180,r=d==-90?34:28;x.moveTo(0,10);x.lineTo(Math.cos(q)*r,Math.sin(q)*r)}x.moveTo(0,10);x.lineTo(2,42);x.stroke()});
const petS=i=>spr('pt'+i,64,(x,w)=>{x.translate(w/2,w/2);const g=x.createLinearGradient(0,-24,0,24);g.addColorStop(0,i?'#fff0f6':'#ffd3e4');g.addColorStop(1,i?'#ff9fc6':'#f27fb0');x.fillStyle=g;x.beginPath();x.moveTo(0,24);x.bezierCurveTo(-26,8,-20,-24,-4,-23);x.lineTo(0,-16);x.lineTo(4,-23);x.bezierCurveTo(20,-24,26,8,0,24);x.fill()});
// n штук падают с ветром wx и скоростью sp; q(i) — спрайт, sz — размер, fl — кувыркаются
function fallS(t,n,q,sz,sp,wx,fl,al){const X=W*1.24,Y=H*1.16;ctx.save();for(let i=0;i<n;i++){const z=hsh(i*11+2),d=.45+z,s=sz*(.45+z*z*1.5)*(W<700?.8:1),x=((hsh(i+.3)*X+t*wx*d+Math.sin(t*(.7+z*.6)+i*2.1)*26*d)%X+X)%X-W*.12,y=(hsh(i*3+.7)*Y+t*sp*d)%Y-H*.08;ctx.save();ctx.translate(x,y);if(fl){ctx.rotate(t*(.5+z)*(i%2?1:-1)+i*2);ctx.scale(1,.25+.75*Math.abs(Math.cos(t*(1.3+z)+i*1.7)))}ctx.globalAlpha=(al||.95)*(z>.86?.72:1);ctx.drawImage(q(i),-s,-s,2*s,2*s);ctx.restore()}ctx.restore()}
function rainS(t,n,a,sl){for(let l=0;l<2;l++){const N=l?n*.28:n,L=l?46:20,v=l?1500:1000;ctx.lineWidth=l?1.7:.9;ctx.strokeStyle='rgba(205,220,250,'+(l?a*.62:a)+')';ctx.beginPath();for(let i=0;i<N;i++){const h=hsh(i*5+l*77),x=((hsh(i+l*31)*W*1.3-t*v*sl)%(W*1.3)+W*1.3)%(W*1.3)-W*.12,y=(hsh(i*7+3+l)*(H+80)+t*v*(.85+h*.3))%(H+80)-50,k=.7+h*.6;ctx.moveTo(x,y);ctx.lineTo(x-L*sl*k,y+L*k)}ctx.stroke()}}
const mob3=()=>LQ?.4:W<700?.6:1;
const ARP={0:t=>fallS(t,14*mob3(),i=>leafS(i%3),13,46,34,1),2:t=>rainS(t,150*mob3(),.30,.10),5:t=>{ctx.save();ctx.globalCompositeOperation='lighter';const q=dotS('du','255,236,200');for(let i=0;i<34*mob3();i++){const z=hsh(i*3+1),x=((hsh(i)*W+t*6*(z-.5)+Math.sin(t*.3+i)*16)%W+W)%W,y=((hsh(i*7)*G-t*5*(.4+z))%G+G)%G,s=1.2+z*z*4;ctx.globalAlpha=.16+.30*Math.abs(Math.sin(t*.7+i));ctx.drawImage(q,x-s,y-s,2*s,2*s)}ctx.restore()},
 6:t=>rainS(t,110*mob3(),.24,.14),7:t=>fallS(t,70*mob3(),()=>dotS('sn','255,255,255'),5.5,52,26,0,.9),10:()=>{},17:t=>rainS(t,120*mob3(),.22,.18),18:()=>{},19:t=>fallS(t,26*mob3(),i=>petS(i%2),9,44,30,1)};
// ── предметы боя в 3D-режиме: фотографии вместо рисунков (assets/s) ──
const SIM={},simg=n=>{let i=SIM[n];if(!i){i=SIM[n]=new Image();i.src='assets/s/'+n+'.webp'+(AV?'?v='+AV:'')}return i.complete&&i.naturalWidth?i:null};
const EMO=/[\u{1F000}-\u{1FAFF}\u2190-\u21FF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]/gu,noEmo=t=>(''+t).replace(EMO,'').trim();
function put(n,x,y,h,r,a,fx){const i=simg(n);if(!i)return 0;const w=h*i.naturalWidth/i.naturalHeight;ctx.save();ctx.translate(x,y);if(fx)ctx.scale(fx,1);if(r)ctx.rotate(r);if(a!=null)ctx.globalAlpha*=a;ctx.drawImage(i,-w/2,-h/2,w,h);ctx.restore();return w}
const SHOT={tapki:['slipper',22,1],admin:['bubble',30,0],izb:['ballot',21,1],diktor:['diktor',36,0],umka:['snow',27,1]},GIC={g_petarda:'petard',g_medkit:'medkit',g_dron:'drone',g_megafon:'mega',g_dym:'can'};
const VSP={flag:'flag',fireworks:'v_fireworks',lightning:'v_lightning',hearts:'heart'};
const warmS=()=>{for(const n of['slipper','bubble','ballot','diktor','snow','potato','baton','petard','drone','para','medkit','mega','can',item('fx').id,item('au').id,VSP[item('v').vk]])if(n)simg(n)};
// свет поверх светлого пола: сначала цвет, потом сияние
const GLW=[['source-over',.85],['lighter',.6]];
// купленный след удара: серп огня, льда или молний вокруг бьющей руки или ноги
function swoosh(f,p,F){const i=simg(F.id);if(!i||!p||!(f.atk>0)||!(f.tot>0))return;const q=Math.min(1,1-f.atk/f.tot),s=f.dir,a0=f.tr[0];let dx=s,dy=0;
 if(f.tr.length>2){const vx=p[0]-a0.x,vy=p[1]-a0.y,l=Math.hypot(vx,vy);if(l>5*FS){dx=vx/l;dy=vy/l}}
 if(dx*s<.2){const l=Math.hypot(.2,dy)||1;dx=.2*s/l;dy/=l}
 const w=f.swd=f.swd&&f.swk==f.tot?[f.swd[0]*.7+dx*.3,f.swd[1]*.7+dy*.3]:[dx,dy];f.swk=f.tot;const th=Math.atan2(w[1],w[0]*s),D=(f.sp||f.spin?142:112)*FS*(.74+.42*q),al=Math.sin(Math.PI*Math.min(1,Math.max(0,q*1.12)));
 ctx.save();ctx.translate(p[0]-w[0]*D*.30,p[1]-w[1]*D*.30);ctx.scale(s,1);ctx.rotate(th-.66);for(const [m,k] of GLW){ctx.globalCompositeOperation=m;ctx.globalAlpha=al*k*.92;ctx.drawImage(i,-D/2,-D/2,D,D*i.naturalHeight/i.naturalWidth)}ctx.restore()}
// аура: светящееся кольцо на полу, дальняя половина за ногами, ближняя перед ними
function ring3(id,x,y,w,front,al){const i=simg(id);if(!i)return;const t=performance.now(),h=w*.40,iw=i.naturalWidth,ih=i.naturalHeight,m=.5+.5*Math.sin(t/430),k=(al||1)*(.86+.14*Math.sin(t/210));ctx.save();ctx.translate(x,y);
 for(const [fx,q] of[[1,.35+.65*m],[-1,.35+.65*(1-m)]]){ctx.save();ctx.scale(fx,1);for(const [md,z] of GLW){ctx.globalCompositeOperation=md;ctx.globalAlpha=Math.min(1,k*q*z);if(front)ctx.drawImage(i,0,ih/2,iw,ih/2,-w/2,0,w,h/2);else ctx.drawImage(i,0,0,iw,ih/2,-w/2,-h/2,w,h/2)}ctx.restore()}ctx.restore()}
const aura3=(f,front)=>{const A=item('au');if(f.p&&f.hp>0&&A.col)ring3(A.id,f.x,G+1*FS,152*FS*(1+.03*Math.sin(performance.now()/330)),front)};
// эффекты победы из фотографий: vfx(вид, ширина, высота, время, x, y, где стоит древко)
const vfx0=vfx,CNF=['#ece7dd','#c8102e','#e2b34a','#f6f3ec','#d8364c','#2f6fd0','#3f9e63'];let FWK=null;
function fwk(){if(FWK)return FWK;const i=simg('v_fireworks');if(!i)return null;FWK=[null,205,45,120].map(h=>{const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const x=c.getContext('2d');x.drawImage(i,0,0);if(h!=null){x.globalCompositeOperation='hue';x.fillStyle='hsl('+h+',90%,50%)';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='destination-in';x.drawImage(i,0,0)}return c});return FWK}
vfx=function(k,w,h,t,cx,cy,fl){if(!G3on)return vfx0(k,w,h,t,cx,cy);const u=Math.min(w,h);ctx.save();
 if(k=='confetti'){const n=LQ?50:110;for(let i=0;i<n;i++){const d=.6+((i*37)%100)/100*.9,x=((i*97.3+Math.sin(t*1.2+i*1.7)*.05*u*d)%(w+40)+w+40)%(w+40)-20,y=(t*(.16+(i%7)*.028)*u*d+i*53.7)%(h+60)-30,f=Math.cos(t*(2.4+(i%5)*.6)+i),z=(.0105+(i%3)*.003)*u*d;ctx.save();ctx.translate(x,y);ctx.rotate(t*(.7+(i%4)*.25)+i);ctx.scale(1,Math.abs(f)<.08?.08:f);ctx.fillStyle=CNF[i%7];ctx.fillRect(-z,-z*.62,2*z,1.24*z);ctx.fillStyle=f>0?'rgba(255,255,255,'+.38*f*f+')':'rgba(20,6,4,'+(.18+.34*-f)+')';ctx.fillRect(-z,-z*.62,2*z,1.24*z);ctx.restore()}}
 if(k=='fireworks'){const F=fwk();ctx.globalCompositeOperation='lighter';if(F)for(let q=0;q<5;q++){const c=t+q*.47,T0=2.35,p=(c%T0)/T0,n=Math.floor(c/T0)*5+q,x=w*(.14+((n*37)%73)/100),y=h*(.13+((n*53)%23)/100);
   if(p<.17){const e=p/.17,yy=h*.62+(y-h*.62)*e*(2-e);const g=ctx.createLinearGradient(x,yy,x,yy+.10*h);g.addColorStop(0,'rgba(255,236,190,.9)');g.addColorStop(1,'rgba(255,190,90,0)');ctx.fillStyle=g;ctx.fillRect(x-.0022*u-.5,yy,.0044*u+1,.10*h)}
   else{const e=(p-.17)/.83,R=u*(.24+((n*17)%10)/90)*(.22+.78*(1-Math.pow(1-e,3)));ctx.globalAlpha=e<.5?1:Math.max(0,1-(e-.5)/.5);ctx.drawImage(F[n%F.length],x-R,y-R+e*e*R*.3,2*R,2*R);if(e<.1){const g=ctx.createRadialGradient(x,y,1,x,y,R*1.6);g.addColorStop(0,'rgba(255,240,210,'+.8*(1-e/.1)+')');g.addColorStop(1,'rgba(255,220,170,0)');ctx.fillStyle=g;ctx.fillRect(x-R*1.6,y-R*1.6,R*3.2,R*3.2)}ctx.globalAlpha=1}}}
 if(k=='lightning'){const T0=1.15,n=Math.floor(t/T0),p=(t%T0)/T0,i=simg('v_lightning');if(p<.40&&i){const a=p<.05?1:p<.09?.3:p<.15?1:1-(p-.15)/.25,H_=cy+.02*h,W_=H_*.62,x=fl?cx+((n*37)%40-20)*w/900:cx+(n%2?-.25:.25)*Math.min(w,h*1.2);ctx.globalCompositeOperation='lighter';ctx.fillStyle='rgba(150,185,255,'+.20*a+')';ctx.fillRect(-60,-60,w+120,h+120);ctx.globalAlpha=a;ctx.translate(x,0);ctx.scale(n%2?-1:1,1);ctx.drawImage(i,-W_*.42,-.02*H_,W_,H_*1.03);ctx.drawImage(i,-W_*.42,-.02*H_,W_,H_*1.03);const r=.16*u,g=ctx.createRadialGradient(0,cy,2,0,cy,r);g.addColorStop(0,'rgba(220,235,255,.95)');g.addColorStop(.3,'rgba(110,160,255,.5)');g.addColorStop(1,'rgba(80,120,255,0)');ctx.fillStyle=g;ctx.fillRect(-r,cy-r,2*r,2*r)}}
 if(k=='flag'){const i=simg('flag');if(i){const q=fl||{x:cx-.13*u,y:h*.93,h:Math.min(.70*h,Math.max(.3*h,(cx-.13*u)/.80)),s:-1},hh=q.h,ww=hh*i.naturalWidth/i.naturalHeight,px=ww*.12,n=40,sw=i.naturalWidth*.88/n;ctx.translate(q.x,q.y-hh);ctx.scale(q.s,1);ctx.drawImage(i,0,0,i.naturalWidth*.12,i.naturalHeight,-px*.6,0,px,hh);for(let j=0;j<n;j++){const e=j/n,dy=(Math.sin(t*4.2-e*6.5)*.026+Math.sin(t*2.3-e*3.1)*.018)*hh*Math.min(1,e*2.2),x=-px*.6+px+j*(ww-px)/n;ctx.drawImage(i,i.naturalWidth*.12+j*sw,0,sw,i.naturalHeight,x,dy,(ww-px)/n+.7,hh)}}}
 if(k=='hearts'){const i=simg('heart');if(i)for(let j=0;j<(LQ?14:26);j++){const d=.55+((j*41)%100)/100,x=((j*61.7*w/420+Math.sin(t*1.4+j*1.9)*.035*u)%w+w)%w,y=h+40-((t*(.10+(j%4)*.028)*u*d+j*41*h/420)%(h+90)),z=.085*u*d*(1+.08*Math.sin(t*5+j)),e=Math.min(1,y/(h*.22));ctx.globalAlpha=Math.max(0,.94*e);ctx.drawImage(i,x-z/2,y-z/2,z,z*.9)}}
 ctx.restore()};
function streak(x,y,d,L,h,c,a){const g=ctx.createLinearGradient(x-d*L,0,x,0);g.addColorStop(0,'rgba('+c+',0)');g.addColorStop(1,'rgba('+c+','+a+')');ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(x-d*L,y);ctx.quadraticCurveTo(x-d*L*.3,y-h/2,x,y-h/2);ctx.lineTo(x,y+h/2);ctx.quadraticCurveTo(x-d*L*.3,y+h/2,x-d*L,y);ctx.fill()}
// шаровая молния: ядро, ореол и живые разряды
function plasma(x,y,c,d){const C=(rgbOf(c)||[255,210,90]).join(),R=20*FS*.8;ctx.save();ctx.globalCompositeOperation='lighter';streak(x,y,d,R*5,R*1.1,C,.55);let g=ctx.createRadialGradient(x,y,0,x,y,R*2.5);g.addColorStop(0,'rgba('+C+',.60)');g.addColorStop(1,'rgba('+C+',0)');ctx.fillStyle=g;ctx.fillRect(x-R*2.5,y-R*2.5,R*5,R*5);g=ctx.createRadialGradient(x,y,0,x,y,R);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.45,'rgba(255,255,255,.85)');g.addColorStop(1,'rgba('+C+',0)');ctx.fillStyle=g;ctx.fillRect(x-R,y-R,2*R,2*R);ctx.lineCap='round';for(let i=0;i<6;i++){let a=Math.random()*6.283,px=x,py=y;ctx.strokeStyle='rgba('+(i%2?'255,255,255':C)+',.85)';ctx.lineWidth=(i%2?1.1:2.2)*FS*.5;ctx.beginPath();ctx.moveTo(px,py);px+=Math.cos(a)*R*.4;py+=Math.sin(a)*R*.4;ctx.moveTo(px,py);for(let k=0;k<6;k++){a+=(Math.random()-.5)*1.9;px+=Math.cos(a)*R*.26;py+=Math.sin(a)*R*.26;ctx.lineTo(px,py)}ctx.stroke()}ctx.restore()}
function shots3(){const t=performance.now();for(const s of shots){const y=G-(s.y+78)*FS,q=SHOT[s.o.s.look];if(!q||!simg(q[0])){plasma(s.x,y,s.c,s.dir);continue}const h=q[1]*FS,r=q[2]?t/85*s.dir:Math.sin(t/60)*.12;ctx.save();ctx.globalCompositeOperation='lighter';streak(s.x,y,s.dir,h*3.4,h*.8,q[0]=='bubble'?'80,170,255':'255,255,255',.28);ctx.restore();for(let k=3;k;k--)put(q[0],s.x-s.dir*k*h*.42,y,h,r-k*.45*s.dir*q[2],.16);put(q[0],s.x,y,h,r)}}
function tosses3(){const t=performance.now()/1000;for(const p of tosses){if(p.x===undefined)continue;const n=p.k=='bomb'?'petard':p.k=='potato'?'potato':'baton',h=(n=='petard'?11:n=='potato'?20:17)*Math.max(1.25,FS),vx=p.x-(p.lx??p.x),vy=p.y-(p.ly??p.y);p.lx=p.x;p.ly=p.y;for(let k=2;k;k--)put(n,p.x-vx*k*.8,p.y-vy*k*.8,h,p.r-k*.22,.18);const w=put(n,p.x,p.y,h,p.r);
  if(n=='petard'&&w){const a=p.r,x=p.x+Math.cos(a)*w*.52,y=p.y+Math.sin(a)*w*.52,R=h*(.9+Math.random()*.7);ctx.save();ctx.globalCompositeOperation='lighter';const g=ctx.createRadialGradient(x,y,0,x,y,R);g.addColorStop(0,'rgba(255,250,220,1)');g.addColorStop(.3,'rgba(255,190,70,.8)');g.addColorStop(1,'rgba(255,90,20,0)');ctx.fillStyle=g;ctx.fillRect(x-R,y-R,2*R,2*R);ctx.strokeStyle='rgba(255,220,130,.9)';ctx.lineWidth=1.5;for(let i=0;i<5;i++){const b=Math.random()*6.283,l=R*(.5+Math.random());ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+Math.cos(b)*l,y+Math.sin(b)*l);ctx.stroke()}ctx.restore()}}
 if(tosses.some(p=>p.tgt!='E'&&p.t>.35)&&!over){const y=G-(P.y+160)*FS,z=.5+.5*Math.sin(t*14);ctx.save();ctx.textAlign='center';ctx.font=kf(28+5*z);ctx.strokeStyle='rgba(16,8,6,.8)';ctx.lineWidth=6;ctx.lineJoin='round';ctx.fillStyle=P.blk?'#7ddb8f':'#ff5a55';const s=noEmo(T(P.blk?'🛡 БЛОК!':'⚠ БЛОК!'));ctx.strokeText(s,P.x,y);ctx.fillText(s,P.x,y);ctx.restore()}}
// клуб дыма: много мягких пятен, низ темнее
const puffS=i=>spr('pf'+i,160,(x,w)=>{for(let k=0;k<26;k++){const a=hsh(k+i*31)*6.283,r=hsh(k*3+i)*44,cx=80+Math.cos(a)*r,cy=80+Math.sin(a)*r*.8,R=20+hsh(k*7+i)*22,l=Math.round(196+34*(1-cy/160)-hsh(k*5)*18),g=x.createRadialGradient(cx,cy,0,cx,cy,R);g.addColorStop(0,'rgba('+l+','+l+','+(l+4)+',.26)');g.addColorStop(1,'rgba('+l+','+l+','+(l+4)+',0)');x.fillStyle=g;x.fillRect(0,0,w,w)}});
let medT=0;
function gadgets3(){const t=performance.now();
 if(drone){const x=drone.x+Math.sin(t/330)*4,y=drone.y+Math.sin(t/240)*3,h=23*Math.max(1.1,FS);put('drone',x,y,h,Math.sin(t/410)*.05);if(t%600<300){ctx.save();ctx.globalCompositeOperation='lighter';glow(x,y-h*.1,h*.35,'255,60,50',.9);ctx.restore()}}
 if(smoke>0){const a=Math.min(1,smoke/1.2)*Math.min(1,(3.2-smoke)*3);ctx.save();for(let i=0;i<13;i++){const q=(t/2600+i*.137)%1,x=E.x+Math.sin(t/900+i*1.7)*46*FS,y=G-(12+q*135)*FS,r=(34+q*34+i%3*7)*FS;ctx.globalAlpha=a*.85*Math.sin(Math.PI*Math.min(1,q*1.15+.12));ctx.save();ctx.translate(x,y);ctx.rotate(i+t/2400*(i%2?1:-1));ctx.drawImage(puffS(i%3),-r,-r,2*r,2*r);ctx.restore()}ctx.restore()}
 rings=rings.filter(r=>t-r.t0<700);for(const r of rings){const q=(t-r.t0)/700,y=G-104*FS,x=r.x+r.d*34*FS;put('mega',x,y,27*FS,-r.d*.06+Math.sin(t/18)*.03,Math.min(1,(1-q)*4),r.d);ctx.save();ctx.globalCompositeOperation='lighter';for(let i=0;i<4;i++){const R=(24+q*230+i*24)*FS*.6,a=(1-q)*(.75-i*.14);if(a<=0)continue;ctx.strokeStyle='rgba(255,226,160,'+a+')';ctx.lineWidth=(5-i)*FS*.5;ctx.beginPath();ctx.arc(x,y,R,r.d>0?-.5:Math.PI-.5,r.d>0?.5:Math.PI+.5);ctx.stroke()}ctx.restore()}
 if(medT&&t-medT<1100&&P){const q=(t-medT)/1100;put('medkit',P.x,G-(P.y+158+q*26)*FS,26*FS,0,Math.min(1,(1-q)*2.5))}}
function doc3(ph){if(!doc)return;const d=doc,f=d.f,t=performance.now()/1000;
 if(d.st=='fall'&&ph==1){const a=Math.sin(t*2.4)*.05,h=150*FS;put('para',f.x+Math.sin(t*2.4)*5*FS,G-(d.y+118)*FS-h/2,h,a)}
 if(ph!=2)return;const lab=(s,x,y,z,c)=>{ctx.save();ctx.textAlign='center';ctx.font=kf(z);ctx.lineJoin='round';ctx.lineWidth=z*.2;ctx.strokeStyle='rgba(16,8,6,.8)';ctx.strokeText(s,x,y);ctx.fillStyle=c;ctx.fillText(s,x,y);ctx.restore()},X=Math.max(56,Math.min(W-(W<700?66:142),f.x));
 if(d.st=='wait'){const p=.5+.5*Math.sin(t*6),y=G-160*FS,left=Math.max(0,8-d.t)/8,z=Math.max(24,Math.min(34,W*.06));put('medkit',X,y-z*1.55-p*5,z*1.35);lab(noEmo(T('➕ СЮДА!')),X,y-4,z+3*p,'#7ddb8f');ctx.save();ctx.fillStyle='rgba(16,8,6,.7)';ctx.fillRect(X-38,y+5,76,8);ctx.fillStyle='#5fc777';ctx.fillRect(X-37,y+6,74*left,6);ctx.restore()}
 if(d.st=='heal')lab('+'+d.add+'%',P.x,G-(150+d.t*40)*FS,38,'#7ddb8f')}
