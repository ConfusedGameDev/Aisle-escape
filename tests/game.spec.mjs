import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
const html=readFileSync('index.html','utf8');
for(const mobile of [false,true]){
test('shift lifecycle '+(mobile?'mobile':'desktop'),async({browser})=>{
 const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1280,height:800},isMobile:mobile,hasTouch:mobile});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.route('https://**/*',r=>r.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 await expect(page.locator('#hud')).toBeVisible();
 await expect(page.locator('#menu')).toBeHidden();
 await page.locator('#pause').click();
 await expect(page.locator('#pauseScreen')).toBeVisible();
 await expect(page.locator('#pauseMusic')).toHaveText('Music: off');
 await page.locator('#pauseMusic').click();
 await expect(page.locator('#pauseMusic')).toHaveText('Music: on');
 await page.locator('#pauseMusic').click();
 await page.locator('#resume').click();
 await expect(page.locator('#pauseScreen')).toBeHidden();
 await page.locator('#pause').click();
 await page.locator('#restart').click();
 await expect(page.locator('#hud')).toBeVisible();
 await page.locator('#pause').click();
 await page.locator('#quit').click();
 await expect(page.locator('#menu')).toBeVisible();
 expect(errors).toEqual([]);
 await page.close();
});
}

test('checkout lines advance, release customers and reset',async({page})=>{
 await page.route('https://**/*',r=>r.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 const result=await page.evaluate(()=>{
   newGame();
   elapsed=4;
   customers.forEach(c=>Object.assign(c,{x:-5,z:6-c.id*.25}));
   inviteShoppers();
   const line=customers.filter(c=>c.checkout).sort((a,b)=>a.checkout.slot-b.checkout.slot);
   const [first,second]=line;
   const walk=()=>{elapsed+=.05;for(const c of line)if(c.checkout)visitCheckout(c,.05)};
   const firstDeadline=first.checkout.deadline;
   while(first.checkout && first.checkout.start==null && elapsed<firstDeadline)walk();
   const waiting=first.checkout?.start!=null&&second.checkout?.slot===1&&
     second.checkout.start==null&&dist(first,second)>1;
   // Random walking speeds change arrival time. Wait within the queue deadline.
   const deadline=second.checkout.deadline;
   while(second.checkout && second.checkout.start==null && elapsed<deadline)walk();
   const advanced=!first.checkout&&second.checkout?.start!=null;
   second.alert=.15;walk();
   const interrupted=!second.checkout;
   elapsed=25;inviteShoppers();
   const switched=customers.filter(c=>c.checkout?.x===5).length;
   newGame();
   return [line.length,line.every(c=>!pushesCart(c.id)),waiting,advanced,interrupted,
     switched,queueTurn,nextQueue,customers.some(c=>c.checkout)];
 });
 expect(result).toEqual([2,true,true,true,true,2,0,3,false]);
});

test('stocking, recovery and customer interruption',async({page})=>{
 await page.route('https://**/*',r=>r.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 const result=await page.evaluate(()=>{
   player.x=STORAGE.x;player.z=STORAGE.z;
   elapsed=10;doAction();
   const loaded=inventory.length;
   const dept=inventory[0];
   dropStock(true);
   const dropped=inventory.length===0&&piles.length===1;
   player.x+=3;player.z+=3;
   piles[0].x=player.x;piles[0].z=player.z;
   elapsed+=1;doAction();
   const recovered=inventory.length;
   Object.assign(player,TARGET(DEPTS[dept]));
   elapsed+=1;doAction();
   const delivered=stocked;
   player.x=STORAGE.x;player.z=STORAGE.z;
   elapsed+=1;doAction();
   immunity=0;catchPlayer(customers[0]);
   return {loaded,dropped,recovered,delivered,score,interrupted:!!escort&&inventory.length===0&&caught===1};
 });
 expect(result).toEqual({loaded:1,dropped:true,recovered:1,delivered:1,score:100,interrupted:true});
});

test('actual Three.js renderer stays active through a shift',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.route('https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js',r=>r.fulfill({contentType:'application/javascript',headers:{'access-control-allow-origin':'*'},body:readFileSync('node_modules/three/build/three.module.js','utf8')}));
 await page.route('https://esm.sh/**',r=>r.abort());
 await page.setContent(html);
 await expect(page.locator('#rendererlabel')).toHaveText('THREE.JS / 3D',{timeout:15000});
 await page.locator('#start').click();
 await expect(page.locator('#hud')).toBeVisible();
 await page.evaluate(()=>{Object.assign(player,STORAGE);elapsed=10;doAction();const dept=inventory[0];Object.assign(player,TARGET(DEPTS[dept]));elapsed+=1;doAction();});
 await page.waitForTimeout(500);
 expect(await page.evaluate(()=>({active:!!render3,stocked}))).toEqual({active:true,stocked:1});
 await page.locator('#pause').click();
 await page.locator('#resume').click();
 expect(await page.evaluate(()=>!!render3)).toBe(true);
 expect(errors).toEqual([]);
});

test('Blender market and animated clerk load during a shift',async({page})=>{
 page.on('console',msg=>{if(msg.type()==='error'&&msg.text().includes('Shader Error'))errors.push(msg.text())});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 const three='https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js';
 const headers={'access-control-allow-origin':'*'};
 await page.route('https://**/*',route=>{
   const url=new URL(route.request().url());
   if(url.pathname==='/')return route.fulfill({contentType:'text/html',body:html.replace(
     'render3={reset,resize,render}', 'window.inspectStore=()=>({world,pmesh,cmeshes,updatePerson,aisleSigns,streaks:scene.getObjectByName("SpeedStreaks")});render3={reset,resize,render}')});
   if(url.pathname.startsWith('/assets/')&&url.pathname.endsWith('.glb'))
     return route.fulfill({path:url.pathname.slice(1)});
   const file=url.href===three?'build/three.module.js':url.pathname.split('0.160.1/')[1];
   if(!file)return route.abort();
   const body=readFileSync('node_modules/three/'+file,'utf8').replaceAll("from 'three'","from '"+three+"'");
   return route.fulfill({contentType:'application/javascript',headers,body});
 });
 await page.goto('https://aisle.test/');
 await expect(page.locator('#rendererlabel')).toHaveText('THREE.JS / 3D',{timeout:15000});
 await page.locator('#start').click();
 await page.waitForFunction(()=>inspectStore().pmesh?.action && inspectStore().world.getObjectByName('Rack'));
 const counts=await page.evaluate(()=>{
   const {world,pmesh,cmeshes}=inspectStore();
   return [world.getObjectByName('Rack').count,world.getObjectByName('Cart').count,
     ...DEPTS.map((_,i)=>world.getObjectByName('Product'+i).count),
     cmeshes.filter(m=>m.arms[0].name.startsWith('Sleeve')).length,pmesh.clips.size];
 });
 expect(counts).toEqual([6,6,42,42,42,42,42,42,8,6]);
 const storefront=await page.evaluate(()=>{
   const {world}=inspectStore();
   const tills=world.getObjectByName('Checkout');
   tills.computeBoundingBox();
   const posters=[];
   world.traverse(o=>{if(o.name.startsWith('Endcap'))posters.push(o.material.map)});
   return [tills.count,tills.boundingBox.min.z>=LIMIT.z1,posters.length,new Set(posters).size,
     !!world.getObjectByName('Cashier2'),!!world.getObjectByName('Cashier4')];
 });
 expect(storefront).toEqual([5,true,12,6,true,true]);
 const carts=await page.evaluate(()=>{
   const {cmeshes,updatePerson}=inspectStore();
   return cmeshes.flatMap((m,i)=>{
     if(!m.cart)return [];
     const a={...customers[i],x:5,z:0,angle:0,walk:4};
     updatePerson(a,m,false);
     const grip=m.arms.every(arm=>{
       const hand=arm.position.clone().set(0,-.536,0).applyQuaternion(arm.quaternion).add(arm.position);
       return Math.abs(hand.z-(m.cart.position.z-.46*m.cart.scale.z))<.01 &&
         Math.abs(hand.y-1.076)<.01 && Math.abs(hand.x)<.41;
     });
     const grounded=m.g.position.y===0 && m.g.rotation.z===0;
     // Facing the bakery from the west should turn the basket clear.
     updatePerson({...a,x:-1.9,z:-3,angle:Math.PI/2},m,false);
     const yaw=m.g.rotation.y;
     const clear=!blocked(-1.9+1.035*Math.sin(yaw),-3+1.035*Math.cos(yaw),.465);
     return [grip&&grounded&&clear&&m.cart.children.length===2];
   });
 });
 expect(carts).toEqual([true,true,true]);
 const browsing=await page.evaluate(()=>{
   const {cmeshes,updatePerson}=inspectStore();
   const customer=id=>({...customers[id],x:DEPTS[2].x-2.1,z:DEPTS[2].z,
     angle:0,nextBrowse:0,alert:0,cool:0,browse:null});
   const c=customer(3),m=cmeshes[3];
   const stopped=browseShelf(c,1.3);
   updatePerson(c,m,false);
   const inspecting=m.sample?.visible&&m.sample.name==='Product2'&&
     Math.abs(c.angle-Math.PI/2)<.01;
   const resumed=!browseShelf(c,1.4)&&!browseShelf(c,.1);
   updatePerson(c,m,false);
   const hidden=!m.sample.visible;
   const other=customer(7);
   browseShelf(other,1);
   other.alert=.2;
   const interrupted=!browseShelf(other,.1)&&!other.browse;
   const outfits=!!m.g.getObjectByName('Shopper3')&&!!cmeshes[7].g.getObjectByName('Shopper4');
   return [stopped,inspecting,resumed,hidden,interrupted,outfits,!browseShelf(customer(0),1)];
 });
 expect(browsing).toEqual(Array(7).fill(true));
 const reactions=await page.evaluate(()=>{
   const {cmeshes,updatePerson}=inspectStore();
   return cmeshes.map((m,id)=>{
     const a={...customers[id],x:5,z:1,angle:0,walk:0,browse:null,alert:.95};
     updatePerson(a,m,false);
     const notice=m.head.morphTargetDictionary.Notice;
     const reacts=m.head.morphTargetInfluences[notice]===1&&m.ex.visible&&
       Math.abs(m.head.rotation.y)>.1&&
       (m.cart?m.arms.every(arm=>Math.abs(arm.rotation.x+Math.atan2(.458,.279))<.01)
              :m.arms[0].rotation.z<0);
     const sole=i=>m.feet[i].localToWorld(m.feet[i].position.clone().set(0,-.159,0));
     const step=m.cart ? .39 : .46;
     const start=sole(0);
     a.alert=0;
     let planted=true,raised=false,second;
     for(let k=1;k<=32;k++){
       a.walk=5*step*k/16;a.z=1+step*k/16;
       updatePerson(a,m,false);
       if(k===16)second=sole(1);
       const side=k<=16?0:1;
       const foot=sole(side);
       planted&&=Math.abs(foot.y)<.003&&foot.distanceTo(side?second:start)<.003;
       raised||=sole(1-side).y>.08&&m.knees[1-side].rotation.x>.6;
     }
     return reacts&&!m.ex.visible&&m.head.morphTargetInfluences[notice]===0&&
       m.arms[0].rotation.z===0&&planted&&raised;
   });
 });
 expect(reactions).toEqual(Array(8).fill(true));
 const transitions=await page.evaluate(()=>{
   const {pmesh:m,updatePerson}=inspectStore();
   const a={...player};
   const saved={inventory,escort};
   function step(dx){
     a.x+=dx;
     updatePerson(a,m,true);
     return m.action.getClip().name;
   }
   try{
     inventory=[];escort=null;
     const result=[step(0),step(.09)];
     const phase=m.phase;
     inventory=[0];
     result.push(step(.09),Math.round(((m.phase-phase+1)%1)*216),step(0));
     inventory=[];
     escort={customer:customers[0],dept:0};
     result.push(step(.09),step(0));
     return result;
   }finally{
     inventory=saved.inventory;escort=saved.escort;
     updatePerson(player,m,true);
   }
 });
 expect(transitions).toEqual(['Idle','Run','CarryRun',9,'CarryIdle','GuideRun','Guide']);
 if(process.env.CLERK_PREVIEW){
   const png=await page.evaluate(async three=>{
     const T=await import(three);
     const {GLTFLoader}=await import('https://esm.sh/three@0.160.1/examples/jsm/loaders/GLTFLoader.js');
     const loader=new GLTFLoader();
     const scene=new T.Scene(),camera=new T.OrthographicCamera(-2.03,2.03,1.15,-1.15,.01,20);
     camera.position.set(0,1.04,6);
     const painter=clerkMaterial(T);
     const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
     renderer.setSize(1624,920);
     renderer.setClearColor(0xe6ddff);
     const dancers=[];
     for(const [i,name] of ['mika','bruno','yuki'].entries()){
       const asset=await loader.loadAsync('assets/characters/'+name+'.glb');
       asset.scene.traverse(o=>{if(o.isMesh)o.material=painter});
       const mixer=new T.AnimationMixer(asset.scene);
       const idle=mixer.clipAction(asset.animations.find(c=>c.name==='Idle')).play();
       const run=mixer.clipAction(asset.animations.find(c=>c.name==='Run')).play().setEffectiveWeight(0);
       dancers.push({idle,run,mixer,face:asset.scene.getObjectByName('Head')});
       mixer.update(.12);
       asset.scene.position.x=(i-1)*1.29;
       asset.scene.rotation.y=[.20,0,-.19][i];
       scene.add(asset.scene);
     }
     const ink=inkRenderer(T,renderer);
     const capture=(portrait=false)=>{
       if(portrait)renderer.render(scene,camera);
       else ink(scene,camera);
       return renderer.domElement.toDataURL().split(',')[1];
     };
     const data=[capture()];
     for(const clerk of scene.children)clerk.rotation.y+=Math.PI;
     data.push(capture());
     renderer.setSize(812,460);
     for(const [i,clerk] of scene.children.entries())clerk.rotation.y=[.9,-.43,-1.02][i];
     for(let f=0;f<96;f++){
       const t=f/24;
       for(const [i,{idle,run,mixer,face}] of dancers.entries()){
         const weight=Math.max(0,Math.min(1,(t-1.1)*4,(3.65-t)*4));
         run.setEffectiveWeight(weight);
         idle.setEffectiveWeight(1-weight);
         mixer.setTime(t);
         animateExpression(face,t,weight,run.time/run.getClip().duration,i*.23);
       }
       data.push(capture());
     }
     renderer.setSize(480,320);
     renderer.setClearColor(0x000000,0);
     camera.left=-.72;camera.right=.72;camera.top=.48;camera.bottom=-.48;
     camera.position.y=1.60;
     camera.updateProjectionMatrix();
     for(const [i,clerk] of scene.children.entries()){
       scene.children.forEach(o=>o.visible=o===clerk);
       clerk.position.x=0;
       clerk.rotation.y=[.32,-.26,-.18][i];
       data.push(capture(true));
       animateExpression(dancers[i].face,.85,0,0);
       data.push(capture(true));
     }
     renderer.dispose();
     return data;
   },three);
   const {writeFileSync}=await import('node:fs');
   for(const [i,frame] of png.slice(2,-6).entries())writeFileSync(test.info().outputPath('frame-'+i+'.png'),Buffer.from(frame,'base64'));
   for(const [i,name] of ['mika','bruno','yuki'].entries())writeFileSync('assets/portraits/'+name+'.png',Buffer.from(png.at(i*2-6),'base64'));
   for(const [i,name] of ['mika','bruno','yuki'].entries())writeFileSync(test.info().outputPath(name+'-blink.png'),Buffer.from(png.at(i*2-5),'base64'));
   writeFileSync('art/lineup-toon-v8.png',Buffer.from(png[0],'base64'));
   writeFileSync('art/lineup-toon-back-v8.png',Buffer.from(png[1],'base64'));
 }
 await page.screenshot({path:test.info().outputPath('aisle-store.png')});
 for(const [x,z,label] of [[2.2,-3,'stocking'],[0,-6.25,'behind-rack']]){
   await page.evaluate(([x,z])=>{Object.assign(player,{x,z,angle:0});inventory=[1];immunity=100},[x,z]);
   await page.waitForTimeout(750);
   expect(await page.evaluate(()=>!!render3 && inspectStore().pmesh.crate.visible)).toBe(true);
   await page.screenshot({path:test.info().outputPath(label+'.png')});
   if(label==='stocking'){
     expect(await page.evaluate(()=>inspectStore().aisleSigns[1].userData.count)).toBe(1);
     await expect(page.locator('#context')).toHaveText('Stock Bakery ×1');
     await page.evaluate(()=>{inventory=[1,1,1];doAction()});
     await expect(page.locator('#toast.delivery')).toHaveText('Bakery ×3+300');
     await page.waitForFunction(()=>inspectStore().aisleSigns[1].userData.count===0);
     await expect(page.locator('#context')).toBeHidden();
     await page.waitForTimeout(230);
     await page.screenshot({path:test.info().outputPath('delivery.png')});
   }
 }
 await page.evaluate(()=>{Object.assign(player,{x:3,z:1.6});inventory=[];immunity=100});
 await page.keyboard.down('d');
 await page.waitForFunction(()=>inspectStore().streaks.visible);
 await page.waitForTimeout(180);
 await page.screenshot({path:test.info().outputPath('running.png')});
 await page.keyboard.up('d');
 await page.waitForFunction(()=>!inspectStore().streaks.visible);
 await page.emulateMedia({reducedMotion:'reduce'});
 await page.keyboard.down('a');
 await page.waitForTimeout(220);
 expect(await page.evaluate(()=>inspectStore().streaks.visible)).toBe(false);
 await page.keyboard.up('a');
 expect(errors).toEqual([]);
});

for(const mobile of [false,true]){
 test('published build starts in 3D '+(mobile?'mobile':'desktop'),async({browser})=>{
   const live=process.env.AISLE_LIVE==='1';
   const origin=live?'https://aisle-escape.vercel.app':'https://aisle.test';
   const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1280,height:800},isMobile:mobile,hasTouch:mobile});
   const errors=[],loaded=new Set();
   page.on('pageerror',error=>errors.push(error.message));
   page.on('response',response=>{
     if(response.ok())loaded.add(new URL(response.url()).pathname);
     else errors.push(response.status()+' '+response.url());
   });
   await page.route('**/*',route=>{
     const url=new URL(route.request().url());
     if(url.origin!==origin){errors.push(url.href);return route.abort()}
     if(live)return route.continue();
     return route.fulfill({path:'dist'+(url.pathname==='/'?'/index.html':url.pathname)});
   });
   await page.goto(origin+'/');
   await expect(page.locator('.portrait img.ready')).toHaveCount(3);
   await expect(page.locator('#rendererlabel')).toHaveText('THREE.JS / 3D',{timeout:15000});
   await expect(page.locator('#menu')).toHaveClass(/showcase/);
   await page.screenshot({path:test.info().outputPath('menu.png')});
   await page.locator('#menuMusic').click();
   await page.waitForFunction(()=>audio.track?.currentTime>.12 && !audio.track.paused);
   expect(await page.evaluate(()=>audio.track.loop)).toBe(true);
   await expect(page.locator('#menuMusic .beatMeter')).toBeVisible();
   await page.waitForFunction(()=>document.querySelector('#menuMusic i').style.transform.startsWith('scaleY'));
   const clerk=mobile?'yuki':'bruno';
   await page.locator('[data-char="'+(mobile?2:1)+'"]').click();
   await page.locator('#start').click();
   for(const path of ['/assets/market.glb','/assets/characters/'+clerk+'.glb']){
     await expect.poll(()=>loaded.has(path)).toBe(true);
   }
   await expect(page.locator('#hud')).toBeVisible();
   await page.waitForFunction(()=>!!render3);
   await page.screenshot({path:test.info().outputPath('shift.png')});
   await page.locator('#pause').click();
   await expect(page.locator('#pauseScreen')).toBeVisible();
   const pausedAt=await page.evaluate(()=>audio.track.paused?audio.track.currentTime:-1);
   expect(pausedAt).toBeGreaterThan(.1);
   await page.locator('#resume').click();
   await page.waitForFunction(t=>audio.track.currentTime>t+.12,pausedAt);
   await page.locator('#mute').click();
   expect(await page.evaluate(()=>audio.track.paused)).toBe(true);
   await expect(page.locator('#mute .beatMeter')).toBeHidden();
   expect(errors).toEqual([]);
   await page.close();
 });
}

async function setupCheckout(page){
 await page.evaluate(()=>{
   window.arriveAtTill=(lane=0)=>{
     const x=TILLS[lane].x;
     const shopper=customers[lane+1];
     Object.assign(shopper,{x,z:12.28,alert:0,checkout:{x,slot:0,deadline:elapsed+28}});
     visitCheckout(shopper,0);
   };
 });
}

test('patience, deadlines, rating cutoffs and pause use shift time',async({page})=>{
 await page.route('https://**/*',route=>route.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 await setupCheckout(page);
 const data=await page.evaluate(()=>{
   const ratings=[0,1499,1500,3199,3200,4999,5000].map(starsFor);
   const sample=ticket(1,25,300);
   const timeline=[0,10,19,25].map(t=>{
     elapsed=sample.due-25+t;
     return [mood(sample),payout(sample)];
   });
   newGame();
   arriveAtTill();tick(0,10);
   const first=order.till;
   const c=customers[0];
   immunity=0;catchPlayer(c);
   const before=[remaining,payout(escort),payout(order)];
   setMode('pause');tick(0,20);
   const after=[remaining,payout(escort),payout(order)];
   setMode('play');
   tick(0,25);
   const escortExpired=!escort && missed===1 && served===0 && score===0;
   tick(0,10);
   const tillExpired=!order && missed===2 && score===0;
   arriveAtTill(1);tick(0,10);
   const second=order.till;
   remaining=.05;tick(.1);
   const result=[mode,remaining,score,missed];
   newGame();
   const reset=[mode,remaining,missed,deliveries,score,order,escort];
   return {ratings,timeline,first,second,before,after,escortExpired,tillExpired,result,reset};
 });
 expect(data.ratings).toEqual([0,0,1,1,2,2,3]);
 expect(data.timeline).toEqual([[0,300],[1,180],[2,75],[2,0]]);
 expect(data.first).toBe(0);
 expect(data.second).toBe(1);
 expect(data.before).toEqual(data.after);
 expect(data.escortExpired&&data.tillExpired).toBe(true);
 expect(data.result).toEqual(['end',0,0,3]);
 expect(data.reset).toEqual(['play',240,0,0,0,null,null]);
});

test('registers require the correct stock, and escorts require customer arrival',async({page})=>{
 await page.route('https://**/*',route=>route.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 await setupCheckout(page);
 const data=await page.evaluate(()=>{
   arriveAtTill();startCall();order.dept=2;
   inventory=[0,0];
   Object.assign(player,deliverySpots[0]);doAction();
   const wrongItem=[deliveries,score,inventory.length];
   elapsed+=1;Object.assign(player,TARGET(DEPTS[2]));doAction();
   const picked=[...inventory];
   elapsed+=1;doAction();
   Object.assign(player,deliverySpots[1]);elapsed+=1;doAction();
   const wrongTill=[deliveries,score,inventory.length];
   Object.assign(player,deliverySpots[0]);
   dropStock();elapsed+=1;doAction();
   const recovered=inventory.includes(2)&&!piles.length;
   elapsed=order.due-17.5;doAction();
   if(customers[1].checkout)throw Error("Customer stayed after delivery");
   const delivered=[deliveries,score,...inventory];
   arriveAtTill(1);startCall();order.dept=0;
   Object.assign(player,deliverySpots[1]);elapsed=order.due-7;doAction();
   const slower=[deliveries,score,inventory.length];
   const c=customers[0];
   immunity=0;catchPlayer(c);escort.dept=4;
   Object.assign(player,TARGET(DEPTS[4]));Object.assign(c,STORAGE);
   tick(0);const waiting=!!escort&&served===0;
   Object.assign(c,player);elapsed=escort.due-5;tick(0);
   const guided=[served,score,escort===null];
   return {wrongItem,picked,wrongTill,recovered,delivered,slower,waiting,guided};
 });
 expect(data.wrongItem).toEqual([0,0,2]);
 expect(data.picked).toEqual([0,0,2]);
 expect(data.wrongTill).toEqual([0,0,3]);
 expect(data.recovered).toBe(true);
 expect(data.delivered).toEqual([1,225,0,0]);
 expect(data.slower).toEqual([2,315,1]);
 expect(data.waiting).toBe(true);
 expect(data.guided).toEqual([1,375,true]);
});

for(const mobile of [false,true]){
 test('timed order in the store and final stars '+(mobile?'mobile':'desktop'),async({browser})=>{
   const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1280,height:800},isMobile:mobile,hasTouch:mobile});
   const errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   const live=process.env.AISLE_LIVE==='1';
   if(!live)await page.route('https://aisle.test/**',route=>{
     const path=new URL(route.request().url()).pathname;
     return route.fulfill({path:'dist'+(path==='/'?'/index.html':path)});
   });
   await page.goto(live?'https://aisle-escape.vercel.app/':'https://aisle.test/');
   await expect(page.locator('#menu')).toHaveClass(/showcase/);
   await page.locator('#start').click();
 await setupCheckout(page);
   await page.evaluate(()=>{
     immunity=100;arriveAtTill();startCall();order.dept=3;toastTime=0;$('toast').classList.remove('show');
     Object.assign(player,TARGET(DEPTS[3]));
   });
   await expect(page.locator('#requests')).toContainText('Fetch Drinks');
   const interact=()=>mobile?page.locator('#action').tap():page.keyboard.press('e');
   await interact();
   await expect(page.locator('#requests')).toContainText('Deliver Drinks');
   await page.evaluate(()=>{dropStock(true);player.z-=2.5;});
   await expect(page.locator('#requests')).toContainText('↓ Recover Drinks');
   await page.screenshot({path:test.info().outputPath('recover.png')});
   await page.evaluate(()=>{Object.assign(player,TARGET(DEPTS[3]));lastAction=-1;});
   await expect(page.locator('#actionLabel')).toHaveText('PICK UP');
   await interact();
   await expect(page.locator('#requests')).toContainText('Deliver Drinks');
   await page.evaluate(()=>{Object.assign(player,deliverySpots[0]);order.due=elapsed+8;lastAction=-1;});
   await expect(page.locator('#requests')).toContainText('Angry');
   await expect(page.locator('#actionLabel')).toHaveText('SERVE');
   await page.waitForTimeout(600);
   await page.screenshot({path:test.info().outputPath('register.png')});
   await interact();
   await expect.poll(()=>page.evaluate(()=>deliveries)).toBe(1);
   await page.evaluate(()=>{
     arriveAtTill(1);startCall();immunity=0;catchPlayer(customers[0]);
     Object.assign(player,{x:-4,z:2});Object.assign(escort.customer,{x:-2.7,z:2});
     escort.dept=0;escort.due=elapsed+5;
     toastTime=0;$('toast').classList.remove('show');
   });
   await expect(page.locator('.request')).toHaveCount(2);
   await page.waitForTimeout(550);
   await page.screenshot({path:test.info().outputPath('patience.png')});
   await page.evaluate(()=>{
     closeEscort();closeCall();stocked=41;score=4700;inventory=[2];lastAction=-1;
     Object.assign(player,TARGET(DEPTS[2]));remaining=60;doAction();
   });
   await expect(page.locator('#reportStars .won')).toHaveCount(3);
   await expect(page.locator('#results')).toContainText('5100');
   await page.screenshot({path:test.info().outputPath('stars.png')});
   await page.locator('#again').click();
   await expect(page.locator('#requests')).toBeEmpty();
   expect(errors).toEqual([]);
   await page.close();
 });
}

test('register recovery wins over closer stock and clears on timeout',async({page})=>{
 await page.route('https://**/*',route=>route.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 await setupCheckout(page);
 const result=await page.evaluate(()=>{
   arriveAtTill();startCall();order.dept=2;order.picked=true;
   const other={x:player.x,z:player.z,items:[0]};
   const wanted={x:player.x+1.2,z:player.z,items:[1,2]};
   piles=[other,wanted];
   inventory=Array(CLERKS[selected].cap-1).fill(0);
   const prompt=context().text;
   doAction();
   const picked=orderReady() && wanted.items.join()==='1' && other.items.join()==='0';
   dropStock();
   const marked=!!recoveryPile();
   elapsed=order.due;serviceTimers();
   return {prompt,picked,marked,cleared:recoveryPile()===null};
 });
 expect(result).toEqual({prompt:'Recover register item',picked:true,marked:true,cleared:true});
});

test('solid shoppers and staffed register requests',async({page})=>{
 await page.route('https://**/*',r=>r.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 const result=await page.evaluate(()=>{
   newGame();
   customers.forEach((c,i)=>Object.assign(c,{x:5,z:i}));
   const c=customers[1];
   Object.assign(player,{x:-5,z:3});
   Object.assign(c,{x:-5,z:5});
   move(player,0,5);
   const blockedPlayer=player.z<=4.12 && player.z>4;
   move(c,0,-5);
   const blockedShopper=c.z-player.z>=.88;
   move(player,1.5,0);move(player,0,3);
   const passedAround=player.z>7;
   elapsed=10;serviceTimers();
   const empty=!order;
   Object.assign(player,{x:0,z:0});
   inviteShoppers();
   const head=customers.find(a=>a.checkout?.slot===0);
   serviceTimers();
   const walking=!order;
   for(let i=0;i<500&&!order;i++){
     elapsed+=.05;visitCheckout(head,.05);serviceTimers();
   }
   const arrived=order.shopper===head&&TILLS[order.till].x===head.checkout.x;
   const at={x:head.x,z:head.z};
   elapsed=order.due-1;immunity=0;catchPlayer(head);visitCheckout(head,.1);
   const held=!!head.checkout&&!escort&&dist(at,head)===0;
   elapsed=order.due;serviceTimers();
   return {blockedPlayer,blockedShopper,passedAround,empty,walking,arrived,held,released:!head.checkout&&!order};
 });
 expect(result).toEqual({blockedPlayer:true,blockedShopper:true,passedAround:true,empty:true,walking:true,arrived:true,held:true,released:true});
});

for(const startX of [-5,-7.65])test('walk out between two converging shoppers at x='+startX,async({page})=>{
 await page.route('https://**/*',r=>r.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 const result=await page.evaluate(x=>{
   newGame();
   immunity=100;
   customers=customers.slice(1,3);
   Object.assign(player,{x,z:3});
   customers.forEach((c,i)=>Object.assign(c,{x:x+(i ? .75 : -.75),z:3.5,goal:player}));
   keys.add('s');
   let distance=Infinity;
   for(let i=0;i<60;i++){
     tick(1/60);
     for(const c of customers)distance=Math.min(distance,dist(c,player));
   }
   keys.clear();
   return {distance,z:player.z};
 },startX);
 expect(result.distance).toBeGreaterThanOrEqual(.88);
 expect(result.z).toBeGreaterThan(5);
});

test('cart yields into the open aisle beside a waiting customer',async({page})=>{
 await page.route('https://**/*',r=>r.abort());
 await page.setContent(html);
 await page.locator('#start').click();
 await setupCheckout(page);
 const result=await page.evaluate(()=>{
   newGame();
   immunity=100;
   customers=customers.slice(0,2);
   arriveAtTill();startCall();
   const [cart,waiting]=customers;
   const anchor={x:waiting.x,z:waiting.z};
   Object.assign(player,{x:-4.1,z:11.25});
   Object.assign(cart,{x:-5.2,z:11.25,goal:player});
   keys.add('a');
   let clearance=Infinity;
   for(let i=0;i<55;i++){
     tick(1/60);
     clearance=Math.min(clearance,dist(cart,waiting),dist(cart,player));
   }
   keys.clear();
   return {clearance,x:player.x,stayed:order?.shopper===waiting&&dist(anchor,waiting)===0};
 });
 expect(result.stayed).toBe(true);
 expect(result.clearance).toBeGreaterThanOrEqual(1.04);
 expect(result.x).toBeLessThan(-6);
});
