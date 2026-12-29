// Scenes that make the viewer think: guess first, link the everyday thing to the market term, watch a trader react.
import { Board, node, prog, reveal, popIn, draw, track, lerp, clamp01, EASE } from './base.js';
import { thing } from './things.js';

/** guess_first: a question, two or three answers, a short ring, then the true answer stays. Always answered on screen.
 *  { question, options: [..], answer: index, ask_at: [per option], ring: [from, to], reveal_at, why } */
export function guessFirst(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.options.length;
  const q = g.appendChild(node('g')), rowsQ = b.text(q, p.question, { x: B.x + B.w / 2, y: B.y + 60, size: 64, weight: 800, anchor: 'middle', maxW: B.w, lines: 3 });
  const lines = q.querySelectorAll('tspan').length || 1, y0 = B.y + 60 + lines * 74, avail = B.y + B.h - y0 - (p.why ? 110 : 20), h = Math.min(170, avail / n), wide = b.portrait ? B.w : 1100, x = B.x + (B.w - wide) / 2;
  const cards = p.options.map((o, i) => {
    const gg = g.appendChild(node('g')), y = y0 + i * h, ok = i === p.answer;
    const plate = b.panel(gg, x, y, wide, h - 24, { r: 24, sw: 4 });
    gg.appendChild(node('circle', { cx: x + 72, cy: y + (h - 24) / 2, r: 36, fill: P.line })); b.text(gg, 'ABC'[i], { x: x + 72, y: y + (h - 24) / 2 + 15, size: 42, weight: 800, anchor: 'middle' });
    b.text(gg, o, { x: x + 134, y: y + (h - 24) / 2 + 17, size: 50, weight: 700, maxW: wide - 290 });
    const mark = gg.appendChild(node('path', { d: ok ? `M${x + wide - 112} ${y + (h - 24) / 2}l18 22l40 -46` : `M${x + wide - 104} ${y + (h - 24) / 2 - 20}l40 40m0 -40l-40 40`, fill: 'none', stroke: ok ? P.gainHi : P.lossHi, 'stroke-width': 12, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
    return { gg, plate, mark, ok };
  });
  const rx = B.x + B.w / 2, ry = Math.min(B.y + B.h - 60, y0 + n * h + 60), ring = g.appendChild(node('circle', { cx: rx, cy: ry, r: 52, fill: 'none', stroke: P.key, 'stroke-width': 14, 'stroke-linecap': 'round', pathLength: 1, transform: `rotate(-90 ${rx} ${ry})` })), sec = b.num(g, '', { x: rx, y: ry + 18, size: 50, anchor: 'middle' });
  const why = p.why && b.chip(g, p.why, { x: B.x + B.w / 2, y: B.y + B.h - 20, size: 42, color: P.gain, maxW: B.w - 50 });
  return { update(t) {
    b.tick(t); reveal(q, prog(t, -0.4, 0.5), 20);
    const done = prog(t, p.reveal_at - 0.1, 0.4);
    cards.forEach((c, i) => {
      reveal(c.gg, prog(t, (p.ask_at ? p.ask_at[i] : 0.6 + i * 0.35) - 0.1, 0.45) * (c.ok ? 1 : lerp(1, 0.38, done)), 26);
      c.mark.setAttribute('opacity', done); c.plate.setAttribute('stroke', done > 0.5 && c.ok ? P.gain : P.line); c.plate.setAttribute('fill', done > 0.5 && c.ok ? '#0B3B2C' : P.panel);
    });
    const [a, z] = p.ring || [p.reveal_at - 1.5, p.reveal_at - 0.1], on = t >= a && t < z;
    ring.setAttribute('visibility', on ? 'visible' : 'hidden'); sec.setAttribute('visibility', on ? 'visible' : 'hidden');
    if (on) { draw(ring, 1 - (t - a) / (z - a)); sec.textContent = Math.ceil(z - t); }
    if (why) reveal(why.g, prog(t, p.reveal_at + 0.4, 0.45), 18);
  } };
}

/** same_thing: everyday side and market side, joined part by part, plus where the comparison stops being true.
 *  { left_title, right_title, pairs: [{ thing: 'ticket', left, right, at }], stops: { label, at }, titles_at } */
export function sameThing(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.pairs.length, hw = B.w * 0.43, h = Math.min(210, (B.h - 90 - (p.stops ? 110 : 0)) / n);
  const titles = g.appendChild(node('g'));
  b.text(titles, p.left_title, { x: B.x + hw / 2, y: B.y + 40, size: 40, weight: 800, fill: P.keyHi, anchor: 'middle', maxW: hw }); b.text(titles, p.right_title, { x: B.x + B.w - hw / 2, y: B.y + 40, size: 40, weight: 800, fill: P.gainHi, anchor: 'middle', maxW: hw });
  const rows = p.pairs.map((q, i) => {
    const y = B.y + 76 + i * h, mid = y + (h - 22) / 2, L = g.appendChild(node('g')), R = g.appendChild(node('g')), has = !!q.thing;
    b.panel(L, B.x, y, hw, h - 22, { r: 22 }); b.panel(R, B.x + B.w - hw, y, hw, h - 22, { r: 22 });
    const pic = has ? thing(L, q.thing, B.x + 84, mid, Math.min(118, h - 50)) : null, lx = has ? B.x + 156 : B.x + 28;
    const T = (G, s, x, w) => { const e = b.text(G, s, { x, y: mid + 14, size: 40, weight: 700, maxW: w, lines: 2 }); const k = e.querySelectorAll('tspan').length; if (k > 1) e.setAttribute('y', mid - 8); return e; };
    T(L, q.left, lx, B.x + hw - lx - 16); T(R, q.right, B.x + B.w - hw + 28, hw - 50);
    const link = g.appendChild(node('path', { d: `M${B.x + hw + 8} ${mid}H${B.x + B.w - hw - 10}`, pathLength: 1, fill: 'none', stroke: P.key, 'stroke-width': 9, 'stroke-linecap': 'round' }));
    return { ...q, L, R, link, pic };
  });
  const stop = p.stops && b.chip(g, p.stops.label, { x: B.x + B.w / 2, y: B.y + B.h - 24, size: 38, color: P.loss, maxW: B.w - 50 });
  return { update(t) {
    b.tick(t);
    if (p.titles_at !== undefined) reveal(titles, prog(t, p.titles_at - 0.1, 0.45), 18);
    const live = rows.reduce((a, r, i) => (t >= r.at - 0.15 ? i : a), -1);
    rows.forEach((r, i) => { const k = prog(t, r.at - 0.15, 0.45), dim = i === live || live < 0 ? 1 : 0.55; reveal(r.L, k * dim, 0, -34); draw(r.link, prog(t, (r.right_at ?? r.at + 0.45) - 0.15, 0.4, EASE.move)); reveal(r.R, prog(t, (r.right_at ?? r.at + 0.45) + 0.1, 0.45) * dim, 0, 34); if (r.pic && i === live) r.pic.inner.setAttribute('opacity', 1); });
    if (stop) reveal(stop.g, prog(t, p.stops.at - 0.1, 0.45), 18);
  } };
}

/** trader_face: Trader Life comedy. An original character watches a live line; mood changes and the tap land on their words.
 *  { path: [[t, price], ...], moods: [{ mood: 'calm'|'greedy'|'smug'|'shock'|'dead'|'sad', at }], taps: [{ label: 'BUY', at }], tags: [{ label, at, out, color }] } */
export function traderFace(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, ch = b.portrait ? { x: B.x, y: B.y, w: B.w, h: 400 } : { x: B.x, y: B.y, w: B.w * 0.58, h: B.h };
  b.panel(g, ch.x, ch.y, ch.w, ch.h);
  const id = `${b.id}ch`; b.defs.appendChild(node('clipPath', { id }, node('rect', { x: ch.x + 4, y: ch.y + 4, width: ch.w - 8, height: ch.h - 8, rx: 24 })));
  const plot = g.appendChild(node('g', { 'clip-path': `url(#${id})` })), pts = p.path, t0 = pts[0][0], t1 = pts[pts.length - 1][0], ps = pts.map((q) => q[1]), lo = Math.min(...ps), hi = Math.max(...ps);
  const x = (t) => lerp(ch.x + 40, ch.x + ch.w - 70, (t - t0) / (t1 - t0)), y = (v) => lerp(ch.y + ch.h - 50, ch.y + 60, (v - lo) / (hi - lo)), jag = (t) => (hi - lo) * 0.018 * (Math.sin(t * 17.3) + Math.sin(t * 29.1 + 1) + Math.sin(t * 41.7 + 2)), at = (t) => track(pts, t) + jag(t);
  const line = plot.appendChild(node('path', { fill: 'none', 'stroke-width': 9, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' })), dot = plot.appendChild(node('circle', { r: 15 }));
  const taps = (p.taps || []).map((q) => { const gg = g.appendChild(node('g')), cx = x(q.at), cy = y(at(q.at)); gg.appendChild(node('circle', { cx, cy, r: 16, fill: P.key, stroke: '#050912', 'stroke-width': 4 })); b.chip(gg, q.label, { x: Math.min(ch.x + ch.w - 120, Math.max(ch.x + 120, cx)), y: cy + 86, size: 44 }); return { ...q, gg }; });
  // the character: hoodie, round head, phone in both hands; every mood is a set of numbers, so faces blend
  const cx = b.portrait ? B.x + B.w / 2 : B.x + B.w * 0.8, cy = b.portrait ? B.y + 590 : B.y + 270, s = b.portrait ? 0.9 : 0.95;
  const who = g.appendChild(node('g')), body = who.appendChild(node('g')), head = who.appendChild(node('g'));
  body.append(node('path', { d: 'M-210 290c0 -120 70 -170 210 -170s210 50 210 170z', fill: '#F59E0B' }), node('path', { d: 'M-90 128c20 44 160 44 180 0c-26 -14 -154 -14 -180 0z', fill: '#B45309' }), node('path', { d: 'M-26 168v60M26 168v60', stroke: '#FDE68A', 'stroke-width': 7, 'stroke-linecap': 'round' }));
  head.append(node('rect', { x: -34, y: 84, width: 68, height: 50, fill: '#A66A38' }), node('ellipse', { cx: 0, cy: 0, rx: 122, ry: 116, fill: '#C68642' }), node('ellipse', { cx: -122, cy: 10, rx: 20, ry: 28, fill: '#A66A38' }), node('ellipse', { cx: 122, cy: 10, rx: 20, ry: 28, fill: '#A66A38' }),
    node('path', { d: 'M-126 -18c-14 -130 96 -150 150 -128c62 -6 118 50 100 130c-14 -34 -30 -48 -50 -54c-50 22 -120 16 -156 -10c-22 12 -36 32 -44 62z', fill: '#1C1410' }));
  const eyes = [-46, 46].map((ex) => { const e = head.appendChild(node('ellipse', { cx: ex, cy: 6, fill: '#fff' })), pu = head.appendChild(node('circle', { fill: '#1C1410' })), br = head.appendChild(node('path', { fill: 'none', stroke: '#1C1410', 'stroke-width': 11, 'stroke-linecap': 'round' })); return { e, pu, br, ex }; });
  const mouth = head.appendChild(node('path', { stroke: '#5B2A1A', 'stroke-width': 10, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' })), sweat = head.appendChild(node('path', { d: 'M104 -44c12 18 14 34 0 36c-14 -2 -12 -18 0 -36z', fill: '#7DD3FC' }));
  const hands = who.appendChild(node('g')); hands.append(node('rect', { x: -58, y: 172, width: 116, height: 190, rx: 20, fill: '#0B1220', stroke: '#94A3B8', 'stroke-width': 5 }), node('circle', { cx: 0, cy: 204, r: 8, fill: '#475569' }), node('ellipse', { cx: -70, cy: 262, rx: 30, ry: 40, fill: '#C68642' }), node('ellipse', { cx: 70, cy: 262, rx: 30, ry: 40, fill: '#C68642' }));
  const F = { // eye rx, ry, pupil r, look x, look y, brow lift, brow tilt, mouth: width, curve, open, sweat, head drop
    calm: [24, 22, 11, 0, 6, 0, 0, 40, 10, 0, 0, 0], greedy: [28, 27, 14, 0, -8, 14, -4, 58, 34, 22, 0, -6], smug: [26, 11, 10, 8, 2, 4, 6, 44, 20, 0, 0, -4],
    shock: [33, 38, 7, 0, 0, 34, -6, 26, -6, 48, 1, -14], dead: [26, 5, 9, 0, 3, -2, 0, 42, 0, 0, 0, 14], sad: [25, 20, 12, 0, 12, 10, -14, 40, -20, 0, 1, 20] };
  const tags = (p.tags || []).map((q) => ({ ...q, chip: b.chip(g, q.label, { x: cx, y: cy - 176 * s, size: 48, color: P[q.color] || P.key, maxW: B.w - 60 }) }));
  return { update(t) {
    b.tick(t);
    const now = Math.min(Math.max(t, t0), t1); let d = '';
    for (let u = t0; u < now; u += 0.05) d += `${d ? 'L' : 'M'}${x(u).toFixed(1)} ${y(at(u)).toFixed(1)}`; d += `${d ? 'L' : 'M'}${x(now).toFixed(1)} ${y(at(now)).toFixed(1)}`;
    const down = track(pts, now) < track(pts, Math.max(t0, now - 0.8)), col = down ? P.loss : P.gain; line.setAttribute('d', d); line.setAttribute('stroke', col); dot.setAttribute('cx', x(now)); dot.setAttribute('cy', y(at(now))); dot.setAttribute('fill', col); dot.setAttribute('r', (14 + 4 * Math.sin(t * 7)).toFixed(1));
    taps.forEach((q) => popIn(q.gg, t, q.at, x(q.at), y(at(q.at))));
    let i = 0; p.moods.forEach((m, k) => { if (t >= m.at) i = k; });
    const A = F[p.moods[Math.max(0, i - 1)].mood], Z = F[p.moods[i].mood], k = i ? prog(t, p.moods[i].at, 0.22) : 1, m = A.map((v, q) => lerp(v, Z[q], k)), blink = Math.abs((t % 2.7) - 1.3) < 0.07 && m[1] > 10 ? 0.12 : 1;
    eyes.forEach((e, q) => { const dir = q ? 1 : -1; e.e.setAttribute('rx', m[0]); e.e.setAttribute('ry', Math.max(2, m[1] * blink)); e.pu.setAttribute('r', Math.min(m[2], Math.max(1.5, m[1] * blink))); e.pu.setAttribute('cx', e.ex + m[3]); e.pu.setAttribute('cy', 6 + m[4] * Math.min(1, m[1] / 22)); const by = -36 - m[5]; e.br.setAttribute('d', `M${e.ex - 28} ${by - dir * m[6] * -1}Q${e.ex} ${by - 10} ${e.ex + 28} ${by + dir * m[6] * -1}`); });
    const w = m[7], cv = m[8], op = m[9]; mouth.setAttribute('d', op > 3 ? `M${-w} 58Q0 ${58 + cv} ${w} 58Q0 ${58 + cv + op * 1.6} ${-w} 58Z` : `M${-w} 60Q0 ${60 + cv} ${w} 60`); mouth.setAttribute('fill', op > 3 ? '#5B2A1A' : 'none');
    sweat.setAttribute('opacity', m[10]); sweat.setAttribute('transform', `translate(0 ${((t * 30) % 46).toFixed(1)})`);
    const breath = Math.sin(t * 2.1) * 4, tap = taps.reduce((a, q) => a + (t > q.at - 0.12 && t < q.at + 0.12 ? 1 - Math.abs(t - q.at) / 0.12 : 0), 0);
    who.setAttribute('transform', `translate(${cx} ${cy}) scale(${s})`); head.setAttribute('transform', `translate(0 ${(breath + m[11]).toFixed(2)}) rotate(${(Math.sin(t * 0.9) * 2).toFixed(2)})`); body.setAttribute('transform', `translate(0 ${(breath * 0.5).toFixed(2)})`); hands.setAttribute('transform', `translate(0 ${(breath * 0.7 + tap * 12).toFixed(2)})`);
    tags.forEach((q) => reveal(q.chip.g, prog(t, q.at - 0.1, 0.3) * (q.out ? 1 - prog(t, q.out - 0.2, 0.2) : 1), 16));
  } };
}

/** punch_lines: big words that land exactly when spoken; earlier ones step back. { lines: [{ text, at, color }], keep, thing, leaves (time the thing drives out of the frame) } */
export function punchLines(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.lines.length, th = p.thing ? 330 : 0, h = Math.min(190, (B.h - th) / n), y0 = B.y + th + (B.h - th - h * n) / 2;
  const pic = p.thing && thing(g, p.thing, B.x + B.w / 2, B.y + 150, 300);
  if (pic && p.leaves !== undefined) pic.setAttribute('data-transit', 1);
  const L = p.lines.map((l, i) => { const gg = g.appendChild(node('g')); b.text(gg, l.text, { x: B.x + B.w / 2, y: y0 + h * (i + 0.66), size: Math.min(b.portrait ? 116 : 130, h * 0.7), weight: 800, fill: P[l.color] || P.text, anchor: 'middle', maxW: B.w, font: P.head }); return { ...l, gg }; });
  return { update(t) { b.tick(t); if (pic) { const go = p.leaves !== undefined ? prog(t, p.leaves - 0.1, 1.1, EASE.exit) : 0; pic.setAttribute('transform', `translate(${(go * b.W * 0.8).toFixed(1)} ${(Math.sin(t * 1.7) * 8 * (1 - go)).toFixed(2)})`); } L.forEach((l, i) => reveal(l.gg, prog(t, l.at - 0.12, 0.4) * (L[i + 1] && !p.keep ? lerp(1, 0.45, prog(t, L[i + 1].at - 0.1, 0.4)) : 1), 34)); } };
}

export const TEMPLATES = { guess_first: guessFirst, same_thing: sameThing, trader_face: traderFace, punch_lines: punchLines };
