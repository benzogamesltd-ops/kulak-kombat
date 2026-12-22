// сжатие бойцов: текстуры → WebP внутрь GLB, квантование + meshopt
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS,EXTTextureWebP} from '@gltf-transform/extensions';
import {quantize,meshopt,simplifyPrimitive,weld,prune} from '@gltf-transform/functions';import {MeshoptEncoder,MeshoptSimplifier,MeshoptDecoder} from 'meshoptimizer';import sharp from 'sharp';import fs from 'fs';
await MeshoptEncoder.ready;await MeshoptSimplifier.ready;await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const D='build/c/',O='build/out/';fs.mkdirSync(O,{recursive:true});const list=process.argv.slice(2);
for(const n of list.length?list:fs.readdirSync(D).filter(f=>f.endsWith('.raw.glb')).map(f=>f.slice(0,-8))){
 const d=await io.read(D+n+'.raw.glb'),r=d.getRoot();d.createExtension(EXTTextureWebP).setRequired(true);const ex=r.listScenes()[0].getExtras();
 for(const k of ['skin','cloth','robe','robe2']){const f=D+n+'_'+k+'.png';if(!fs.existsSync(f))continue;const q=k=='skin'?80:76;const img=await sharp(f).webp({quality:q,effort:6}).toBuffer();const t=d.createTexture(k).setMimeType('image/webp').setImage(new Uint8Array(img));let used=false;for(const m of r.listMaterials())if(m.getName()==k){m.setBaseColorTexture(t);used=true}if(!used)t.dispose()}
 // объединяем материалы с одинаковым именем
 const by={};for(const m of r.listMaterials()){const k=m.getName();if(by[k]){for(const p of m.listParents())if(p.propertyType=='Primitive')p.setMaterial(by[k]);m.dispose()}else by[k]=m}
 // упрощаем тяжёлые части
 for(const me of r.listMeshes())for(const p of me.listPrimitives()){const c=p.getAttribute('POSITION').getCount(),lim={top:3200,pants:1700,skin:9999,hands:9999,hair:3200,shoes:1500}[me.getName()]||2600;if(c>lim&&!p.listTargets().length)simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:lim/c,error:.012})}
 await d.transform(prune({keepAttributes:true,keepLeaves:true,keepExtras:true}),quantize({quantizePosition:14,quantizeNormal:8,quantizeTexcoord:12,quantizeColor:8,quantizeWeight:8,quantizationVolume:'scene'}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizationVolume:'scene',quantizePosition:14,quantizeNormal:8,quantizeTexcoord:12}));
 const b=await io.writeBinary(d);fs.writeFileSync(O+n+'.glb',b);console.log(n,(b.length/1024).toFixed(0)+' КБ',r.listMeshes().map(m=>m.getName()+':'+m.listPrimitives().reduce((a,p)=>a+p.getAttribute('POSITION').getCount(),0)).join(' '))}
