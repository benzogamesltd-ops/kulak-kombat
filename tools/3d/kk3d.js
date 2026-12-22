// KK3D — трёхмерные бойцы Kulak Kombat (three.js). Модели: MakeHuman (CC0), движения: mocap.cs.cmu.edu
import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {MeshoptDecoder as RefDec} from './node_modules/meshoptimizer/meshopt_decoder_reference.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const Q=T.Quaternion,V=T.Vector3;
export const K3={T,clips:null,bones:null,data:null,q:''};
// ── анимации ──
export async function loadAnim(url){const j=await (await fetch(url)).json(),b=atob(j.b64),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);K3.data=new Int16Array(u.buffer);K3.bones=j.bones;K3.clips=j.clips;return j}
export const NB=22;const SWP=[0,1,2,3,4,5,10,11,12,13,6,7,8,9,18,19,20,21,14,15,16,17];
const PAR=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20];
export function newPose(){return{q:new Float32Array(NB*4),x:new Float32Array(3)}}
// выборка клипа в точке u∈[0,1]
export function sample(name,u,out,mir){const c=K3.clips[name],D=K3.data,st=NB*4+3,n=c.n;let f=Math.max(0,Math.min(1,u))*(n-1);if(c.l)f=((u%1)+1)%1*(n-1);const i=Math.min(n-2,Math.floor(f)),k=f-i,a=c.o+i*st,b=a+st;
 for(let j=0;j<NB;j++){const s=mir?SWP[j]:j,p=a+s*4,r=b+s*4;let x=D[p]*(1-k)+D[r]*k,y=D[p+1]*(1-k)+D[r+1]*k,z=D[p+2]*(1-k)+D[r+2]*k,w=D[p+3]*(1-k)+D[r+3]*k;const l=1/Math.hypot(x,y,z,w);if(mir){y=-y;z=-z}out.q[j*4]=x*l;out.q[j*4+1]=y*l;out.q[j*4+2]=z*l;out.q[j*4+3]=w*l}
 for(let j=0;j<3;j++)out.x[j]=(D[a+NB*4+j]*(1-k)+D[b+NB*4+j]*k)/8000*(mir&&j==0?-1:1);return out}
// время удара: контакт клипа приходится на долю h
export function warp(name,p,h){const c=K3.clips[name].c;if(c==null)return p;return p<h?p/h*c:c+(p-h)/(1-h)*(1-c)}
const _a=new Q(),_b=new Q(),_c=new Q();
export function blend(A,B,k,out){for(let j=0;j<NB*4;j+=4){_a.fromArray(A.q,j);_b.fromArray(B.q,j);_a.slerp(_b,k).toArray(out.q,j)}for(let j=0;j<3;j++)out.x[j]=A.x[j]*(1-k)+B.x[j]*k;return out}
// ── боец ──
export class Fighter{constructor(gltf){this.root=new T.Group();this.scene=gltf.scene;this.root.add(gltf.scene);this.b={};this.mesh={};const ex=this.ex=gltf.scene.userData||{};
  gltf.scene.traverse(o=>{if(o.isBone)this.b[o.name]=o;if(o.isMesh){this.mesh[o.name]=o;o.frustumCulled=false}});
  this.bones=K3.bones.map(n=>this.b[n]);this.rt=K3.bones.map(n=>new Q(...((ex.rt||{})[n]||[0,0,0,1])));this.rti=this.rt.map(q=>q.clone().invert());
  this.curl=Object.entries(ex.curl||{}).map(([n,a])=>({b:this.b[n],ax:new V(...a),n}));this.rest=new V().copy(this.b.pelvis.position);
  // высоты стоп для постановки на землю
  this.scene.updateMatrixWorld(true);const wp=n=>new V().setFromMatrixPosition(this.b[n].matrixWorld);this.hip=wp('pelvis').y;this.feet=['l','r'].map(s=>{const f=wp('foot_'+s),t=wp('ball_'+s);return{f:this.b['foot_'+s],t:this.b['ball_'+s],heel:new V(0,-f.y,-.055),toe:new V(0,-t.y,.075),mid:new V(0,-t.y,0)}});
  this.fist={l:1,r:1};this.gy=0;const hs=ex.head||1.13,hh=ex.hands||1.12;this.b.head.scale.setScalar(hs);this.b.hand_l.scale.setScalar(hh);this.b.hand_r.scale.setScalar(hh)}
 fingers(l,r){for(const c of this.curl){const s=c.n.slice(-1)=='l'?l:r,th=c.n[0]=='t',k=+c.n[c.n.length-3]-1;const a=th?[.35,.55,.7][k]*s:[1.45,1.75,1.15][k]*s;c.b.quaternion.setFromAxisAngle(c.ax,a)}}
 apply(p,opt={}){for(let i=0;i<NB;i++){_a.fromArray(p.q,i*4);const pa=PAR[i];_b.copy(_a).multiply(this.rt[i]);if(pa>=0)_b.premultiply(this.rti[pa]);this.bones[i].quaternion.copy(_b)}
  const pb=this.bones[0];pb.position.set(p.x[0]*this.hip,p.x[1]*this.hip,p.x[2]*this.hip);this.fingers(opt.fl??this.fist.l,opt.fr??this.fist.r);
  this.scene.position.set(0,0,0);this.scene.updateMatrixWorld(true);
  if(!opt.air){let m=9;const v=new V(),inv=_im.copy(this.scene.matrixWorld).invert();for(const f of this.feet)for(const [b,o] of[[f.f,f.heel],[f.t,f.toe],[f.t,f.mid]]){v.copy(o).applyMatrix4(b.matrixWorld).applyMatrix4(inv);m=Math.min(m,v.y)}if(opt.low){for(const [n,r] of LOWP){v.setFromMatrixPosition(this.b[n].matrixWorld).applyMatrix4(inv);m=Math.min(m,v.y-r)}}pb.position.y-=m*(opt.gk??1)}
 }}
const _im=new T.Matrix4(),LOWP=[['pelvis',.12],['spine_03',.13],['head',.02],['neck_01',.09],['upperarm_l',.08],['upperarm_r',.08]];
let DEC=null;async function dec(){if(DEC)return DEC;try{if(MeshoptDecoder.supported){await MeshoptDecoder.ready;DEC=MeshoptDecoder}}catch(e){}return DEC||(DEC=RefDec)}
export async function loadGLB(url){const l=new GLTFLoader();l.setMeshoptDecoder(await dec());l.register(p=>{p.textureLoader=new T.TextureLoader(p.options.manager);return{name:'kkimg'}});return new Promise((a,b)=>l.load(url+K3.q,a,undefined,b))}

// ── материалы ──
const TX={};K3.base='assets/';
export function tex(n,srgb=true){const k=n+srgb;if(!TX[k])TX[k]=new Promise(ok=>new T.TextureLoader().load(K3.base+'t/'+n+'.webp'+K3.q,t=>{t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;ok(t)},undefined,()=>ok(null)));return TX[k]}
export const SH={uRim:{value:new T.Color('#88b4ff')},uRimK:{value:1},uTime:{value:0}};
export function patch(m,o={}){const u=m.userData.u={uTint:{value:new T.Vector4(1,1,1,0)},uLum:{value:.35},uFlash:{value:new T.Vector4(1,1,1,0)},uSkin:{value:o.skin?1:0},uPuff:{value:0},uQuilt:{value:0},uDq:{value:new T.Vector4(0,0,0,1)},uPt:{value:new T.Vector4(0,1.3,.055,0)},uPc:{value:new T.Color('#c0182a')},uFz:{value:new T.Vector4(0,200,.3,0)}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,u,SH);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uPuff;varying vec3 vBp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvBp=position;transformed+=normalize(objectNormal)*uPuff;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec4 uTint,uFlash;uniform float uLum,uSkin,uRimK,uQuilt;uniform vec3 uRim,uPc;uniform vec4 uDq,uPt,uFz;varying vec3 vBp;\nfloat h3(vec3 p){return fract(sin(dot(p,vec3(12.99,78.23,37.72)))*43758.55);}float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}').replace('#include <map_fragment>',`#ifdef USE_MAP
 vec4 sdc=texture2D(map,vMapUv);if(uTint.a>0.){float l=dot(sdc.rgb,vec3(.3,.59,.11))/uLum;sdc.rgb=mix(sdc.rgb,uTint.rgb*clamp(l,.2,1.8),uTint.a);}vec3 bm=vBp*uDq.w+uDq.xyz;if(uPt.x>1.5){sdc.rgb=mix(sdc.rgb,uPc*clamp(dot(sdc.rgb,vec3(.3,.59,.11))/max(uLum,.02)*.0+1.,.6,1.2),1.-smoothstep(uPt.z,uPt.z+.005,abs(bm.y-uPt.y)));}else if(uPt.x>.5){float c1=n3(bm*9.)*.65+n3(bm*21.)*.35,c2=n3(bm*8.+7.)*.65+n3(bm*19.+3.)*.35;sdc.rgb=c1>.56?sdc.rgb*.45:c2>.58?sdc.rgb*vec3(1.75,1.5,1.15):sdc.rgb;}if(uQuilt>0.){float q_=abs(fract(bm.y*13.3)-.5)*2.;sdc.rgb*=.55+.55*smoothstep(0.,.45,1.-q_)*smoothstep(0.,.18,q_);}diffuseColor*=sdc;
#else
 if(uTint.a>0.)diffuseColor.rgb=mix(diffuseColor.rgb,uTint.rgb,uTint.a);
 if(uFz.x>0.){vec3 bm=vBp*uDq.w+uDq.xyz;float a_=n3(bm*uFz.y);if(a_<uFz.z+(1.-uFz.z)*uFz.x*.92)discard;diffuseColor.rgb*=(.55+.60*uFz.x)*(.85+.3*n3(bm*60.));}
#endif`).replace('#include <opaque_fragment>',`{float fv=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);float up=.55+.45*normal.y;outgoingLight+=uRim*uRimK*pow(fv,3.2)*up*.55;if(uSkin>.5){outgoingLight+=diffuseColor.rgb*vec3(.10,.028,.018)*(1.-fv*.5);}outgoingLight=mix(outgoingLight,uFlash.rgb,uFlash.a);}
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'kk'+(o.skin?1:0);return m}
const LUM={};
export async function dress(f){const ex=f.ex,jobs=[],col=c=>new T.Color(c);f.mats={};
 for(const o of Object.values(f.mesh))for(const me of(o.isMesh?[o]:[])){const n=me.material.name,part=me.name.replace(/_\d+$/,''),key=part+'|'+n;let M=f.mats[key];if(!M){const src=me.material,P={roughness:.82,metalness:0,vertexColors:true,side:src.side};
   if(n=='skin')Object.assign(P,{map:src.map,roughness:.5});if(n=='cloth'||n=='robe'||n=='robe2')Object.assign(P,{map:src.map,roughness:ex.rough??.86});if(n=='leather')P.roughness=.4;if(n=='metal')Object.assign(P,{metalness:.92,roughness:.34});if(n=='gold')Object.assign(P,{metalness:1,roughness:.28});if(n=='hands')Object.assign(P,{roughness:.6});if(n=='fur')P.roughness=1;if(n=='gloss')P.roughness=.16;
   if(n=='glass')Object.assign(P,{transparent:true,opacity:ex.glassA??.35,roughness:.08,metalness:.1,depthWrite:false,vertexColors:true});
   if(n=='hands'){P.color=new T.Color(ex.glove||'#ddd');P.roughness=ex.gloveM?.36:ex.gloveL?.38:.8;P.metalness=ex.gloveM?.9:0}
   M=patch(new T.MeshStandardMaterial(P),{skin:n=='skin'});M.name=n;f.mats[key]=M;
   if(n=='cloth'&&ex.garment&&ex.garment!='male_elegantsuit01')jobs.push(tex('n_'+ex.garment,false).then(t=>{if(t){M.normalMap=t;M.normalScale.set(1,-1).multiplyScalar(ex.nk??1);M.needsUpdate=true}}));
   if(n=='shoes'){M.roughness=ex.shoeR??.62;jobs.push(tex(ex.shoe).then(t=>{M.map=t;if(ex.shoeTint&&ex.shoeTint!='#ffffff'){const c=col(ex.shoeTint);M.userData.u.uTint.value.set(c.r,c.g,c.b,1);M.userData.u.uLum.value=ex.shoeL??.22}M.needsUpdate=true}))}
   if(n=='hair'||n=='brow'||n=='lash'){M.side=T.DoubleSide;M.alphaTest=n=='hair'?.42:.03;if(n!='hair'){M.transparent=true;M.depthWrite=false}M.roughness=n=='hair'?.55:.9;if(n!='hair')M.vertexColors=false;const tn=n=='hair'?ex.hair:n=='brow'?ex.brow:ex.lash,ti=n=='hair'?ex.hairTint:n=='brow'?ex.browTint:'#1a1210';jobs.push(tex(tn).then(t=>{M.map=t;if(ti!='#ffffff'){const c=col(ti);M.userData.u.uTint.value.set(c.r,c.g,c.b,1);M.userData.u.uLum.value=n=='hair'?(ex.hairL??.06):.12}M.needsUpdate=true}))}
   if(n=='eyes'){M.roughness=.08;M.vertexColors=false;jobs.push(tex('eye_'+(ex.eye||'brown')).then(t=>{M.map=t;M.needsUpdate=true}))}}
  me.material=M;me.castShadow=n!='glass'&&n!='lash'&&n!='brow';me.receiveShadow=n!='glass';me.frustumCulled=false}
 {const pb=f.b.pelvis;for(const o of Object.values(f.mesh)){if(!o.isSkinnedMesh)continue;const i=o.skeleton.bones.indexOf(pb);if(i<0)continue;const p=new T.Vector3();let b=pb;const ch=[];while(b&&b.isBone){p.add(b.position);b=b.parent}const m=new T.Matrix4().makeTranslation(p).multiply(o.skeleton.boneInverses[i]),e=m.elements;const u=o.material.userData.u;if(u)u.uDq.value.set(e[12],e[13],e[14],e[5])}}
 // морфы лица
 f.face=[];for(const o of Object.values(f.mesh))if(o.morphTargetDictionary)f.face.push(o);await Promise.all(jobs);return f}
export function face(f,e){for(const o of f.face)for(const k in o.morphTargetDictionary)o.morphTargetInfluences[o.morphTargetDictionary[k]]=e[k]||0}
