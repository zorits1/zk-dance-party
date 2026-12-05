import fs from 'fs';
import * as THREE from 'three';
import {FBXLoader} from 'three/examples/jsm/loaders/FBXLoader.js';
const [,, inDir, outDir]=process.argv;
fs.mkdirSync(outDir,{recursive:true});
const NAMES=['Hips','LeftUpLeg','RightUpLeg','Spine','LeftLeg','RightLeg','Spine1','LeftFoot','RightFoot','Spine2','LeftToeBase','RightToeBase','Neck','LeftShoulder','RightShoulder','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand','LeftHandIndex1','RightHandIndex1'];
const ld=new FBXLoader();
for(const f of fs.readdirSync(inDir).filter(x=>x.endsWith('.fbx'))){
  try{
    const b=fs.readFileSync(inDir+'/'+f); const ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);
    const o=ld.parse(ab,'');
    const bones={}; o.traverse(n=>{ if(n.isBone||n.name.startsWith('mixamorig')) bones[n.name.replace(/^mixamorig:?/,'')]=n });
    const clip=o.animations[0]; if(!clip){console.log('NOANIM',f);continue}
    const mx=new THREE.AnimationMixer(o); const act=mx.clipAction(clip); act.play();
    const fps=30, L=Math.floor(clip.duration*fps)+1, out=new Float32Array(L*24*3);
    let miss=NAMES.filter(n=>!bones[n]); 
    const v=new THREE.Vector3();
    for(let i=0;i<L;i++){ mx.setTime(i/fps); o.updateMatrixWorld(true);
      NAMES.forEach((n,j)=>{ const b=bones[n]||bones['Hips']; b.getWorldPosition(v); out.set([v.x,v.y,v.z],(i*24+j)*3) }) }
    fs.writeFileSync(outDir+'/'+f.replace(/\.fbx$/,'.f32'),Buffer.from(out.buffer));
    fs.writeFileSync(outDir+'/'+f.replace(/\.fbx$/,'.json'),JSON.stringify({L,fps,dur:clip.duration,miss}));
    console.log('OK',f,L,'frames',miss.length?('missing '+miss):'');
  }catch(e){console.log('ERR',f,e.message.slice(0,120))}
}
