// Render an HTML file to PDF with Chromium (Playwright). usage: node render.js in.html out.pdf "Volume N"
const { chromium } = require('playwright');
(async () => {
  const [inp, out, vol] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + inp, { waitUntil: 'load', timeout: 600000 });
  await page.evaluate(() => document.fonts.ready);
  const footer = `<div style="width:100%;font-family:'Noto Sans',sans-serif;font-size:7.5px;color:#6b7a88;padding:0 12mm;display:flex;justify-content:space-between;">
    <span>Complete Ultrasound Diseases &amp; Radiology Terminology – A to Z · ${vol}</span>
    <span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;
  await page.pdf({
    path: out, format: 'A4', printBackground: true, outline: true, tagged: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer,
    margin: { top: '13mm', bottom: '15mm', left: '12mm', right: '12mm' }, timeout: 0,
  });
  await browser.close();
})();
