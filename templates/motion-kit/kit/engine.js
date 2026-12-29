// Motion kit engine: plays a shot list on one WebGL canvas plus an HTML text layer, driven by HyperFrames' hf-seek.
// Shots with template 'clip' are <video> elements written into index.html by build_project.py; the engine only
// draws their text overlay. Every frame is a function of the seek time alone.
import { getShared, UI, disposeScene, preloadImages, IMAGE_FILE, countUp } from './core.js';
import { mapFly } from './maps.js';
import { TEMPLATES as CHARTS } from './charts.js';
import { TEMPLATES as STORY } from './story.js';
import { TEMPLATES as STICKMAN } from './stickman/stickman.js';
import { TEMPLATES as MINIATURE } from './miniature/miniature.js';
import { TEMPLATES as EXPLAINERS } from './explainers/explainers.js';
import { TEMPLATES as FLOW } from './flow.js';
import { TEMPLATES as FIGURE } from './figure.js';
import { TEMPLATES as TEACH, prepareTeach, renderPost } from './teach/teach.js';
import { keepLastFrame, dropGhost, travel } from './teach/travel.js';

const TEMPLATES = { map_fly: mapFly, ...CHARTS, ...STORY, ...STICKMAN, ...MINIATURE, ...EXPLAINERS, ...FLOW, ...FIGURE, ...TEACH };

/** Every image path named anywhere in the shot params (photos, plates, backgrounds). */
function imageUrls(value, out = []) {
  if (typeof value === 'string' && IMAGE_FILE.test(value)) out.push(value);
  else if (value && typeof value === 'object') Object.values(value).forEach((v) => imageUrls(v, out));
  return out;
}

export async function start({ shots, width, height, captions = null }) {
  const canvas = document.getElementById('gl');
  const shared = getShared(canvas, width, height);
  await preloadImages(shots.flatMap((s) => imageUrls(s.params)));
  await prepareTeach(shots);   // physics, Lottie and GSAP plugins load only when a shot of this project needs them
  const ui = new UI(document.getElementById('ui'));
  const art = document.getElementById('art');   // SVG layer of the 2D kits (stickman scenes, miniatures)
  const vignette = document.getElementById('vignette');
  const cap = captions ? new UI(document.getElementById('captions')) : null;
  const groups = captions ? captionGroups(captions) : [];
  const portrait = height > width;
  const ctx = { shared, ui, art, portrait, aspect: width / height, width, height };
  let current = null, kept = null;   // kept: last frame of the shot before, only for shots that travel

  function enter(shot) {
    if (current && current.inst && current.inst.scene) disposeScene(current.inst.scene);
    ui.clear();
    art.innerHTML = '';
    ui.root.dataset.template = shot.template;
    const make = TEMPLATES[shot.template];
    if (!make && shot.template !== 'clip') throw new Error(`unknown template ${shot.template} in ${shot.id}`);
    current = { shot, inst: make ? make(ctx, shot.params || {}, shot.span ?? shot.end - shot.start) : null };   // span: the full length of a piece shown as an excerpt
    const cam = current.inst && current.inst.camera;
    if (portrait && cam && cam.setViewOffset) {   // 9:16 3D scenes sit 10 % higher, clear of the centre caption band (labels follow: toScreen uses this projection)
      cam.setViewOffset(width, height, 0, height * 0.1, width, height);
      cam.updateProjectionMatrix();
    }
  }

  function renderAt(time) {
    let shot = shots.find((s) => time >= s.start && time < s.end) || shots[shots.length - 1];
    if (!current || current.shot !== shot) {
      const before = shot.travel && shots[shots.indexOf(shot) - 1];
      if (before && before.template !== 'clip') {   // built from the plan, not from what was on screen, so any frame can be rendered alone
        if (!current || current.shot !== before) enter(before);
        const last = current.inst; last.update(before.end - before.start);
        if (last.scene && !renderPost(ctx, last, before.post)) shared.renderer.render(last.scene, last.camera);
        kept = keepLastFrame(ctx, last, canvas);
      } else if (kept) { kept = null; dropGhost(); travel(ctx, canvas, null, null, null, 1); }
      enter(shot);
    }
    const t = time - shot.start + (shot.from || 0);   // from: excerpt in-point (Shorts reuse a long-video piece from its key moment)
    const inst = current.inst;
    canvas.style.opacity = inst && inst.scene ? '1' : '0';
    if (shot.template === 'clip' && shot.params && shot.params.iris) {   // footage opens in a circle from a point of the
      const ir = shot.params.iris, k = Math.min(1, Math.max(0, t / (ir.len || 0.45)));   // previous shot (its last frame stays on the canvas)
      const v = document.getElementById(`v${String(shots.indexOf(shot)).padStart(4, '0')}`);
      if (v) v.style.clipPath = k < 1 ? `circle(${(k * k * 80).toFixed(2)}% at ${ir.x ?? 50}% ${ir.y ?? 50}%)` : 'none';
      if (k < 1) canvas.style.opacity = '1';
    }
    vignette.style.opacity = art.childElementCount ? '0' : '1';   // the dark vignette is for 3D and footage, not paper scenes
    if (inst) {
      inst.update(t);
      if (inst.scene && !renderPost(ctx, inst, shot.post)) shared.renderer.render(inst.scene, inst.camera);
      if (inst.scene) declutter(ui.root);
    }
    if (shot.travel) travel(ctx, canvas, shot.travel, kept, inst, time - shot.start);
    ui.root.classList.toggle('has-hook', !!(shot.overlay && shot.overlay.hook));   // the hook replaces the template's header
    if (shot.overlay) overlay(ui, shot.overlay, time - shot.start, shot.end - shot.start);   // overlays run from the cut, not the excerpt in-point
    if (cap) drawCaption(cap, groups, time);
  }

  window.addEventListener('hf-seek', (e) => renderAt(e.detail.time));
  window.__mkRender = renderAt;   // tests and contact sheets
  renderAt(0);
}

const k01 = (x) => Math.min(1, Math.max(0, x));
/** 3D scenes project their labels each frame; two that land on each other are pushed apart vertically (overlapping
 *  chart labels). Overlays, captions and the hook are fixed layout and never moved. */
function declutter(root) {
  const items = [...root.querySelectorAll('.mk')].filter((e) => +e.style.opacity > 0.05 && !/\b(ov-|hook|kicker|caption)/.test(e.className) && e.textContent.trim());
  const boxes = items.map((e) => ({ e, r: e.getBoundingClientRect() })).sort((a, b) => a.r.top - b.r.top);
  for (let i = 1; i < boxes.length; i++) {
    for (let j = 0; j < i; j++) {
      const a = boxes[j].r, b = boxes[i].r;
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (w > 4 && h > 2) {   // the lower one moves down, but in the lower half the upper one moves up (never into the caption band)
        const H = root.clientHeight || 1, up = b.bottom > H * 0.5, m = up ? boxes[j] : boxes[i];
        const top = parseFloat(m.e.style.top) || 0;
        m.e.style.top = `${top + ((up ? -1 : 1) * (h + 6) / H) * 100}%`;
        m.r = m.e.getBoundingClientRect();
      }
    }
  }
}
/** Word-by-word captions: groups of up to 4 words; a group ends at a sentence end (punctuation or the builder's `brk`: the
 *  end of a script sentence Whisper left unpunctuated), a pause over 0.35 s, or a clause comma once it holds 3+ words
 *  (an orphan like "In reality," rides with the next words). */
function captionGroups(words) {
  // sentence chunks (a sentence end, the builder's brk or a pause over 0.35 s); a 1-2 word clause cut off by a pause joins
  // the next chunk; each chunk then splits into groups of at most 4 words, as even as possible (5 -> 3 + 2, never 4 + 1)
  const chunks = []; let cur = [];
  words.forEach((w, i) => {
    cur.push(w);
    const next = words[i + 1], end = w.brk || /[.?!]$/.test(w.w);
    // a pause right before a sentence's last word never leaves that word alone ('… every evening at' | '6.')
    if (end || !next || (next.start - w.end > 0.35 && !(cur.length <= 2 && /[,;:]$/.test(w.w)) && !(next.brk || /[.?!]$/.test(next.w)))) { chunks.push(cur); cur = []; }
  });
  const groups = [];
  chunks.forEach((c) => {
    const n = Math.ceil(c.length / 4); let i = 0;
    for (let k = 0; k < n; k++) { const size = Math.round((c.length - i) / (n - k)); groups.push(c.slice(i, i + size)); i += size; }
  });
  return groups.map((g, i) => ({ words: g, start: g[0].start, end: Math.max(g[g.length - 1].end, groups[i + 1] ? 0 : 0) }));
}
function drawCaption(ui, groups, t) {
  const g = groups.find((x, i) => t >= x.start - 0.05 && t < (groups[i + 1] ? groups[i + 1].start - 0.05 : x.end + 0.6));
  if (!g) { ui.hide('cap'); return; }
  const html = g.words.map((w) => `<span class="${t >= w.start - 0.03 ? 'on' : ''}">${w.w.replace(/[<>]/g, '').replace(/&/g, '&amp;')}</span>`).join(' ');
  ui.show('cap', 'caption', { html, k: 1, x: 50, y: 67 });   // one band between the content (above 60 %) and the lower third (80 %+)
}
/** Text over any shot (clips mostly): { title, sub, at } lower third, { count: { value, prefix, suffix, usd, at } } a
 *  big count-up, { kicker } a top line, { tags: [{ text, x, y, at }] } labels placed in % of the frame. */
function overlay(ui, o, t) {
  const at = o.at ?? 0.3;
  if (o.title) {
    ui.show('ov_bar', 'ov-bar', { html: '', k: k01((t - at) / 0.6) });
    ui.show('ov_title', 'ov-title', { typed: o.title, k: k01((t - at) / 0.8) });
    if (o.sub) ui.show('ov_sub', 'ov-sub', { html: o.sub, k: k01((t - at - 0.5) / 0.6) });
  }
  if (o.kicker) ui.show('ov_kick', 'kicker', { html: o.kicker, k: k01((t - 0.15) / 0.5), x: 50, y: 9 });
  if (o.hook) ui.show('ov_hook', 'hook', { html: o.hook, k: 1, x: 50, y: o.hookY ?? 12 });   // Shorts A13: 17, below the top 12 % kept for the UI   // Shorts: the hook line is there on frame 1
  if (o.count) {
    const c = o.count, ca = c.at ?? 0.4;
    const v = countUp(t, ca, c.len || 2.2, c.value);   // lands exactly, from 60 %
    const txt = `${c.prefix ?? ''}${v.toLocaleString((window.__studio?.locale || 'en-US'), { maximumFractionDigits: c.decimals ?? 0, minimumFractionDigits: c.decimals ?? 0 })}${c.suffix ?? ''}`;
    ui.show('ov_count', 'big ov-plate', { html: txt, k: k01((t - ca) / 0.3), x: 50, y: c.y ?? 44 });
    if (c.usd) ui.show('ov_usd', 'usd ov-plate', { html: c.usd, k: k01((t - ca - 1.2) / 0.5), x: 50, y: (c.y ?? 44) + 9 });
  }
  (o.tags || []).forEach((g, i) => ui.show(`ov_tag${i}`, g.cls || 'tag gold', { html: g.text, k: k01((t - (g.at ?? 0.5)) / 0.5), x: g.x, y: g.y }));   // cls: 'legal' chip in Shorts
}
