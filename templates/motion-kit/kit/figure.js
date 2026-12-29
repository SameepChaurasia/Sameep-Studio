// figure_card: one number, one idea — the number scenes that replace a cash pile for every amount. SVG on the #art
// layer in the flow cards' look (setting plate drifting behind, top-left key light, vignette); every frame is a pure
// function of t. Text is fitted to its box (never cut); a box that cannot fit even at its smallest size is reported in
// window.__kitIssues so the build-time look check fails before anything is rendered.
//
// params: {
//   mode: 'counter' | 'ledger',
//   counter: value, prefix, suffix, decimals, display (final text, e.g. '₹8,500 Cr'), label (what is counted),
//            compare: { text, value?, display? } (a second figure from the same row: '≈ $1.03 billion', 'vs ₹544 at peak'),
//            land (s from the shot start the count ends = the spoken number),
//            hook (set by the builder on shot 1 of a Short: the final number from frame 1, re-emphasised on its word)
//   ledger:  title, rows: [{ label, display, at }], total: { label, display, at }
//   kicker (small heading), bg_image (the setting, dimmed)
// }
import { EASE, prog, follow, push, KEY } from './motion.js';

const NS = 'http://www.w3.org/2000/svg';
const GOLD = '#d4af37', IVORY = '#f5f1e6', MUTED = '#a7acb5', INK = '#0b0e14';
const clamp01 = (x) => Math.min(1, Math.max(0, x));

function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v !== undefined && v !== null) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
}

/** Shrink a text node's font until it fits maxW (its full text, never cut); report it when even minSize is too wide. */
function fit(node, text, size, maxW, minSize) {
  node.textContent = text;
  let s = size;
  node.setAttribute('font-size', s);
  while (node.getComputedTextLength() > maxW && s > minSize) { s -= 2; node.setAttribute('font-size', s); }
  if (node.getComputedTextLength() > maxW + 1) (window.__kitIssues = window.__kitIssues || []).push(`figure_card text does not fit: ${text}`);
  return s;
}

/** Split text into at most `lines` lines that each fit maxW at `size` (measured); the rest is reported, never dropped silently. */
function lines(probe, text, size, maxW, max) {
  probe.setAttribute('font-size', size);
  const out = [''];
  for (const w of String(text).split(/\s+/).filter(Boolean)) {
    probe.textContent = (out[out.length - 1] + ' ' + w).trim();
    if (probe.getComputedTextLength() > maxW && out[out.length - 1]) out.push(w);
    else out[out.length - 1] = probe.textContent;
  }
  if (out.length > max) (window.__kitIssues = window.__kitIssues || []).push(`figure_card text needs ${out.length} lines: ${text}`);
  return out;
}

const fmt = (v, d, usd) => Number(v).toLocaleString(usd ? 'en-US' : (window.__studio?.locale || 'en-US'), { minimumFractionDigits: d, maximumFractionDigits: d });

function backdrop(svg, defs, p, W, H) {
  const blur = el('filter', { id: 'fg_bg' }, defs);
  el('feGaussianBlur', { stdDeviation: 5 }, blur);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: '#121722' }, svg);
  const img = p.bg_image ? el('image', { href: p.bg_image, x: -200, y: -40, width: W + 400, height: H + 80, preserveAspectRatio: 'xMidYMid slice', opacity: 0.9, filter: 'url(#fg_bg)' }, svg) : null;
  const veil = el('rect', { x: 0, y: 0, width: W, height: H, fill: INK, 'fill-opacity': 0.36 }, svg);   // a 0.5 veil read as underexposed
  const key = el('radialGradient', { id: 'fg_key', cx: '0.3', cy: '0.25', r: '0.75' }, defs);
  el('stop', { offset: '0', 'stop-color': '#f5e7c0', 'stop-opacity': 0.14 }, key);
  el('stop', { offset: '1', 'stop-color': '#f5e7c0', 'stop-opacity': 0 }, key);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#fg_key)' }, svg);
  const vg = el('radialGradient', { id: 'fg_vig', cx: '0.45', cy: '0.42', r: '0.75' }, defs);
  el('stop', { offset: '0.5', 'stop-color': INK, 'stop-opacity': 0 }, vg);
  el('stop', { offset: '1', 'stop-color': INK, 'stop-opacity': 0.6 }, vg);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#fg_vig)' }, svg);
  /** R2 rack focus: the plate reads sharp until the card enters (k 0), then softens and dims behind it (k 1). */
  const focus = (k) => {
    if (!img) return;
    const b = (1 + 4 * k).toFixed(2);
    blur.firstChild.setAttribute('stdDeviation', b);
    if (p.bg_lift > 1) img.style.filter = `brightness(${p.bg_lift}) blur(${b}px)`;   // bg_lift: a dark plate brought up
    veil.setAttribute('fill-opacity', (0.14 + 0.22 * k).toFixed(3));
  };
  focus.img = img;
  return focus;
}

export function figureCard(ctx, p, dur) {
  const W = ctx.width, H = ctx.height, portrait = ctx.portrait;
  const svg = el('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}`, style: 'position:absolute;inset:0' }, ctx.art);
  const defs = el('defs', {}, svg);
  const focus = backdrop(svg, defs, p, W, H);
  const sheen = el('linearGradient', { id: 'fg_sheen', x1: '0', y1: '0', x2: '1', y2: '0' }, defs);
  [[0, 0], [0.5, 0.35], [1, 0]].forEach(([o, a]) => el('stop', { offset: o, 'stop-color': '#fff4d6', 'stop-opacity': a }, sheen));
  const shadow = el('filter', { id: 'fg_sh', x: '-20%', y: '-20%', width: '140%', height: '160%' }, defs);
  el('feDropShadow', { dx: (-KEY.x * 10).toFixed(1), dy: (-KEY.y * 10).toFixed(1), stdDeviation: 14, 'flood-color': 'rgb(5,7,12)', 'flood-opacity': 0.6 }, shadow);
  const mote = el('radialGradient', { id: 'fg_mote' }, defs);
  el('stop', { offset: '0', 'stop-color': '#f5e7c0', 'stop-opacity': 0.55 }, mote);
  el('stop', { offset: '1', 'stop-color': '#f5e7c0', 'stop-opacity': 0 }, mote);
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const motes = Array.from({ length: 22 }, () => ({ x0: rnd() * W, y0: rnd() * H * 1.1, v: 18 + rnd() * 46,
    c: el('circle', { r: (4 + rnd() * 10).toFixed(1), fill: 'url(#fg_mote)' }, svg) }));
  const cam = el('g', {}, svg);
  const maxW = W * (portrait ? 0.68 : 0.7);   // 0.84 plus the push reached the 9:16 frame edges
  // composition above the caption band (landscape 82 %) / above the centre caption band (portrait 56 %)
  const cy = portrait ? H * 0.36 : H * 0.44;
  const mode = p.mode || 'counter';
  let draw, cardIn = () => 1;

  if (mode === 'ledger') {
    const rows = (p.rows || []).slice(0, portrait ? 4 : 5), pw = portrait ? W * 0.88 : W * 0.66, rh = portrait ? 104 : 96;
    const ph = 170 + rows.length * rh + (p.total ? rh + 30 : 0);
    const px = (W - pw) / 2, py = cy - ph / 2;
    const page = el('g', { filter: 'url(#fg_sh)' }, cam);
    el('rect', { x: px, y: py, width: pw, height: ph, rx: 6, fill: '#e9dfc4' }, page);
    el('rect', { x: px, y: py, width: pw, height: 18, fill: '#1e3a2a' }, page);   // the ledger's cloth spine band
    el('line', { x1: px + pw * 0.06, y1: py + 18, x2: px + pw * 0.06, y2: py + ph, stroke: '#b5443a', 'stroke-width': 2, opacity: 0.6 }, page);
    for (let y = py + 150; y < py + ph - 10; y += rh / 2) el('line', { x1: px + 20, y1: y, x2: px + pw - 20, y2: y, stroke: '#8fa7b8', 'stroke-width': 1, opacity: 0.35 }, page);
    el('line', { x1: px + pw * 0.7, y1: py + 110, x2: px + pw * 0.7, y2: py + ph - 10, stroke: '#8fa7b8', 'stroke-width': 1.5, opacity: 0.5 }, page);
    const head = el('text', { x: px + pw * 0.09, y: py + 92, fill: '#2a2a2a', 'font-family': 'Playfair', 'font-weight': 700 }, page);
    fit(head, p.title || 'Ledger', portrait ? 56 : 54, pw * 0.84, 30);
    const items = rows.concat(p.total ? [{ ...p.total, total: true }] : []).map((r, i) => {
      const y = py + 150 + i * rh + (r.total ? 30 : 0) + rh * 0.62;
      const g = el('g', {}, page);
      if (r.total) {
        el('line', { x1: px + pw * 0.66, y1: y - rh * 0.72, x2: px + pw * 0.95, y2: y - rh * 0.72, stroke: '#2a2a2a', 'stroke-width': 3 }, g);
        el('line', { x1: px + pw * 0.66, y1: y + 18, x2: px + pw * 0.95, y2: y + 18, stroke: '#2a2a2a', 'stroke-width': 3 }, g);
        el('line', { x1: px + pw * 0.66, y1: y + 26, x2: px + pw * 0.95, y2: y + 26, stroke: '#2a2a2a', 'stroke-width': 3 }, g);
      }
      const lab = el('text', { x: px + pw * 0.09, y, fill: r.total ? '#151515' : '#333', 'font-family': 'Inter', 'font-weight': r.total ? 800 : 600 }, g);
      fit(lab, r.label, portrait ? 42 : 40, pw * 0.56, 22);
      const amt = el('text', { x: px + pw * 0.95, y, fill: r.total ? '#8a1c14' : '#151515', 'font-family': 'JetBrains Mono', 'font-weight': 700, 'text-anchor': 'end' }, g);
      fit(amt, r.display, portrait ? 46 : 44, pw * 0.27, 22);
      const hl = el('rect', { x: px + pw * 0.06, y: y - rh * 0.55, width: 0, height: rh * 0.75, fill: '#ffd84a', opacity: 0.35 }, g);
      return { g, hl, at: r.at ?? 0.5 + i * 0.6, total: !!r.total };
    });
    const sweep = el('rect', { x: -400, y: py, width: 300, height: ph, fill: 'url(#fg_sheen)', opacity: 0.5 }, cam);
    draw = (t) => {
      items.forEach((it, i) => {
        const k = prog(t, it.at - 0.35, 0.6);
        it.g.setAttribute('opacity', clamp01(k).toFixed(3));
        it.g.setAttribute('transform', `translate(${((1 - k) * -18).toFixed(1)} 0)`);
        const last = i === items.length - 1 || items[i + 1].at > t + 0.3;
        it.hl.setAttribute('width', (pw * 0.89 * clamp01(prog(t, it.at, 0.8)) * (it.total || last ? 1 : 0.0001)).toFixed(1));
      });
      sweep.setAttribute('x', (px - 300 + ((t * 260) % (pw + 600))).toFixed(1));
    };
  } else {
    const usd = (p.prefix || '').includes('$');
    // nothing starts empty. The panel, its label and its number enter together (0.3 s) just before the count; the count
    // runs from 60 % of the value to the value in 0.8 s, landing on the spoken number (never "₹0 Cr" on a faded card).
    // Until then the plate itself is the picture (sharp; rack focus as the card enters). A hook card is complete at frame 1.
    const land = Math.max(p.hook ? 0.3 : 1.2, Math.min(p.land ?? dur * 0.45, dur - 1.2));
    const start = land - 0.8, enter = p.hook ? -1 : start - 0.3;
    const plain = String(p.display || p.value).replace(/[₹$,.%×x\s]|lakh|crore|Cr\b|million|billion|bn\b|[MK]W|Mt\/yr|Mt\b|days?\b|(?<=\d)[BMK]\b/gi, '');
    const counts = !p.hook && Number(p.value) > 0 && !/[<>≈~+]/.test(p.display || '') && /^\d+$/.test(plain) && !/^(19|20)\d\d$/.test(plain);   // a bound ('< ₹3 Cr', '50%+'), a year or a date ('2017', '27 Jan') is shown whole, never counted
    cardIn = (t) => clamp01(prog(t, enter, 0.3));
    const card = el('g', {}, cam);
    if (p.bg_image) {   // label and comparison stay readable on a photo background: one dark scrim behind the whole block
      const top = cy - (portrait ? 235 : 215), bottom = cy + (portrait ? 310 : 290);
      el('rect', { x: (W - maxW) / 2 - 70, y: top, width: maxW + 140, height: bottom - top, rx: 28, fill: 'rgba(11,14,20,0.66)' }, card);
    }
    const label = el('text', { x: W / 2, y: cy - (portrait ? 170 : 168), fill: GOLD, 'font-family': 'Inter', 'font-weight': 700, 'text-anchor': 'middle', 'letter-spacing': 6 }, card);
    fit(label, String(p.label || '').toUpperCase(), portrait ? 40 : 34, maxW, 22);
    const finalText = p.display || `${p.prefix || ''}${fmt(p.value, p.decimals || 0, usd)}${p.suffix || ''}`;
    const num = el('text', { x: W / 2, y: cy + (portrait ? 60 : 70), fill: IVORY, 'font-family': 'Inter', 'font-weight': 800, 'text-anchor': 'middle', filter: 'url(#fg_sh)', style: 'font-variant-numeric: tabular-nums' }, card);   // tabular digits, a counting number no longer wobbles sideways
    const size = fit(num, finalText, portrait ? 210 : 230, maxW, 90);
    const numW = num.getComputedTextLength();
    const rule = el('rect', { x: W / 2 - numW / 2, y: cy + (portrait ? 100 : 110), width: 0, height: 8, rx: 4, fill: GOLD }, card);
    const shine = el('rect', { x: 0, y: cy - size * 0.75, width: size * 1.4, height: size * 0.95, fill: 'url(#fg_sheen)', opacity: 0 }, card);
    let cmp = null, bars = null;
    if (p.compare && p.compare.text) {
      const probe = el('text', { 'font-family': 'Inter', 'font-weight': 500 }, card);
      const cl = lines(probe, p.compare.text, portrait ? 46 : 42, maxW, 2);
      probe.remove();
      cmp = el('text', { x: W / 2, y: cy + (portrait ? 180 : 185), fill: MUTED, 'font-family': 'Inter', 'font-weight': 500, 'font-size': portrait ? 46 : 42, 'text-anchor': 'middle' }, card);
      cl.slice(0, 2).forEach((s, i) => el('tspan', { x: W / 2, dy: i ? (portrait ? 56 : 52) : 0 }, cmp).textContent = s);
      if (p.compare.value && p.value && p.compare.value !== p.value) {   // the two figures as two bars to scale (same unit only)
        const big = Math.max(p.value, p.compare.value), bw = maxW * 0.8, bx = (W - bw) / 2, by = cy + (portrait ? 250 : 245);
        bars = [p.value, p.compare.value].map((v, i) => el('rect', { x: bx, y: by + i * 26, width: 0, height: 16, rx: 8, fill: i ? '#5b6475' : GOLD, 'data-w': (bw * v / big).toFixed(1) }, card));
      }
    }
    const numY = +num.getAttribute('y');
    draw = (t) => {
      const k = clamp01((t - start) / (land - start));
      const eased = 1 - Math.pow(1 - k, 3);
      num.textContent = !counts || k >= 1 ? finalText : `${p.prefix || ''}${fmt(p.value * (0.6 + 0.4 * eased), p.decimals || 0, usd)}${p.suffix || ''}`;
      card.setAttribute('opacity', cardIn(t).toFixed(3));
      card.setAttribute('transform', `translate(0 ${((1 - cardIn(t)) * 14).toFixed(1)})`);
      if (p.hook) {   // the number is there from frame 1; its spoken word gives it one soft pulse
        const pulse = 1 + 0.07 * Math.sin(Math.PI * clamp01((t - land + 0.15) / 0.6));
        num.setAttribute('transform', `translate(${W / 2} ${numY}) scale(${pulse.toFixed(4)}) translate(${-W / 2} ${-numY})`);
      }
      rule.setAttribute('width', (numW * clamp01(prog(t, land, 0.7))).toFixed(1));
      rule.setAttribute('x', (W / 2 - (numW * clamp01(prog(t, land, 0.7))) / 2).toFixed(1));
      const s = t - land;   // a light sweep crosses the number once it has landed
      const sw = s;   // one light sweep across the landed number (a repeating sweep jumped back = a jitter flip)
      shine.setAttribute('opacity', sw > 0 && sw < 1.6 ? '0.55' : '0');
      shine.setAttribute('x', (W / 2 - numW / 2 - size + clamp01(sw / 1.6) * (numW + size)).toFixed(1));
      if (cmp) cmp.setAttribute('opacity', clamp01(p.hook ? 1 : follow(t, land + 0.3, 0.6)).toFixed(3));
      if (bars) bars.forEach((b, i) => b.setAttribute('width', (+b.dataset.w * clamp01(prog(t, land + 0.4 + i * 0.25, 0.9))).toFixed(1)));
    };
  }
  if (p.kicker) {   // gold on a dark plate at a readable size (muted grey 26 px was lost on light plates)
    const plate = el('rect', { rx: 10, fill: 'rgba(11,14,20,0.8)' }, svg);
    const kk = el('text', { x: W / 2, y: H * (portrait ? 0.2 : 0.1), fill: GOLD, 'font-family': 'Inter', 'font-weight': 700, 'text-anchor': 'middle', 'letter-spacing': 5 }, svg);
    fit(kk, p.kicker.toUpperCase(), portrait ? 36 : 32, W * 0.8, 24);
    const b = kk.getBBox();
    Object.entries({ x: b.x - 24, y: b.y - 8, width: b.width + 48, height: b.height + 16 }).forEach(([k, v]) => plate.setAttribute(k, v.toFixed(1)));
  }
  return {
    update(t) {
      const z = push(t, dur, 1.06, { text: true }), drift = (t / Math.max(1, dur)) * 60;   // slow push on the figure, plate trucks the other way
      cam.setAttribute('transform', `translate(${(W / 2 * (1 - z) - drift * 0.3).toFixed(1)} ${(H * 0.42 * (1 - z)).toFixed(1)}) scale(${z.toFixed(4)})`);
      if (focus.img) focus.img.setAttribute('x', (-200 - drift * 3).toFixed(1));
      focus(cardIn(t));   // plate trucks the same way as the card, faster (opposite flows read as jitter flips in qa-sync)
      motes.forEach((m, i) => {   // motes drift up through the light at their own speeds (a still figure card read as STILL)
        const y = (m.y0 - t * m.v) % (H * 1.1);
        m.c.setAttribute('cy', ((y + H * 1.1) % (H * 1.1) - H * 0.05).toFixed(1));
        m.c.setAttribute('cx', m.x0.toFixed(1));   // straight up: a sideways sway read as jitter
      });
      draw(t);
    },
  };
}

export const TEMPLATES = { figure_card: figureCard };
