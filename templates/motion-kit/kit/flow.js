// flow_diagram: an explainer card chain (money flows, cause -> effect, A vs B, parts adding up) in the channel's
// dark institutional look. SVG on the #art layer; every frame is a pure function of t; motion from kit/motion.js
// (enter curve, 60 ms stagger, arrows lead and cards follow through, one top-left key light, push <= 1.08,
// the setting plate drifting slowly behind). Every card lands with its read time left before the cut.
// After the cards land the shot keeps real (not camera-only) motion: a two-depth parallax truck (plate and cards move
// against each other, >= 30 px/s apart), value tokens streaming along each arrow, and a slow light sweep over the cards.
//
// params: {
//   kicker: small heading (optional), mode: 'chain' (A -> B -> C) | 'versus' (A vs B) | 'sum' (A + B + C [= total]),
//   nodes: [{ label, value (number, optional), prefix, suffix, decimals, display (text instead of the count), sub, at }],
//   total: { label, value, prefix, suffix, display, at } (sum mode; label alone is fine), op: '+'|'−'|'×'|'÷' (sum mode sign), focus: index of the gold card (default: last),
//   bg_image: the setting, dimmed behind the cards (optional)
// }
// `at` = seconds from the shot start the card lands (the builder puts it on the spoken word); missing = staggered.
import { EASE, DUR, prog, follow, push, stagger, KEY } from './motion.js';

const NS = 'http://www.w3.org/2000/svg';
const GOLD = '#d4af37', IVORY = '#f5f1e6', MUTED = '#8a8f98', PANEL = '#161b26', INK = '#0b0e14';
const clamp01 = (x) => Math.min(1, Math.max(0, x));

function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v !== undefined && v !== null) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
}
const fmt = (v, d = 0) => Number(v).toLocaleString((window.__studio?.locale || 'en-US'), { minimumFractionDigits: d, maximumFractionDigits: d });

/** Wrap a label into at most `lines` lines of about `chars` characters. */
function wrap(str, chars, lines = 3) {
  const out = [''];
  for (const w of String(str).split(/\s+/)) {
    if ((out[out.length - 1] + ' ' + w).trim().length > chars && out[out.length - 1]) out.push(w);
    else out[out.length - 1] = (out[out.length - 1] + ' ' + w).trim();
  }
  if (out.length > lines) (window.__kitIssues = window.__kitIssues || []).push(`flow card label needs ${out.length} lines: ${str}`);   // never drop words silently
  return out.slice(0, lines);
}

export function flowDiagram(ctx, p, dur) {
  const W = ctx.width, H = ctx.height, portrait = ctx.portrait;
  const nodes = (p.nodes || []).slice(0, portrait ? 4 : 5);
  if (!nodes.length) throw new Error('flow_diagram needs nodes');
  const mode = p.mode || 'chain', n = nodes.length;
  const focus = p.focus ?? n - 1;
  const svg = el('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}`, style: 'position:absolute;inset:0' }, ctx.art);
  const defs = el('defs', {}, svg);
  // soft shadow down-right of the key light, tinted with the background (never pure black)
  const f = el('filter', { id: 'fd_shadow', x: '-20%', y: '-20%', width: '150%', height: '160%' }, defs);
  el('feDropShadow', { dx: (-KEY.x * 14).toFixed(1), dy: (-KEY.y * 14).toFixed(1), stdDeviation: 16, 'flood-color': 'rgb(5,7,12)', 'flood-opacity': 0.55 }, f);
  const lit = el('linearGradient', { id: 'fd_card', x1: '0', y1: '0', x2: '1', y2: '1' }, defs);   // lit top-left, darker bottom-right
  el('stop', { offset: '0', 'stop-color': '#323b4e' }, lit);
  el('stop', { offset: '1', 'stop-color': '#1d2331' }, lit);
  const gold = el('linearGradient', { id: 'fd_gold', x1: '0', y1: '0', x2: '1', y2: '1' }, defs);
  el('stop', { offset: '0', 'stop-color': '#3a3220' }, gold);
  el('stop', { offset: '1', 'stop-color': '#1d1a12' }, gold);
  const sh = el('linearGradient', { id: 'fd_sheen', x1: '0', y1: '0', x2: '1', y2: '0' }, defs);   // the sweep band
  [[0, 0], [0.5, 0.2], [1, 0]].forEach(([o, a]) => el('stop', { offset: o, 'stop-color': '#fff4d6', 'stop-opacity': a }, sh));
  const blur = el('filter', { id: 'fd_bg' }, defs);
  el('feGaussianBlur', { stdDeviation: 4 }, blur);

  el('rect', { x: 0, y: 0, width: W, height: H, fill: '#141a25' }, svg);
  const bgImg = p.bg_image ? el('image', { href: p.bg_image, x: -220, y: -40, width: W + 440, height: H + 80, preserveAspectRatio: 'xMidYMid slice', opacity: 0.8, filter: 'url(#fd_bg)', style: p.bg_lift > 1 ? `filter: brightness(${p.bg_lift}) blur(4px)` : null }, svg) : null;   // bg_lift: a dark plate brought up
  el('rect', { x: 0, y: 0, width: W, height: H, fill: 'rgba(11,14,20,0.35)' }, svg);   // keeps cards and text on top of the plate, light enough that a dark plate is not underexposed
  const keyGlow = el('radialGradient', { id: 'fd_key', cx: '0.3', cy: '0.25', r: '0.7' }, defs);   // the key light, top-left
  el('stop', { offset: '0', 'stop-color': '#f5e7c0', 'stop-opacity': 0.16 }, keyGlow);
  el('stop', { offset: '1', 'stop-color': '#f5e7c0', 'stop-opacity': 0 }, keyGlow);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#fd_key)' }, svg);
  const vg = el('radialGradient', { id: 'fd_vig', cx: '0.42', cy: '0.4', r: '0.75' }, defs);   // vignette, brighter toward the key light
  el('stop', { offset: '0.55', 'stop-color': INK, 'stop-opacity': 0 }, vg);
  el('stop', { offset: '1', 'stop-color': INK, 'stop-opacity': 0.5 }, vg);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#fd_vig)' }, svg);

  const cam = el('g', {}, svg);   // the camera: one slow push toward the focus card
  // layout inside the 5 % safe margin, above the caption band (landscape) / between hook and captions (portrait)
  const safeX = W * 0.05, top = portrait ? H * 0.2 : H * 0.14, bottom = portrait ? H * 0.6 : H * 0.74;   // Shorts captions own 61-73 %
  let cw, ch, pos;
  if (portrait) {
    cw = W * 0.78; ch = Math.min(260, (bottom - top - (n - 1) * 70) / n);
    pos = nodes.map((_, i) => [W / 2, top + ch / 2 + i * (ch + 70) + ((bottom - top) - (n * ch + (n - 1) * 70)) / 2]);
  } else {
    const gap = n > 3 ? 90 : 130;
    cw = n === 1 ? W * 0.56 : Math.min(460, ((W - 2 * safeX - 120) / 1.08 - (n - 1) * gap) / n); ch = n === 1 ? 360 : 300;   // one text card fills the frame, not a small box in it   // room for the 1.08 push and the +-60 px truck (5th card left the frame)
    const row = n * cw + (n - 1) * gap, x0 = (W - row) / 2 + cw / 2, cy = (top + bottom) / 2 + (p.kicker ? 30 : 0);
    pos = nodes.map((_, i) => [x0 + i * (cw + gap), cy]);
  }
  const ats = nodes.map((nd, i) => nd.at ?? stagger(0.35, i, Math.min(0.9, (dur * 0.55) / Math.max(1, n))));
  // the first card is the shot's subject: a label card (no number to land on a word) is on screen by 0.6 s, never after
  // seconds of empty plate; a card cued after its successor moves ahead of it
  if (nodes[0].value === undefined && !nodes[0].display) ats[0] = Math.min(ats[0], 0.6);
  for (let i = n - 2; i >= 0; i--) ats[i] = Math.max(0.3, Math.min(ats[i], ats[i + 1] - 0.45));
  ats.forEach((a, i) => { if (i && a < ats[i - 1] + 0.45) ats[i] = ats[i - 1] + 0.45; });   // one focus at a time
  const limit = Math.max(ats[0] + 0.45 * (n - 1), dur - 2.2 - DUR.enter * 0.5);   // the last card still holds 1 s + 0.3 s/word
  if (ats[n - 1] > limit) {
    const a0 = Math.min(ats[0], limit - 0.45 * (n - 1)), k = (limit - a0) / Math.max(1e-6, ats[n - 1] - ats[0]);
    for (let i = 0; i < n; i++) ats[i] = a0 + (ats[i] - ats[0]) * k;
  }

  let kicker = null;
  if (p.kicker) {
    kicker = el('g', {}, cam);   // gold on a dark plate (muted grey was lost on light or busy backgrounds)
    const plate = el('rect', { rx: 10, fill: 'rgba(11,14,20,0.8)' }, kicker);
    const kt = el('text', { x: W / 2, y: portrait ? H * 0.17 : top - 10, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 700,
      'font-size': portrait ? 40 : 34, fill: GOLD, 'letter-spacing': '0.14em' }, kicker);
    kt.textContent = String(p.kicker).toUpperCase().slice(0, 48);
    const b = kt.getBBox();
    Object.entries({ x: b.x - 24, y: b.y - 8, width: b.width + 48, height: b.height + 16 }).forEach(([k, v]) => plate.setAttribute(k, v.toFixed(1)));
  }

  // connectors first (under the cards)
  const links = [];
  for (let i = 1; i < n; i++) {
    const [ax, ay] = pos[i - 1], [bx, by] = pos[i];
    const g = el('g', {}, cam);
    if (mode === 'chain') {
      const x1 = portrait ? ax : ax + cw / 2 + 14, y1 = portrait ? ay + ch / 2 + 12 : ay, x2 = portrait ? bx : bx - cw / 2 - 22, y2 = portrait ? by - ch / 2 - 18 : by;
      const len = Math.hypot(x2 - x1, y2 - y1);
      const line = el('path', { d: `M${x1} ${y1} L${x2} ${y2}`, stroke: GOLD, 'stroke-width': 5, fill: 'none', 'stroke-linecap': 'round', 'stroke-dasharray': len, 'stroke-dashoffset': len }, g);
      const ang = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI;
      const head = el('path', { d: 'M0 -13 L22 0 L0 13 Z', fill: GOLD, transform: `translate(${x2} ${y2}) rotate(${ang})`, opacity: 0 }, g);
      const pulses = [0, 0.25, 0.5, 0.75].map(() => el('circle', { r: 10, fill: '#f2d27a', opacity: 0 }, g));
      links.push((t) => {   // the arrow leads: it draws in the 0.45 s before the card it points to lands
        const k = EASE.move(clamp01((t - (ats[i] - 0.45)) / 0.45));
        line.setAttribute('stroke-dashoffset', (len * (1 - k)).toFixed(1));
        head.setAttribute('opacity', clamp01((k - 0.85) / 0.15).toFixed(2));
        pulses.forEach((c, j) => {   // then value keeps flowing along it: a steady mechanical loop (linear is right here)
          const f = (((t - ats[i]) / 1.6 + j * 0.25) % 1 + 1) % 1, on = t > ats[i] + 0.2;
          c.setAttribute('cx', (x1 + (x2 - x1) * f).toFixed(1)); c.setAttribute('cy', (y1 + (y2 - y1) * f).toFixed(1));
          c.setAttribute('opacity', on ? (0.9 * Math.sin(Math.PI * f)).toFixed(2) : 0);
        });
      });
    } else {
      const sym = el('text', { x: (ax + bx) / 2, y: (ay + by) / 2 + 16, 'text-anchor': 'middle', 'font-family': 'Playfair, serif', 'font-weight': 800,
        'font-size': mode === 'versus' ? 54 : 64, fill: GOLD }, g);
      sym.textContent = mode === 'versus' ? 'VS' : p.op || '+';   // op '−' '×' '÷' for a sum that is not an addition (it always drew '+')
      links.push((t) => { const k = prog(t, ats[i] - 0.3, 0.4); sym.setAttribute('opacity', k.toFixed(3)); });
    }
  }

  const cards = nodes.map((nd, i) => {
    const [cx, cy] = pos[i], isFocus = i === focus;
    const g = el('g', {}, cam), inner = el('g', {}, g);
    const clip = el('clipPath', { id: `fd_clip${i}` }, defs);
    el('rect', { x: cx - cw / 2, y: cy - ch / 2, width: cw, height: ch, rx: 22 }, clip);
    el('rect', { x: cx - cw / 2, y: cy - ch / 2, width: cw, height: ch, rx: 22, fill: isFocus ? 'url(#fd_gold)' : 'url(#fd_card)', stroke: isFocus ? GOLD : 'rgba(212,175,55,0.45)',
      'stroke-width': isFocus ? 3 : 1.5, filter: 'url(#fd_shadow)' }, inner);
    el('path', { d: `M${cx - cw / 2 + 22} ${cy - ch / 2 + 1.5} L${cx + cw / 2 - 22} ${cy - ch / 2 + 1.5}`, stroke: 'rgba(245,241,230,0.18)', 'stroke-width': 2 }, inner);   // rim light on the lit edge
    const hasValue = nd.value !== undefined || nd.display;
    const solo = n === 1 && !hasValue, fs = solo ? (portrait ? 56 : 54) : (portrait ? 44 : 38), lh = solo ? 66 : 46;
    const label = wrap(nd.label || '', solo ? (portrait ? 24 : Math.round(cw / 28)) : portrait ? 30 : Math.max(12, Math.round(cw / 19)), hasValue ? 2 : 3);
    if ((hasValue ? 120 + label.length * 38 : label.length * lh + 20) > ch - 12) (window.__kitIssues = window.__kitIssues || []).push(`flow card too small for its text (${Math.round(ch)} px): ${nd.label}`);
    const big = el('text', { x: cx, y: cy - (portrait ? 4 : 18) + (hasValue ? 0 : -999), 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 800,
      'font-size': portrait ? 72 : Math.min(76, cw / 5.4), fill: isFocus ? GOLD : IVORY, style: 'font-variant-numeric: tabular-nums' }, inner);
    const lines = label.map((s, k) => {
      const y = hasValue ? cy + (portrait ? 56 : 46) + k * 38 : cy - (label.length - 1) * lh / 2 + k * lh + fs * 0.32;
      const tx = el('text', { x: cx, y, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': hasValue ? 600 : 700,
        'font-size': hasValue ? (portrait ? 34 : 30) : fs, fill: hasValue ? MUTED : IVORY }, inner);
      tx.textContent = s;
      return tx;
    });
    // sub-labels readable on a phone (were 24 px muted grey); a sub that would touch the label lines fails the build
    const subFs = portrait ? 34 : 30, subY = cy + ch / 2 - 22;
    const sub = nd.sub ? el('text', { x: cx, y: subY, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 600, 'font-size': subFs, fill: '#d9dde5' }, inner) : null;
    if (sub) sub.textContent = String(nd.sub).slice(0, 40);
    const lastLine = label.length ? (hasValue ? cy + (portrait ? 56 : 46) + (label.length - 1) * 38 : cy - (label.length - 1) * lh / 2 + (label.length - 1) * lh + fs * 0.32) : cy;
    if (sub && lastLine + 10 > subY - subFs * 0.75) (window.__kitIssues = window.__kitIssues || []).push(`flow card sub-label runs into its label: ${nd.sub}`);
    // the key light sliding across the card face (top-left to bottom-right), one pass every 2.6 s, cards out of phase
    const sheen = el('rect', { x: -cw * 0.25, y: -ch, width: cw * 0.5, height: ch * 3, fill: 'url(#fd_sheen)', opacity: 0 }, el('g', { 'clip-path': `url(#fd_clip${i})` }, inner));
    return (t) => {
      const k = prog(t, ats[i], DUR.enter), kf = follow(t, ats[i], DUR.enter, 0.09);   // label follows the card 90 ms late
      const sw = (((t - ats[i] - DUR.enter) / 2.6 + i * 0.37) % 1 + 1) % 1;
      sheen.setAttribute('opacity', t > ats[i] + DUR.enter ? 1 : 0);
      sheen.setAttribute('transform', `translate(${(cx - cw * 0.9 + sw * cw * 1.8).toFixed(1)} ${cy.toFixed(1)}) rotate(18)`);
      g.setAttribute('opacity', k.toFixed(3));
      g.setAttribute('transform', `translate(0 ${((1 - k) * 26).toFixed(1)})`);
      lines.forEach((l) => l.setAttribute('opacity', kf.toFixed(3)));
      if (hasValue) {
        if (nd.display) big.textContent = nd.display;
        else {   // count-up lands as the card settles: >= 1.2 s, then holds
          const c = EASE.enter(clamp01((t - ats[i]) / 1.2));
          big.textContent = `${nd.prefix ?? ''}${fmt(nd.value * c, nd.decimals ?? 0)}${nd.suffix ?? ''}`;
        }
      }
    };
  });

  let totalFn = null;
  if (mode === 'sum' && p.total) {
    const tot = p.total, at = tot.at ?? ats[n - 1] + 0.9;
    const y = portrait ? bottom + 40 : bottom + 10;
    const line = el('path', { d: `M${W * 0.3} ${y - 54} L${W * 0.7} ${y - 54}`, stroke: GOLD, 'stroke-width': 3 }, cam);
    const tx = el('text', { x: W / 2, y, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 800, 'font-size': portrait ? 64 : 58, fill: GOLD }, cam);
    totalFn = (t) => {
      const k = prog(t, at, DUR.enter), c = EASE.enter(clamp01((t - at) / 1.2));
      line.setAttribute('opacity', k.toFixed(3)); tx.setAttribute('opacity', k.toFixed(3));
      const fig = tot.display ?? (tot.value !== undefined ? `${tot.prefix ?? ''}${fmt(tot.value * (0.6 + 0.4 * c), tot.decimals ?? 0)}${tot.suffix ?? ''}` : '');   // no "= 0" without a figure; counts from 60 %
      tx.textContent = `= ${fig} ${tot.label ?? ''}`.replace(/\s+/g, ' ').trim();
    };
  }

  const [fx, fy] = pos[Math.min(focus, n - 1)];
  return {
    update(t) {
      const s = push(t, dur, 1.08, { text: true });
      // parallax truck at a steady speed: the far plate slides left 24 px/s, the near cards right 10 px/s (clamped to the margins)
      const u = t - dur / 2, px = Math.max(-200, Math.min(200, -24 * u)), cx0 = Math.max(-60, Math.min(60, 10 * u));
      if (bgImg) bgImg.setAttribute('transform', `translate(${px.toFixed(1)} 0)`);
      const ox = (fx - W / 2) * 0.25, oy = (fy - H / 2) * 0.25;   // push toward the focus card, a quarter of the way
      cam.setAttribute('transform', `translate(${(cx0 + W / 2 + ox).toFixed(1)} ${H / 2 + oy}) scale(${s.toFixed(4)}) translate(${-(W / 2 + ox)} ${-(H / 2 + oy)})`);
      if (kicker) kicker.setAttribute('opacity', prog(t, 0.05, 0.5).toFixed(3));
      links.forEach((fn) => fn(t));
      cards.forEach((fn) => fn(t));
      if (totalFn) totalFn(t);
    },
  };
}

export const TEMPLATES = { flow_diagram: flowDiagram };
