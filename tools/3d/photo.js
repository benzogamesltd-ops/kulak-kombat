// Фотофоны арен: картинка кладётся в кадр так, что пол продолжает настоящую перспективу сцены.
// Нижняя часть — земля (сдвигается вместе с бойцами), верхняя — задник на своей глубине. Свет на бойцах берётся из той же картинки.
import * as T from 'three';import {K3} from './kk3d.js';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
// h — горизонт, b — где кончается земля, f — строка под ногами (доли высоты фото)
// L — три источника [цвет, сила, азимут°, высота°] (0° — от зрителя, 180° — из глубины; первый даёт тень), a — небо/земля/сила, e — сила света из фото
// s — цвет и плотность тени, r — отражение бойцов в полу, g — блики на мокром полу, A/B — живые детали (до и после чтения картинки)
export const PH=[
{x:.95,h:.52,b:.60,f:.80,L:[['#ff9a50',3.4,-150,28],['#ffd6bc',1.8,-28,46],['#ffb060',1.8,130,34]],a:['#8a78b0','#4a3530',1.1],e:1,s:['#100810',.62],r:.10,g:.6,
 A:'float m=smoothstep(.13,.06,uv.y)*smoothstep(.25,.31,uv.x);uv+=m*vec2(.007,.004)*(vn(uv*vec2(16.,22.)-vec2(T*.35,-T*.12))-.5);'},
{x:.96,h:.42,b:.60,f:.80,L:[['#ffeccc',3.0,-18,66],['#7aa4ff',2.1,-125,26],['#7aa4ff',2.1,125,26]],a:['#d8d4c0','#7a5a38',1.1],e:1,s:['#140a04',.55],r:.26,g:.15,
 B:'float k=step(.80,hs(vec2(floor(T*13.),2.)))*step(.62,hs(vec2(floor(T*.6),5.)));vec2 q=(uv-vec2(.753,.04))*vec2(1.5,1.);vec2 q2=(uv-vec2(.71,.93))*vec2(3.,1.);c0*=1.-k*.55*(exp(-dot(q,q)*60.)+exp(-dot(q2,q2)*26.));'},
{x:1,h:.54,b:.575,f:.81,L:[['#ffc888',2.5,-22,58],['#35d6ff',3.4,-118,22],['#ff3a68',3.6,118,22]],a:['#5a6a8a','#241c20',1.0],e:1.1,s:['#030306',.62],r:.46,g:1,w:1,
 B:'float n=step(.90,hs(vec2(floor(T*9.),step(.5,uv.x))));float sat=max(c0.r,max(c0.g,c0.b))-min(c0.r,min(c0.g,c0.b));c0*=1.-n*.45*smoothstep(.35,.7,sat);'},
{x:.86,h:.49,b:.55,f:.80,L:[['#fff0de',3.5,-22,58],['#2a8cff',4.0,-140,26],['#2a8cff',4.0,140,26]],a:['#7088c0','#141c38',.9],e:.8,s:['#00030c',.6],r:.62,g:.5,
 A:'float my=uv.y<.55?uv.y:.375+(.690-uv.y)*.85;vec2 q=vec2((uv.x-.5)*1.5,(my-.375)*2.7);float r=length(q),w=smoothstep(.33,.05,r)*(uv.y<.55?1.:step(uv.y,.80));float a=.75*sin(T*.45)*w;q=mat2(cos(a),-sin(a),sin(a),cos(a))*q;vec2 u2=vec2(q.x/1.5+.5,q.y/2.7+.375);if(uv.y>.55)u2.y=.690-(u2.y-.375)/.85;uv=mix(uv,u2,step(.001,w));',
 B:'float sc=step(abs(uv.x-.5),.334)*step(.235,uv.y)*step(uv.y,.475)+step(abs(uv.x-.5),.334)*step(.565,uv.y)*step(uv.y,.80)*.8;c0*=1.+sc*.20*sin(r*34.-T*2.6)*smoothstep(.06,.3,l);'},
{x:.92,h:.62,b:.645,f:.82,L:[['#cfe0ff',2.6,-30,52],['#ffb060',2.9,-118,26],['#ffb060',2.9,118,26]],a:['#5a7ac0','#20283c',1.1],e:1.1,s:['#02040c',.6],r:.46,g:.8,
 B:'if(uv.y<.48){float an=atan(uv.x-.5,.56-uv.y),m=smoothstep(.10,.30,c0.b-c0.r)*smoothstep(.48,.36,uv.y);c0*=1.+m*.38*sin(an*7.+T*.7);}float ph=step(.598,uv.y)*step(uv.y,.652);c0+=ph*smoothstep(.45,.8,l)*(hs(floor(uv*vec2(420.,300.))+floor(T*5.))-.45)*.55;'},
{x:.95,h:.55,b:.66,f:.83,L:[['#fff2dc',2.9,-62,46],['#fff6ea',2.7,116,38],['#ffb868',1.5,-155,44]],a:['#c8a880','#4a3018',1.0],e:1.1,s:['#080402',.6],r:.22,g:0,
 B:'vec2 q=(uv-vec2(.5,.07))*vec2(1.5,1.);c0*=1.+exp(-dot(q,q)*70.)*.22*(vn(vec2(T*7.,uv.x*30.))-.5)*2.;float bm=smoothstep(.16,.42,l)*step(uv.y,.62)*step(.08,uv.y);c0+=bm*.10*(vn(uv*vec2(26.,20.)+vec2(T*.12,-T*.08))-.5);'},
{x:.82,h:.52,b:.615,f:.80,L:[['#c8d8f4',2.2,-30,55],['#3a78ff',3.6,150,26],['#ffd8a0',1.3,-130,30]],a:['#8aa0c4','#30343c',1.15],e:1.1,s:['#040508',.6],r:.36,g:.8,w:1,st:1,
 B:'float bl=smoothstep(.16,.45,c0.b-max(c0.r,c0.g)*.9),lo=step(.62,uv.y)+step(uv.y,.43)*step(.37,uv.y);vec2 mk=vec2(exp(-pow((uv.x-.556)/.0165,2.)),exp(-pow((uv.x-.5855)/.0165,2.)))*bl*lo;vec2 sw=vec2(max(0.,sin(T*6.6)),max(0.,-sin(T*6.6)));c0*=1.-dot(mk,1.-sw)*.62;c0+=dot(mk,sw)*vec3(.09,.14,.18);vec2 q=(uv-vec2(.556,.40))*vec2(1.5,1.),q2=(uv-vec2(.5855,.40))*vec2(1.5,1.);c0+=vec3(.03,.09,.30)*(exp(-dot(q,q)*90.)*sw.x+exp(-dot(q2,q2)*90.)*sw.y);'},
{x:.72,h:.56,b:.60,f:.80,L:[['#bcd2ff',2.7,-152,40],['#a8c0ff',1.7,-30,46],['#58ffb0',2.6,140,34]],a:['#5a7ae0','#8aa0e0',1.1],e:1.1,s:['#081250',.5],r:.05,g:0,
 B:'float au=smoothstep(.06,.34,max(c0.g,c0.r)-c0.b*.55)*step(uv.y,.36);float wv=sin(uv.x*17.+T*.55)*.5+sin(uv.x*41.-T*.9+uv.y*9.)*.3+sin(uv.x*7.-T*.35)*.4;c0*=1.+au*.42*wv;c0+=step(.62,uv.y)*step(.985,hs(floor(uv*vec2(620.,410.))))*max(0.,sin(T*2.+hs(floor(uv*vec2(620.,410.))+3.)*40.))*.35;'},
{x:.80,h:.535,b:.565,f:.80,L:[['#ffffff',2.4,-30,60],['#e8eef8',1.7,-130,40],['#e8eef8',1.7,130,40]],a:['#dfe8f4','#a8a49c',1.5],e:1,s:['#181820',.42],r:0,g:0,cs:.10,
 A:'if(uv.y>.285&&uv.y<.475&&uv.x>.36&&uv.x<.64){vec3 z=texture2D(t,uv).rgb;uv.x+=.0016*sin(uv.y*46.-T*2.1+uv.x*70.)*smoothstep(.1,.3,z.r-z.g)*smoothstep(.29,.36,uv.y);}'},
{x:.92,h:.50,b:.635,f:.81,L:[['#ff8c3c',3.8,170,26],['#ffdcc8',1.9,-35,48],['#ff9a60',2.1,-130,30]],a:['#b088b8','#6a4028',1.15],e:1,s:['#160806',.6],r:0,g:0,
 A:'float m=smoothstep(.495,.52,uv.y)*smoothstep(.635,.60,uv.y)*smoothstep(.60,.63,uv.x)*smoothstep(.83,.80,uv.x);uv.x+=m*.0022*sin(uv.x*52.-T*1.7+uv.y*30.);',
 B:'vec2 q=(uv-vec2(.555,.445))*vec2(1.5,1.);c0+=vec3(.16,.07,.015)*exp(-dot(q,q)*26.)*(.6+.4*sin(T*.8));'},
{x:.78,h:.735,b:.765,f:.885,L:[['#fff0d6',3.5,-38,42],['#cfe4ff',1.6,-140,35],['#ffe8d0',1.8,135,35]],a:['#9cc4f4','#b0a090',1.3],e:1,s:['#1c2230',.55],r:0,g:0,cs:.12},
{x:.88,h:.66,b:.68,f:.86,L:[['#ffb45c',3.8,116,26],['#ffe4c8',2.0,-30,46],['#ffb880',1.7,-130,30]],a:['#d8a8c0','#a06848',1.15],e:1,s:['#281018',.52],r:.05,g:0,
 A:'vec2 bo=vec2(0.);vec2 d1=(uv-vec2(.371,.158))*vec2(1.5,1.),d2=(uv-vec2(.695,.252))*vec2(1.5,1.),d3=(uv-vec2(.851,.098))*vec2(1.5,1.),d4=(uv-vec2(.056,.448))*vec2(1.5,1.);bo+=smoothstep(.085,.05,length(d1))*vec2(.004*sin(T*.31),.010*sin(T*.42));bo+=smoothstep(.075,.045,length(d2))*vec2(-.004*sin(T*.27+1.),.009*sin(T*.37+2.));bo+=smoothstep(.115,.075,length(d3))*vec2(.005*sin(T*.23+3.),.010*sin(T*.33+4.));bo+=smoothstep(.04,.024,length(d4))*vec2(.002*sin(T*.3),.005*sin(T*.4+5.));uv+=bo;if(uv.x>.842&&uv.x<.876&&uv.y>.235&&uv.y<.285)uv.y+=.0022*sin((uv.x-.842)*330.-T*7.)*smoothstep(.844,.862,uv.x);'},
{x:.76,h:.585,b:.675,f:.85,L:[['#fff0d2',3.5,60,44],['#e0ecff',1.6,-32,42],['#fff0d8',1.8,-135,35]],a:['#a8ccf4','#8a7c68',1.3],e:1,s:['#181c26',.55],r:0,g:0,cs:.10,
 A:'if(uv.y<.72&&(uv.x>.745||uv.x<.19)){vec3 z=texture2D(t,uv).rgb;float k=smoothstep(.0,.12,z.g-z.b)*smoothstep(.0,.05,z.g-z.r*.93);uv+=k*vec2(.0016,.0011)*vec2(sin(T*1.5+uv.y*38.),cos(T*1.2+uv.x*44.));}'},
{x:.92,h:.575,b:.595,f:.81,L:[['#ff9c54',3.4,178,26],['#ffdcd4',1.9,-32,48],['#ffae58',2.6,120,28]],a:['#b070b0','#5a2c3c',1.1],e:1,s:['#140616',.55],r:.36,g:.9,
 B:'float fl=.92+.12*vn(vec2(T*3.,uv.x*14.));c0*=mix(1.,fl,smoothstep(.55,.9,l));'},
{x:.92,h:.63,b:.675,f:.84,L:[['#ffcc8a',2.7,-60,40],['#ffb060',2.9,116,26],['#ff7a90',2.3,-162,30]],a:['#7080c0','#3c3040',1.1],e:1.1,s:['#06040c',.58],r:.36,g:1,
 B:'float fl=.88+.24*vn(vec2(T*2.6,uv.x*12.));c0*=mix(1.,fl,smoothstep(.45,.85,l)*smoothstep(.12,.35,c0.g-c0.b));'},
{x:.92,h:.55,b:.61,f:.81,L:[['#ffb050',3.8,126,24],['#ffe0c8',2.0,-32,46],['#ffa870',1.7,-130,28]],a:['#e0a8a0','#8a5c38',1.15],e:1,s:['#240e08',.55],r:0,g:0,
 B:'vec2 q=(uv-vec2(.79,.44))*vec2(1.5,1.);c0+=vec3(.12,.06,.01)*exp(-dot(q,q)*14.)*(.6+.4*sin(T*.7));'},
{x:.80,h:.71,b:.775,f:.885,L:[['#fff4dc',3.9,68,52],['#dceaff',1.7,-35,42],['#ffffff',1.8,-140,40]],a:['#9cc8ff','#d8c4a8',1.35],e:1,s:['#3a3858',.55],r:0,g:0,
 A:'vec2 e1=(uv-vec2(.05,.17))*vec2(1.5,1.),e2=(uv-vec2(.95,.19))*vec2(1.5,1.);float k1=smoothstep(.46,.18,length(e1))*smoothstep(.05,.2,length(e1))*step(uv.y,.40),k2=smoothstep(.46,.18,length(e2))*smoothstep(.05,.2,length(e2))*step(uv.y,.40);uv.y+=.0042*(k1*sin(T*1.1+length(e1)*9.)+k2*sin(T*1.25+2.+length(e2)*9.));'},
{x:.82,h:.60,b:.62,f:.81,L:[['#dfe8f4',2.3,-30,60],['#ffb860',2.1,-118,28],['#ffb860',1.9,122,28]],a:['#a8b4c4','#4a4e54',1.3],e:1.05,s:['#06080c',.52],r:.44,g:.9,w:1,
 B:'float fl=.90+.2*vn(vec2(T*2.2,uv.x*13.));c0*=mix(1.,fl,smoothstep(.5,.85,l)*smoothstep(.1,.4,c0.r-c0.b));'},
{x:.95,h:.61,b:.635,f:.81,L:[['#ffe4c8',2.5,-25,55],['#ff4ad8',3.6,-118,24],['#2ab8ff',3.6,118,24]],a:['#6a6a9c','#2c2428',1.0],e:1.1,s:['#020204',.62],r:.46,g:1,
 A:'vec2 st=(uv-vec2(.496,.54))*vec2(1.5,1.);float sm=smoothstep(.10,.04,length(st*vec2(1.5,.8)));uv+=sm*vec2(.010,.007)*(vec2(vn(uv*vec2(34.,26.)+vec2(0.,T*1.3)),vn(uv*vec2(26.,34.)+vec2(5.,T*1.5)))-.5);',
 B:'float mx=max(c0.r,max(c0.g,c0.b)),sa=mx-min(c0.r,min(c0.g,c0.b));float bb=(1.-smoothstep(.25,.27,uv.x)+smoothstep(.73,.75,uv.x))*(uv.y<.50?smoothstep(.5,.7,mx):smoothstep(.12,.4,mx)*step(.68,uv.y))*smoothstep(.25,.5,sa);float ha=(sin(T*.5+floor(uv.x*4.)*1.3)*.55)*bb;c0=clamp(hue(c0,ha),0.,1.);'},
{x:.92,h:.62,b:.68,f:.82,L:[['#dfe6ff',2.9,176,46],['#ffe4d0',2.0,-32,46],['#ff7ac8',2.9,125,28]],a:['#7a70d0','#3a2848',1.05],e:1.1,s:['#04030e',.55],r:.40,g:1,
 A:'if(uv.y<.45&&(uv.x<.40||uv.x>.60)){vec3 z=texture2D(t,uv).rgb;float k=smoothstep(.04,.2,z.r-z.g);uv+=k*vec2(.0014,.0010)*vec2(sin(T*1.3+uv.y*34.),cos(T*1.1+uv.x*40.));}',
 B:'float fl=.90+.2*vn(vec2(T*2.,uv.x*30.));c0*=mix(1.,fl,smoothstep(.6,.9,l)*step(.28,uv.y));'}];
// титул: площадь ночью, красный дым
PH.t={x:1,h:.645,b:.666,f:.82,r:.40,g:.9,L:[['#ffe0d0',2.6,-30,52],['#ff4a30',3.0,-118,26],['#ff4a30',3.0,118,26]],a:['#a05050','#2a1010',1.0],e:1,s:['#080203',.6],
 A:'float m=smoothstep(.47,.56,uv.y)*smoothstep(.668,.64,uv.y);uv+=m*vec2(.010,.006)*(vec2(vn(uv*vec2(13.,18.)-vec2(T*.22,-T*.10)),vn(uv*vec2(17.,13.)+vec2(4.-T*.16,T*.13)))-.5);',
 B:'float rd=smoothstep(.10,.45,c0.r-c0.g);c0*=1.+rd*.30*(vn(vec2(T*1.6+floor(uv.x*3.)*7.,uv.x*4.))-.45)*smoothstep(.40,.60,uv.y);if(uv.y<.45){float bm=smoothstep(.20,.42,min(c0.g,c0.b)*1.6);c0*=1.+bm*.35*sin(T*.6+uv.x*9.);}'};
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const FS=p=>`precision highp float;uniform sampler2D t;uniform vec2 S;uniform vec4 P,K;uniform vec3 Z;uniform float T,M,Q;varying vec2 v;
float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+vec2(1.,1.)),f.x),f.y);}
vec3 hue(vec3 c,float a){vec3 k=vec3(.57735);float s=sin(a),o=cos(a);return c*o+cross(k,c)*s+k*dot(k,c)*(1.-o);}
float ring(vec2 p,float k){vec2 i=floor(p),f=fract(p);float h=hs(i+k),n=fract(T*(.55+.5*h)+h*9.);vec2 o=vec2(hs(i+3.1+k),hs(i+7.7+k))*.46+.27;float d=length(f-o);return smoothstep(.05,.0,abs(d-n*.30))*(1.-n);}
void main(){vec2 p=vec2(v.x*S.x,(1.-v.y)*S.y);
 float q_=(p.x-S.x*.5)/K.z,y=K.w+(p.y-K.y)/K.z,c=K.x-S.x*.5,dh=K.w-Z.x,tD=dh/max(y-Z.x,.01),t1=min(tD,Z.y),X=c+q_*t1,t2=t1,yb=y;
 if(t1<Z.z){t2=2.*Z.z-t1;yb=Z.x+dh/t2;}
 vec2 uv=vec2((S.x*.5+X/t2-P.x)/P.z,(yb-P.y)/P.w);vec2 gp=vec2(X/M,t1*7.6);float g=smoothstep(Z.y,Z.y*.55,tD);
 ${p.A||''}
 vec3 c0=texture2D(t,uv,Q+(1.-g)*.55).rgb;float l=dot(c0,vec3(.3,.59,.11));
 ${p.B||''}
 ${p.g?`if(g>0.){float hf=max(0.,l-dot(texture2D(t,uv,3.4).rgb,vec3(.3,.59,.11)));c0+=c0/max(l,.06)*hf*g*${(+p.g).toFixed(2)}*(vn(uv*vec2(170.,110.)+vec2(T*.7,T*2.3))*2.-1.)*1.1;}`:''}
 ${p.w?`{float f=smoothstep(2.6,1.1,t1)*g;if(f>0.)c0+=(ring(gp*1.9,0.)+ring(gp*2.7+3.3,5.))*f*(.05+.22*l);}`:''}
 ${p.cs?`{float s_=smoothstep(.45,.75,vn(gp*vec2(.22,.12)+vec2(T*.10,T*.03)));c0*=1.-${p.cs.toFixed(2)}*s_*g;}`:''}
 c0+=(hs(p+fract(T)*61.)-.5)*.016;
 gl_FragColor=vec4(c0,1.);}`;
const geo=new T.PlaneGeometry(2,2),cam=new T.OrthographicCamera(-1,1,1,-1,0,1),ES=new T.Scene();let quad=null;
const PC={};let ORD=[];
// средняя яркость картинки — чтобы ночные фоны освещали бойцов не хуже дневных
function lumOf(im){try{const c=document.createElement('canvas');c.width=24;c.height=16;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0,24,16);const d=x.getImageData(0,0,24,16).data;let s=0;for(let i=0;i<d.length;i+=4)s+=.3*Math.pow(d[i]/255,2.2)+.59*Math.pow(d[i+1]/255,2.2)+.11*Math.pow(d[i+2]/255,2.2);return s/384}catch(e){return .15}}
export const photo=i=>PC[i]&&PC[i].ok?PC[i]:null;
export function needPhoto(i,base){const p=PH[i];if(!p)return Promise.resolve(null);if(PC[i])return PC[i].job;const o=PC[i]={i,p,ok:0};
 o.job=new Promise(ok=>{const im=new Image();im.onload=async()=>{try{await im.decode()}catch(e){}const t=o.tex=new T.Texture(im);t.flipY=false;t.colorSpace=T.NoColorSpace;t.wrapS=t.wrapT=T.MirroredRepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;o.lum=lumOf(im);
  o.u={t:{value:t},S:{value:new T.Vector2()},P:{value:new T.Vector4()},K:{value:new T.Vector4()},Z:{value:new T.Vector3()},T:{value:0},M:{value:1},Q:{value:0}};o.mat=new T.ShaderMaterial({uniforms:o.u,vertexShader:VS,fragmentShader:FS(p),depthTest:false,depthWrite:false,toneMapped:false});o.ok=1;ok(o)};
  im.onerror=()=>{delete PC[i];ok(null)};im.src=base+'a/'+i+'.webp'+K3.q});return o.job}
/** оставляем в памяти только нужные фоны */
export function keepPhotos(L){for(const k in PC)if(k!='t'&&!L.includes(+k)&&PC[k].ok){const o=PC[k];o.tex.dispose();o.mat.dispose();o.env&&o.env.dispose();delete PC[k]}}
export function dropEnv(){for(const k in PC)PC[k].env=null}
/** окружение для бликов и рассеянного света: фото обёрнуто вокруг сцены */
export function envOfPhoto(R,o){if(o.env)return o.env.texture;const s=new T.Scene(),m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,toneMapped:false,uniforms:{t:{value:o.tex},h:{value:o.p.h},k:{value:cl(.20/Math.max(o.lum,.01),.75,3.2)}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'uniform sampler2D t;uniform float h,k;varying vec3 d;void main(){vec3 n=normalize(d);float az=atan(n.x,-n.z),el=asin(clamp(n.y,-1.,1.));vec2 q=vec2(.5+az/1.0472,clamp(h-el/(el>0.?1.15:.9),.03,.97));vec3 c=pow(texture2D(t,q,3.).rgb,vec3(2.2));float l=max(c.r,max(c.g,c.b));c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.62);c*=k*(1.+5.*smoothstep(.45,1.,l));gl_FragColor=vec4(c,1.);}'});
 s.add(new T.Mesh(new T.SphereGeometry(10,32,24),m));const g=new T.PMREMGenerator(R);o.env=g.fromScene(s,.03,.1,50);g.dispose();m.dispose();return o.env.texture}
/** куда лёг кадр: G — линия ног, pp — пикселей в метре */
export function place(o,W,H,G,pp){const p=o.p,hs=Math.max(W*1.05/1.5,G/p.f*1.01),ws=hs*1.5,Y=G-p.f*hs,yh=Y+p.h*hs,dh=G-yh;return{o,X:W/2-ws*(p.cx||.5),Y,ws,hs,yh,e:cl(dh/pp,.72,2.1),zb:dh/Math.max((p.b-p.h)*hs,3),zt:dh/(Y+hs-yh)}}
/** титул: горизонт фото совмещается с горизонтом камеры */
export function placeT(o,W,H,gy,yh,cx=.5){const p=o.p,hs=Math.max(W*1.06/1.5,yh/p.h*1.01),ws=hs*1.5,Y=yh-p.h*hs,dh=gy-yh;return{o,X:W/2-ws*cx,Y,ws,hs,yh,zb:dh/Math.max((p.b-p.h)*hs,3),zt:dh/(Y+hs-yh)}}
export function drawPhoto(R,q,v,time,bias){const o=q.o,u=o.u;u.S.value.set(v.W,v.H);u.P.value.set(q.X,q.Y,q.ws,q.hs);u.K.value.set(v.wx,v.gy,v.ppm/v.wp,v.wg);u.Z.value.set(q.yh,q.zb,q.zt);u.M.value=v.wp;u.T.value=time%600;u.Q.value=bias||0;if(!quad){quad=new T.Mesh(geo,o.mat);quad.frustumCulled=false;ES.add(quad)}quad.material=o.mat;R.render(ES,cam)}
/** прогреть: загрузить картинку в видеопамять и собрать шейдер заранее */
export function warmPhoto(R,o){R.initTexture(o.tex);if(!quad){quad=new T.Mesh(geo,o.mat);quad.frustumCulled=false;ES.add(quad)}quad.material=o.mat;R.compile(ES,cam)}
/** мигалка: сила синего света на бойцах */
export const strobe=t=>.35+.75*Math.abs(Math.sin(t*6.6));
