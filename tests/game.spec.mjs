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
