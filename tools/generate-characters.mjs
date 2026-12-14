import * as T from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { mkdir, writeFile } from 'node:fs/promises';
globalThis.FileReader=class {readAsArrayBuffer(b){b.arrayBuffer().then(v=>{this.result=v;this.onloadend?.()})} readAsDataURL(b){b.arrayBuffer().then(v=>{this.result='data:'+b.type+';base64,'+Buffer.from(v).toString('base64');this.onloadend?.()})}};
const specs=[['mika',0xff782c,0xefb98e,1],['bruno',0x30243b,0x986044,1.3],['yuki',0x64e8b2,0xe8b998,.9]];
await mkdir('assets/characters',{recursive:true});
for(const [name,hair,skin,broad] of specs){
 const root=new T.Group();root.name=name;
 const mats=new Map();function mesh(p,n,g,c,x,y,z,sx=1,sy=1,sz=1){if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:.85}));let m=new T.Mesh(g,mats.get(c));m.name=n;m.position.set(x,y,z);m.scale.set(sx,sy,sz);p.add(m);return m}
 const ball=new T.SphereGeometry(1,16,12), cube=new T.BoxGeometry(1,1,1);
 const ell=(p,n,c,x,y,z,a,b,d)=>mesh(p,n,ball,c,x,y,z,a,b,d);
 const box=(p,n,c,x,y,z,a,b,d)=>mesh(p,n,cube,c,x,y,z,a,b,d);
 const purple=0x59318b,lime=0xd7ff32,dark=0x251638;
 const torso=new T.Group();torso.name='Torso';torso.position.y=.9;root.add(torso);
 ell(torso,'Jacket',purple,0,0,0,.39*broad,.43,.27);
 box(torso,'Apron',dark,0,-.03,.24,.48*broad,.47,.08);
 box(torso,'Badge',lime,.15,.13,.3,.17,.09,.025);
 const head=new T.Group();head.name='Head';head.position.y=.72;torso.add(head);
 ell(head,'Face',skin,0,0,0,.46*broad,.42,.39);
 for(const side of [-1,1]){ell(head,'Ear',skin,side*.43*broad,0,0,.1,.14,.1);ell(head,'Eye',0xfff5de,side*.15,.04,.34,.105,.13,.06);ell(head,'Pupil',dark,side*.15,.04,.39,.052,.08,.025)}
 ell(head,'Nose',skin,0,-.06,.39,.08,.07,.08);
 for(let j=0;j<5;j++){let t=ell(head,'Hair',hair,(j-2)*.15,.23,.19,.14,.21,.17);t.rotation.z=(j-2)*.22}
 ell(head,'Hat',purple,0,.36,-.04,.47*broad,.19,.42);
 if(name==='yuki'){ell(head,'Pom',lime,0,.56,0,.11,.11,.11);for(const x of [-.15,.15])mesh(head,'Glasses',new T.TorusGeometry(.13,.025,8,20),dark,x,.04,.42);}
 else box(head,'Visor',lime,0,.28,.34,.65*broad,.07,.44);
 const legs=[],arms=[];
 for(const side of [-1,1]){const suffix=side<0?'L':'R';let leg=new T.Group();leg.name='Leg'+suffix;leg.position.set(side*.18*broad,.55,0);root.add(leg);ell(leg,'Trouser',dark,0,-.2,0,.14*broad,.27,.14);ell(leg,'Sneaker',lime,0,-.4,.12,.22*broad,.14,.31);box(leg,'Sole',0xfff4dc,0,-.51,.12,.39*broad,.08,.48);legs.push(leg);let arm=new T.Group();arm.name='Arm'+suffix;arm.position.set(side*.43*broad,.23,0);torso.add(arm);ell(arm,'Sleeve',purple,0,-.16,0,.15*broad,.23,.15);ell(arm,'Hand',skin,0,-.4,0,.11,.13,.11);arms.push(arm)}
 const socket=new T.Object3D();socket.name='CargoSocket';socket.position.set(0,-.08,.5);torso.add(socket);
 const clips=[];for(const [clip,run,carry] of [['Idle',false,false],['Run',true,false],['CarryIdle',false,true],['CarryRun',true,true],['Guide',true,false]]){const tracks=[];const times=[0,.25,.5,.75,1];for(let i=0;i<2;i++){const sign=i?1:-1;const qtrack=(node,angles)=>new T.QuaternionKeyframeTrack(node.name+'.quaternion',times,angles.flatMap(a=>[Math.sin(a/2),0,0,Math.cos(a/2)]));tracks.push(qtrack(legs[i],run?[0,sign*.55,0,-sign*.55,0]:[0,0,0,0,0]));tracks.push(qtrack(arms[i],carry?Array(5).fill(-1.1):run?[0,-sign*.4,0,sign*.4,0]:[0,0,0,0,0]));}tracks.push(new T.VectorKeyframeTrack('Torso.position',times,(run?[.9,.96,.9,.96,.9]:[.9,.91,.9,.91,.9]).flatMap(y=>[0,y,0])));clips.push(new T.AnimationClip(clip,1,tracks))}
 const glb=await new GLTFExporter().parseAsync(root,{binary:true,animations:clips});await writeFile('assets/characters/'+name+'.glb',Buffer.from(glb));
 console.log('Generated '+name+'.glb');
}
