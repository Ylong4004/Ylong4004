/* Technical asset packing only: lossless rectangular crops of the approved
 * imagegen frames. No drawing, recoloring, interpolation, or AI calls here. */
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..');
const SOURCE = path.join(ROOT, 'assets/source');
const OUTPUT = path.join(SOURCE, 'sprites');

const CROPS = [
  { input: 'fimel-studio-original.png', output: 'fimel-wordmark.png', box: [130, 490, 1000, 380] },
  { input: 'pixel-workshop-night.png', output: 'window-night.png', box: [1300, 10, 350, 370] },
  { input: 'pixel-workshop-day.png', output: 'window-day.png', box: [1300, 10, 350, 370] },
  { input: 'pixel-workshop-night-typing.png', output: 'typing-night.png', box: [675, 610, 145, 105] },
  { input: 'pixel-workshop-day-typing.png', output: 'typing-day.png', box: [675, 610, 145, 105] },
];

(async () => {
  const options = { headless: true };
  if (process.env.PIXEL_BROWSER_PATH) options.executablePath = process.env.PIXEL_BROWSER_PATH;
  else if (process.platform === 'win32') options.channel = 'msedge';
  const browser = await chromium.launch(options);
  fs.mkdirSync(OUTPUT, { recursive: true });
  try {
    const page = await browser.newPage();
    const manifest = [];
    for (const item of CROPS) {
      const bytes = fs.readFileSync(path.join(SOURCE, item.input));
      const uri = 'data:image/png;base64,' + bytes.toString('base64');
      const data = await page.evaluate(async ({uri, box}) => {
        const image = new Image(); image.src = uri; await image.decode();
        const [x,y,width,height] = box;
        if (x+width>image.width || y+height>image.height) throw new Error('Crop exceeds source bounds.');
        const canvas = document.createElement('canvas');
        canvas.width=width; canvas.height=height;
        const context=canvas.getContext('2d'); context.imageSmoothingEnabled=false;
        context.drawImage(image,x,y,width,height,0,0,width,height);
        return canvas.toDataURL('image/png').split(',')[1];
      }, {uri,box:item.box});
      fs.writeFileSync(path.join(OUTPUT,item.output),Buffer.from(data,'base64'));
      manifest.push(item);
    }
    fs.writeFileSync(path.join(OUTPUT,'manifest.json'),JSON.stringify({schema:1,crops:manifest},null,2)+'\n');
    console.log(`Exported ${CROPS.length} lossless animation/brand crops.`);
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exit(1)});
