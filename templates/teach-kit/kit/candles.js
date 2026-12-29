// Candle and chart scenes. Every price is synthetic or passed in by the plan; nothing here invents market data.
import { person } from './things.js';
import { CURRENCY, Board, node, prog, reveal, popIn, draw, track, lerp, clamp01, mulberry32, fmtIN, EASE } from './base.js';

const price = (v, unit) => `${unit ?? CURRENCY}${fmtIN(v, Number.isInteger(v) ? 0 : 1)}`;

/** One candle as SVG: set(o,h,l,c) redraws it, so it can form tick by tick. y maps a price to pixels. */
function candle(board, parent, cx, width, y) {
  const P = board.P, g = parent.appendChild(node('g'));
  const wick = g.appendChild(node('line', { x1: cx, x2: cx, 'stroke-width': Math.max(3, width * 0.07), 'stroke-linecap': 'round' }));
  const body = g.appendChild(node('rect', { x: cx - width / 2, width, rx: Math.min(8, width * 0.08) }));
  const shine = g.appendChild(node('rect', { x: cx - width / 2 + width * 0.1, width: width * 0.13, rx: 4, fill: '#fff', opacity: 0.16 }));
  return {
    g, wick, body,
    set(o, h, l, c) {
      const up = c >= o, col = up ? P.gain : P.loss, top = y(Math.max(o, c)), bot = y(Math.min(o, c)), bh = Math.max(4, bot - top);
      wick.setAttribute('y1', y(h)); wick.setAttribute('y2', y(l)); wick.setAttribute('stroke', up ? P.gainHi : P.lossHi);
      body.setAttribute('y', top); body.setAttribute('height', bh); body.setAttribute('fill', col);
      shine.setAttribute('y', top + 6); shine.setAttribute('height', Math.max(0, bh - 12));
    },
  };
}

/** candle_day: the same day seen twice. Left: the price moving through the day. Right: the candle forming from it, joined by guide lines.
 *  { stops: [{ name, price, at }] (first = open, last = close; any order of high/low), unit, left_title, right_title,
 *    focus: [{ what: 'body'|'upper'|'lower'|'wicks', at, label }] , times: ['9 AM','6 PM'] } */
export function candleDay(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer;
  const split = b.portrait ? 0.6 : 0.62, gap = 34;
  const L = { x: B.x, y: B.y, w: B.w * split - gap / 2, h: B.h }, R = { x: B.x + B.w * split + gap / 2, y: B.y, w: B.w * (1 - split) - gap / 2, h: B.h };
  const panels = g.appendChild(node('g'));
  [[L, p.left_title], [R, p.right_title]].forEach(([q, title]) => {
    b.panel(panels, q.x, q.y, q.w, q.h);
    if (title) b.text(panels, title, { x: q.x + q.w / 2, y: q.y + 54, size: 31, weight: 600, fill: P.muted, anchor: 'middle', maxW: q.w - 40 });
  });
  const S = p.stops, prices = S.map((s) => s.price), hi = Math.max(...prices), lo = Math.min(...prices), pad = (hi - lo) * 0.16;
  const yTop = B.y + 110, yBot = B.y + B.h - (p.times ? 90 : 50);
  const y = (v) => lerp(yBot, yTop, (v - lo + pad) / (hi - lo + 2 * pad));
  // the day's path: jagged between the named stops, always through them
  const rnd = mulberry32(p.seed ?? 7), N = 26, pts = [];
  S.slice(1).forEach((s, i) => {
    const a = S[i];
    for (let k = 0; k < N; k++) {
      const u = k / N, noise = (rnd() - 0.5) * (hi - lo) * 0.13 * Math.sin(Math.PI * u);
      pts.push([a.at + (s.at - a.at) * u, Math.min(hi, Math.max(lo, lerp(a.price, s.price, EASE.move(u)) + noise))]);
    }
  });
  pts.push([S[S.length - 1].at, S[S.length - 1].price]);
  const t0 = S[0].at, t1 = S[S.length - 1].at;
  const x = (tt) => lerp(L.x + 42, L.x + L.w - 60, (tt - t0) / Math.max(0.01, t1 - t0));
  if (p.times) p.times.forEach((s, i) => b.text(panels, s, { x: i ? L.x + L.w - 34 : L.x + 34, y: B.y + B.h - 34, size: 27, weight: 500, fill: P.muted, anchor: i ? 'end' : 'start' }));
  const area = g.appendChild(node('path', { fill: b.gradient([[0, P.cool, 0.28], [1, P.cool, 0]]) }));
  const line = g.appendChild(node('path', { fill: 'none', stroke: P.cool, 'stroke-width': 6, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }));
  const cx = R.x + R.w * 0.36, cw = Math.min(118, R.w * 0.34), body = candle(b, g, cx, cw, y);
  const guides = S.map((s) => {
    const gg = g.appendChild(node('g'));
    gg.appendChild(node('line', { x1: x(s.at), x2: cx + cw / 2 + 14, y1: y(s.price), y2: y(s.price), stroke: P.key, 'stroke-width': 3, 'stroke-dasharray': '4 10', 'stroke-linecap': 'round', opacity: 0.8 }));
    gg.appendChild(node('circle', { cx: x(s.at), cy: y(s.price), r: 12, fill: P.key, stroke: '#050912', 'stroke-width': 4 }));
    return gg;
  });
  // labels on the candle side, spread so two close prices never collide
  const order = S.map((s, i) => ({ i, y: y(s.price) })).sort((q, r) => q.y - r.y);
  for (let k = 1; k < order.length; k++) order[k].y = Math.max(order[k].y, order[k - 1].y + 96);
  const labelY = []; order.forEach((o) => { labelY[o.i] = o.y; });
  const labels = S.map((s, i) => {
    const gg = g.appendChild(node('g')), lx = cx + cw / 2 + 28, room = R.x + R.w - lx - 14;
    b.text(gg, s.name, { x: lx, y: labelY[i] - 6, size: 33, weight: 800, fill: P.keyHi, maxW: room });
    b.num(gg, price(s.price, p.unit), { x: lx, y: labelY[i] + 32, size: 34, maxW: room });
    return gg;
  });
  const dot = g.appendChild(node('circle', { r: 15, fill: P.text })), halo = g.appendChild(node('circle', { r: 30, fill: P.text, opacity: 0.18 }));
  const focus = (p.focus || []).map((f) => {
    const o = S[0].price, c = S[S.length - 1].price, a = Math.max(o, c), z = Math.min(o, c);
    const [q, r] = f.what === 'upper' || f.what === 'wicks' ? [hi, a] : f.what === 'lower' ? [z, lo] : [a, z];
    const gg = g.appendChild(node('g'));
    gg.appendChild(node('rect', { x: cx - cw / 2 - 16, y: y(q) - 8, width: cw + 32, height: y(r) - y(q) + 16, rx: 14, fill: P.key, 'fill-opacity': 0.16, stroke: P.keyHi, 'stroke-width': 5 }));
    if (f.what === 'wicks') gg.appendChild(node('rect', { x: cx - cw / 2 - 16, y: y(z) - 8, width: cw + 32, height: y(lo) - y(z) + 16, rx: 14, fill: P.key, 'fill-opacity': 0.16, stroke: P.keyHi, 'stroke-width': 5 }));
    const c1 = b.chip(gg, f.label, { x: L.x + L.w / 2, y: Math.min(yBot - 20, Math.max(yTop + 60, (y(q) + y(r)) / 2 + 12)), size: 42, maxW: L.w - 70 });
    gg.insertBefore(node('path', { d: `M${L.x + L.w / 2 + c1.tx.getBBox().width / 2 + 18} ${Math.min(yBot - 20, Math.max(yTop + 60, (y(q) + y(r)) / 2 + 12)) - 12}L${cx - cw / 2 - 18} ${(y(q) + y(r)) / 2}`, stroke: P.keyHi, 'stroke-width': 4, fill: 'none' }), c1.g);
    return { ...f, gg };
  });
  return { update(t) {
    b.tick(t);
    reveal(panels, prog(t, p.enter ?? -1, 0.6), 30);
    const now = Math.min(t, t1), seen = pts.filter((q) => q[0] <= now);
    let cur = S[0].price;
    if (t >= t0) {
      const nx = pts.find((q) => q[0] > now), a = seen[seen.length - 1];
      cur = nx ? lerp(a[1], nx[1], (now - a[0]) / (nx[0] - a[0])) : a[1];
      const d = [...seen, [now, cur]].map((q, i) => `${i ? 'L' : 'M'}${x(q[0]).toFixed(1)} ${y(q[1]).toFixed(1)}`).join('');
      line.setAttribute('d', d);
      area.setAttribute('d', `${d}L${x(now).toFixed(1)} ${yBot}L${x(t0)} ${yBot}Z`);
      const vals = [...seen.map((q) => q[1]), cur];
      body.set(S[0].price, Math.max(...vals), Math.min(...vals), cur);
    }
    body.g.setAttribute('visibility', t >= t0 ? 'visible' : 'hidden');
    const pulse = 0.5 + 0.5 * Math.sin(t * 5);
    [dot, halo].forEach((e) => { e.setAttribute('cx', x(Math.max(t0, now)).toFixed(1)); e.setAttribute('cy', y(cur).toFixed(1)); e.setAttribute('visibility', t >= t0 ? 'visible' : 'hidden'); });
    halo.setAttribute('r', (22 + 14 * pulse).toFixed(1));
    const lit = focus.find((f, i) => t >= f.at && (!focus[i + 1] || t < focus[i + 1].at));
    S.forEach((s, i) => { const k = prog(t, s.at - 0.12, 0.45); guides[i].setAttribute('opacity', (k * (lit ? 0.25 : 1)).toFixed(3)); reveal(labels[i], k, 0, 26); });
    line.setAttribute('opacity', lit ? 0.3 : 1); area.setAttribute('opacity', lit ? 0.3 : 1);
    focus.forEach((f, i) => { const next = focus[i + 1]; f.gg.setAttribute('opacity', (prog(t, f.at - 0.1, 0.4) * (next ? 1 - prog(t, next.at - 0.25, 0.25) : 1)).toFixed(3)); });
  } };
}

/** candle_shapes: one large candle changes shape on each spoken name; a shelf below collects the shapes learned.
 *  { shapes: [{ name, meaning, o, h, l, c, prev?: [o,h,l,c], at, meaning_at }], gallery: true (all shapes large, no stage) } prices on a 0..100 scale */
export function candleShapes(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, S = p.shapes, n = S.length;
  if (p.gallery) return gallery(b, S);
  const shelfH = b.portrait ? 270 : 640, stageBox = b.portrait ? { x: B.x, y: B.y, w: B.w, h: B.h - shelfH - 30 } : { x: B.x, y: B.y, w: B.w * 0.56, h: B.h };
  b.panel(g, stageBox.x, stageBox.y, stageBox.w, stageBox.h);
  const cy = (v) => lerp(stageBox.y + stageBox.h - 46, stageBox.y + 46, v / 100);
  const cx = stageBox.x + stageBox.w * 0.25, big = candle(b, g, cx + 6, 132, cy), prev = candle(b, g, cx - 118, 96, cy);
  const words = S.map((s) => {
    const gg = g.appendChild(node('g')), tx = stageBox.x + stageBox.w * 0.45, w = stageBox.w * 0.52;
    const rows = b.text(gg, s.name, { x: tx, y: stageBox.y + stageBox.h * 0.42, size: 76, weight: 800, fill: P.keyHi, maxW: w, lines: 2 }).childElementCount || 1;
    gg.meaning = gg.appendChild(node('g')); b.text(gg.meaning, s.meaning, { x: tx, y: stageBox.y + stageBox.h * 0.42 + rows * 84 - 8, size: 43, weight: 600, maxW: w, lines: 3 });
    return gg;
  });
  const cols = b.portrait ? n : 3, slotW = (b.portrait ? B.w : B.w * 0.41) / cols, rows = Math.ceil(n / cols);
  const ox = b.portrait ? B.x : B.x + B.w * 0.59, oy = b.portrait ? B.y + B.h - shelfH : B.y, slotH = (b.portrait ? shelfH : B.h) / rows;
  const slots = S.map((s, i) => {
    const x = ox + (i % cols) * slotW, y0 = oy + Math.floor(i / cols) * slotH, mid = x + slotW / 2;
    b.panel(g, x + 6, y0 + 6, slotW - 12, slotH - 12, { r: 18, shadow: false });
    const ring = g.appendChild(node('rect', { x: x + 6, y: y0 + 6, width: slotW - 12, height: slotH - 12, rx: 18, fill: 'none', stroke: P.key, 'stroke-width': 5 }));
    const gg = g.appendChild(node('g')), my = (v) => lerp(y0 + slotH - 72, y0 + 28, v / 100);
    if (s.prev) candle(b, gg, mid - 22, 28, my).set(...s.prev);
    candle(b, gg, mid + (s.prev ? 16 : 0), s.prev ? 36 : 40, my).set(s.o, s.h, s.l, s.c);
    b.text(gg, s.short || s.name, { x: mid, y: y0 + slotH - 28, size: 26, weight: 700, anchor: 'middle', maxW: slotW - 26 });
    return { gg, ring, mid, y: y0 + slotH / 2 };
  });
  const keys = ['o', 'h', 'l', 'c'];
  // the tug of war itself, shown until the first shape is named: the knot and the candle move together
  const tug = S[0].at > 1 ? g.appendChild(node('g')) : null, rx = stageBox.x + stageBox.w * 0.7, ry = stageBox.y + stageBox.h * 0.56, reach = stageBox.w * 0.19;
  const knot = tug && (() => {
    const rope = tug.appendChild(node('path', { d: `M${rx - reach - 40} ${ry}H${rx + reach + 40}`, stroke: '#E7BE86', 'stroke-width': 11, 'stroke-linecap': 'round' })), who = [person(tug, 0, rx - reach - 30, ry - 6, 150), person(tug, 3, rx + reach + 30, ry - 6, 150)];
    b.text(tug, 'buyers', { x: rx - reach - 30, y: ry + 122, size: 36, weight: 800, fill: P.gainHi, anchor: 'middle' }); b.text(tug, 'sellers', { x: rx + reach + 30, y: ry + 122, size: 36, weight: 800, fill: P.lossHi, anchor: 'middle' });
    return { rope, who, flag: tug.appendChild(node('path', { d: 'M-15 -42h30v60l-15 -13l-15 13z', fill: P.key })) };
  })();
  return { update(t) {
    b.tick(t);
    let i = 0; S.forEach((s, k) => { if (t >= s.at - 0.25) i = k; });
    const cur = S[i], from = S[Math.max(0, i - 1)], k = i ? prog(t, cur.at - 0.25, 0.55, EASE.move) : 1;
    const wait = S[0].at - 0.25;   // before the first name: a live tug of war, the candle flips between green and red
    if (t < wait) { const pull = 50 + 34 * Math.sin(t * 3.1) * Math.min(1, (wait - t) * 2 + 0.2); big.set(50, Math.max(50, pull) + 8, Math.min(50, pull) - 8, pull); if (knot) { const off = (50 - pull) * 1.6; knot.flag.setAttribute('transform', `translate(${(rx + off).toFixed(1)} ${ry})`); knot.who.forEach((q) => q.setAttribute('transform', `translate(${(off * 0.5).toFixed(1)} 0)`)); } }
    else big.set(...keys.map((q) => lerp(i ? from[q] : 50, cur[q], i ? k : prog(t, wait, 0.55, EASE.move))));
    if (tug) tug.setAttribute('opacity', (1 - prog(t, S[0].at - 0.35, 0.25)).toFixed(3));
    if (cur.prev) prev.set(...cur.prev);
    prev.g.setAttribute('opacity', cur.prev ? k : 0);
    S.forEach((s, q) => {
      const on = prog(t, s.at - 0.1, 0.4), off = S[q + 1] ? prog(t, S[q + 1].at - 0.3, 0.2) : 0;
      reveal(words[q], on * (1 - off), 0, 30); if (s.meaning_at !== undefined) words[q].meaning.setAttribute('opacity', prog(t, s.meaning_at - 0.1, 0.4));
      popIn(slots[q].gg, t, s.at + 0.35, slots[q].mid, slots[q].y, { c: 24 });
      slots[q].ring.setAttribute('opacity', (on * (1 - off)).toFixed(3));
    });
  } };
}

/** All shapes at once, large, popping in on their times. */
function gallery(b, S) {
  const B = b.box, g = b.layer, cols = 3, rows = Math.ceil(S.length / cols), w = B.w / cols, h = B.h / rows;
  const slots = S.map((s, i) => {
    const x = B.x + (i % cols) * w, y0 = B.y + Math.floor(i / cols) * h, gg = g.appendChild(node('g')), my = (v) => lerp(y0 + h - 104, y0 + 44, v / 100), mid = x + w / 2;
    b.panel(gg, x + 8, y0 + 8, w - 16, h - 16, { r: 24, shadow: false });
    if (s.prev) candle(b, gg, mid - 48, 56, my).set(...s.prev);
    candle(b, gg, mid + (s.prev ? 32 : 0), s.prev ? 74 : 86, my).set(s.o, s.h, s.l, s.c);
    b.text(gg, s.short || s.name, { x: mid, y: y0 + h - 40, size: 36, weight: 800, anchor: 'middle', maxW: w - 40 });
    return { gg, mid, y: y0 + h / 2 };
  });
  return { update(t) { b.tick(t); slots.forEach((q, i) => popIn(q.gg, t, S[i].at, q.mid, q.y, { c: 26, from: 0.7 })); } };
}

/** chart_walk: candles print in order; levels, zones, trend lines and labels appear on their word, each ON the chart.
 *  { path: [[u 0..1, price]...] + n (seeded candles through it) | candles: [[o,h,l,c]...], print: [[t, count], ...] (count = candles shown),
 *    levels: [{ price, label, at, color, out }], zones: [{ lo, hi, label, at, color, out }], lines: [{ from: [i, price], to: [i, price], at, color }],
 *    marks: [{ i, label, at, out, side: 'up'|'down', color, wick: true }], focus: [{ i, j, at, out }], unit, date (required for real data) } */
export function chartWalk(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer;
  const C = p.candles || seeded(p.path, p.n || 24, p.seed ?? 3, p.wild ?? 0.5), n = C.length;
  const lvls = [...(p.levels || []).map((l) => l.price), ...(p.zones || []).flatMap((z) => [z.lo, z.hi])];
  const hi = Math.max(...C.map((c) => c[1]), ...lvls), lo = Math.min(...C.map((c) => c[2]), ...lvls), pad = (hi - lo) * 0.13;
  b.panel(g, B.x, B.y, B.w, B.h);
  const id = `${b.id}clip`; b.defs.appendChild(node('clipPath', { id }, node('rect', { x: B.x + 4, y: B.y + 4, width: B.w - 8, height: B.h - 8, rx: 24 })));
  const plot = g.appendChild(node('g', { 'clip-path': `url(#${id})` }));
  const y = (v) => lerp(B.y + B.h - 34, B.y + 34, (v - lo + pad) / (hi - lo + 2 * pad));
  const x0 = B.x + 34, step = (B.w - 68) / n, x = (i) => x0 + (i + 0.5) * step;
  for (let k = 1; k < 5; k++) plot.appendChild(node('line', { x1: B.x, x2: B.x + B.w, y1: B.y + (B.h * k) / 5, y2: B.y + (B.h * k) / 5, stroke: P.line, 'stroke-width': 1.5, opacity: 0.55 }));
  const color = (c, d) => P[c] || c || P[d];
  const zones = (p.zones || []).map((z) => {
    const gg = plot.appendChild(node('g')), col = color(z.color, 'key');
    const r = gg.appendChild(node('rect', { x: B.x, y: y(z.hi), height: y(z.lo) - y(z.hi), fill: col, 'fill-opacity': 0.2, stroke: col, 'stroke-width': 3 }));
    return { ...z, gg, r, chip: b.chip(g, z.label, { x: B.x + B.w * (z.x ?? 0.24), y: y(z.hi) - 26, size: 36, color: col, maxW: B.w * 0.6 }) };
  });
  const candles = C.map((c, i) => { const q = candle(b, plot, x(i), step * 0.62, y); q.set(...c); return q; });
  const lines = (p.lines || []).map((l) => ({ ...l, e: plot.appendChild(node('path', { d: `M${x(l.from[0])} ${y(l.from[1])}L${x(l.to[0])} ${y(l.to[1])}`, pathLength: 1, fill: 'none', stroke: color(l.color, 'keyHi'), 'stroke-width': 6, 'stroke-linecap': 'round' })) }));
  const levels = (p.levels || []).map((l) => {
    const col = color(l.color, 'key');
    return { ...l, e: plot.appendChild(node('path', { d: `M${B.x} ${y(l.price)}H${B.x + B.w}`, pathLength: 1, fill: 'none', stroke: col, 'stroke-width': 5 })),
      chip: b.chip(g, l.label, { x: B.x + B.w * (l.x ?? 0.24), y: y(l.price) - 26, size: 36, color: col, maxW: B.w * 0.6 }) };
  });
  const marks = (p.marks || []).map((m) => {
    const c = C[m.i], up = (m.side || 'up') === 'up', ay = y(up ? c[1] : c[2]) + (up ? -16 : 16), gg = g.appendChild(node('g')), col = color(m.color, 'keyHi');
    if (m.wick) gg.appendChild(node('rect', { x: x(m.i) - step * 0.42, y: y(Math.min(c[0], c[3])) - 4, width: step * 0.84, height: y(c[2]) - y(Math.min(c[0], c[3])) + 12, rx: 10, fill: col, 'fill-opacity': 0.2, stroke: col, 'stroke-width': 4 }));
    const tipY = ay + (up ? -74 : 98), half = B.w * 0.28;
    const cx = Math.min(B.x + B.w - half, Math.max(B.x + half, x(m.i)));
    const chip = b.chip(gg, m.label, { x: cx, y: tipY, size: 38, color: col, maxW: half * 2 - 60 });
    gg.insertBefore(node('path', { d: `M${x(m.i)} ${ay}V${up ? tipY + 20 : tipY - 40}`, stroke: col, 'stroke-width': 5, 'stroke-linecap': 'round' }), chip.g);
    return { ...m, gg };
  });
  if (p.date) b.text(g, p.date, { x: B.x + B.w - 22, y: B.y + 40, size: 24, weight: 500, fill: P.muted, anchor: 'end' });
  const dot = plot.appendChild(node('circle', { r: 9, fill: P.text }));
  const print = p.print || [[0, 0], [Math.min(dur * 0.7, 4), n]];
  const window01 = (t, e) => prog(t, e.at - 0.1, 0.45) * (e.out ? 1 - prog(t, e.out, 0.3) : 1);
  return { update(t) {
    b.tick(t);
    const shown = track(print, t, (u) => clamp01(u)), focus = (p.focus || []).find((f) => t >= f.at && (!f.out || t < f.out));
    candles.forEach((q, i) => {
      const k = clamp01(shown - i), c = C[i];
      q.g.setAttribute('visibility', k > 0 ? 'visible' : 'hidden');
      if (k > 0 && k < 1) { const o = c[0], first = c[3] >= o ? c[2] : c[1], v = track([[0, o], [0.35, first], [0.75, c[3] >= o ? c[1] : c[2]], [1, c[3]]], k); q.set(o, Math.max(o, v, k > 0.35 && c[3] < o ? c[1] : v), Math.min(o, v, k > 0.35 && c[3] >= o ? c[2] : v), v); dot.setAttribute('cx', x(i)); dot.setAttribute('cy', y(v)); }
      else if (k >= 1) q.set(...c);
      q.g.setAttribute('opacity', focus && (i < focus.i || i > (focus.j ?? focus.i)) ? 0.26 : 1);
    });
    const last = Math.max(0, Math.min(n - 1, Math.ceil(shown) - 1));
    if (shown >= n || shown === Math.floor(shown)) { dot.setAttribute('cx', x(last)); dot.setAttribute('cy', y(C[last][3])); }
    dot.setAttribute('r', (8 + 3 * Math.sin(t * 6)).toFixed(1)); dot.setAttribute('visibility', shown > 0 ? 'visible' : 'hidden');
    zones.forEach((z) => { const k = window01(t, z); z.r.setAttribute('width', B.w * k); z.gg.setAttribute('opacity', k); reveal(z.chip.g, k, 14); });
    levels.forEach((l) => { const k = window01(t, l); draw(l.e, k); reveal(l.chip.g, prog(t, l.at + 0.15, 0.4) * (l.out ? 1 - prog(t, l.out, 0.3) : 1), 14); });
    lines.forEach((l) => draw(l.e, prog(t, l.at - 0.1, 0.7, EASE.move)));
    marks.forEach((m) => reveal(m.gg, window01(t, m), (m.side || 'up') === 'up' ? -18 : 18));
  } };
}

/** Candles that follow a hand-drawn price path, reproducible from the seed. */
function seeded(path, n, seed, wild) {
  const rnd = mulberry32(seed), at = (u) => track(path, u, (k) => k), span = Math.max(...path.map((q) => q[1])) - Math.min(...path.map((q) => q[1]));
  let o = at(0);
  return Array.from({ length: n }, (_, i) => {
    const c = at((i + 1) / n) + (rnd() - 0.5) * span * 0.05 * wild, r = span * 0.05 * wild;
    const k = [o, Math.max(o, c) + rnd() * r, Math.min(o, c) - rnd() * r, c]; o = c; return k;
  });
}

/** payoff: an option's profit and loss at expiry, drawn live, with a price dot that slides and a live result.
 *  { kind: 'call'|'put', side: 'buy'|'sell', strike, premium, range: [lo, hi], draw_at, slide: [[t, price]...],
 *    tags: [{ price, label, at }], loss_at, gain_at, unit_note } */
export function payoff(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, sign = p.side === 'sell' ? -1 : 1;
  const value = (s) => sign * (Math.max(0, p.kind === 'put' ? p.strike - s : s - p.strike) - p.premium);
  const [lo, hi] = p.range, ends = [value(lo), value(hi), value(p.strike)], top = Math.max(...ends), bot = Math.min(...ends), pad = (top - bot) * 0.22;
  b.panel(g, B.x, B.y, B.w, B.h);
  const x = (s) => lerp(B.x + 40, B.x + B.w - 40, (s - lo) / (hi - lo)), y = (v) => lerp(B.y + B.h - 100, B.y + 130, (v - bot + pad * 0.4) / (top - bot + pad));
  g.appendChild(node('line', { x1: B.x + 20, x2: B.x + B.w - 20, y1: y(0), y2: y(0), stroke: P.muted, 'stroke-width': 3, opacity: 0.7 }));
  b.text(g, 'no profit, no loss', { x: B.x + 40, y: y(0) - 14, size: 27, weight: 500, fill: P.muted });
  const be = p.kind === 'put' ? p.strike - p.premium : p.strike + p.premium, pts = [lo, p.strike, hi];
  const d = pts.map((s, i) => `${i ? 'L' : 'M'}${x(s)} ${y(value(s))}`).join('');
  const poly = (list, col) => g.appendChild(node('polygon', { points: list.map((s) => `${x(s)},${y(value(s))}`).join(' ') + ` ${x(list[list.length - 1])},${y(0)} ${x(list[0])},${y(0)}`, fill: col, 'fill-opacity': 0.24 }));
  const left = [lo, ...(p.strike < be ? [p.strike] : []), be], right = [be, ...(p.strike > be ? [p.strike] : []), hi];
  const lossSide = value(lo) < 0 ? left : right, gainSide = value(lo) < 0 ? right : left;
  const lossFill = poly(lossSide, P.loss), gainFill = poly(gainSide, P.gain);
  const line = g.appendChild(node('path', { d, pathLength: 1, fill: 'none', stroke: P.keyHi, 'stroke-width': 9, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }));
  b.text(g, p.axis || 'share price on expiry day', { x: B.x + B.w / 2, y: B.y + B.h - 28, size: 29, weight: 500, fill: P.muted, anchor: 'middle' });
  const tags = (p.tags || []).map((q) => {
    const gg = g.appendChild(node('g')), px = x(q.price), py = y(value(q.price));
    gg.appendChild(node('circle', { cx: px, cy: py, r: 13, fill: P.key, stroke: '#050912', 'stroke-width': 4 }));
    b.chip(gg, q.label, { x: Math.min(B.x + B.w - 190, Math.max(B.x + 190, px)), y: py + (q.below ? 74 : -42), size: 34, maxW: 360 });
    return { ...q, gg };
  });
  const dotG = g.appendChild(node('g')), drop = dotG.appendChild(node('line', { stroke: P.text, 'stroke-width': 3, 'stroke-dasharray': '3 9' })), dot = dotG.appendChild(node('circle', { r: 17, fill: P.text, stroke: '#050912', 'stroke-width': 4 }));
  const read = b.chip(g, `${CURRENCY} 0000`, { x: B.x + B.w / 2, y: B.y + 76, size: 58, num: true });
  return { update(t) {
    b.tick(t);
    draw(line, prog(t, p.draw_at ?? 0.2, 1.2, EASE.move));
    lossFill.setAttribute('opacity', prog(t, p.loss_at ?? 1.2, 0.5)); gainFill.setAttribute('opacity', prog(t, p.gain_at ?? 1.6, 0.5));
    tags.forEach((q) => reveal(q.gg, prog(t, q.at - 0.1, 0.45), 16));
    const on = p.slide && t >= p.slide[0][0] - 0.1; dotG.setAttribute('visibility', on ? 'visible' : 'hidden'); read.g.setAttribute('visibility', on ? 'visible' : 'hidden');
    if (on) {
      const s = track(p.slide, t), v = value(s), col = v >= 0 ? P.gainHi : P.lossHi;
      dot.setAttribute('cx', x(s)); dot.setAttribute('cy', y(v)); drop.setAttribute('x1', x(s)); drop.setAttribute('x2', x(s)); drop.setAttribute('y1', y(v)); drop.setAttribute('y2', y(0));
      read.tx.textContent = `${v >= 0 ? '+' : '−'}${CURRENCY}${fmtIN(Math.abs(Math.round(v)))}`; read.tx.setAttribute('fill', col); read.plate.setAttribute('stroke', col); read.fit();
    }
  } };
}

export const TEMPLATES = { candle_day: candleDay, candle_shapes: candleShapes, chart_walk: chartWalk, payoff_curve: payoff };
