const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const types = {'.html':'text/html','.js':'text/javascript','.woff2':'font/woff2'};
const srv = http.createServer((q, r) => { const f = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, {'Content-Type': types[path.extname(f)] || 'application/octet-stream'}); r.end(d); }); }).listen(8765);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 } });
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.log('CONSOLE', m.text()));
  const shots = (process.argv[2] || '1,2,3,4,5,6').split(',');
  for (const s of shots) {
    const t = Date.now();
    await p.goto(`http://localhost:8765/index.html?shot=${s}`);
    await p.waitForFunction(() => window.__done, null, { timeout: 120000 });
    await p.screenshot({ path: `out/shot${s}.png` });
    console.log('shot', s, (Date.now() - t) + 'ms');
  }
  await b.close(); srv.close();
})();
