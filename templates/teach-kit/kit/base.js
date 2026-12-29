// teach-kit base: channel themes, the SVG board every 2D teaching scene draws on, and timing helpers.
// House contract (same as motion-kit): build once, then update(t) for any t in any order. No clocks, no Math.random.
import { clamp01, lerp, mulberry32, fmtIN } from '../core.js';
import { prog, EASE, spring } from '../motion.js';

export { clamp01, lerp, mulberry32, fmtIN, prog, EASE, spring };

export const THEMES = {
  night: { bg0: '#1B2E52', bg1: '#070D1A', panel: '#111C33', panelHi: '#1D2C4D', line: '#33476B', grid: '#2A3F66', text: '#F8FAFC', muted: '#94A3B8',
    gain: '#10B981', gainHi: '#34D399', loss: '#EF4444', lossHi: '#F87171', key: '#F59E0B', keyHi: '#FBBF24', cool: '#38BDF8',
    head: "'Inter'", body: "'Inter'", num: "'JetBrains Mono','Inter'" },
  slate: { bg0: '#1A202B', bg1: '#0B0E14', panel: '#151A23', panelHi: '#222938', line: '#39414F', grid: '#1D232E', text: '#F5F1E6', muted: '#A3A8B1',
    gain: '#2E8B57', gainHi: '#6FBF8F', loss: '#C0392B', lossHi: '#E0705F', key: '#D4AF37', keyHi: '#F2D27A', cool: '#5B84B1',
    head: "'Playfair'", body: "'Inter'", num: "'Inter'" },
  saffron: { bg0: '#4A2A16', bg1: '#1A0D07', panel: '#2A170C', panelHi: '#3C2212', line: '#6B4526', grid: '#331C0E', text: '#FFF3DC', muted: '#D2B48C',
    gain: '#5E8C4A', gainHi: '#9CC27F', loss: '#A8321E', lossHi: '#D9664E', key: '#E39A2D', keyHi: '#FFC865', cool: '#4F8FA8',
    head: "'Playfair'", body: "'Inter'", num: "'Inter'" },
};

// channel.json "colors" replace single colours of every theme, e.g. { "key": "#22D3EE", "bg1": "#04121A" }
for (const theme of Object.values(THEMES)) Object.assign(theme, window.__studio?.colors);
export const CURRENCY = window.__studio?.currency || '$';

/** The channel's theme: from the shot, else from the project (spec.theme). */
export const themeOf = (params) => params.theme || document.getElementById('ui').dataset.theme || 'slate';

const NS = 'http://www.w3.org/2000/svg';
let uid = 0;

/** SVG node with attributes; children appended in order. */
export function node(tag, attrs = {}, ...kids) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v !== undefined && v !== null) e.setAttribute(k, v);
  kids.flat().forEach((c) => c && e.appendChild(c));
  return e;
}

/** Report a layout problem to the build check (tools/studio/frames.mjs reads window.__kitIssues). */
export function report(kind, text) {
  (window.__kitIssues = window.__kitIssues || []).push({ kind, text: String(text).slice(0, 160) });
}

/** The drawing board of one shot: themed moving background, headline, content box, text that always fits. */
export class Board {
  constructor(ctx, params) {
    this.ctx = ctx; this.P = THEMES[themeOf(params)]; this.portrait = ctx.portrait;
    this.W = ctx.width; this.H = ctx.height; this.id = `tk${uid++}`;
    // content box: clear of the hook/headline above and the captions below (portrait) or the caption band (landscape)
    this.box = this.portrait ? { x: 64, y: 350, w: 952, h: 910 } : { x: 130, y: 200, w: 1660, h: 640 };
    this.svg = node('svg', { viewBox: `0 0 ${this.W} ${this.H}`, 'font-variant-numeric': 'tabular-nums' });
    this.defs = this.svg.appendChild(node('defs'));
    this.background(params.backdrop);
    this.layer = this.svg.appendChild(node('g'));
    ctx.art.appendChild(this.svg);
    if (params.head) this.headline(params.head, params.head_at ?? 0.1);
    if (params.source) this.sourceLine(params.source);
  }

  gradient(stops, { id = `${this.id}g${uid++}`, x1 = 0, y1 = 0, x2 = 0, y2 = 1, radial = false } = {}) {
    const g = radial ? node('radialGradient', { id, cx: '50%', cy: radial === 'glow' ? '50%' : '42%', r: radial === 'glow' ? '50%' : '75%' }) : node('linearGradient', { id, x1, y1, x2, y2 });
    stops.forEach(([o, c, a = 1]) => g.appendChild(node('stop', { offset: o, 'stop-color': c, 'stop-opacity': a })));
    this.defs.appendChild(g);
    return `url(#${id})`;
  }

  /** Soft drop shadow lit from the top left (house key light). */
  shadow(blur = 14, dy = 10, opacity = 0.45) {
    const id = `${this.id}s${blur}_${dy}`;
    if (!this.defs.querySelector(`#${id}`)) {
      const f = node('filter', { id, x: '-30%', y: '-30%', width: '170%', height: '180%' });
      f.appendChild(node('feDropShadow', { dx: dy * 0.6, dy, stdDeviation: blur, 'flood-color': '#000', 'flood-opacity': opacity }));
      this.defs.appendChild(f);
    }
    return `url(#${id})`;
  }

  background(kind = 'grid') {
    const { W, H, P } = this;
    this.svg.appendChild(node('rect', { width: W, height: H, fill: this.gradient([[0, P.bg0], [1, P.bg1]], { radial: true }) }));
    if (kind === 'plain') { this.gridG = null; return; }
    const cell = 90, id = `${this.id}grid`;
    const pat = node('pattern', { id, width: cell, height: cell, patternUnits: 'userSpaceOnUse' },
      node('path', { d: `M${cell} 0H0V${cell}`, fill: 'none', stroke: P.grid, 'stroke-width': 1.6 }));
    this.defs.appendChild(pat); this.gridPat = pat;
    this.svg.appendChild(node('rect', { width: W, height: H, fill: `url(#${id})`, opacity: 0.85 }));
    this.glow = this.svg.appendChild(node('ellipse', { cx: W / 2, cy: H * 0.42, rx: W * 0.5, ry: H * 0.24, fill: this.gradient([[0, P.key, 0.13], [1, P.key, 0]], { radial: 'glow' }) }));
  }

  /** Background life: the grid drifts one way, the light moves slowly. Text and charts stay still (house rule). */
  tick(t) {
    if (this.gridPat) this.gridPat.setAttribute('patternTransform', `translate(${(-t * 14).toFixed(2)} ${(-t * 9).toFixed(2)})`);
    if (this.glow) this.glow.setAttribute('cx', (this.W * (0.5 + 0.12 * Math.sin(t * 0.5))).toFixed(1));
    if (this.head) reveal(this.head.g, prog(t, this.head.at, 0.6), 18);
  }

  headline(text, at) {
    const size = this.portrait ? 58 : 60, y = this.portrait ? 236 : 116;
    const g = this.layer.appendChild(node('g'));
    this.text(g, text, { x: this.W / 2, y, size, weight: 800, font: this.P.head, anchor: 'middle', maxW: this.W - (this.portrait ? 130 : 260), lines: 2 });
    this.head = { g, at };
  }

  sourceLine(text) {
    const y = this.portrait ? 1296 : 868;
    this.text(this.layer, text, { x: this.W / 2, y, size: this.portrait ? 29 : 24, weight: 600, fill: this.P.muted, anchor: 'middle', maxW: this.W - 140 });
  }

  /** Text that always fits maxW: wraps to `lines`, then shrinks (never below 72 % of the asked size: that is reported). */
  text(parent, str, { x = 0, y = 0, size = 40, weight = 600, fill, font, anchor = 'start', maxW, lines = 1, lh = 1.16, spacing, opacity } = {}) {
    const e = parent.appendChild(node('text', { x, y, 'font-size': size, 'font-weight': weight, fill: fill || this.P.text, 'font-family': font || this.P.body, 'text-anchor': anchor, 'letter-spacing': spacing, opacity }));
    this.setText(e, str, { maxW, lines, lh, size });
    return e;
  }
  setText(e, str, { maxW, lines = 1, lh = 1.16, size } = {}) {
    size = size || +e.getAttribute('font-size');
    const x = e.getAttribute('x') || 0, words = String(str).split(' ');
    for (let s = size; ; s -= Math.max(1, size * 0.04)) {
      e.setAttribute('font-size', s.toFixed(1)); e.textContent = '';
      const rows = [];
      let row = '';
      const fits = (v) => { e.textContent = v; return !maxW || e.getComputedTextLength() <= maxW; };
      let ok = true;
      for (const w of words) {
        const next = row ? `${row} ${w}` : w;
        if (fits(next)) row = next; else { if (!row) { ok = false; break; } rows.push(row); row = w; if (!fits(w)) { ok = false; break; } }
      }
      rows.push(row);
      if ((ok && rows.length <= lines) || s < size * 0.72) {
        if (!ok || rows.length > lines) report('text too long', str);
        e.textContent = '';
        if (rows.length === 1) e.textContent = rows[0];
        else rows.forEach((r, i) => e.appendChild(Object.assign(node('tspan', { x, dy: i ? (s * lh).toFixed(1) : 0 }), { textContent: r })));
        return rows.length;
      }
    }
  }

  num(parent, str, o = {}) { return this.text(parent, str, { font: this.P.num, weight: 700, ...o }); }

  panel(parent, x, y, w, h, { r = 26, fill, stroke, sw = 2, shadow = true } = {}) {
    return parent.appendChild(node('rect', { x, y, width: w, height: h, rx: r, fill: fill || this.gradient([[0, this.P.panelHi], [1, this.P.panel]]), stroke: stroke || this.P.line, 'stroke-width': sw, filter: shadow ? this.shadow() : null }));
  }

  /** Label chip placed ON the thing it names (spatial contiguity): dark plate, coloured edge. */
  chip(parent, str, { x, y, size = 34, color, anchor = 'middle', num = false, maxW } = {}) {
    const g = parent.appendChild(node('g'));
    const plate = g.appendChild(node('rect', { rx: 12, fill: '#050912', 'fill-opacity': 0.9, stroke: color || this.P.key, 'stroke-width': 2.5 }));
    const tx = this.text(g, str, { x, y, size, weight: 700, anchor, font: num ? this.P.num : this.P.body, maxW });
    const fit = () => {
      const b = tx.getBBox();
      const a = { x: b.x - 16, y: b.y - 7, width: b.width + 32, height: b.height + 14 };
      Object.entries(a).forEach(([k, v]) => plate.setAttribute(k, v.toFixed(1)));
    };
    fit();
    return { g, tx, plate, fit };
  }
}

/** Fade + slide in. k from prog(); the element ends exactly in place and never moves again. */
export function reveal(el, k, dy = 24, dx = 0) {
  k = clamp01(k);
  el.setAttribute('opacity', k.toFixed(3));
  el.setAttribute('transform', `translate(${(dx * (1 - k)).toFixed(2)} ${(dy * (1 - k)).toFixed(2)})`);
}

/** Icons and objects may land with a small overshoot (never text, charts or documents). */
export function popIn(el, t, at, cx, cy, { k = 260, c = 21, from = 0.4 } = {}) {
  const s = t < at ? 0 : lerp(from, 1, spring(t - at, { k, c }));
  el.setAttribute('opacity', clamp01((t - at) / 0.14).toFixed(3));
  el.setAttribute('transform', `translate(${cx} ${cy}) scale(${s.toFixed(4)}) translate(${-cx} ${-cy})`);
}

/** A stroke that draws itself (paths need pathLength=1). */
export function draw(el, k) {
  el.setAttribute('stroke-dasharray', '1 1');
  el.setAttribute('stroke-dashoffset', (1 - clamp01(k)).toFixed(4));
  el.setAttribute('visibility', k <= 0.0005 ? 'hidden' : 'visible');
}

/** A number that counts up and lands exactly on `land` (the time its word is spoken), then holds. */
export function counting(t, land, to, { from = 0, len = 1.1 } = {}) {
  if (t >= land) return to;
  return lerp(from, to, EASE.move((t - (land - len)) / len));
}

export const rupees = (v) => `${v < 0 ? '−' : ''}${CURRENCY}${fmtIN(Math.abs(Math.round(v)))}`;

/** Piecewise value of keyframes [[t, v], ...] with eased travel between them. */
export function track(keys, t, ease = EASE.move) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], ease((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])));
  return keys[keys.length - 1][1];
}
