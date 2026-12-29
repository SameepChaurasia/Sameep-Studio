// Settings: the 2D illustrated place a stickman scene happens in, as parallax layers (sky 0 · far 0.25 · mid 0.55 ·
// ground 1 · front 1.3) in a 1920×1080 design space, plus small moving background life. Presets: 'mine' (drawn: a
// terraced iron-ore hill with a haul road) and 'image' (a Kaggle plate or a downloaded 2D background as the far layer).
import { el } from './lib/ink.js';
import { INK, PAPER, ACCENT } from './presets.js';

export const W = 1920, H = 1080;
export const PARALLAX = { sky: 0, far: 0.25, mid: 0.55, ground: 1, front: 1.3 };
const path = (g, d, fill, stroke = INK, w = 1.6, extra = {}) => el('path', { d, fill, stroke, 'stroke-width': w, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', ...extra }, g);
const rnd = (seed) => () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

/** Points along a polyline at distance s (wraps), with the segment direction. */
function along(pts, s) {
  const segs = pts.slice(1).map((q, i) => ({ a: pts[i], b: q, len: Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]) }));
  const total = segs.reduce((n, sg) => n + sg.len, 0);
  let d = ((s % total) + total) % total;
  for (const sg of segs) {
    if (d <= sg.len) { const k = d / sg.len; return { x: sg.a[0] + (sg.b[0] - sg.a[0]) * k, y: sg.a[1] + (sg.b[1] - sg.a[1]) * k, dx: sg.b[0] - sg.a[0], dy: sg.b[1] - sg.a[1], total }; }
    d -= sg.len;
  }
  return { x: pts[0][0], y: pts[0][1], dx: 1, dy: 0, total };
}

/** An ore truck in side view, facing +x, wheels on y = 0. Returns the wheel groups to spin. */
export function truck(g, { load = ACCENT, body = '#d9a441' } = {}) {
  path(g, 'M-34 -12 L8 -12 L12 -30 L-38 -30Z', body, INK, 1.4);                 // dump bed
  path(g, 'M-36 -30 Q-14 -44 8 -30Z', load, INK, 1.2);                          // ore heap
  path(g, 'M12 -12 L12 -32 L26 -32 L32 -20 L32 -12Z', body, INK, 1.4);           // cab
  path(g, 'M15 -29 L24 -29 L28 -21 L15 -21Z', '#cfe0e3', INK, 0.9);              // window
  path(g, 'M-40 -12 L34 -12', 'none', INK, 2);
  return [-24, 20].map((x) => {
    const w = el('g', { transform: `translate(${x} -6)` }, g);
    el('circle', { r: 7, fill: '#2c2724', stroke: INK, 'stroke-width': 1 }, w);
    path(w, 'M-4.5 0 L4.5 0 M0 -4.5 L0 4.5', 'none', '#bdb3a1', 1.2);
    return w;
  });
}

const LIFE = {
  trucks(layer, o) {   // { path: [[x,y]...], count, speed px/s, scale, flip }
    const items = Array.from({ length: o.count || 3 }, () => { const g = el('g', {}, layer); return { g, wheels: truck(g, o) }; });
    return (t) => items.forEach((it, i) => {
      const s = t * (o.speed || 60) + i * (along(o.path, 0).total / (o.count || 3));
      const p = along(o.path, s), dir = p.dx < 0 ? -1 : 1, ang = (Math.atan2(p.dy, Math.abs(p.dx)) * 180) / Math.PI * dir;
      it.g.setAttribute('transform', `translate(${p.x.toFixed(1)} ${p.y.toFixed(1)}) rotate(${ang.toFixed(2)}) scale(${dir * (o.scale || 1)} ${o.scale || 1})`);
      it.wheels.forEach((w, j) => w.setAttribute('transform', `translate(${j ? 20 : -24} -6) rotate(${((s / 7) * 57.3).toFixed(1)})`));
    });
  },
  clouds(layer, o) {
    const r = rnd(o.seed || 3);
    const items = Array.from({ length: o.count || 4 }, () => {
      const x = -600 + r() * 3200, y = (o.y || [120, 300])[0] + r() * ((o.y || [120, 300])[1] - (o.y || [120, 300])[0]), s = 0.7 + r() * 0.7;
      const g = el('g', {}, layer);
      path(g, 'M-60 0 Q-58 -26 -30 -24 Q-20 -48 8 -40 Q30 -58 48 -32 Q76 -30 70 0Z', PAPER, INK, 1.3);
      return { g, x, y, s };
    });
    return (t) => items.forEach((c) => c.g.setAttribute('transform', `translate(${(((c.x + t * (o.speed || 8)) + 700) % 3400 - 700).toFixed(1)} ${c.y}) scale(${c.s})`));
  },
  dust(layer, o) {   // { x, y, w, count }: puffs drifting up and away
    const r = rnd(o.seed || 7);
    const items = Array.from({ length: o.count || 10 }, () => ({ c: el('circle', { fill: '#d6b08a', stroke: 'none' }, layer), x: o.x + r() * (o.w || 300), t0: r() * 4, s: 0.6 + r() * 0.8 }));
    return (t) => items.forEach((d) => {
      const k = ((t + d.t0) % 4) / 4;
      d.c.setAttribute('cx', (d.x + k * 60 * d.s).toFixed(1)); d.c.setAttribute('cy', (o.y - k * 70).toFixed(1));
      d.c.setAttribute('r', (6 + k * 22 * d.s).toFixed(1)); d.c.setAttribute('opacity', (0.38 * Math.sin(Math.PI * k)).toFixed(3));
    });
  },
  crowd(layer, o) {   // { x, y, w, rows, seed }: rows of small people dots, swaying
    const r = rnd(o.seed || 11), items = [];
    for (let row = 0; row < (o.rows || 3); row++) {
      for (let x = o.x; x < o.x + (o.w || 600); x += 16 + r() * 10) {
        const g = el('g', {}, layer), y = o.y + row * 16;
        path(g, 'M-6 14 Q-6 2 0 2 Q6 2 6 14Z', ['#c9b48a', '#e6dfcf', '#8e6f5a', '#b5532f', '#6b7a58'][Math.floor(r() * 5)], INK, 0.8);
        el('circle', { cy: -2, r: 4, fill: '#c99a72', stroke: INK, 'stroke-width': 0.8 }, g);
        items.push({ g, x: x + row * 7, y, ph: r() * 6 });
      }
    }
    return (t) => items.forEach((it) => it.g.setAttribute('transform', `translate(${it.x.toFixed(1)} ${(it.y - Math.max(0, Math.sin(t * 3 + it.ph)) * 2.5).toFixed(1)})`));
  },
  flags(layer, o) {   // bunting between two points: plain coloured triangles, no symbols
    const [a, b] = [o.from, o.to], n = o.count || 14, cols = o.colors || ['#d9a441', '#b5532f', '#e6dfcf', '#6b7a58'];
    const pt = (k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + Math.sin(Math.PI * k) * (o.sag || 40)];
    path(layer, `M${a[0]} ${a[1]} Q${(a[0] + b[0]) / 2} ${(a[1] + b[1]) / 2 + 2 * (o.sag || 40)} ${b[0]} ${b[1]}`, 'none', INK, 1.1);
    const items = Array.from({ length: n }, (_, i) => ({ g: path(layer, 'M-9 0 L9 0 L0 20Z', cols[i % cols.length], INK, 0.9), p: pt((i + 0.5) / n), i }));
    return (t) => items.forEach((f) => f.g.setAttribute('transform', `translate(${f.p[0].toFixed(1)} ${f.p[1].toFixed(1)}) rotate(${(6 * Math.sin(t * 2.4 + f.i * 0.7)).toFixed(2)})`));
  },
  birds(layer, o) {
    const r = rnd(o.seed || 5);
    const items = Array.from({ length: o.count || 4 }, () => ({ g: path(layer, 'M-7 0 Q-3 -4 0 0 Q3 -4 7 0', 'none', INK, 1.3), x: r() * 1800, y: (o.y || 200) + r() * 120, ph: r() * 6 }));
    return (t) => items.forEach((b) => b.g.setAttribute('transform', `translate(${(((b.x + t * 45) % 2600) - 300).toFixed(1)} ${(b.y + Math.sin(t + b.ph) * 8).toFixed(1)}) scale(1 ${(0.6 + 0.4 * Math.sin(t * 9 + b.ph)).toFixed(2)})`));
  },
  smoke(layer, o) {   // { x, y }: a chimney's puffs
    const items = Array.from({ length: 6 }, (_, i) => ({ c: el('circle', { fill: '#cfc6b8', stroke: INK, 'stroke-width': 0.8 }, layer), t0: i * 0.7 }));
    return (t) => items.forEach((d) => {
      const k = ((t + d.t0) % 4.2) / 4.2;
      d.c.setAttribute('cx', (o.x + k * 50).toFixed(1)); d.c.setAttribute('cy', (o.y - k * 160).toFixed(1));
      d.c.setAttribute('r', (8 + k * 26).toFixed(1)); d.c.setAttribute('opacity', (0.8 * (1 - k)).toFixed(3));
    });
  },
};

/** Terraced iron-ore hill with a zigzag haul road; returns the road polyline (for trucks). */
function drawMine(L) {
  // sky: warm paper, low sun
  el('rect', { x: -10, y: -10, width: W + 20, height: H + 20, fill: '#f6eedd' }, L.sky);
  el('circle', { cx: 1480, cy: 280, r: 86, fill: '#f0d6a0', stroke: 'none' }, L.sky);
  // far hills with a few hatch strokes
  const ridge = 'M-900 640 Q-500 520 -100 610 T 700 590 T 1500 560 T 2300 600 T 3100 590';
  path(L.far, `${ridge} L3100 1000 L-900 1000Z`, '#eddcc0', 'none');
  path(L.far, ridge, 'none', INK, 1.5);   // only the ridge is inked: the hills run behind the ground band
  for (let x = -700; x < 2900; x += 140) path(L.far, `M${x} ${640 + (x % 3) * 8} l26 -10`, 'none', INK, 0.8);
  // the mine: five benches stepping up a red hill
  let xl = 560, xr = 2360, y = 800;
  const shades = [['#b9654a', '#d89c78'], ['#a95a40', '#cf8d69'], ['#b9654a', '#d89c78'], ['#a95a40', '#cf8d69'], ['#9b5139', '#c7835f']];
  const road = [[2600, 812]];
  for (let k = 0; k < 5; k++) {
    const [wall, ledge] = shades[k];
    path(L.mid, `M${xl} ${y} L${xr} ${y} L${xr - 40} ${y - 56} L${xl + 40} ${y - 56}Z`, wall, INK, 1.4);
    path(L.mid, `M${xl + 40} ${y - 56} L${xr - 40} ${y - 56} L${xr - 72} ${y - 68} L${xl + 72} ${y - 68}Z`, ledge, INK, 1.1);
    for (let x = xl + 90; x < xr - 90; x += 120) path(L.mid, `M${x} ${y - 8} l10 -36`, 'none', INK, 0.6);   // drill marks
    road.push(k % 2 ? [xl + 70, y - 62] : [xr - 70, y - 62]);
    road.push(k % 2 ? [xr - 120, y - 62 - 0.01] : [xl + 120, y - 62 - 0.01]);
    xl += 72; xr -= 72; y -= 68;
  }
  path(L.mid, `M${xl} ${y} Q${(xl + xr) / 2} ${y - 60} ${xr} ${y}Z`, '#c7835f', INK, 1.3);   // the uncut top
  path(L.mid, `M${road.map((p) => p.join(' ')).join(' L')}`, 'none', '#ecdcc0', 9, { opacity: 0.9 });
  // ground band
  path(L.ground, 'M-900 905 Q 0 890 960 902 T 3100 900 L3100 1400 L-900 1400Z', '#e8d5b4', INK, 1.6);
  for (let x = -700; x < 3000; x += 210) path(L.ground, `M${x} ${960 + (x % 7) * 6} q40 -6 80 0`, 'none', INK, 0.8);   // tyre ruts
  for (let x = -640; x < 3000; x += 330) path(L.ground, `M${x} 925 q-8 -26 6 -30 q6 -14 18 -2 q14 -6 12 10 q10 10 -4 22Z`, '#a9a46b', INK, 1.1);   // scrub
  path(L.front, 'M-80 1080 Q-40 1010 40 1020 Q90 990 130 1040 L150 1080Z', '#cdb08a', INK, 1.4);
  path(L.front, 'M1820 1080 Q1850 1030 1910 1034 Q1960 1010 2000 1080Z', '#cdb08a', INK, 1.4);
  return road.reverse();
}

/** Build the layers into `root`; returns { layers, groundY, life, road }. */
export function buildSetting(root, spec) {
  const layers = Object.fromEntries(Object.keys(PARALLAX).map((k) => [k, el('g', { 'data-layer': k }, root)]));
  const s = typeof spec === 'string' ? { preset: spec } : spec || {};
  let road = null, groundY = s.ground_y ?? 930;
  if ((s.preset || 'image') === 'mine') road = drawMine(layers);
  else {
    if (!s.image) throw new Error('stickman setting: preset "mine" or an image (plate / 2D background) is required');
    el('rect', { x: -10, y: -10, width: W + 20, height: H + 20, fill: PAPER }, layers.sky);
    el('image', { href: s.image, decoding: 'sync', x: -W * 0.12, y: -H * 0.08, width: W * 1.24, height: H * 1.16, preserveAspectRatio: 'xMidYMid slice' }, layers.far);
    el('rect', { x: -W * 0.2, y: -H * 0.2, width: W * 1.4, height: H * 1.4, fill: PAPER, opacity: s.wash ?? 0.12 }, layers.far);   // pulls plates toward the paper tone
    groundY = s.ground_y ?? 960;
    if (s.ground !== false) path(layers.ground, `M-900 ${groundY - 18} L3100 ${groundY - 18} L3100 1400 L-900 1400Z`, s.ground_color || '#e8d5b4', INK, 1.4, { opacity: 0.92 });
  }
  const life = (s.life || []).map((o) => {
    if (!LIFE[o.type]) throw new Error(`unknown life ${o.type}`);
    return LIFE[o.type](layers[o.layer || 'mid'], o.type === 'trucks' && !o.path ? { ...o, path: road } : o);
  });
  return { layers, groundY, life: (t) => life.forEach((fn) => fn(t)), road };
}

