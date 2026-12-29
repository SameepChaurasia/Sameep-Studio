// iso_miniature: a 2D isometric miniature diorama (flat vector, thin ink outline, soft shadows, the episode palette)
// assembled from a JSON layout, with moving trucks, ships and people, a camera that pans and zooms across it, and
// labels/signs. Pure function of t: every moving part is computed from the seek time.
//
// params: {
//   ground: [{ from: [gx, gy], to: [gx, gy], color }],              // land, water ('water': true) and yards
//   pieces: [{ type, at: [gx, gy], ...type options }],            // see PIECES below
//   paths: { name: [[gx, gy], ...] },                              // routes for movers and roads
//   movers: [{ type: truck|car|jeep|cycle|ship|people, path, count, speed (grid units/s), color }],
//   labels: [{ text, at: [gx, gy, z], in, out, kind: place|company|note }],
//   camera: [{ t, at: [gx, gy], zoom }],
//   kicker, title (≤ 7 words, from the script)
// }
const NS = 'http://www.w3.org/2000/svg';
const TW = 96, TH = 48, ZU = 44;
const INK = '#2a2320', PAPER = '#f3ead8';
export const PALETTE = { ground: '#e9dcc0', ore: '#b5532f', ochre: '#c98b3b', wall: '#efe6d2', roof: '#9c4f38', gold: '#d4af37',
  water: '#8fb0b0', grass: '#a9a46b', road: '#ecdcbd', concrete: '#d8d0c0', steel: '#7d8a93', white: '#f6f3ec' };

// Two palettes: 'earth' (default) and 'ink' (scene param `palette`).
// shortcut: the palette is swapped in place for the whole page; pass it per piece if one video ever mixes both.
const EARTH = { ...PALETTE };
const PALETTES = { earth: EARTH, ink: { ...EARTH, ground: '#e8dfc8', ore: '#c8893a', ochre: '#c8893a', roof: '#8a5a33', wall: '#f1e8d4',
  steel: '#5b7a99', indigo: '#2e3a6e', red: '#b23a48', brick: '#a8553d', court: '#b5523b', water: '#8fa6b8' } };

const el = (tag, attrs, parent) => { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); if (parent) parent.appendChild(n); return n; };
export const iso = (gx, gy, z = 0) => [(gx - gy) * (TW / 2), (gx + gy) * (TH / 2) - z * ZU];
const pts = (list) => list.map((p) => iso(...p).map((n) => n.toFixed(1)).join(' ')).join(' L');
const poly = (g, list, fill, w = 1) => el('path', { d: `M${pts(list)}Z`, fill, stroke: INK, 'stroke-width': w, 'stroke-linejoin': 'round' }, g);
function shade(hex, k) {
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.max(0, Math.min(255, Math.round(v * k))));
  return `#${c.map((v) => v.toString(16).padStart(2, '0')).join('')}`;
}
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => { x = clamp01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };

/** A box on the ground grid with three shaded faces and a soft shadow. */
export function box(g, x, y, w, d, h, color, z0 = 0, shadow = true) {
  if (shadow && z0 === 0) el('path', { d: `M${pts([[x + 0.12, y - 0.05, 0], [x + w + 0.42, y - 0.05, 0], [x + w + 0.42, y + d + 0.2, 0], [x + 0.12, y + d + 0.2, 0]])}Z`, fill: 'rgba(70,45,25,0.16)' }, g);
  poly(g, [[x + w, y, z0], [x + w, y + d, z0], [x + w, y + d, z0 + h], [x + w, y, z0 + h]], shade(color, 0.76));   // +gx face
  poly(g, [[x, y + d, z0], [x + w, y + d, z0], [x + w, y + d, z0 + h], [x, y + d, z0 + h]], shade(color, 0.92));   // +gy face
  poly(g, [[x, y, z0 + h], [x + w, y, z0 + h], [x + w, y + d, z0 + h], [x, y + d, z0 + h]], shade(color, 1.1));    // top
}

/** Text or a group laid flat on the +gy face plane at grid (x, y+d, z): for signs on facades. */
function onFace(g, x, yFace, z) {
  const [ox, oy] = iso(x, yFace, z), k = Math.hypot(TW / 2, TH / 2);
  return el('g', { transform: `matrix(${(TW / 2 / k).toFixed(4)} ${(TH / 2 / k).toFixed(4)} 0 1 ${ox.toFixed(1)} ${oy.toFixed(1)})` }, g);
}
function windows(g, x, y, w, d, h, z0, rows, lit) {
  const cols = Math.max(1, Math.round(w * 2.2)), list = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const u0 = x + (c + 0.25) * (w / cols), u1 = u0 + 0.5 * (w / cols), v0 = z0 + (r + 0.3) * (h / (rows + 0.3)), v1 = v0 + 0.45 * (h / (rows + 0.3));
    list.push(poly(g, [[u0, y + d, v0], [u1, y + d, v0], [u1, y + d, v1], [u0, y + d, v1]], '#6f7b83', 0.6));
  }
  return (t) => lit && list.forEach((n, i) => n.setAttribute('fill', Math.sin(i * 12.9 + Math.floor(t * 0.6 + i)) > 0.2 ? '#f2d27a' : '#6f7b83'));
}
let SIGNS = [];   // screen-x extent of every sign, so a portrait frame can fade one the edge would cut
function sign(g, x, yFace, z, w, text, { bg = PAPER, color = INK, size = 15 } = {}) {
  const face = onFace(g, x, yFace, z), len = w * Math.hypot(TW / 2, TH / 2), [ox] = iso(x, yFace, z);
  SIGNS.push({ face, x0: ox, x1: ox + len * (TW / 2) / Math.hypot(TW / 2, TH / 2) });
  el('rect', { x: 0, y: -size * 1.9, width: len.toFixed(1), height: (size * 1.9).toFixed(1), fill: bg, stroke: INK, 'stroke-width': 1.2 }, face);
  const tx = el('text', { x: (len / 2).toFixed(1), y: (-size * 0.62).toFixed(1), 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 800, 'font-size': size, fill: color, 'letter-spacing': '0.04em' }, face);
  tx.textContent = text;
  return face;
}
function cone(g, gx, gy, r, h, color) {
  const [cx, cy] = iso(gx, gy, 0), [ax, ay] = iso(gx, gy, h), rx = r * Math.SQRT2 * (TW / 2), ry = r * Math.SQRT2 * (TH / 2);
  el('ellipse', { cx: cx + 10, cy: cy + 4, rx, ry, fill: 'rgba(70,45,25,0.16)' }, g);
  el('path', { d: `M${cx - rx} ${cy} L${ax} ${ay} L${cx + rx} ${cy} A${rx} ${ry} 0 0 1 ${cx - rx} ${cy}Z`, fill: color, stroke: INK, 'stroke-width': 1 }, g);
  el('path', { d: `M${ax} ${ay} L${cx + rx} ${cy} A${rx} ${ry} 0 0 1 ${cx + rx * 0.2} ${cy + ry * 0.98}Z`, fill: shade(color, 0.8), stroke: 'none' }, g);
}
function tree(g, gx, gy, s = 1) {
  const [x, y] = iso(gx, gy, 0);
  el('ellipse', { cx: x + 8, cy: y + 3, rx: 16 * s, ry: 7 * s, fill: 'rgba(70,45,25,0.16)' }, g);
  el('path', { d: `M${x} ${y} L${x} ${y - 22 * s}`, stroke: INK, 'stroke-width': 2.2 }, g);
  el('circle', { cx: x, cy: y - 30 * s, r: 15 * s, fill: PALETTE.grass, stroke: INK, 'stroke-width': 1 }, g);
}
function palm(g, gx, gy, s = 1) {
  const [x, y] = iso(gx, gy, 0);
  el('path', { d: `M${x} ${y} Q${x + 6 * s} ${y - 30 * s} ${x + 2 * s} ${y - 58 * s}`, stroke: '#7a5a3a', 'stroke-width': 3.2, fill: 'none' }, g);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2, ex = x + 2 * s + Math.cos(a) * 26 * s, ey = y - 58 * s + Math.sin(a) * 10 * s + 8 * s;
    el('path', { d: `M${x + 2 * s} ${y - 58 * s} Q${(x + ex) / 2} ${y - 70 * s} ${ex} ${ey}`, stroke: '#5f7d45', 'stroke-width': 5 * s, fill: 'none', 'stroke-linecap': 'round' }, g);
  }
}

// Pieces: each draws into its own group and may return update(t). o = the layout entry.
const PIECES = {
  benches(g, o) {   // terraced mine benches rising in steps (iron-ore red)
    const [x, y] = o.at, [w, d] = o.size || [6, 5], levels = o.levels || 4, step = o.step || 0.55, h = o.h || 0.4;
    for (let k = 0; k < levels; k++) box(g, x + k * step, y + k * step, w - 2 * k * step, d - 2 * k * step, h, k % 2 ? '#c06a4c' : PALETTE.ore, k * h, k === 0);
  },
  stockpile(g, o) { cone(g, o.at[0], o.at[1], o.r || 1, o.h || 1.2, o.color || PALETTE.ore); },
  conveyor(g, o) {   // straight belt along gx or gy on legs, belt dashes run toward `to`
    const [a, b] = [o.from, o.to], z = o.z || 0.7, alongX = Math.abs(b[0] - a[0]) >= Math.abs(b[1] - a[1]);
    const len = alongX ? b[0] - a[0] : b[1] - a[1];
    for (let k = 0; k <= Math.abs(len); k += 1) { const p = alongX ? [a[0] + Math.sign(len) * k, a[1]] : [a[0], a[1] + Math.sign(len) * k]; el('path', { d: `M${pts([[p[0], p[1], 0], [p[0], p[1], z]])}`, stroke: INK, 'stroke-width': 1.6 }, g); }
    const [x0, y0] = [Math.min(a[0], b[0]), Math.min(a[1], b[1])];
    box(g, x0 - (alongX ? 0 : 0.15), y0 - (alongX ? 0.15 : 0), alongX ? Math.abs(len) : 0.3, alongX ? 0.3 : Math.abs(len), 0.12, PALETTE.steel, z, false);
    const belt = el('path', { d: `M${pts([[a[0], a[1], z + 0.13], [b[0], b[1], z + 0.13]])}`, stroke: PALETTE.ore, 'stroke-width': 5, 'stroke-dasharray': '10 8', fill: 'none' }, g);
    return (t) => belt.setAttribute('stroke-dashoffset', (-t * 40).toFixed(1));
  },
  building(g, o) {
    const [x, y] = o.at, [w, d, h] = o.size || [1.6, 1.2, 1.4];
    box(g, x, y, w, d, h, o.color || PALETTE.wall);
    const lights = windows(g, x, y, w, d, h, 0, o.rows || Math.max(1, Math.round(h / 0.7)), o.lit);
    if (o.roof === 'gable') {
      poly(g, [[x, y + d, h], [x + w, y + d, h], [x + w, y + d / 2, h + 0.6], [x, y + d / 2, h + 0.6]], shade(o.roof_color || PALETTE.roof, 0.95));
      poly(g, [[x + w, y, h], [x + w, y + d, h], [x + w, y + d / 2, h + 0.6]], shade(o.roof_color || PALETTE.roof, 0.75));
    }
    if (o.sign) sign(g, x + 0.08, y + d, h + 0.02, w - 0.16, o.sign, { size: o.sign_size || 13 });
    return lights;
  },
  house(g, o) { return PIECES.building(g, { size: [0.9, 0.8, 0.6], roof: 'gable', ...o }); },
  office(g, o) {   // company office: block + rooftop sign with the company name
    const [x, y] = o.at, [w, d, h] = o.size || [2.4, 1.4, 1.5];
    const lights = PIECES.building(g, { ...o, size: [w, d, h], sign: null, lit: o.lit ?? true });
    if (o.sign) {
      el('path', { d: `M${pts([[x + 0.3, y + d * 0.6, h], [x + 0.3, y + d * 0.6, h + 0.35]])} M${pts([[x + w - 0.3, y + d * 0.6, h], [x + w - 0.3, y + d * 0.6, h + 0.35]])}`, stroke: INK, 'stroke-width': 2 }, g);
      sign(g, x - 0.1, y + d * 0.6, h + 0.35, w + 0.2, o.sign, { size: o.sign_size || 15, bg: PALETTE.white, color: PALETTE.ore });
    }
    return lights;
  },
  bank(g, o) {   // columns and a pediment on the front face
    const [x, y] = o.at, [w, d, h] = o.size || [2.2, 1.4, 1.2];
    box(g, x, y, w, d, h, o.color || PALETTE.concrete);
    for (let c = 0; c < 5; c++) { const u = x + 0.15 + c * ((w - 0.3) / 4); box(g, u, y + d, 0.12, 0.12, h * 0.85, PALETTE.white, 0, false); }
    poly(g, [[x, y + d + 0.12, h], [x + w, y + d + 0.12, h], [x + w / 2, y + d + 0.12, h + 0.45]], PALETTE.white);
    if (o.sign) sign(g, x + 0.3, y + d + 0.13, h * 0.9, w - 0.6, o.sign, { size: 11 });
  },
  shopfront(g, o) {   // a 1989-style finance shop: small block, striped awning, painted sign
    const [x, y] = o.at, [w, d, h] = o.size || [1.4, 1.0, 0.9];
    box(g, x, y, w, d, h, o.color || '#e6d6b0');
    poly(g, [[x + 0.2, y + d, 0], [x + 0.6, y + d, 0], [x + 0.6, y + d, 0.6], [x + 0.2, y + d, 0.6]], '#6b5a44', 0.8);   // shutter door
    for (let i = 0; i < 5; i++) poly(g, [[x + (i * w) / 5, y + d, h * 0.72], [x + ((i + 1) * w) / 5, y + d, h * 0.72], [x + ((i + 1) * w) / 5, y + d + 0.3, h * 0.55], [x + (i * w) / 5, y + d + 0.3, h * 0.55]], i % 2 ? PALETTE.white : PALETTE.ore, 0.7);
    if (o.sign) sign(g, x + 0.05, y + d, h * 0.98, w - 0.1, o.sign, { size: o.sign_size || 10, bg: '#f2d27a' });
  },
  offshore_office(g, o) {
    const [x, y] = o.at;
    PIECES.building(g, { at: [x, y], size: [1.8, 1.2, 1.8], color: PALETTE.white, sign: o.sign, sign_size: 11 });
    [[x - 0.6, y + 1.6], [x + 2.2, y + 0.4], [x + 2.4, y + 1.6]].forEach(([a, b]) => palm(g, a, b));
  },
  assembly(g, o) {   // wide legislature block with a central dome (style of a state assembly, no emblem)
    const [x, y] = o.at, w = 4.2, d = 2, h = 1.2;
    box(g, x, y, w, d, h, PALETTE.concrete);
    box(g, x + 1.5, y + 0.4, 1.2, 1.2, 0.5, PALETTE.white, h, false);
    const [cx, cy] = iso(x + 2.1, y + 1.0, h + 0.5);
    el('path', { d: `M${cx - 46} ${cy} A46 46 0 0 1 ${cx + 46} ${cy}Z`, fill: PALETTE.white, stroke: INK, 'stroke-width': 1 }, g);
    for (let c = 0; c < 9; c++) box(g, x + 0.2 + c * 0.47, y + d, 0.12, 0.12, h * 0.9, PALETTE.white, 0, false);
  },
  courthouse(g, o) {
    const [x, y] = o.at, w = 2.6, d = 1.6, h = 1.3;
    box(g, x, y, w, d, h, PALETTE.concrete);
    for (let c = 0; c < 6; c++) box(g, x + 0.15 + c * 0.45, y + d, 0.12, 0.12, h * 0.85, PALETTE.white, 0, false);
    poly(g, [[x, y + d + 0.12, h], [x + w, y + d + 0.12, h], [x + w / 2, y + d + 0.12, h + 0.55]], PALETTE.white);
    if (o.sign) sign(g, x + 0.4, y + d + 0.13, h * 0.95, w - 0.8, o.sign, { size: 11 });
  },
  jail(g, o) {   // perimeter wall, a cell block and a watchtower
    const [x, y] = o.at, w = 3.4, d = 2.6;
    box(g, x, y, w, 0.15, 0.7, PALETTE.concrete); box(g, x, y, 0.15, d, 0.7, PALETTE.concrete);
    box(g, x + 0.9, y + 0.7, 1.6, 1.0, 0.9, '#b9b2a4');
    windows(g, x + 0.9, y + 0.7, 1.6, 1.0, 0.9, 0, 2, false);
    box(g, x + w - 0.5, y + d - 0.5, 0.5, 0.5, 1.5, PALETTE.concrete); box(g, x + w - 0.6, y + d - 0.6, 0.7, 0.7, 0.18, PALETTE.roof, 1.5, false);
    box(g, x + 0.15, y + d - 0.15, w - 0.15, 0.15, 0.7, PALETTE.concrete); box(g, x + w - 0.15, y + 0.15, 0.15, d - 0.3, 0.7, PALETTE.concrete);
  },
  mandap(g, o) {   // palace-grounds wedding set: platform, gold pillars, temple-style roof, string lights
    const [x, y] = o.at, w = 3, d = 3;
    box(g, x, y, w, d, 0.3, '#e9d3a1');
    [[0.2, 0.2], [w - 0.4, 0.2], [0.2, d - 0.4], [w - 0.4, d - 0.4]].forEach(([a, b]) => box(g, x + a, y + b, 0.2, 0.2, 1.6, PALETTE.gold, 0.3, false));
    box(g, x, y, w, d, 0.2, PALETTE.ore, 1.9, false);
    poly(g, [[x, y + d, 2.1], [x + w, y + d, 2.1], [x + w / 2, y + d / 2, 3.1]], shade(PALETTE.gold, 0.95));
    poly(g, [[x + w, y, 2.1], [x + w, y + d, 2.1], [x + w / 2, y + d / 2, 3.1]], shade(PALETTE.gold, 0.75));
    const bulbs = [];
    for (let i = 0; i <= 14; i++) { const [bx, by] = iso(x + (i / 14) * w, y + d, 1.9 - Math.sin((Math.PI * i) / 14) * 0.25); bulbs.push(el('circle', { cx: bx, cy: by, r: 3, fill: '#f2d27a', stroke: 'none' }, g)); }
    return (t) => bulbs.forEach((b, i) => b.setAttribute('opacity', (0.55 + 0.45 * Math.sin(t * 4 + i * 1.3)).toFixed(2)));
  },
  crane(g, o) {   // port crane: mast and a boom that slews slowly
    const [x, y] = o.at;
    box(g, x, y, 0.4, 0.4, 2.4, PALETTE.ochre);
    const boom = el('path', { stroke: INK, 'stroke-width': 3, fill: 'none' }, g), cable = el('path', { stroke: INK, 'stroke-width': 1, fill: 'none' }, g);
    return (t) => {
      const a = (o.angle || 0.6) + 0.5 * Math.sin(t * 0.35), ex = x + 0.2 + Math.cos(a) * 2.2, ey = y + 0.2 + Math.sin(a) * 2.2;
      boom.setAttribute('d', `M${pts([[x + 0.2, y + 0.2, 2.4], [ex, ey, 2.4]])}`);
      cable.setAttribute('d', `M${pts([[ex, ey, 2.4], [ex, ey, 1.2 + 0.4 * Math.sin(t * 0.8)]])}`);
    };
  },
  jetty(g, o) { box(g, o.at[0], o.at[1], (o.size || [3, 0.8])[0], (o.size || [3, 0.8])[1], 0.25, PALETTE.concrete); },
  tree(g, o) { tree(g, o.at[0], o.at[1], o.s || 1); },
  palm(g, o) { palm(g, o.at[0], o.at[1], o.s || 1); },
  // ---- more pieces
  bus_depot(g, o) {   // 1911 bus depot: open tiled-roof shed on posts (three bays), a booking office at one end
    const [x, y] = o.at, w = 3.2, d = 1.6, h = 0.9, tile = PALETTE.brick || PALETTE.roof;
    box(g, x, y, w, d, 0.06, PALETTE.road, 0, false);
    for (let c = 0; c < 4; c++) { box(g, x + c * ((w - 0.12) / 3), y + d - 0.12, 0.12, 0.12, h, PALETTE.roof, 0, false); box(g, x + c * ((w - 0.12) / 3), y, 0.12, 0.12, h, PALETTE.roof, 0, false); }
    poly(g, [[x - 0.1, y + d + 0.1, h], [x + w + 0.1, y + d + 0.1, h], [x + w + 0.1, y + d / 2, h + 0.55], [x - 0.1, y + d / 2, h + 0.55]], shade(tile, 0.95));
    poly(g, [[x + w + 0.1, y - 0.1, h], [x + w + 0.1, y + d + 0.1, h], [x + w + 0.1, y + d / 2, h + 0.55]], shade(tile, 0.72));
    PIECES.building(g, { at: [x + w + 0.3, y + 0.3], size: [0.9, 1.0, 0.7], roof: 'gable', roof_color: tile, sign: o.sign, sign_size: 10 });
  },
  factory(g, o) {   // long shed with a sawtooth roof and a chimney, sign on the front
    const [x, y] = o.at, [w, d, h] = o.size || [3.4, 1.8, 0.9], bays = Math.max(3, Math.round(w / 0.7));
    box(g, x, y, w, d, h, o.color || PALETTE.wall);
    windows(g, x, y, w, d, h, 0, 1, o.lit);
    for (let i = 0; i < bays; i++) {
      const a = x + (i * w) / bays, b = x + ((i + 1) * w) / bays;
      poly(g, [[a, y, h], [a, y + d, h], [a, y + d, h + 0.42], [a, y, h + 0.42]], '#c9d4dc', 0.8);   // north-light glass
      poly(g, [[a, y, h + 0.42], [a, y + d, h + 0.42], [b, y + d, h], [b, y, h]], shade(o.roof_color || PALETTE.steel, 0.95), 0.8);
    }
    if (o.chimney !== false) box(g, x + w - 0.5, y + 0.2, 0.25, 0.25, h + 1.3, PALETTE.brick || PALETTE.roof);
    if (o.sign) sign(g, x + 0.2, y + d, h * 0.92, Math.min(w - 0.4, 2.6), o.sign, { size: o.sign_size || 12 });
    if (o.glow) {   // foundry: furnace glow through the open door, pulsing
      const door = poly(g, [[x + 0.5, y + d, 0], [x + 1.1, y + d, 0], [x + 1.1, y + d, h * 0.7], [x + 0.5, y + d, h * 0.7]], '#e8892f', 0.8);
      return (t) => door.setAttribute('fill-opacity', (0.65 + 0.35 * Math.sin(t * 5.3) * Math.sin(t * 2.1)).toFixed(2));
    }
  },
  workshop(g, o) {   // small brick workshop (UK motorcycle maker): roll-up door, slate gable roof, no logo
    const [x, y] = o.at, w = 1.8, d = 1.2, h = 0.85;
    box(g, x, y, w, d, h, PALETTE.brick || '#a8553d');
    poly(g, [[x + 0.4, y + d, 0], [x + 1.2, y + d, 0], [x + 1.2, y + d, h * 0.75], [x + 0.4, y + d, h * 0.75]], '#6f7579', 0.8);
    for (let i = 1; i < 5; i++) el('path', { d: `M${pts([[x + 0.4, y + d, (h * 0.75 * i) / 5], [x + 1.2, y + d, (h * 0.75 * i) / 5]])}`, stroke: INK, 'stroke-width': 0.5 }, g);
    poly(g, [[x, y + d, h], [x + w, y + d, h], [x + w, y + d / 2, h + 0.5], [x, y + d / 2, h + 0.5]], shade('#5a5f66', 0.95));
    poly(g, [[x + w, y, h], [x + w, y + d, h], [x + w, y + d / 2, h + 0.5]], shade('#5a5f66', 0.75));
    if (o.sign) sign(g, x + 0.1, y + d, h + 0.02, w - 0.2, o.sign, { size: 10 });
  },
  ebike_shop(g, o) {   // Swiss e-bike shop: chalet block, deep gable roof, three bikes parked in front
    const [x, y] = o.at;
    PIECES.building(g, { at: [x, y], size: [1.6, 1.2, 0.9], roof: 'gable', roof_color: '#6b4a32', color: '#f6f3ec', sign: o.sign, sign_size: 10 });
    for (let i = 0; i < 3; i++) MOVERS.cycle(el('g', {}, g), { x: x + 0.3 + i * 0.45, y: y + 1.55, dx: 1, dy: 0 }, { color: PALETTE.steel });
  },
  colonial_hq(g, o) {   // colonial stone headquarters: four rows of arched windows, cornice
    const [x, y] = o.at, w = 2.6, d = 1.8, h = 2.0;
    box(g, x, y, w, d, h, '#d9cbb0');
    for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) {
      const u = x + 0.2 + c * ((w - 0.4) / 5.6), z = 0.2 + r * 0.45;
      const [ax, ay] = iso(u, y + d, z), [bx, by] = iso(u + 0.22, y + d, z);
      el('path', { d: `M${ax} ${ay} L${ax} ${ay - 12} Q${(ax + bx) / 2} ${(ay + by) / 2 - 20} ${bx} ${by - 12} L${bx} ${by}Z`, fill: '#4a5563', stroke: INK, 'stroke-width': 0.6 }, g);
    }
    box(g, x - 0.06, y - 0.06, w + 0.12, d + 0.12, 0.14, '#cdbd9f', h, false);
    if (o.sign) sign(g, x + 0.5, y + d, 0.16, w - 1.0, o.sign, { size: 10 });
  },
  high_court(g, o) {   // red Indo-Saracenic high court: long red block, white arches, corner domes, central dome
    const [x, y] = o.at, w = 3.6, d = 1.6, h = 1.2, red = PALETTE.court || '#b5523b';
    box(g, x, y, w, d, h, red);
    for (let c = 0; c < 8; c++) {
      const u = x + 0.2 + c * 0.42, [ax, ay] = iso(u, y + d, 0.05), [bx, by] = iso(u + 0.24, y + d, 0.05);
      el('path', { d: `M${ax} ${ay} L${ax} ${ay - 26} Q${(ax + bx) / 2} ${(ay + by) / 2 - 36} ${bx} ${by - 26} L${bx} ${by}Z`, fill: '#f6f3ec', stroke: INK, 'stroke-width': 0.6 }, g);
    }
    [[0.1, 0.1], [w - 0.5, 0.1], [0.1, d - 0.5], [w - 0.5, d - 0.5]].forEach(([a, b]) => {
      box(g, x + a, y + b, 0.4, 0.4, 1.1, red, h, false);
      const [cx, cy] = iso(x + a + 0.2, y + b + 0.2, h + 1.1);
      el('path', { d: `M${cx - 13} ${cy} Q${cx - 13} ${cy - 18} ${cx} ${cy - 26} Q${cx + 13} ${cy - 18} ${cx + 13} ${cy}Z`, fill: '#f0e6d2', stroke: INK, 'stroke-width': 0.9 }, g);
    });
    const [mx, my] = iso(x + w / 2, y + d / 2, h + 0.1);
    el('path', { d: `M${mx - 40} ${my} Q${mx - 40} ${my - 52} ${mx} ${my - 70} Q${mx + 40} ${my - 52} ${mx + 40} ${my}Z`, fill: '#f0e6d2', stroke: INK, 'stroke-width': 1.1 }, g);
    if (o.sign) sign(g, x + 0.6, y + d, h * 0.97, w - 1.2, o.sign, { size: 11 });
  },
  aircraft(g, o) {   // parked jet along +gx: fuselage, swept wings, fin; `livery` colours fin and stripe
    drawJet(g, o.at[0], o.at[1], o.livery || '#b23a2e', o.scale || 1);
  },
  printing_press(g, o) {   // sheet-fed press: base, two rollers, sheets travel through and stack up at the output tray
    const [x, y] = o.at, ink = o.color || '#4a5563';
    box(g, x, y, 2.4, 1.0, 0.55, ink);
    box(g, x + 0.35, y + 0.1, 0.45, 0.8, 0.35, shade(ink, 1.25), 0.55, false);
    box(g, x + 1.15, y + 0.1, 0.45, 0.8, 0.35, shade(ink, 1.25), 0.55, false);
    box(g, x + 2.4, y + 0.15, 0.7, 0.7, 0.3, PALETTE.steel);   // output tray
    const sheets = Array.from({ length: 3 }, () => el('path', { fill: PALETTE.white, stroke: INK, 'stroke-width': 0.6 }, g));
    const pile = el('path', { fill: '#efe4cc', stroke: INK, 'stroke-width': 0.6 }, g);
    if (o.sign) sign(g, x + 0.1, y + 1.0, 0.05, 2.2, o.sign, { size: 11 });
    return (t) => {   // a steady mechanical cycle (linear is right for machines), one sheet every 0.8 s
      sheets.forEach((s, i) => {
        const k = ((t / 0.8 + i / 3) % 1), sx = x - 0.4 + k * 3.0;
        s.setAttribute('d', `M${pts([[sx, y + 0.2, 0.92], [sx + 0.5, y + 0.2, 0.92], [sx + 0.5, y + 0.8, 0.92], [sx, y + 0.8, 0.92]])}Z`);
      });
      const h = 0.32 + Math.min(0.3, t * 0.03);
      pile.setAttribute('d', `M${pts([[x + 2.5, y + 0.25, h], [x + 3.0, y + 0.25, h], [x + 3.0, y + 0.75, h], [x + 2.5, y + 0.75, h]])}Z`);
    };
  },
  runway(g, o) {   // flat dark strip with a dashed centre line, along +gx
    const [x, y] = o.at, [w, d] = o.size || [12, 1.4];
    poly(g, [[x, y, 0], [x + w, y, 0], [x + w, y + d, 0], [x, y + d, 0]], '#55595e', 0.8);
    el('path', { d: `M${pts([[x + 0.3, y + d / 2, 0.01], [x + w - 0.3, y + d / 2, 0.01]])}`, stroke: PALETTE.white, 'stroke-width': 2, 'stroke-dasharray': '14 12', fill: 'none' }, g);
  },
  smoke(g, o) {
    const puffs = Array.from({ length: 6 }, (_, i) => ({ c: el('circle', { fill: '#cfc6b8', stroke: INK, 'stroke-width': 0.6 }, g), t0: i * 0.7 }));
    return (t) => puffs.forEach((p) => {
      const k = ((t + p.t0) % 4.2) / 4.2, [px, py] = iso(o.at[0], o.at[1], (o.z || 1.5) + k * 2.2);
      p.c.setAttribute('cx', (px + k * 30).toFixed(1)); p.c.setAttribute('cy', py.toFixed(1)); p.c.setAttribute('r', (6 + k * 16).toFixed(1)); p.c.setAttribute('opacity', (0.8 * (1 - k)).toFixed(2));
    });
  },
};
const FLAT = { road: true, border: true, runway: true };

/** A jet on the ground grid, nose toward +gx (dir 1) or -gx (dir -1): fuselage box, swept wings and tailplane, fin. */
function drawJet(g, x, y, livery, s = 1, dir = 1) {
  const L = 2.6 * s, W = 0.36 * s, H = 0.36 * s, z = 0.18 * s, x0 = x - L / 2, nose = dir > 0 ? x0 + L : x0, tail = dir > 0 ? x0 : x0 + L;
  el('path', { d: `M${pts([[x0 + 0.2, y - 1.0 * s, 0], [x0 + L, y - 0.2 * s, 0], [x0 + L, y + 0.4 * s, 0], [x0 + 0.2, y + 1.3 * s, 0]])}Z`, fill: 'rgba(70,45,25,0.14)' }, g);
  const wing = (side) => poly(g, [[x - 0.35 * dir * s, y + W / 2, z + 0.12 * s], [x + 0.25 * dir * s, y + W / 2, z + 0.12 * s], [x - 0.55 * dir * s, y + W / 2 + side * 1.25 * s, z + 0.1 * s], [x - 0.85 * dir * s, y + W / 2 + side * 1.25 * s, z + 0.1 * s]], '#d9dcdf', 0.8);
  wing(-1);
  box(g, x0, y, L, W, H, '#eef0f1', z, false);
  box(g, x0 + 0.25 * s, y - 0.01, L - 0.5 * s, W + 0.02, 0.06 * s, livery, z + 0.16 * s, false);   // cheatline
  wing(1);
  poly(g, [[tail, y + W / 2, z + H], [tail + 0.45 * dir * s, y + W / 2, z + H], [tail + 0.1 * dir * s, y + W / 2, z + H + 0.6 * s], [tail - 0.05 * dir * s, y + W / 2, z + H + 0.6 * s]], livery, 0.8);   // fin
  const [nx, ny] = iso(nose, y + W / 2, z + H * 0.6);
  el('circle', { cx: nx, cy: ny, r: 4 * s, fill: '#2a3440', stroke: INK, 'stroke-width': 0.6 }, g);   // cockpit
}

/** Position along a grid polyline at distance s (wraps): { x, y, dx, dy, total }. */
function along(path, s) {
  const segs = path.slice(1).map((q, i) => ({ a: path[i], b: q, len: Math.hypot(q[0] - path[i][0], q[1] - path[i][1]) }));
  const total = segs.reduce((n, sg) => n + sg.len, 0);
  let d = ((s % total) + total) % total;
  for (const sg of segs) {
    if (d <= sg.len) { const k = d / sg.len; return { x: sg.a[0] + (sg.b[0] - sg.a[0]) * k, y: sg.a[1] + (sg.b[1] - sg.a[1]) * k, dx: sg.b[0] - sg.a[0], dy: sg.b[1] - sg.a[1], total }; }
    d -= sg.len;
  }
  return { x: path[0][0], y: path[0][1], dx: 1, dy: 0, total };
}

const MOVERS = {
  truck(g, p, o) {   // cab + ore bed, oriented along the dominant grid axis of travel
    g.innerHTML = '';
    const alongX = Math.abs(p.dx) >= Math.abs(p.dy), fwd = Math.sign(alongX ? p.dx : p.dy) || 1;
    const L = 0.9, Wd = 0.42, x = p.x - (alongX ? L / 2 : Wd / 2), y = p.y - (alongX ? Wd / 2 : L / 2);
    const cabAtEnd = fwd > 0, body = o.color || '#d9a441';
    if (alongX) {
      box(g, cabAtEnd ? x : x + 0.3, y, 0.6, Wd, 0.32, body); box(g, cabAtEnd ? x + 0.62 : x, y, 0.28, Wd, 0.42, body);
      if (o.loaded !== false) box(g, (cabAtEnd ? x : x + 0.3) + 0.05, y + 0.05, 0.5, Wd - 0.1, 0.12, PALETTE.ore, 0.32, false);
    } else {
      box(g, x, cabAtEnd ? y : y + 0.3, Wd, 0.6, 0.32, body); box(g, x, cabAtEnd ? y + 0.62 : y, Wd, 0.28, 0.42, body);
      if (o.loaded !== false) box(g, x + 0.05, (cabAtEnd ? y : y + 0.3) + 0.05, Wd - 0.1, 0.5, 0.12, PALETTE.ore, 0.32, false);
    }
  },
  car(g, p, o) {   // low saloon: body + glass cabin, oriented like the truck
    g.innerHTML = '';
    const alongX = Math.abs(p.dx) >= Math.abs(p.dy), L = 0.8, Wd = 0.38, body = o.color || '#2b2b2e';
    const x = p.x - (alongX ? L / 2 : Wd / 2), y = p.y - (alongX ? Wd / 2 : L / 2);
    box(g, x, y, alongX ? L : Wd, alongX ? Wd : L, 0.16, body);
    box(g, x + (alongX ? 0.22 : 0.04), y + (alongX ? 0.04 : 0.22), alongX ? 0.36 : Wd - 0.08, alongX ? Wd - 0.08 : 0.36, 0.12, '#9fb3bd', 0.16, false);
  },
  cycle(g, p, o) {   // a bicycle with a rider: two wheels along the travel axis, frame, upright figure
    g.innerHTML = '';
    const alongX = Math.abs(p.dx) >= Math.abs(p.dy), half = 0.22;
    const [ax, ay] = iso(p.x - (alongX ? half : 0), p.y - (alongX ? 0 : half), 0), [bx, by] = iso(p.x + (alongX ? half : 0), p.y + (alongX ? 0 : half), 0);
    el('ellipse', { cx: (ax + bx) / 2 + 4, cy: (ay + by) / 2 + 2, rx: 14, ry: 4, fill: 'rgba(70,45,25,0.16)' }, g);
    [[ax, ay], [bx, by]].forEach(([x, y]) => el('ellipse', { cx: x, cy: y - 6, rx: 6, ry: 6, fill: 'none', stroke: INK, 'stroke-width': 1.4 }, g));
    el('path', { d: `M${ax} ${ay - 6} L${(ax + bx) / 2} ${(ay + by) / 2 - 12} L${bx} ${by - 6} M${(ax + bx) / 2} ${(ay + by) / 2 - 12} L${(ax + bx) / 2} ${(ay + by) / 2 - 22}`, stroke: INK, 'stroke-width': 1.4, fill: 'none' }, g);
    const [rx, ry] = [(ax + bx) / 2, (ay + by) / 2 - 22];
    el('path', { d: `M${rx - 3} ${ry} L${rx - 2} ${ry - 11} L${rx + 3} ${ry - 11} L${rx + 3} ${ry}Z`, fill: o.color || '#f6f3ec', stroke: INK, 'stroke-width': 0.7 }, g);
    el('circle', { cx: rx, cy: ry - 14, r: 3.4, fill: '#c99a72', stroke: INK, 'stroke-width': 0.7 }, g);
  },
  bus(g, p, o) {   // 1911 motor bus: long body, cream canvas roof, dark bonnet at the front
    g.innerHTML = '';
    const alongX = Math.abs(p.dx) >= Math.abs(p.dy), fwd = Math.sign(alongX ? p.dx : p.dy) || 1, L = 1.1, Wd = 0.44, body = o.color || PALETTE.indigo || '#2e3a6e';
    const x = p.x - (alongX ? L / 2 : Wd / 2), y = p.y - (alongX ? Wd / 2 : L / 2), cab = fwd > 0 ? 0 : 0.22, bon = fwd > 0 ? L - 0.22 : 0;
    if (alongX) { box(g, x + cab, y, L - 0.22, Wd, 0.36, body); box(g, x + bon, y + 0.06, 0.22, Wd - 0.12, 0.2, '#3b3a38'); box(g, x + cab, y - 0.02, L - 0.22, Wd + 0.04, 0.06, '#efe4cc', 0.36, false); }
    else { box(g, x, y + cab, Wd, L - 0.22, 0.36, body); box(g, x + 0.06, y + bon, Wd - 0.12, 0.22, 0.2, '#3b3a38'); box(g, x - 0.02, y + cab, Wd + 0.04, L - 0.22, 0.06, '#efe4cc', 0.36, false); }
  },
  tractor(g, p, o) {   // farm tractor: red body, big dark rear wheels
    g.innerHTML = '';
    const alongX = Math.abs(p.dx) >= Math.abs(p.dy), fwd = Math.sign(alongX ? p.dx : p.dy) || 1;
    const x = p.x - (alongX ? 0.35 : 0.18), y = p.y - (alongX ? 0.18 : 0.35), rear = fwd > 0 ? 0.08 : 0.5;
    box(g, x, y, alongX ? 0.7 : 0.36, alongX ? 0.36 : 0.7, 0.24, o.color || PALETTE.indigo || '#2e3a6e');
    [-0.04, 0.36].forEach((side) => {
      const [wx, wy] = iso(alongX ? x + rear + 0.06 : x + side + 0.02, alongX ? y + side + 0.02 : y + rear + 0.06, 0.12);
      el('ellipse', { cx: wx, cy: wy, rx: 8, ry: 10, fill: '#2b2b2b', stroke: INK, 'stroke-width': 1 }, g);
    });
  },
  jeep(g, p, o) {   // boxy white jeep with a red/blue light bar (police)
    g.innerHTML = '';
    const alongX = Math.abs(p.dx) >= Math.abs(p.dy), L = 0.78, Wd = 0.42;
    const x = p.x - (alongX ? L / 2 : Wd / 2), y = p.y - (alongX ? Wd / 2 : L / 2);
    box(g, x, y, alongX ? L : Wd, alongX ? Wd : L, 0.36, o.color || PALETTE.white);
    box(g, x + (alongX ? 0.3 : 0.1), y + (alongX ? 0.1 : 0.3), 0.12, 0.1, 0.05, '#c0392b', 0.36, false);
    box(g, x + (alongX ? 0.3 : 0.24), y + (alongX ? 0.24 : 0.3), 0.12, 0.1, 0.05, '#2f5fa8', 0.36, false);
  },
  plane(g, p, o) {   // a jet taxiing along its path (keep paths along gx: the drawing faces +-gx)
    g.innerHTML = '';
    drawJet(g, p.x, p.y, o.color || '#b23a2e', o.scale || 0.8, Math.sign(p.dx) || 1);
  },
  ship(g, p, o) {   // bulk carrier: hull, red ore holds, bridge at the stern
    g.innerHTML = '';
    const x = p.x - 1.4, y = p.y - 0.4;
    box(g, x, y, 2.8, 0.8, 0.35, o.color || '#56606a', -0.05);
    for (let i = 0; i < 3; i++) box(g, x + 0.5 + i * 0.6, y + 0.15, 0.45, 0.5, 0.08, PALETTE.ore, 0.3, false);
    box(g, x + 0.05, y + 0.1, 0.4, 0.6, 0.55, PALETTE.white, 0.3, false);
  },
  people(g, p) {   // a tiny figure dot
    g.innerHTML = '';
    const [px, py] = iso(p.x, p.y, 0);
    el('ellipse', { cx: px + 3, cy: py + 1, rx: 5, ry: 2, fill: 'rgba(70,45,25,0.18)' }, g);
    el('path', { d: `M${px - 3} ${py} L${px - 2.5} ${py - 9} L${px + 2.5} ${py - 9} L${px + 3} ${py}Z`, fill: '#8e6f5a', stroke: INK, 'stroke-width': 0.6 }, g);
    el('circle', { cx: px, cy: py - 12, r: 3, fill: '#c99a72', stroke: INK, 'stroke-width': 0.6 }, g);
  },
};

let styled = false;
function injectStyle() {
  if (styled) return;
  styled = true;
  const css = document.createElement('style');
  css.textContent = `
.mini-place { font: 700 30px/1 'Playfair'; color: #2a2320; background: rgba(243,234,216,0.92); padding: 8px 14px; border-bottom: 3px solid #b5532f; }
.mini-company { font: 800 24px/1 'Inter'; letter-spacing: 0.06em; color: #f6f3ec; background: #b5532f; padding: 8px 14px; }
.mini-note { font: 600 22px/1.2 'Inter'; color: #2a2320; background: rgba(243,234,216,0.9); padding: 6px 10px; }
.mini-border { font: 700 22px/1 'Inter'; letter-spacing: 0.18em; color: #8e2a22; text-shadow: 0 1px 0 #f3ead8, 0 0 6px #f3ead8; }
.mini-kicker { font: 700 30px/1 'Inter'; letter-spacing: 0.26em; text-transform: uppercase; color: #d4af37; background: rgba(11,14,20,0.8); padding: 10px 22px 12px; border-radius: 10px; }
.mini-title { font: 700 52px/1.1 'Playfair'; color: #2a2320; }`;
  document.head.appendChild(css);
}

function isoMiniature(ctx, p, dur) {
  injectStyle();
  SIGNS = [];
  if (p.palette) { if (!PALETTES[p.palette]) throw new Error(`unknown miniature palette ${p.palette}`); Object.assign(PALETTE, PALETTES[p.palette]); }
  const FW = ctx.portrait ? 1080 : 1920, FH = ctx.portrait ? 1920 : 1080;
  const svg = el('svg', { viewBox: `0 0 ${FW} ${FH}` }, ctx.art);
  // Paper and land are soft gradients, not one flat colour: a flat field reads as a broken frame in QA (flat-colour check)
  const defs = el('defs', {}, svg), paper = p.paper || PAPER;
  const rg = el('radialGradient', { id: 'mini-paper', cx: '45%', cy: '40%', r: '75%' }, defs);
  el('stop', { offset: '0%', 'stop-color': shade(paper, 1.04) }, rg); el('stop', { offset: '100%', 'stop-color': shade(paper, 0.86) }, rg);
  const lg = el('linearGradient', { id: 'mini-ground', x1: '0', y1: '0', x2: '1', y2: '1' }, defs);
  el('stop', { offset: '0%', 'stop-color': shade(PALETTE.ground, 1.04) }, lg); el('stop', { offset: '100%', 'stop-color': shade(PALETTE.ground, 0.9) }, lg);
  el('rect', { x: 0, y: 0, width: FW, height: FH, fill: 'url(#mini-paper)' }, svg);
  const world = el('g', {}, svg), flat = el('g', {}, world), solid = el('g', {}, world);
  (p.ground || []).forEach((gr) => {
    const [a, b] = [gr.from, gr.to];
    poly(flat, [[a[0], a[1], 0], [b[0], a[1], 0], [b[0], b[1], 0], [a[0], b[1], 0]], gr.color || (gr.water ? PALETTE.water : 'url(#mini-ground)'), 1.2);
    if (gr.water) for (let i = 0; i < 12; i++) { const gx = a[0] + ((i * 7.3) % (b[0] - a[0])), gy = a[1] + ((i * 3.7) % (b[1] - a[1])); el('path', { d: `M${pts([[gx, gy, 0], [gx + 0.5, gy, 0]])}`, stroke: '#f3ead8', 'stroke-width': 1.4, opacity: 0.7 }, flat); }
  });
  const paths = p.paths || {};
  const updates = [];
  (p.pieces || []).filter((o) => FLAT[o.type]).forEach((o) => {
    if (o.type === 'runway') return PIECES.runway(flat, o);   // a flat rectangle, no route
    const route = paths[o.path] || o.points;
    if (o.type === 'road') {
      const d = `M${pts(route.map(([x, y]) => [x, y, 0]))}`;
      el('path', { d, stroke: INK, 'stroke-width': (o.width || 0.5) * 70 + 3, fill: 'none', 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, flat);
      el('path', { d, stroke: o.color || PALETTE.road, 'stroke-width': (o.width || 0.5) * 70, fill: 'none', 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, flat);
      el('path', { d, stroke: '#b8a27c', 'stroke-width': 2, 'stroke-dasharray': '12 12', fill: 'none' }, flat);
    } else {   // border: a dashed red state line
      el('path', { d: `M${pts(route.map(([x, y]) => [x, y, 0]))}`, stroke: '#8e2a22', 'stroke-width': 4, 'stroke-dasharray': '16 10', fill: 'none' }, flat);
    }
  });
  const items = (p.pieces || []).filter((o) => !FLAT[o.type]).map((o) => {
    if (!PIECES[o.type]) throw new Error(`unknown miniature piece ${o.type}`);
    const g = el('g', {}, solid), sz = o.size || [1, 1];
    const fn = PIECES[o.type](g, o);
    if (fn) updates.push(fn);
    return { g, depth: (o.at || o.from)[0] + (o.at || o.from)[1] + (sz[0] + sz[1]) / 2 };
  });
  const signs = SIGNS;
  const movers = (p.movers || []).flatMap((m) => {
    const route = paths[m.path];
    if (!route) throw new Error(`mover path ${m.path} missing`);
    return Array.from({ length: m.count || 1 }, (_, i) => ({ m, route, i, g: el('g', {}, solid) }));
  });
  // portrait (Shorts, A13): a little closer and centred at 45 % so the scene sits above the captions
  const PZ = ctx.portrait ? 1.2 : 1, CY = ctx.portrait ? FH * 0.45 : FH / 2;
  const camAt = (t) => {
    const keys = p.camera || [{ t: 0, at: [0, 0], zoom: 1 }];
    let i = 0;
    while (i < keys.length - 2 && t > keys[i + 1].t) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)], k = a === b ? 1 : ease((t - a.t) / Math.max(1e-6, b.t - a.t));
    return { gx: a.at[0] + (b.at[0] - a.at[0]) * k, gy: a.at[1] + (b.at[1] - a.at[1]) * k, z: (a.zoom + (b.zoom - a.zoom) * k) * PZ };
  };
  const frame = (gx, gy, z, c) => { const [x, y] = iso(gx, gy, z), [cx, cy] = iso(c.gx, c.gy, 0); return { x: ((FW / 2 + (x - cx) * c.z) / FW) * 100, y: ((CY + (y - cy) * c.z) / FH) * 100 }; };

  return {
    scene: null,
    update(t) {
      const c = camAt(t), [cx, cy] = iso(c.gx, c.gy, 0);
      world.setAttribute('transform', `translate(${FW / 2} ${CY}) scale(${c.z.toFixed(4)}) translate(${(-cx).toFixed(1)} ${(-cy).toFixed(1)})`);
      updates.forEach((fn) => fn(t));
      if (ctx.portrait) signs.forEach((sg) => sg.face.setAttribute('opacity', clamp01(Math.min(FW / 2 + (sg.x0 - cx) * c.z, FW / 2 - (sg.x1 - cx) * c.z) / 40 - 0.2).toFixed(3)));
      const order = items.map((it) => ({ g: it.g, depth: it.depth }));
      movers.forEach((mv) => {
        const total = along(mv.route, 0).total, s = mv.m.loop === false ? Math.min(total, t * (mv.m.speed || 1) + mv.i * (mv.m.gap ?? total / (mv.m.count || 1))) : t * (mv.m.speed || 1) + mv.i * (mv.m.gap ?? total / (mv.m.count || 1));
        const pos = along(mv.route, s);
        MOVERS[mv.m.type](mv.g, pos, mv.m);
        order.push({ g: mv.g, depth: pos.x + pos.y + 0.5 });
      });
      order.sort((a, b) => a.depth - b.depth).forEach((o) => solid.appendChild(o.g));   // painter's order, movers included
      (p.labels || []).forEach((lb, i) => {
        const k = Math.min(clamp01((t - (lb.in ?? 0.3)) / 0.4), lb.out !== undefined ? clamp01((lb.out - t) / 0.4) : 1);
        const at = frame(lb.at[0], lb.at[1], lb.at[2] || 0, c);
        ctx.ui.show(`lb${i}`, `mini-${lb.kind || 'place'}`, { html: lb.text, k, x: ctx.portrait ? Math.min(78, Math.max(22, at.x)) : at.x, y: at.y, dy: 12 });
      });
      if (p.kicker) ctx.ui.show('kicker', 'mini-kicker', { html: p.kicker, k: clamp01(t / 0.5), x: 50, y: 7 });
      if (p.title) ctx.ui.show('title', 'mini-title', { html: p.title, k: clamp01((t - 0.2) / 0.6), x: 50, y: 13 });
    },
  };
}

export const TEMPLATES = { iso_miniature: isoMiniature };
