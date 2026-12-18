const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async()=>{
  const out=path.resolve('output/video/lovable_viewport_recording'); fs.mkdirSync(out,{recursive:true});
  const browser=await chromium.launch({headless:true, executablePath:'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe'});
  const context=await browser.newContext({viewport:{width:1280,height:720}, recordVideo:{dir:out,size:{width:1280,height:720}}});
  const page=await context.newPage(); await page.goto('http://127.0.0.1:5173'); await page.waitForLoadState('networkidle');
  await page.waitForTimeout(10000);
  await page.getByRole('button',{name:'Générer l’audio'}).click(); await page.waitForTimeout(25000);
  await page.getByRole('button',{name:'Majao → Mambo'}).click(); await page.waitForTimeout(3000);
  await page.getByRole('button',{name:'Musique réelle'}).click(); await page.waitForTimeout(18000);
  await page.getByRole('button',{name:'Multi-modèles'}).click(); await page.waitForTimeout(18000);
  await page.getByRole('button',{name:'Exercice'}).click(); await page.waitForTimeout(55000);
  await page.screenshot({path:'output/video/lovable_viewport_final.png'});
  await page.close(); await context.close(); await browser.close();
  const files=fs.readdirSync(out); console.log(files.join('\n'));
})();
