// pixel_explainer: pixel-art sprites that pop in, tokens that travel between them and a counter, as SVG on the #art layer.
// Every frame is a pure function of t. Times in params are seconds from the shot start.

const NS = 'http://www.w3.org/2000/svg';
const GOLD = '#d4af37', IVORY = '#f5f1e6', MUTED = '#8a8f98', LOSS = '#c0392b', GAIN = '#2e8b57', STEEL = '#5b84b1', INK = '#0b0e14';
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const smooth = (x) => { x = clamp01(x); return x * x * (3 - 2 * x); };
const outBack = (x) => { x = clamp01(x); const c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const lerp = (a, b, k) => a + (b - a) * k;
const fmt = (v, d = 0) => v.toLocaleString((window.__studio?.locale || 'en-US'), { minimumFractionDigits: d, maximumFractionDigits: d });
const NEVER = 1e9;
const when = (v) => (v === undefined || v === null ? -1 : v);   // a cue the narration never names is part of the set

function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v !== undefined && v !== null) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
}
function text(parent, x, y, str, { size = 30, weight = 600, fill = IVORY, anchor = 'middle', family = 'Inter', ls, halo = true } = {}) {
  const n = el('text', { x, y, 'text-anchor': anchor, 'font-family': family, 'font-weight': weight, 'font-size': size, fill,
    'letter-spacing': ls, style: 'font-variant-numeric: tabular-nums' + (halo ? '; paint-order: stroke; stroke: rgba(11,14,20,0.85); stroke-width: 6px; stroke-linejoin: round' : '') }, parent);
  n.textContent = str;
  return n;
}
/** Fade + rise in at `at` (0.5 s). */
function reveal(node, t, at, len = 0.5, rise = 14) {
  const k = smooth((t - at) / len);
  node.setAttribute('opacity', k.toFixed(3));
  node.setAttribute('transform', `translate(0 ${((1 - k) * rise).toFixed(1)})`);
}
/** A crisp pixel sprite centred at (cx, cy); pops in (overshoot) at `at`. */
function sprite(parent, href, cx, cy, size) {
  const g = el('g', {}, parent);
  el('ellipse', { cx, cy: cy + size * 0.33, rx: size * 0.36, ry: size * 0.09, fill: 'rgba(0,0,0,0.45)' }, g);
  el('image', { href, x: cx - size / 2, y: cy - size / 2, width: size, height: size, style: 'image-rendering: pixelated', preserveAspectRatio: 'xMidYMid meet' }, g);
  return {
    g, cx, cy, size,
    pop(t, at) {   // drops onto the platform with a bounce (0.8 s): a real move, not a fade
      const k = outBack((t - at) / 0.8), drop = (1 - smooth((t - at) / 0.8)) * size * 0.45;
      g.setAttribute('opacity', clamp01((t - at) / 0.2).toFixed(3));
      g.setAttribute('transform', `translate(${cx} ${(cy - drop).toFixed(1)}) scale(${(0.7 + 0.3 * k).toFixed(4)}) translate(${-cx} ${-cy})`);
    },
  };
}
/** Point at fraction u along a polyline. */
function along(pts, u) {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  let d = clamp01(u) * seg.reduce((a, b) => a + b, 0);
  for (let i = 0; i < seg.length; i++) {
    if (d <= seg[i] || i === seg.length - 1) { const k = seg[i] ? d / seg[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)]; }
    d -= seg[i];
  }
  return pts[pts.length - 1];
}
const plen = (pts) => pts.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
/** A pixel pipe that fills from its source at `at`, then carries money tokens (square coins) at a steady speed. */
function pipe(parent, pts, color, { width = 22, tokens = GOLD } = {}) {
  const d = 'M' + pts.map((p) => p.join(' ')).join(' L');
  const L = plen(pts);
  const casing = el('path', { d, fill: 'none', stroke: '#1a2130', 'stroke-width': width + 8, 'stroke-linejoin': 'miter', 'stroke-dasharray': `${L} ${L}` }, parent);
  const fill = el('path', { d, fill: 'none', stroke: color, 'stroke-width': width, 'stroke-linejoin': 'miter', 'stroke-dasharray': `${L} ${L}` }, parent);
  el('path', { d, fill: 'none', stroke: 'rgba(255,255,255,0.18)', 'stroke-width': 4, transform: `translate(0 ${-width / 3})` }, parent);
  const coins = [...Array(Math.max(3, Math.round(L / 46)))].map(() => el('rect', { width: 18, height: 18, fill: tokens, stroke: INK, 'stroke-width': 2 }, parent));
  return (t, at) => {
    const k = smooth((t - at) / 0.9);
    casing.setAttribute('stroke-dashoffset', (L * (1 - smooth((t - at + 1.4) / 1.2))).toFixed(1));
    fill.setAttribute('stroke-dashoffset', (L * (1 - k)).toFixed(1));
    coins.forEach((c, i) => {
      const u = ((t - at - 0.9) * 150 / L + i / coins.length) % 1;
      const on = t > at + 0.9;
      const [x, y] = along(pts, u);
      c.setAttribute('x', (x - 9).toFixed(1)); c.setAttribute('y', (y - 9).toFixed(1));
      c.setAttribute('opacity', on ? Math.min(1, (t - at - 0.9) / 0.3).toFixed(2) : '0');
    });
  };
}

/** Dark stage: soft vignette gradient + an isometric pixel platform (dithered), sized per orientation. */
function stage(ctx, { platform = true } = {}) {
  const P = ctx.portrait, W = P ? 1080 : 1920, H = P ? 1920 : 1080;
  const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: 'xMidYMid meet' }, ctx.art);
  const defs = el('defs', {}, svg);
  const rg = el('radialGradient', { id: 'exbg', cx: '50%', cy: '42%', r: '75%' }, defs);
  el('stop', { offset: '0%', 'stop-color': '#3a4866' }, rg); el('stop', { offset: '100%', 'stop-color': '#1a2233' }, rg);
  const pat = el('pattern', { id: 'exdither', width: 8, height: 8, patternUnits: 'userSpaceOnUse' }, defs);
  el('rect', { width: 8, height: 8, fill: '#2b3650' }, pat); el('rect', { width: 4, height: 4, fill: '#33405e' }, pat); el('rect', { x: 4, y: 4, width: 4, height: 4, fill: '#33405e' }, pat);
  el('rect', { width: W, height: H, fill: 'url(#exbg)' }, svg);
  const g = el('g', {}, svg), hud = el('g', {}, svg);   // g: world + platform (framed by cam + push); hud: fixed labels
  if (platform) {
    const cx = W / 2, cy = P ? 860 : 520, hw = P ? 520 : 900, hh = hw * 0.42;
    el('polygon', { points: `${cx - hw},${cy} ${cx},${cy - hh} ${cx + hw},${cy} ${cx},${cy + hh}`, fill: 'url(#exdither)', stroke: 'rgba(212,175,55,0.35)', 'stroke-width': 2 }, g);
    el('polygon', { points: `${cx - hw},${cy} ${cx},${cy + hh} ${cx},${cy + hh + 22} ${cx - hw},${cy + 22}`, fill: '#0f1420' }, g);
    el('polygon', { points: `${cx + hw},${cy} ${cx},${cy + hh} ${cx},${cy + hh + 22} ${cx + hw},${cy + 22}`, fill: '#121826' }, g);
  }
  return { svg, g, hud, P, W, H, at: (l, p) => (P ? p : l) };
}
/** Slow shot-level camera push + horizontal drift (always <= 1.08x; hud labels stay fixed in safe margin). */
function push(st, t, dur, fx, fy, amount = 0.06, p = {}) {
  const u = smooth(t / Math.max(0.5, dur)), cam = p.cam;
  const maxZ = cam ? Math.min(1.08, Math.max(1.0, cam.z || 1)) : 1 + Math.min(0.065, amount);
  const k = cam ? lerp(Math.max(1.0, (cam.z || 1) - 0.045), maxZ, u) : lerp(1.0, maxZ, u);
  const dx = lerp(-20, 20, u);
  st.g.setAttribute('transform', cam
    ? `translate(${st.W / 2} ${st.H / 2}) scale(${k.toFixed(4)}) translate(${(-cam.x + dx).toFixed(1)} ${(-cam.y).toFixed(1)})`
    : `translate(${fx} ${fy}) scale(${k.toFixed(4)}) translate(${(-fx + dx).toFixed(1)} ${(-fy).toFixed(1)})`);
}
/** A labelled number that counts from `from` to `to`, landing exactly at `land`. */
function counter(parent, x, y, { prefix = '', suffix = '', decimals = 0, size = 64, fill = GOLD, anchor = 'middle' } = {}) {
  const n = text(parent, x, y, '', { size, weight: 800, fill, anchor });
  return (t, from, to, land, len = 1.6) => {
    const k = 1 - Math.pow(1 - smooth((t - (land - len)) / len), 2);
    n.textContent = `${prefix}${fmt(lerp(from, to, t >= land ? 1 : k), decimals)}${suffix}`;
    n.setAttribute('opacity', t < land - len ? (from ? 1 : 0) : 1);
  };
}

// ---------------------------------------------------------------- generic pixel explainer (PIXEL ERA beats and the rest)
/** params: { sprites: [{ src, at, label, sub }], links: true (moving tokens between neighbours), counter: { value, prefix, suffix,
 *  decimals, land, label, usd }, chips: [{ text, at }] } */
function pixelExplainer(ctx, p, dur) {
  const st = stage(ctx), n = p.sprites.length;
  const cols = st.P ? Math.min(2, n) : n, rowsN = Math.ceil(n / cols);
  const size = st.P ? Math.min(420, 860 / cols) : Math.min(440, 1500 / n);
  const centers = p.sprites.map((_, i) => {
    const c = i % cols, r = Math.floor(i / cols);
    return st.P ? [540 + (c - (Math.min(cols, n - r * cols) - 1) / 2) * (size + 40), 820 + (r - (rowsN - 1) / 2) * (size + 90)]
      : [960 + (i - (n - 1) / 2) * (size + 60), 470];
  });
  if (p.counter && n === 1 && !st.P) centers[0] = [420, 470];   // counter scenes: the sprite left, its unit grid right
  const links = el('g', {}, st.g);
  const linkFns = p.links === false ? [] : centers.slice(1).map((c, i) => pipe(links, [[centers[i][0] + size * 0.32, centers[i][1] + size * 0.18], [c[0] - size * 0.32, c[1] + size * 0.18]], '#2b3a55', { width: 10 }));
  const sp = p.sprites.map((s, i) => ({ s, sp: sprite(st.g, s.src, centers[i][0], centers[i][1], size), lab: s.label ? text(st.g, centers[i][0], centers[i][1] + size * 0.56, s.label, { size: st.P ? 32 : 32, weight: 700 }) : null, sub: s.sub ? text(st.g, centers[i][0], centers[i][1] + size * 0.56 + 38, s.sub, { size: 24, weight: 500, fill: MUTED }) : null }));
  const C = p.counter, roll = C ? counter(st.g, st.W / 2, st.at(170, 420), { prefix: C.prefix || '', suffix: C.suffix || '', decimals: C.decimals || 0, size: st.P ? 84 : 92 }) : null;
  const cl = C && C.label ? text(st.g, st.W / 2, st.at(222, 470), C.label, { size: 30, weight: 600, fill: MUTED }) : null;
  const cu = C && C.usd ? text(st.g, st.W / 2, st.at(262, 515), C.usd, { size: 28, weight: 600, fill: IVORY }) : null;
  const chips = (p.chips || []).map((c, i) => ({ c, n: text(st.g, st.W / 2, st.at(780 + i * 48, 1300 + i * 50), c.text, { size: st.P ? 34 : 36, weight: 700, fill: GOLD }) }));
  const times = p.sprites.map((s, i) => (s.at ?? Math.min(0.2 + i * 0.55, dur * 0.6)));
  const grid = C && n === 1 ? [...Array(60)].map((_, i) => el('image', { href: p.sprites[0].src, x: st.at(760, 110) + (i % 12) * st.at(80, 72), y: st.at(300, 1000) + Math.floor(i / 12) * st.at(80, 64),
    width: 76, height: 76, style: 'image-rendering: pixelated', opacity: 0 }, st.g)) : [];   // unit icons drop in as the count climbs
  const rollLen = C ? (C.len || Math.max(1.6, when(C.land) - 0.3)) : 0;
  return {
    update(t) {
      sp.forEach(({ sp: s, lab, sub }, i) => {
        s.pop(t, times[i]);
        if (lab) reveal(lab, t, times[i] + 0.25); if (sub) reveal(sub, t, times[i] + 0.4);
      });
      linkFns.forEach((f, i) => f(t, Math.max(times[i], times[i + 1]) + 0.2));
      grid.forEach((g, i) => {
        const k = smooth((t - (when(C.land) - rollLen) - (i / grid.length) * rollLen) / 0.6);
        g.setAttribute('opacity', Math.min(1, k * 3).toFixed(2));
        g.setAttribute('transform', `translate(0 ${(-(1 - k) * 160).toFixed(1)})`);
      });
      if (roll) { roll(t, C.from || 0, C.value, when(C.land), rollLen); if (cl) reveal(cl, t, when(C.land) - 1.2); if (cu) reveal(cu, t, when(C.land) + 0.3); }
      chips.forEach(({ c, n }) => reveal(n, t, when(c.at)));
      push(st, t, dur, st.W / 2, st.at(480, 820), 0.06, p);
    },
  };
}

export const TEMPLATES = { pixel_explainer: pixelExplainer };
