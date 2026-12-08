/* Optional browser regression checks. No script is sent to GitHub readers. */
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const { pathToFileURL }=require('node:url');
const { chromium }=require('playwright');
const ROOT=path.resolve(__dirname,'..');
const OUT=path.join(ROOT,'docs/previews');

(async()=>{
 const options={headless:true};
 if(process.env.PIXEL_BROWSER_PATH) options.executablePath=process.env.PIXEL_BROWSER_PATH;
 else if(process.platform==='win32') options.channel='msedge';
 const browser=await chromium.launch(options);
 fs.mkdirSync(OUT,{recursive:true});
 fs.mkdirSync(path.join(ROOT,'.preview'),{recursive:true});
 const results=[];
 try{
  for(const theme of ['dark','light']){
   const page=await browser.newPage({viewport:{width:1672,height:941},reducedMotion:'no-preference'});
   await page.goto(pathToFileURL(path.join(ROOT,`assets/generated/room-${theme}.svg`)).href);
   await page.evaluate(()=>{document.documentElement.setAttribute('width','1672');document.documentElement.setAttribute('height','941');for(const a of document.getAnimations()){a.pause();a.currentTime=0;}});
   async function phase(target,time){await page.evaluate(({target,time})=>{for(const a of document.getAnimations())if(a.effect.target.matches(target))a.currentTime=time;},{target,time});}
   const hand={x:675,y:610,width:145,height:105};
   const head={x:852,y:397,width:160,height:145};
   const pane={x:1300,y:10,width:350,height:370};
   const mullion={x:1466,y:55,width:6,height:110};
   const logo={x:112,y:88,width:418,height:159};
   const baseHand=await page.screenshot({clip:hand});
   const baseHead=await page.screenshot({clip:head});
   await phase('.typing',400);
   const activeHand=await page.screenshot({clip:hand});
   const activeHead=await page.screenshot({clip:head});
   assert(!baseHand.equals(activeHand),'The typing hand must visibly change.');
   assert(baseHead.equals(activeHead),'Typing must not move the head or the whole scene.');
   fs.writeFileSync(path.join(OUT,`typing-${theme}-a.png`),baseHand);
   fs.writeFileSync(path.join(OUT,`typing-${theme}-b.png`),activeHand);
   await phase('.typing',0);
   const firstWindow=await page.screenshot({clip:pane});
   const firstFrame=await page.screenshot({clip:mullion});
   await phase('.window-cycle',19200);
   const secondWindow=await page.screenshot({clip:pane});
   const secondFrame=await page.screenshot({clip:mullion});
   assert(!firstWindow.equals(secondWindow),'The window must show another time of day.');
   assert(firstFrame.equals(secondFrame),'The window frame must remain stationary.');
   await page.screenshot({path:path.join(OUT,`room-${theme}-opposite-window.png`)});
   await phase('.window-cycle',0);
   const firstBrand=await page.screenshot({clip:logo});
   await phase('.brand-scan',4800);
   const secondBrand=await page.screenshot({clip:logo});
   assert(!firstBrand.equals(secondBrand),'The original wordmark should receive a scan.');
   await page.emulateMedia({reducedMotion:'reduce'});
   const reduced=await page.evaluate(()=>({count:document.getAnimations().length,typing:getComputedStyle(document.querySelector('.typing')).opacity,window:getComputedStyle(document.querySelector('.window-cycle')).opacity}));
   assert.equal(reduced.count,0,'Reduced motion must stop all CSS animation.');
   assert.equal(reduced.typing,'0');assert.equal(reduced.window,'0');
   results.push({theme,typingChangesHand:true,headStaysStill:true,dayNightChangesWindow:true,windowFrameStaysStill:true,wordmarkScanVisible:true,reducedMotionStopsAll:true});
   await page.close();
  }
  console.log(JSON.stringify(results,null,2));
  fs.writeFileSync(path.join(ROOT,'.preview/motion-checks.json'),JSON.stringify(results,null,2)+'\n');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1)});
