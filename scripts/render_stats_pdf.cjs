/* A document renderer, not an interactive browser session.
 * Render the assembled local book with the installed Chromium print engine.
 * Requires PLAYWRIGHT_MODULE and CHROME_EXECUTABLE if not on default paths.
 */
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const playwright = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

(async () => {
  const root = path.resolve(__dirname, '..');
  const input = path.join(root, 'tmp/stats-print/mathematical-statistics-notes.html');
  const output = path.join(root, 'academics/statistics/mathematical-statistics-notes.pdf');
  if (!fs.existsSync(input)) throw new Error('Run print_stats_notes.py first.');
  const browser = await playwright.chromium.launch({
    executablePath: process.env.CHROME_EXECUTABLE,
    headless: true,
  });
  try {
    const page = await browser.newPage();
    const failures = [];
    page.on('pageerror', error => failures.push(error.message));
    await page.goto(pathToFileURL(input).href, {waitUntil: 'load'});
    await page.waitForFunction(() => document.documentElement.dataset.mathReady === 'true', null, {timeout: 60000});
    await page.evaluate(() => document.fonts.ready);
    const audit = await page.evaluate(() => ({
      modules: document.querySelectorAll('.book-module').length,
      solutions: document.querySelectorAll('details[open]').length,
      math: document.querySelectorAll('mjx-container').length,
      errors: [...document.querySelectorAll('mjx-merror')].map(e => e.textContent),
      missing: [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute('href').slice(1)).filter(id => !document.getElementById(id)),
      wideEquations: [...document.querySelectorAll('.equation')].filter(e => e.scrollWidth > e.clientWidth + 2).map(e => ({module:e.closest('article').id, text:e.textContent.slice(0,120)})),
    }));
    if (failures.length || audit.errors.length || audit.missing.length || audit.modules !== 34) {
      throw new Error(JSON.stringify({failures, audit}));
    }
    await page.pdf({
      path: output, format: 'Letter', printBackground: true, preferCSSPageSize: true,
      displayHeaderFooter: true, tagged: true, outline: true,
      headerTemplate: '<div style="font:8px Arial;color:#60706b;width:100%;margin:0 68px;">NUMBERS WITH DAN · MATHEMATICAL STATISTICS</div>',
      footerTemplate: '<div style="font:9px Arial;color:#60706b;width:100%;margin:0 68px;display:flex;justify-content:space-between;"><span>Study edition · December 2026</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
    });
    console.log(JSON.stringify({output, bytes:fs.statSync(output).size, audit}, null, 2));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
