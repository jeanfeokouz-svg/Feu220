const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const types = {'.html':'text/html','.js':'text/javascript','.woff2':'font/woff2','.json':'application/json'};
const port = 8800 + Math.floor(Math.random()*100);
const srv = http.createServer((q, r) => { const f = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, {'Content-Type': types[path.extname(f)] || 'application/octet-stream'}); r.end(d); }); }).listen(port);
const [mode, a, b, pr='2', fps='24', outDir='frames'] = process.argv.slice(2);
(async () => {
  const br = await chromium.launch({ args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await br.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type()==='error' && console.log('CONSOLE', m.text()));
  await p.goto(`http://localhost:${port}/scene.html?pr=2`);
  await p.waitForFunction(() => window.__ready, null, { timeout: 120000 });
  fs.mkdirSync(outDir, { recursive: true });
  if (mode === 'preview') {
    const tl = JSON.parse(fs.readFileSync('timeline.json'));
    for (const s of tl.shots) { const t = s.start + s.dur * (+a || 0.5); await p.evaluate(t => window.renderAt(t), t); await p.screenshot({ path: `${outDir}/p${s.id.padStart(2,'0')}.jpg`, type: 'jpeg', quality: 85 }); }
  } else {
    const f0 = +a, f1 = +b; const t0 = Date.now();
    for (let f = f0; f < f1; f++) { await p.evaluate(t => window.renderAt(t), f / +fps); await p.screenshot({ path: `${outDir}/f${String(f).padStart(5,'0')}.jpg`, type: 'jpeg', quality: 92 }); if ((f - f0) % 100 === 0) console.log('frame', f, ((Date.now()-t0)/(f-f0+1)).toFixed(0)+'ms/f'); }
  }
  await br.close(); srv.close();
})();
