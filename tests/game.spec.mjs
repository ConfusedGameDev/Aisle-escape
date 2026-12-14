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
