import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {AnimationMixer,Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

for(const name of ['mika','bruno','yuki']){
  const bytes=await readFile('assets/characters/'+name+'.glb');
  const {scene,animations}=await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer,'');
  const mixer=new AnimationMixer(scene);
  const box=new Box3(), position=new Vector3();
  for(const clip of animations){
    assert(clip.tracks.every(track=>track.times[0]===0),name+' late start '+clip.name);
    if(!clip.name.endsWith('Run'))continue;
    const action=mixer.clipAction(clip).play();
    let slide=0,minY=Infinity;
    for(let i=0;i<120;i++){
      mixer.setTime(clip.duration*i/120);
      scene.updateMatrixWorld(true);
      for(const [side,offset] of [['L',0],['R',60]]){
        const foot=scene.getObjectByName('Ankle'+side);
        minY=Math.min(minY,box.setFromObject(foot,true).min.y);
        const phase=((i+offset)%120)/120;
        if(phase<=1/3){
          foot.getWorldPosition(position);
          slide=Math.max(slide,Math.abs(position.z+phase*2.16-.36));
        }
      }
    }
    assert(minY>=-.001 && minY<.005 && slide<.002,name+' '+clip.name+' floor '+minY+' slide '+slide);
    console.log(name,clip.name,'lowest sole',minY.toFixed(5),'max slide',slide.toFixed(5));
    action.stop();
  }
}
