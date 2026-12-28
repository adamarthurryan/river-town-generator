// Opens the town of trials.py in today's viewer, clicks on the priory that was left unfinished, and says what it reads.
// node viewer.cjs FOLDER_OF_THE_VIEWERS TOWN FOLDER_FOR_THE_PICTURE
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [web, town, out] = process.argv.slice(2);

const server = http.createServer((request, response) => {
  const name = path.basename(request.url.split('?')[0]);
  const file = name === 'millford.json' ? town : path.join(web, name);           // the file stands in for a town of the viewer
  if (!fs.existsSync(file)) return response.writeHead(404).end();
  response.writeHead(200, { 'Content-Type': name.endsWith('.json') ? 'application/json' : 'text/html' });
  fs.createReadStream(file).pipe(response);
});

server.listen(0, async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1000, height: 800 } });
  page.on('console', message => message.type() === 'error' && console.log(`console: ${message.text()}`));
  page.on('pageerror', error => console.log(`error: ${error.message}`));
  await page.goto(`http://localhost:${server.address().port}/index.html`);
  await page.waitForTimeout(3000);
  await page.evaluate(() => look(234, 180));
  console.log((await page.evaluate(() => document.getElementById('spot').innerText)).trim());
  await page.screenshot({ path: path.join(out, 'priory.png') });
  await browser.close();
  server.close();
});
