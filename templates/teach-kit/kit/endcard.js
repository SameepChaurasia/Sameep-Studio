// The closing card of a video: the channel name (or logo) rises in, the address types itself, a line draws under it.
// Everything on it comes from "end_card" in channel.json: { name, logo, line, url, foot, say }.
import { Board, node, prog, reveal, draw, clamp01, EASE } from './base.js';

/** { name, logo: 'image file' (instead of the name), line, url, foot, legal } */
function endCard(ctx, p) {
  const b = new Board(ctx, p), P = b.P, g = b.layer, cx = b.W / 2, y0 = b.portrait ? 620 : 330;
  const rise = g.appendChild(node('g'));
  if (p.logo) {
    const size = b.portrait ? 380 : 280;
    rise.appendChild(node('image', { href: p.logo, x: cx - size / 2, y: y0 - size, width: size, height: size, preserveAspectRatio: 'xMidYMid meet' }));
  } else b.text(rise, p.name || 'Your channel', { x: cx, y: y0, size: b.portrait ? 118 : 132, weight: 800, anchor: 'middle', maxW: b.W - 130, lines: 2 });
  const under = rise.getBBox(), y1 = Math.max(y0 + (b.portrait ? 190 : 150), under.y + under.height + 70), size = b.portrait ? 62 : 66;
  const small = g.appendChild(node('g')); b.text(small, p.line || 'Thanks for watching', { x: cx, y: y1, size: 42, weight: 600, fill: P.muted, anchor: 'middle', maxW: b.W - 120 });
  const full = p.url || '', url = b.text(g, full || ' ', { x: cx, y: y1 + size * 1.7, size, weight: 700, fill: P.keyHi, anchor: 'middle', maxW: b.W - 110 }), width = Math.max(full ? url.getComputedTextLength() : 0, b.W * 0.3);
  if (full) { url.setAttribute('text-anchor', 'start'); url.setAttribute('x', cx - url.getComputedTextLength() / 2); }
  const line = g.appendChild(node('path', { d: `M${cx - width / 2} ${y1 + size * 1.7 + 34}h${width}`, pathLength: 1, stroke: P.key, 'stroke-width': 8, 'stroke-linecap': 'round', fill: 'none' }));
  const foot = g.appendChild(node('g'));
  if (p.foot) b.text(foot, p.foot, { x: cx, y: y1 + size * 1.7 + 112, size: 34, weight: 600, fill: P.muted, anchor: 'middle', maxW: b.W - 110 });
  if (p.legal) b.text(g, p.legal, { x: cx, y: b.portrait ? 1500 : 1000, size: b.portrait ? 32 : 25, weight: 600, fill: P.muted, anchor: 'middle', maxW: b.portrait ? 820 : 1500, lines: 2 });
  return { update(t) {
    b.tick(t);
    reveal(rise, prog(t, 0.02, 0.55), 40); reveal(small, prog(t, 0.35, 0.45), 18);
    if (full) url.textContent = full.slice(0, Math.round(full.length * clamp01((t - 0.55) / 0.7)));
    draw(line, prog(t, 1.1, 0.7, EASE.move)); reveal(foot, prog(t, 1.1, 0.5), 18);
  } };
}

export const TEMPLATES = { end_card: endCard };
