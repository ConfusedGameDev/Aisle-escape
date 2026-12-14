import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
for(const name of ['mika','bruno','yuki']){
 const b=await readFile('assets/characters/'+name+'.glb');
 assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
 const n=b.readUInt32LE(12);assert.equal(b.readUInt32LE(16),0x4e4f534a);
 const g=JSON.parse(b.subarray(20,20+n).toString());
 assert(g.nodes.some(x=>x.name==='CargoSocket'));
 for(const clip of ['Idle','Run','CarryIdle','CarryRun','Guide'])assert(g.animations.some(x=>x.name===clip&&x.channels.length>=5),name+' missing '+clip);
 assert(g.meshes.length>0);console.log(name+' validated: '+b.length+' bytes');
}
