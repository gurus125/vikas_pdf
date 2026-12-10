// Render an HTML file to PDF with Chromium (Playwright). usage: node render.js in.html out.pdf
const { chromium } = require('playwright');
(async () => {
  const [inp, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + inp, { waitUntil: 'load', timeout: 600000 });
  await page.evaluate(() => document.fonts.ready);
  const footer = `<div style="width:100%;font-family:'Noto Sans',sans-serif;font-size:7px;color:#8a8f98;padding:0 12mm;display:flex;justify-content:space-between;">
    <span>Pharmacology A to Z for MBBS · Organ-wise &amp; Disease-wise</span>
    <span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;
  await page.pdf({
    path: out, format: 'A4', printBackground: true, outline: true, tagged: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer,
    margin: { top: '14mm', bottom: '15mm', left: '12mm', right: '12mm' }, timeout: 0,
  });
  await browser.close();
})();
