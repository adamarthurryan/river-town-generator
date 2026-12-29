// Opens the towns of `trials.py towns` in today's 2D viewer, new beside old at a like number of homes, and puts
// the pictures on one sheet, viewer.png. It says all that the browser complains of.
//   NODE_PATH=$(npm root -g) node planning/reviews/r3d-trial/viewer.cjs
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const root = path.join(__dirname, '../../..'), towns = path.join(root, 'looks/r3d');
// The town, and the year; the old one is shown when it first had as many homes (`trials.py villages`).
const VIEWS = [
  ['new-1', 1150], ['old-1', 1125],
  ['new-1', 1300], ['old-1', 1265],
  ['new-2', 1300], ['old-2', 1215],
  ['new-3', 1300], ['old-3', 1150],
  ['new-1', 1750], ['old-1', 1750],
];

const server = http.createServer((request, response) => {
  const name = path.basename(request.url.split('?')[0]);
  if (name.endsWith('.json')) {
    response.writeHead(200, { 'Content-Type': 'application/json' });
    return fs.createReadStream(path.join(towns, name)).pipe(response);
  }
  if (name === 'favicon.ico') return response.writeHead(204).end();
  const town = name.replace('.html', '');
  const page = fs.readFileSync(path.join(root, 'web/index.html'), 'utf8')
    .replace(/const TOWNS=\[.*\];/, `const TOWNS=[["${town}","${town}"]];`).replaceAll("'millford'", `"${town}"`);
  response.writeHead(200, { 'Content-Type': 'text/html' });
  response.end(page);
});

server.listen(0, async () => {
  const browser = await chromium.launch();
  const figures = [];
  for (const [town, year] of VIEWS) {
    const context = await browser.newContext({ viewport: { width: 1000, height: 760 } });
    const page = await context.newPage();
    page.on('console', message => message.type() === 'error' && console.log(`console: ${message.text()}`));
    page.on('pageerror', error => console.log(`error: ${error.stack}`));
    await page.goto(`http://localhost:${server.address().port}/${town}.html`);
    await page.waitForTimeout(2000);
    await page.evaluate(year => {
      const slider = document.getElementById('year');
      slider.value = year;
      slider.dispatchEvent(new Event('input'));
    }, year);
    await page.waitForTimeout(1200);
    const picture = (await page.screenshot()).toString('base64');
    figures.push(`<figure><figcaption>${town}, ${year}</figcaption><img src="data:image/png;base64,${picture}"></figure>`);
    console.log(`done: ${town} in ${year}`);
    await context.close();
  }
  const whole = await browser.newPage({ viewport: { width: 1500, height: 100 } });
  await whole.setContent(`<style>body{margin:10px;font:18px sans-serif;display:grid;gap:10px;
    grid-template-columns:1fr 1fr}figure{margin:0}img{width:100%}</style>${figures.join('')}`);
  await whole.screenshot({ path: path.join(__dirname, 'viewer.png'), fullPage: true });
  await browser.close();
  server.close();
});
