// Opens a town of `grow` in both of today's viewers, beside Millford, and puts the pictures on one sheet.
// It says all that the browser complains of.
//   python -m townkit grow tests/author/hamlet.py --seed 1
//   node planning/reviews/phase-3/viewer.cjs hamlet-1 planning/reviews/phase-3/viewer.png [FOLDER_OF_THREE]
// The 3D viewer loads three.js 0.170 from a CDN. Where that is out of reach, unpack `npm pack three@0.170.0` and
// give its folder `package`.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [town, sheet, three] = process.argv.slice(2);
const web = path.join(__dirname, '../../../web');
const TYPES = { '.html': 'text/html', '.json': 'application/json', '.js': 'text/javascript' };
const VIEWS = [
  ['The hamlet in 1010', `grown/index.html`, 1010],
  ['The hamlet in 1040', `grown/index.html`, 1040],
  ['The hamlet in 1100', `grown/index.html`, 1100],
  ['The hamlet in 1100, in 3D', `grown/3d.html?town=${town}`, 1100],
  ['Millford, of the old generator, in 1100', `index.html`, 1100],
  ['Millford in 1100, in 3D', `3d.html?town=millford`, 1100],
];

const server = http.createServer((request, response) => {
  const file = path.join(web, request.url.split('?')[0]);
  if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) return response.writeHead(404).end();
  response.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'text/plain' });
  fs.createReadStream(file).pipe(response);
});

server.listen(0, async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1000, height: 760 } });
  page.on('console', message => message.type() === 'error' && console.log(`console: ${message.text()}`));
  page.on('pageerror', error => console.log(`error: ${error.stack}`));
  page.on('requestfailed', request => console.log(`failed: ${request.url()}`));
  if (three) await page.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', route => {
    route.fulfill({ path: path.join(three, new URL(route.request().url()).pathname.split('three@0.170.0/')[1]) });
  });
  const figures = [];
  for (const [title, address, year] of VIEWS) {
    await page.goto(`http://localhost:${server.address().port}/${address}`);
    await page.waitForTimeout(3000);
    await page.evaluate(year => {
      const slider = document.getElementById('year');
      slider.value = year;
      slider.dispatchEvent(new Event('input'));
    }, year);
    await page.waitForTimeout(address.includes('3d') ? 6000 : 1200);
    const picture = (await page.screenshot()).toString('base64');
    figures.push(`<figure><figcaption>${title}</figcaption><img src="data:image/png;base64,${picture}"></figure>`);
    console.log(`done: ${title}`);
  }
  const whole = await browser.newPage({ viewport: { width: 1400, height: 100 } });
  await whole.setContent(`<style>body{margin:10px;font:18px sans-serif;display:grid;gap:10px;
    grid-template-columns:1fr 1fr}figure{margin:0}img{width:100%}</style>${figures.join('')}`);
  await whole.screenshot({ path: sheet, fullPage: true });
  await browser.close();
  server.close();
});
