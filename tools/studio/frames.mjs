// Seek a built project in headless Chrome and save JPEG frames plus every layout problem the page reports or that can be measured.
//   node frames.mjs <project dir> <jobs.json> <out.json>     jobs: { width, height, samples: [{ t, jpg }] }
import { execFileSync } from 'child_process';
import { createRequire } from 'module';
import fs from 'fs';
import http from 'http';
import os from 'os';
import path from 'path';
import { fileURLToPath } from 'url';

const [dirArg, jobsPath, outPath] = process.argv.slice(2), dir = path.resolve(dirArg), jobs = JSON.parse(fs.readFileSync(jobsPath, 'utf8'));
const win = process.platform === 'win32', need = createRequire(import.meta.url);
const puppeteer = need('puppeteer-core');
const chrome = execFileSync(process.execPath, [fileURLToPath(new URL('../../node_modules/hyperframes/bin/hyperframes.mjs', import.meta.url)), 'browser', 'path'], { encoding: 'utf8', cwd: os.tmpdir() }).trim().split('\n').pop();
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp4': 'video/mp4', '.wav': 'audio/wav', '.woff2': 'font/woff2', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  const file = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
  if (!file.startsWith(dir) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
  const size = fs.statSync(file).size, type = TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream', m = /bytes=(\d*)-(\d*)/.exec(req.headers.range || '');
  if (m) {
    const a = +m[1] || 0, b = m[2] ? +m[2] : size - 1;
    res.writeHead(206, { 'Content-Type': type, 'Content-Range': `bytes ${a}-${b}/${size}`, 'Accept-Ranges': 'bytes', 'Content-Length': b - a + 1 });
    fs.createReadStream(file, { start: a, end: b }).pipe(res);
  } else { res.writeHead(200, { 'Content-Type': type, 'Accept-Ranges': 'bytes', 'Content-Length': size }); fs.createReadStream(file).pipe(res); }
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const gpu = win ? ['--use-angle=d3d11', '--enable-gpu'] : ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: [...gpu, '--ignore-gpu-blocklist', '--mute-audio'] });
const out = [];
try {
  const page = await browser.newPage(), errors = [];
  await page.setViewport({ width: jobs.width, height: jobs.height });
  page.on('pageerror', (e) => errors.push(String(e.message || e)));
  page.on('console', (m) => { if (m.type() === 'error' && !/404|favicon/.test(m.text())) errors.push(m.text()); });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`, { waitUntil: 'load', timeout: 60000 });
  await page.evaluate(() => Promise.race([window.__hf.buildReady.kit, new Promise((ok) => setTimeout(ok, 30000))]));
  for (const s of jobs.samples) {
    const issues = await page.evaluate(async (t) => {
      window.__kitIssues = [];
      try { window.__mkRender(t); window.__mkRender(t); } catch (e) { return [{ kind: 'scene error', text: String(e.message || e).slice(0, 200) }]; }
      for (const v of document.querySelectorAll('video.cl')) {   // HyperFrames plays these in the render; here they are seeked
        const st = +v.dataset.start, on = t >= st && t < st + +v.dataset.duration; v.style.display = on ? 'block' : 'none';
        if (on) { v.currentTime = t - st + +(v.dataset.mediaStart || 0); await new Promise((ok) => { v.onseeked = ok; setTimeout(ok, 2500); }); }
      }
      const W = innerWidth, H = innerHeight, bad = [...window.__kitIssues], seen = (e) => { for (let n = e; n && n.nodeType === 1; n = n.parentNode) { if (n.getAttribute('visibility') === 'hidden') return 0; const o = n.getAttribute('opacity') ?? n.style?.opacity; if (o !== null && o !== '' && +o < 0.35) return 0; } return 1; };
      const items = [...document.querySelectorAll('#art svg text, #ui .mk')].filter((e) => e.textContent.trim() && !e.closest('defs, [data-transit], [data-travel="1"]') && seen(e)).map((e) => ({ e, s: e.textContent.trim().slice(0, 60), r: e.getBoundingClientRect() }));
      const cap = [...document.querySelectorAll('#captions .mk')].filter((e) => e.textContent.trim() && +e.style.opacity > 0.3).map((e) => e.getBoundingClientRect())[0];
      const cut = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
      for (const q of items) {
        if (q.r.left < 8 || q.r.right > W - 8 || q.r.top < 8 || q.r.bottom > H - 8) bad.push({ kind: 'text leaves the frame', text: q.s });
        if (cap && cut(q.r, cap) > 200) bad.push({ kind: 'caption covers text', text: q.s });
      }
      for (let i = 0; i < items.length; i++) for (let j = 0; j < i; j++) { const a = items[i], b = items[j]; if (a.e.contains(b.e) || b.e.contains(a.e)) continue; if (cut(a.r, b.r) > 0.22 * Math.min(a.r.width * a.r.height, b.r.width * b.r.height)) bad.push({ kind: 'text on text', text: `${b.s} / ${a.s}` }); }
      return bad.map((q) => (typeof q === 'string' ? { kind: 'scene', text: q } : q));
    }, s.t);
    if (s.jpg) await page.screenshot({ path: s.jpg, type: 'jpeg', quality: 82 });
    out.push({ t: s.t, issues });
  }
  if (errors.length) out.push({ t: -1, issues: [...new Set(errors)].map((e) => ({ kind: 'page error', text: e.slice(0, 200) })) });
} finally { await browser.close(); server.close(); }
fs.writeFileSync(outPath, JSON.stringify(out, null, 1));
