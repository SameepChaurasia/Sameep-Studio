// Scenes that count people, jars and marks, so a share, an average or an expectation can be seen.
import { Board, node, prog, reveal, lerp, clamp01, EASE, fmtIN, mulberry32 } from './base.js';

/** crowd_grid: a crowd of small people; groups change colour on their word. For "9 out of 10", lotteries, who won and who did not.
 *  { cols, rows, scatter: true (groups picked all over the crowd, like a draw), groups: [{ count, color, label, at, len (seconds until all have changed) }], shown_at } groups are counted from the front, one after the other */
export function crowdGrid(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.cols * p.rows, labels = p.groups.filter((q) => q.label).length, areaH = B.h - labels * 88 - 20, cell = Math.min(B.w / p.cols, areaH / p.rows / 1.12), x0 = B.x + (B.w - cell * p.cols) / 2 + cell / 2, y0 = B.y + cell * 0.6;
  const order = Array.from({ length: n }, (_, i) => i); if (p.scatter) { const rnd = mulberry32(p.seed ?? 21); for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; } }
  const who = Array.from({ length: n }, (_, i) => { const gg = g.appendChild(node('g', { transform: `translate(${(x0 + (i % p.cols) * cell).toFixed(1)} ${(y0 + Math.floor(i / p.cols) * cell * 1.12).toFixed(1)}) scale(${(cell / 100).toFixed(3)})` })); gg.append(node('circle', { cy: -20, r: 20 }), node('path', { d: 'M-34 42c0 -30 14 -38 34 -38s34 8 34 38z' })); return gg; });
  let from = 0; const G = p.groups.map((q, i) => { const mine = order.slice(from, from + q.count); from += q.count; const y = B.y + B.h - (labels - 1 - p.groups.slice(0, i).filter((w) => w.label).length) * 88 - 24; return { ...q, mine, chip: q.label && b.chip(g, q.label, { x: B.x + B.w / 2, y, size: 46, color: P[q.color] || P.key, maxW: B.w - 60 }) }; });
  return { update(t) {
    b.tick(t); const seen = clamp01((t - (p.shown_at ?? -1)) / 0.8);
    who.forEach((e, i) => { e.setAttribute('fill', P.muted); e.setAttribute('opacity', clamp01(seen * 1.6 - (i / n) * 0.6).toFixed(2)); });
    G.forEach((q) => { const k = clamp01((t - q.at + 0.05) / (q.len || 0.7)), upto = Math.round(k * q.mine.length); for (let i = 0; i < upto; i++) who[q.mine[i]].setAttribute('fill', P[q.color] || P.key); if (q.chip) reveal(q.chip.g, prog(t, q.at, 0.4), 16); });
  } };
}

/** jar_index: a shelf of 50 jars, a few large and many small, and one number for the whole shelf. The number is computed from the jars, never typed.
 *  { big: 5, small: 45, big_weight: 0.4 (share of all large jars together), base: 1000, title, moves: [{ who: 'big'|'small', count, pct, at }], tags: [{ label, at, out, color }], number_at, word: 'the shelf' } */
export function jarIndex(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, nb = p.big ?? 5, ns = p.small ?? 45, wb = (p.big_weight ?? 0.4) / nb, ws = (1 - (p.big_weight ?? 0.4)) / ns, base = p.base ?? 1000;
  const board = g.appendChild(node('g')); b.panel(board, B.x + B.w / 2 - 270, B.y, 540, 190); const cap = b.text(board, p.word || 'the whole shelf', { x: B.x + B.w / 2, y: B.y + 50, size: 34, fill: P.muted, anchor: 'middle' }), num = b.num(board, '', { x: B.x + B.w / 2, y: B.y + 144, size: 88, anchor: 'middle' });
  const shelf = (y) => g.appendChild(node('rect', { x: B.x - 10, y, width: B.w + 20, height: 14, rx: 3, fill: '#8A5A33' })), J = [], cols = ['#D9480F', '#E8A317', '#5C940D', '#1971C2', '#A61E4D'];
  const add = (x, y, w, h, kind, i) => { const gg = g.appendChild(node('g')), c = kind === 'big' ? cols[i % 5] : cols[(i * 3 + 1) % 5]; gg.append(node('rect', { x: x - w / 2, y: y - h, width: w, height: h, rx: w * 0.16, fill: c }), node('rect', { x: x - w / 2 - 2, y: y - h - w * 0.13, width: w + 4, height: w * 0.17, rx: 3, fill: '#3B2414' }), node('rect', { x: x - w * 0.36, y: y - h + w * 0.12, width: w * 0.09, height: h * 0.6, rx: 3, fill: '#fff', opacity: 0.28 })); const glow = gg.appendChild(node('rect', { x: x - w / 2, y: y - h, width: w, height: h, rx: w * 0.16, fill: P.gain, opacity: 0 })), arrow = gg.appendChild(node('path', { d: `M${x} ${y - h * 0.68}l${w * 0.24} ${w * 0.3}h${-w * 0.48}z`, fill: '#fff', opacity: 0 })); J.push({ kind, i, glow, arrow, ax: x, ay: y - h * 0.68 + w * 0.15, w: kind === 'big' ? wb : ws }); };
  const y1 = B.y + 470, per = Math.ceil(ns / 3), sw = B.w / per, sh = b.portrait ? 104 : 78; shelf(y1); for (let i = 0; i < nb; i++) add(B.x + (i + 0.5) * (B.w / nb), y1, Math.min(150, B.w / nb - 24), b.portrait ? 210 : 190, 'big', i);
  for (let r = 0; r < 3; r++) { const y = y1 + (r + 1) * (sh + 44); shelf(y); for (let i = 0; i < per && r * per + i < ns; i++) add(B.x + (i + 0.5) * sw, y, sw - 14, sh * 0.82, 'small', r * per + i); }
  const tags = (p.tags || []).map((q) => ({ ...q, chip: b.chip(g, q.label, { x: B.x + B.w / 2, y: B.y + 226, size: 40, color: P[q.color] || P.key, maxW: B.w - 40 }) }));
  const change = (j, t) => (p.moves || []).reduce((a, m) => { const first = m.from || 0; return j.kind === m.who && j.i >= first && j.i < first + m.count ? a + m.pct * prog(t, m.at - 0.05, 0.8, EASE.move) : a; }, 0);
  return { update(t) {
    b.tick(t); let sum = 0;
    J.forEach((j) => { const c = change(j, t); sum += j.w * c; const on = Math.min(1, Math.abs(c)); j.glow.setAttribute('fill', c < 0 ? P.loss : P.gain); j.glow.setAttribute('opacity', (on * 0.72).toFixed(2)); j.arrow.setAttribute('opacity', on.toFixed(2)); j.arrow.setAttribute('transform', c < 0 ? `rotate(180 ${j.ax.toFixed(1)} ${j.ay.toFixed(1)})` : ''); });
    const v = base * (1 + sum / 100); num.textContent = fmtIN(Math.round(v)); num.setAttribute('fill', Math.round(v) > base ? P.gainHi : Math.round(v) < base ? P.lossHi : P.text);
    reveal(board, prog(t, (p.number_at ?? -1) - 0.1, 0.45), 18); tags.forEach((q) => reveal(q.chip.g, prog(t, q.at - 0.1, 0.3) * (q.out ? 1 - prog(t, q.out - 0.2, 0.2) : 1), 14));
  } };
}

/** bar_vs_line: a result against what everybody expected. The bar stops below or above the dashed line, and the gap gets the label.
 *  { bars: [{ label, value, expect, unit: '', prefix: '', at (bar grows), expect_at, gap: { label, at } }], max } */
export function barVsLine(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.bars.length, cw = B.w / n, floor = B.y + B.h - 110, H = B.h - 230, max = p.max || Math.max(...p.bars.flatMap((q) => [q.value, q.expect])) * 1.12;
  g.appendChild(node('rect', { x: B.x, y: floor, width: B.w, height: 8, rx: 4, fill: P.line }));
  const bars = p.bars.map((q, i) => {
    const cx = B.x + (i + 0.5) * cw, w = Math.min(230, cw * 0.46), mx = q.max || max, y = (v) => floor - (v / mx) * H, gg = g.appendChild(node('g')), low = q.value < q.expect, col = low ? P.key : P.gain;
    const rect = gg.appendChild(node('rect', { x: cx - w / 2, width: w, rx: 12, fill: b.gradient([[0, low ? P.keyHi : P.gainHi], [1, col]]) })), val = b.num(gg, `${q.prefix || ''}${fmtIN(q.value)}${q.unit || ''}`, { x: cx, y: y(q.value) + 78, size: 62, anchor: 'middle', fill: '#111827', maxW: w - 16 });
    b.text(gg, q.label, { x: cx, y: floor + 66, size: 42, weight: 800, anchor: 'middle', maxW: cw - 20 });
    const L = g.appendChild(node('g')); L.appendChild(node('path', { d: `M${cx - cw * 0.42} ${y(q.expect)}H${cx + cw * 0.42}`, stroke: P.cool, 'stroke-width': 8, 'stroke-dasharray': '22 14', fill: 'none' })); b.chip(L, `expected ${q.prefix || ''}${fmtIN(q.expect)}${q.unit || ''}`, { x: cx, y: y(q.expect) - 34, size: 36, color: P.cool, maxW: cw - 30 });
    const gap = q.gap && b.chip(g, q.gap.label, { x: cx, y: y(q.value) + 190, size: 42, color: low ? P.loss : P.gain, maxW: cw - 24 });
    const note = q.note && b.chip(g, q.note.label, { x: cx, y: y(q.value) + 290, size: 42, color: P.gain, maxW: cw - 24 });
    return { ...q, gg, rect, val, L, gapChip: gap, noteChip: note, y };
  });
  return { update(t) {
    b.tick(t); bars.forEach((q) => { const k = prog(t, q.at - 0.6, 0.8, EASE.move), top = lerp(floor, q.y(q.value), k); q.gg.setAttribute('opacity', clamp01((t - q.at + 0.75) / 0.25).toFixed(2)); q.rect.setAttribute('y', top.toFixed(1)); q.rect.setAttribute('height', Math.max(0, floor - top).toFixed(1)); q.val.setAttribute('opacity', clamp01((k - 0.8) * 5).toFixed(2)); reveal(q.L, prog(t, q.expect_at - 0.1, 0.4), 0, -30); if (q.gapChip) reveal(q.gapChip.g, prog(t, q.gap.at - 0.1, 0.4), 14); if (q.noteChip) reveal(q.noteChip.g, prog(t, q.note.at - 0.1, 0.4), 14); });
  } };
}

export const TEMPLATES = { crowd_grid: crowdGrid, jar_index: jarIndex, bar_vs_line: barVsLine };
