// Rasterize schematic SVG panels to JPEG. usage: node rasterize.js jobs.json
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 320, height: 250 }, deviceScaleFactor: 2.5 });
  for (const j of jobs) {
    const svg = fs.readFileSync(j.svg, 'utf8').replace('<svg ', '<svg width="320" height="250" ');
    await page.setContent(`<html><head><style>body{margin:0}</style></head><body>${svg}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: j.out, type: 'jpeg', quality: 84, clip: { x: 0, y: 0, width: 320, height: 250 } });
  }
  await browser.close();
})();
