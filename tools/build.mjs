import {copyFile, mkdir, readFile, writeFile} from 'node:fs/promises';
import './validate-characters.mjs';
import './check-stride.mjs';

// Only game files belong in the public directory.
async function publish(source, target=source){
  await mkdir('dist/'+target.slice(0,target.lastIndexOf('/')), {recursive:true});
  await copyFile(source,'dist/'+target);
}
for(const name of ['mika','bruno','yuki']){
  await publish('assets/characters/'+name+'.glb');
  await publish('assets/portraits/'+name+'.png');
}
await publish('assets/market.glb');
await publish('assets/night-shift.mp3');
for(const path of ['build/three.module.js','examples/jsm/loaders/GLTFLoader.js',
  'examples/jsm/utils/BufferGeometryUtils.js','LICENSE']){
  await publish('node_modules/three/'+path,'vendor/three/'+path);
}
const source=await readFile('index.html','utf8');
const local=source.replace('https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js','three')
  .replace('https://esm.sh/three@0.160.1/examples/jsm/loaders/GLTFLoader.js','./vendor/three/examples/jsm/loaders/GLTFLoader.js')
  .replace('<head>','<head><script type="importmap">{"imports":{"three":"./vendor/three/build/three.module.js"}}</script>');
if(local.includes('https://'))throw Error('Unexpected remote dependency in game HTML');
await writeFile('dist/index.html',local);
