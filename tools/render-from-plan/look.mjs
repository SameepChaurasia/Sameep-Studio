// Build-time look check (D1): open a built motion-kit project in headless Chrome, seek each sample with __mkRender and
// measure the laid-out page — text cut/overflowing or outside the frame, captions on other text, text on text, the kit's
// own reports (window.__kitIssues: canvas text that did not fit) — and optionally save a JPEG of the frame.
//   node look.mjs <project dir> <jobs.json> <out.json>
// jobs: { width, height, captionZone?: [x0,y0,x1,y1] (% of frame, burned-in captions of long videos),
//         samples: [{ id, t, png? }] }  ->  out: [{ id, t, issues: [{ kind, text }] }]
import { execFileSync } from 'child_process';
import { createRequire } from 'module';
import fs from 'fs';
import http from 'http';
import os from 'os';
import path from 'path';
import { fileURLToPath } from 'url';

const [dirArg, jobsPath, outPath] = process.argv.slice(2);
const dir = path.resolve(dirArg);
const jobs = JSON.parse(fs.readFileSync(jobsPath, 'utf8'));
const puppeteer = createRequire(import.meta.url)('puppeteer-core');
const chrome = execFileSync(process.execPath, [fileURLToPath(new URL('../../node_modules/hyperframes/bin/hyperframes.mjs', import.meta.url)), 'browser', 'path'], { encoding: 'utf8', cwd: os.tmpdir() }).trim().split('\n').pop();

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp4': 'video/mp4', '.wav': 'audio/wav', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf' };
const server = http.createServer((req, res) => {   // static files with byte ranges (video seeking needs them)
  const file = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
  if (!file.startsWith(path.resolve(dir)) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
  const size = fs.statSync(file).size, type = TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream';
  const m = /bytes=(\d*)-(\d*)/.exec(req.headers.range || '');
  if (m) {
    const a = m[1] ? +m[1] : 0, b = m[2] ? +m[2] : size - 1;
    res.writeHead(206, { 'Content-Type': type, 'Content-Range': `bytes ${a}-${b}/${size}`, 'Accept-Ranges': 'bytes', 'Content-Length': b - a + 1 });
    fs.createReadStream(file, { start: a, end: b }).pipe(res);
  } else {
    res.writeHead(200, { 'Content-Type': type, 'Accept-Ranges': 'bytes', 'Content-Length': size });
    fs.createReadStream(file).pipe(res);
  }
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const browser = await puppeteer.launch({ executablePath: chrome, headless: true,
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--mute-audio'] });
const out = [];
try {
  const page = await browser.newPage();
  await page.setViewport({ width: jobs.width, height: jobs.height });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e.message || e)));
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`, { waitUntil: 'load', timeout: 60000 });
  await page.evaluate(() => Promise.race([window.__hf.buildReady.kit, new Promise((ok) => setTimeout(ok, 20000))]));
  for (const s of jobs.samples) {
    const issues = await page.evaluate(async (s, zone) => {
      window.__kitIssues = [];   // R1: cleared BEFORE the first render: templates are built there and report construction-time issues (no bg_image, label too long, no stamp room)
      try { window.__mkRender(s.t); } catch (e) { return [{ kind: 'kit error', text: String(e.message || e).slice(0, 160) }]; }   // one broken shot, not a dead page
      window.__mkRender(s.t);
      for (const v of document.querySelectorAll('video.cl')) {   // HyperFrames plays these in the render; here we seek them
        const st = +v.dataset.start, on = s.t >= st && s.t < st + +v.dataset.duration;
        v.style.display = on ? 'block' : 'none';
        if (on) {
          const want = s.t - st + +(v.dataset.mediaStart || 0);
          if (Math.abs(v.currentTime - want) > 0.05) { v.currentTime = want; await new Promise((ok) => { v.onseeked = ok; setTimeout(ok, 2500); }); }
        }
      }
      await new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok)));
      const W = innerWidth, H = innerHeight;
      const alpha = (e) => { let a = 1; for (let n = e; n && n.nodeType === 1; n = n.parentElement) { const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return 0; a *= +cs.opacity; } return a; };
      const name = (e) => (e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60);
      const texts = [...document.querySelectorAll('#ui .mk, #captions .mk, #art text')]
        .filter((e) => name(e) && alpha(e) > 0.35)
        .map((e) => ({ e, r: e.getBoundingClientRect(), cap: !!e.closest('#captions'), text: name(e) }))
        .filter((x) => x.r.width > 2 && x.r.height > 2);
      const issues = (window.__kitIssues || []).map((m) => ({ kind: 'kit', text: m }));
      for (const x of texts) {
        const { e, r } = x;
        if (r.left < -2 || r.top < -2 || r.right > W + 2 || r.bottom > H + 2) issues.push({ kind: 'outside frame', text: x.text });
        else if (e.namespaceURI !== 'http://www.w3.org/2000/svg' && (e.scrollWidth > e.clientWidth + 3 || e.scrollHeight > e.clientHeight + 3) && getComputedStyle(e).overflow !== 'visible') issues.push({ kind: 'overflow', text: x.text });
      }
      const hit = (a, b) => { const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); return w > 0 && h > 0 ? (w * h) / Math.min(a.width * a.height, b.width * b.height) : 0; };
      const nested = (a, b) => a.e.contains(b.e) || b.e.contains(a.e);
      const caps = texts.filter((x) => x.cap), rest = texts.filter((x) => !x.cap);
      for (const c of caps) for (const o of rest) if (hit(c.r, o.r) > 0.08) issues.push({ kind: 'caption collision', text: `${c.text} / ${o.text}` });
      if (zone) {
        const z = { left: zone[0] * W / 100, top: zone[1] * H / 100, right: zone[2] * W / 100, bottom: zone[3] * H / 100 };
        z.width = z.right - z.left; z.height = z.bottom - z.top;
        for (const o of rest) {
          const w = Math.min(o.r.right, z.right) - Math.max(o.r.left, z.left), h = Math.min(o.r.bottom, z.bottom) - Math.max(o.r.top, z.top);
          if (w > 0 && h > 0 && (w * h) / (o.r.width * o.r.height) > 0.2) issues.push({ kind: 'caption collision', text: `caption band / ${o.text}` });
        }
      }
      const ink = (r) => { const d = r.height * 0.18; return { left: r.left, right: r.right, top: r.top + d, bottom: r.bottom - d, width: r.width, height: r.height - 2 * d }; };   // line boxes include ascent/descent
      for (let i = 0; i < rest.length; i++) for (let j = i + 1; j < rest.length; j++) {
        if (!nested(rest[i], rest[j]) && hit(ink(rest[i].r), ink(rest[j].r)) > 0.1) issues.push({ kind: 'text overlap', text: `${rest[i].text} / ${rest[j].text}` });
      }
      return issues;
    }, s, jobs.captionZone || null);
    if (s.png) await page.screenshot({ path: s.png, type: 'jpeg', quality: 82 });
    out.push({ id: s.id, t: s.t, issues });
  }
  if (errors.length) out.push({ id: '_page', t: 0, issues: errors.slice(0, 5).map((text) => ({ kind: 'page error', text })) });
} finally {
  await browser.close();
  server.close();
}
fs.writeFileSync(outPath, JSON.stringify(out, null, 1));
