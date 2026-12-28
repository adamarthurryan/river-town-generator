// Opens the town of build_world.py in both viewers, and says all that the browser complains of.
// node pictures.cjs FOLDER_OF_THE_VIEWERS FOLDER_FOR_THE_PICTURES [FOLDER_OF_THREE]
// 3d.html loads three.js 0.170.0 from the web. Where that is closed, give the folder of the npm package.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [web, out, three] = process.argv.slice(2);

const TYPES = { '.html': 'text/html', '.json': 'application/json' };
const server = http.createServer((request, response) => {
  const file = path.join(web, path.basename(request.url.split('?')[0]));
  if (!fs.existsSync(file)) return response.writeHead(404).end();
  response.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(response);
});

async function look(browser, page_name, years) {
  const page = await browser.newPage({ viewport: { width: 1000, height: 960 }, deviceScaleFactor: 2 });
  page.on('console', message => message.type() === 'error' && console.log(`${page_name} console: ${message.text()} ${message.location().url}`));
  page.on('pageerror', error => console.log(`${page_name} error: ${error.message}`));
  page.on('requestfailed', request => console.log(`${page_name} not loaded: ${request.url()}`));
  if (three) await page.route('**/npm/three@*/**', route => route.fulfill({ path: path.join(three, route.request().url().split(/three@[^/]*\//)[1]), contentType: 'text/javascript' }));
  await page.goto(`http://localhost:${server.address().port}/${page_name}.html`);
  await page.waitForTimeout(4000);
  for (const year of years) {
    await page.evaluate(year => {
      const slider = document.getElementById('year');
      slider.value = year;
      slider.dispatchEvent(new Event('input'));
    }, year);
    await page.waitForTimeout(1200);
    const said = await page.evaluate(() => ['yr', 'ev', 'load'].map(id => document.getElementById(id)).map(e => e && !e.hidden ? e.textContent.trim() : ''));
    console.log(`${page_name} ${year}: ${said.join(' | ')}`);
    await page.screenshot({ path: path.join(out, `${page_name}-${year}.png`) });
  }
  await page.close();
}

server.listen(0, async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  await look(browser, 'index', [1000, 1140, 1150, 1300]);
  await look(browser, '3d', [1140, 1300]);
  await browser.close();
  server.close();
});
