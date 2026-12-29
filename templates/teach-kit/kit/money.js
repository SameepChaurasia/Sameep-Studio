// Money made visible with things people already handle: a mango tree, a shirt with a price tag, a calculator.
import { CURRENCY, Board, node, prog, reveal, popIn, draw, counting, track, rupees, lerp, clamp01, mulberry32, EASE, fmtIN } from './base.js';
import { thing } from './things.js';

/** growth_tree: money compounding as a mango tree. One mango = the first amount, so the fruit you see IS the multiple.
 *  { principal, rate (yearly, 0.12), years: [[t, year], ...] (the clock), stops: [{ year, at }] (ringed on the time line), max_year, note, unit: { label, at, out } (one big mango with its worth before the tree grows) } */
export function growthTree(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, rnd = mulberry32(p.seed ?? 11);
  const value = (y) => p.principal * Math.pow(1 + p.rate, y), maxY = p.max_year || p.years[p.years.length - 1][1];
  const gx = b.portrait ? B.x + B.w / 2 : B.x + B.w * 0.36, groundY = B.y + B.h - (b.portrait ? 150 : 110), scale = (b.portrait ? 0.92 : 0.8);
  g.appendChild(node('ellipse', { cx: gx, cy: groundY + 12, rx: 430 * scale, ry: 30, fill: '#0c3b2e', opacity: 0.9 }));
  g.appendChild(node('ellipse', { cx: gx, cy: groundY + 6, rx: 330 * scale, ry: 18, fill: '#14532d' }));
  const tree = g.appendChild(node('g')), wood = tree.appendChild(node('g')), leaves = tree.appendChild(node('g')), fruit = tree.appendChild(node('g'));
  const branches = [], tips = [];
  (function grow(x, y, ang, len, w, depth, birth) {
    const x2 = x + Math.cos(ang) * len, y2 = y + Math.sin(ang) * len, bend = (rnd() - 0.5) * len * 0.25;
    const e = wood.appendChild(node('path', { d: `M${x} ${y}Q${(x + x2) / 2 + bend} ${(y + y2) / 2} ${x2} ${y2}`, fill: 'none', stroke: depth < 3 ? '#8B5E3C' : '#A47148', 'stroke-width': w, 'stroke-linecap': 'round', pathLength: 1 }));
    branches.push({ e, birth, w });
    if (depth > 2) for (let k = 0; k < 3; k++) {
      const lx = x2 + (rnd() - 0.5) * 92 * scale, ly = y2 + (rnd() - 0.5) * 78 * scale, rad = (17 + rnd() * 21) * scale;
      leaves.appendChild(node('circle', { cx: lx, cy: ly, r: rad, fill: ['#15803d', '#16a34a', '#22c55e', '#0f766e'][Math.floor(rnd() * 4)], opacity: 0 }));
      leaves.lastChild.birth = birth + 0.05 + rnd() * 0.08; leaves.lastChild.rad = rad;
    }
    if (depth > 3) tips.push([x2, y2]);
    if (depth < 6) { const n = depth === 0 ? 3 : 2; for (let k = 0; k < n; k++) grow(x2, y2, ang + (k - (n - 1) / 2) * (0.62 + rnd() * 0.3) + (rnd() - 0.5) * 0.12, len * (0.74 + rnd() * 0.1), w * 0.66, depth + 1, birth + 0.13); }
  })(gx, groundY, -Math.PI / 2, 168 * scale, 42 * scale, 0, 0);
  // fruit: evenly spread tips, first ones low and central
  const total = Math.round(value(maxY) / p.principal), spots = [];
  tips.sort((a, q) => Math.abs(a[0] - gx) - Math.abs(q[0] - gx));
  for (const s of tips) if (spots.every((q) => Math.hypot(q[0] - s[0], q[1] - s[1]) > 58 * scale)) spots.push(s);
  for (let k = 0; spots.length < total && k < 4000; k++) { const s = tips[Math.floor(rnd() * tips.length)], q = [s[0] + (rnd() - 0.5) * 90, s[1] + rnd() * 80]; if (spots.every((z) => Math.hypot(z[0] - q[0], z[1] - q[1]) > 46 * scale)) spots.push(q); }
  const mangoes = Array.from({ length: Math.min(total, spots.length) }, (_, i) => ({ e: thing(fruit, 'mango', spots[i][0], spots[i][1] + 22, 66 * scale), x: spots[i][0], y: spots[i][1] + 22 }));
  const sprout = thing(g, 'seed', gx, groundY - 6, 90);
  // the clock and the amount
  const rx = b.portrait ? B.x + B.w / 2 : B.x + B.w * 0.8, ry = b.portrait ? B.y + 42 : B.y + 210;
  const amount = b.chip(g, rupees(value(maxY)), { x: rx, y: ry + 22, size: b.portrait ? 80 : 92, num: true, color: P.gain });
  const railY = B.y + B.h - 44, x0 = b.portrait ? B.x + 60 : B.x + B.w * 0.64, x1 = B.x + B.w - 60, X = (y) => lerp(x0, x1, y / maxY);
  const ry2 = b.portrait ? railY : B.y + 400;
  g.appendChild(node('line', { x1: x0, x2: x1, y1: ry2, y2: ry2, stroke: P.line, 'stroke-width': 10, 'stroke-linecap': 'round' }));
  const run = g.appendChild(node('line', { x1: x0, x2: x0, y1: ry2, y2: ry2, stroke: P.key, 'stroke-width': 10, 'stroke-linecap': 'round' }));
  const stops = (p.stops || []).map((s) => {
    const gg = g.appendChild(node('g'));
    gg.appendChild(node('circle', { cx: X(s.year), cy: ry2, r: 15, fill: P.key, stroke: '#050912', 'stroke-width': 4 }));
    b.text(gg, `${s.year} yrs`, { x: X(s.year), y: ry2 - 30, size: 32, weight: 700, anchor: 'middle' });
    return { ...s, gg };
  });
  const knob = g.appendChild(node('circle', { cy: ry2, r: 11, fill: P.text }));
  const unitG = p.unit && g.appendChild(node('g')); if (unitG) { thing(unitG, 'mango', gx, B.y + 400, 300); b.chip(unitG, p.unit.label, { x: gx, y: B.y + 640, size: 64, color: P.key }); }
  if (p.note) b.text(g, p.note, { x: b.portrait ? B.x + B.w / 2 : rx, y: b.portrait ? B.y + B.h + 58 : ry + 100, size: 30, weight: 600, fill: P.muted, anchor: 'middle', maxW: b.portrait ? B.w : B.w * 0.36 });
  return { update(t) {
    b.tick(t);
    const year = track(p.years, t, (u) => u), v = value(year), grown = Math.pow(clamp01(year / (maxY * 0.62)), 0.55);
    if (unitG) reveal(unitG, prog(t, p.unit.at - 0.1, 0.4) * (1 - prog(t, p.unit.out - 0.1, 0.3)), 20);
    amount.tx.textContent = rupees(v); amount.fit();
    run.setAttribute('x2', X(year)); knob.setAttribute('cx', X(year));
    stops.forEach((s) => reveal(s.gg, prog(t, s.at - 0.1, 0.4), 14));
    sprout.setAttribute('opacity', 1 - clamp01(grown * 12));
    branches.forEach((q) => { const k = clamp01((grown - q.birth * 0.8) / 0.24); draw(q.e, k); q.e.setAttribute('stroke-width', (q.w * lerp(0.35, 1, grown)).toFixed(1)); });
    const sway = Math.sin(t * 1.3) * 3;
    leaves.setAttribute('transform', `translate(${sway.toFixed(2)} 0)`); fruit.setAttribute('transform', `translate(${(sway * 0.8).toFixed(2)} 0)`);
    for (const l of leaves.children) { const k = clamp01((grown - l.birth * 0.8) / 0.14); l.setAttribute('opacity', (k * 0.94).toFixed(2)); l.setAttribute('r', (l.rad * k).toFixed(1)); }
    const count = v / p.principal;
    mangoes.forEach((m, i) => { const k = clamp01((count - i - 0.5) * 2.5 + 0) * clamp01((grown - 0.25) * 8); m.e.setAttribute('opacity', k ? 1 : 0); m.e.setAttribute('transform', `translate(${m.x} ${m.y - 26}) scale(${k.toFixed(3)}) translate(${-m.x} ${-(m.y - 26)})`); });
  } };
}

/** price_tag: percent maths on a shirt. The tag shows each price as it is spoken; the ghost of the first price stays as the finish line.
 *  { item: 'shirt', steps: [{ price, badge: '−50%', at (the badge), land (the price arrives) }] (first = start price, its `at` hangs the tag), gap: { label, at }, ask: { label, at, out } } */
export function priceTag(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, S = p.steps, top = Math.max(...S.map((s) => s.price));
  const sx = B.x + B.w * 0.29, sy = B.y + B.h * 0.44, size = b.portrait ? 520 : 560;
  const rail = g.appendChild(node('path', { d: `M${sx - 230} ${sy - size * 0.5}H${sx + 230}`, stroke: P.line, 'stroke-width': 12, 'stroke-linecap': 'round' }));
  const item = thing(g, p.item || 'shirt', sx, sy, size), hang = g.insertBefore(node('path', { d: `M${sx} ${sy - size * 0.42}V${sy - size * 0.5}`, stroke: P.muted, 'stroke-width': 8 }), item);
  const tag = g.appendChild(node('g')), tx = sx + 40, ty = sy + size * 0.52;
  tag.appendChild(node('path', { d: `M${sx + 20} ${sy + size * 0.28}Q${sx + 60} ${sy + size * 0.4} ${tx - 120} ${ty}`, fill: 'none', stroke: '#FFE9B8', 'stroke-width': 4 }));
  tag.appendChild(node('path', { d: `M${tx - 160} ${ty}l46 -54h240a16 16 0 0 1 16 16v76a16 16 0 0 1 -16 16h-240z`, fill: '#FFE9B8', filter: b.shadow() }));
  tag.appendChild(node('circle', { cx: tx - 116, cy: ty, r: 10, fill: '#7A4B26' }));
  const priceTx = b.num(tag, rupees(S[0].price), { x: tx + 14, y: ty + 24, size: 68, fill: '#3B2408', anchor: 'middle' });
  // the bar beside it: same prices as height
  const bx = B.x + B.w * 0.7, bw = b.portrait ? 190 : 260, y0 = B.y + B.h - 70, h0 = B.h - 190, Y = (v) => y0 - (h0 * v) / top;
  const meter = g.appendChild(node('g'));
  b.panel(meter, bx - bw / 2 - 40, Y(top) - 70, bw + 80, h0 + 120, { shadow: false });
  meter.appendChild(node('rect', { x: bx - bw / 2, y: Y(top), width: bw, height: h0, rx: 16, fill: 'none', stroke: P.muted, 'stroke-width': 4, 'stroke-dasharray': '12 12' }));
  const bar = meter.appendChild(node('rect', { x: bx - bw / 2, width: bw, rx: 16 }));
  const read = b.num(meter, '', { x: bx, y: 0, size: 48, anchor: 'middle' });
  const badges = S.map((s, i) => {
    if (!s.badge) return null;
    const up = s.price > S[i - 1].price, gg = g.appendChild(node('g')), cx = sx - 150, cy = sy - 20;
    gg.appendChild(node('path', { d: burst(cx, cy, 128, 104, 14), fill: up ? P.gain : P.loss, filter: b.shadow() }));
    b.num(gg, s.badge, { x: cx, y: cy + 22, size: 62, anchor: 'middle', maxW: 190 });
    return { gg, cx, cy };
  });
  const ask = p.ask && b.chip(g, p.ask.label, { x: B.x + B.w / 2, y: B.y + B.h + 6, size: 52, maxW: B.w - 40 }), wait = p.ask && g.appendChild(node('path', { d: `M${B.x + B.w / 2 - 240} ${B.y + B.h + 48}h480`, pathLength: 1, stroke: P.key, 'stroke-width': 10, 'stroke-linecap': 'round' }));   // the time left to answer
  const gap = p.gap && (() => {
    const last = S[S.length - 1].price, gg = g.appendChild(node('g')), xg = bx + bw / 2 + 16;
    gg.appendChild(node('path', { d: `M${xg} ${Y(top)}h22V${Y(last)}h-22`, fill: 'none', stroke: P.keyHi, 'stroke-width': 7 }));
    gg.appendChild(node('rect', { x: bx - bw / 2, y: Y(top), width: bw, height: Y(last) - Y(top), fill: P.key, 'fill-opacity': 0.25 }));
    b.chip(gg, p.gap.label, { x: bx, y: (Y(top) + Y(last)) / 2 + 14, size: 40, maxW: bw + 150 });
    return gg;
  })();
  return { update(t) {
    b.tick(t);
    let i = 0; S.forEach((s, k) => { if (t >= s.at - 0.3) i = k; });
    reveal(meter, prog(t, S[0].at - 0.1, 0.5), 24); tag.setAttribute('opacity', prog(t, S[0].at - 0.1, 0.4));
    const v = i ? lerp(S[i - 1].price, S[i].price, prog(t, (S[i].land ?? S[i].at + 0.5) - 0.8, 0.8, EASE.move)) : S[0].price, col = i && S[i].price > S[i - 1].price ? P.gain : i ? P.loss : P.cool;
    priceTx.textContent = rupees(v); read.textContent = rupees(v);
    bar.setAttribute('y', Y(v)); bar.setAttribute('height', y0 - Y(v)); bar.setAttribute('fill', col); read.setAttribute('y', Y(v) + 66);
    const sway = 2.2 * Math.sin(t * 1.7);
    [item, hang].forEach((e) => e.setAttribute('transform', `rotate(${sway.toFixed(2)} ${sx} ${sy - size * 0.5})`)); tag.setAttribute('transform', `rotate(${(sway * 1.3).toFixed(2)} ${sx} ${sy - size * 0.5})`);
    badges.forEach((q, k) => { if (!q) return; popIn(q.gg, t, S[k].at - 0.15, q.cx, q.cy); if (S[k + 1] && t > S[k + 1].at - 0.45) q.gg.setAttribute('opacity', 1 - prog(t, S[k + 1].at - 0.45, 0.25)); });
    if (wait) { const on = t > p.ask.at && t < p.ask.out; wait.setAttribute('opacity', on ? 1 : 0); draw(wait, on ? 1 - (t - p.ask.at) / (p.ask.out - p.ask.at) : 0); }
    if (ask) reveal(ask.g, prog(t, p.ask.at - 0.1, 0.4) * (1 - prog(t, p.ask.out - 0.15, 0.2)), 18);
    if (gap) reveal(gap, prog(t, p.gap.at - 0.1, 0.45), 0, 18);
  } };
}
const burst = (cx, cy, R, q, n) => Array.from({ length: n * 2 }, (_, i) => { const a = (Math.PI * i) / n, rad = i % 2 ? q : R; return `${i ? 'L' : 'M'}${(cx + Math.cos(a) * rad).toFixed(1)} ${(cy + Math.sin(a) * rad).toFixed(1)}`; }).join('') + 'Z';

/** fall_and_climb: each row = how far you fell and how much you must gain to be back. Heights are true to scale until the panel ends,
 *  then the climb bar stops at the top with arrows: it goes on. { rows: [{ fall: 50, need: 100, at, need_at }], cap: 160 } */
export function fallAndClimb(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.rows.length, colW = B.w / n, cap = p.cap || 160, deepest = Math.max(...p.rows.map((r) => r.fall)), unit = (B.h - 190) / (cap + deepest), mid = B.y + 80 + cap * unit;   // one scale up and down
  g.appendChild(node('line', { x1: B.x, x2: B.x + B.w, y1: mid, y2: mid, stroke: P.text, 'stroke-width': 5 }));
  b.text(g, p.line_label || 'white line = the money you started with', { x: B.x + B.w / 2, y: B.y + B.h, size: 30, weight: 600, fill: P.muted, anchor: 'middle', maxW: B.w });
  const cols = p.rows.map((r, i) => {
    const cx = B.x + colW * (i + 0.5), w = Math.min(170, colW * 0.36), gg = g.appendChild(node('g')), over = r.need > cap;
    const down = gg.appendChild(node('rect', { x: cx - w - 5, y: mid, width: w, rx: 12, fill: P.loss })), up = gg.appendChild(node('rect', { x: cx + 5, width: w, rx: 12, fill: P.gain }));
    const hd = r.fall * unit, hu = over ? mid - B.y - 10 : r.need * unit;
    const more = over && gg.appendChild(node('path', { d: `M${cx + 5 + w * 0.2} ${B.y - 6}l${w * 0.3} -30l${w * 0.3} 30M${cx + 5 + w * 0.2} ${B.y - 34}l${w * 0.3} -30l${w * 0.3} 30`, fill: 'none', stroke: P.gainHi, 'stroke-width': 11, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
    const a = b.num(g, `−${r.fall}%`, { x: cx - w / 2 - 5, y: mid + hd + 48, size: 40, fill: P.lossHi, anchor: 'middle' }), z = b.num(g, `+${fmtIN(r.need)}%`, { x: cx + w / 2 + 5, y: over ? B.y + 76 : mid - hu - 20, size: r.need > 99 ? 46 : 40, fill: over ? P.text : P.gainHi, anchor: 'middle' });
    return { ...r, down, up, hd, hu, a, z, over, cx, more };
  });
  return { update(t) {
    b.tick(t);
    cols.forEach((c) => {
      const kd = prog(t, c.at - 0.35, 0.7), ku = prog(t, c.need_at - 0.5, c.over ? 1.1 : 0.8, EASE.move);
      c.down.setAttribute('height', c.hd * kd); c.up.setAttribute('height', c.hu * ku); c.up.setAttribute('y', mid - c.hu * ku);
      if (c.more) c.more.setAttribute('opacity', (prog(t, c.need_at + 0.3, 0.3) * (0.65 + 0.35 * Math.sin(t * 6))).toFixed(3));
      reveal(c.a, prog(t, c.at - 0.1, 0.35), -14); reveal(c.z, prog(t, c.need_at - 0.05, 0.35), 14);
    });
    const live = [...cols].reverse().find((c) => t >= c.at - 0.35);
    cols.forEach((c) => { const o = live && live !== c ? 0.45 : 1; [c.down, c.up].forEach((e) => e.setAttribute('opacity', o)); });
  } };
}

/** calc_panel: a calculator filled in on the spoken words, result landing on its word. Looks like the site's tool, drawn by code.
 *  { title, url: 'example.com/calculator', fields: [{ label, value, at }], result: { label, value (number), prefix, suffix, land }, bar: { invested, gained } } */
export function calcPanel(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, w = b.portrait ? B.w : 1120, x = B.x + (B.w - w) / 2;
  const card = g.appendChild(node('g'));
  b.panel(card, x, B.y, w, B.h, { r: 30 });
  card.appendChild(node('rect', { x: x + 26, y: B.y + 24, width: w - 52, height: 62, rx: 31, fill: '#050912', stroke: P.line, 'stroke-width': 2 }));
  [P.loss, P.key, P.gain].forEach((c, i) => card.appendChild(node('circle', { cx: x + 62 + i * 30, cy: B.y + 55, r: 9, fill: c })));
  if (p.url) b.num(card, p.url, { x: x + 160, y: B.y + 66, size: 29, weight: 600, fill: P.gainHi, maxW: w - 220 });
  const n = p.fields.length, fh = Math.min(128, (B.h - 380) / n), fy = B.y + 118;
  const caret = card.appendChild(node('rect', { width: 5, height: 46, fill: P.keyHi }));
  const fields = p.fields.map((f, i) => {
    const y = fy + i * fh, ring = card.appendChild(node('rect', { x: x + 30, y, width: w - 60, height: fh - 18, rx: 18, fill: '#0A1222', stroke: P.line, 'stroke-width': 3 }));
    b.text(card, f.label, { x: x + 62, y: y + (fh - 18) / 2 + 13, size: 36, weight: 600, fill: P.muted, maxW: w * 0.5 });
    return { ...f, y, ring, tx: b.num(card, String(f.value), { x: x + w - 66, y: y + (fh - 18) / 2 + 17, size: 50, anchor: 'end', maxW: w * 0.42 }) };
  });
  const ry = fy + n * fh + 14, rh = B.y + B.h - ry - 30, R = p.result;
  const res = card.appendChild(node('g')), glow = res.appendChild(node('rect', { x: x + 30, y: ry, width: w - 60, height: rh, rx: 22, fill: P.gain, 'fill-opacity': 0.14, stroke: P.gain, 'stroke-width': 4 }));
  b.text(res, R.label, { x: x + w / 2, y: ry + rh / 2 - 66, size: 36, weight: 600, fill: P.muted, anchor: 'middle', maxW: w - 120 });
  const fmt = (v) => `${R.prefix ?? CURRENCY}${fmtIN(v, R.decimals || 0)}${R.suffix ?? ''}`, out = b.num(res, fmt(R.value), { x: x + w / 2, y: ry + rh / 2 + 62, size: Math.min(104, rh * 0.4), fill: P.gainHi, anchor: 'middle', maxW: w - 120 });
  return { update(t) {
    b.tick(t);
    reveal(card, prog(t, 0, 0.5), 40);
    let live = -1;
    fields.forEach((f, i) => {
      const s = String(f.value), k = clamp01((t - f.at + 0.1) / Math.min(0.6, 0.09 * s.length + 0.1));
      f.tx.textContent = s.slice(0, Math.round(s.length * k)); if (t >= f.at - 0.2 && t < R.land - 0.9) live = i;
    });
    fields.forEach((f, i) => f.ring.setAttribute('stroke', i === live ? P.key : P.line));
    if (live >= 0) { const f = fields[live], bb = f.tx.getBBox(); caret.setAttribute('x', x + w - 60); caret.setAttribute('y', f.y + (fh - 18) / 2 - 23); }
    caret.setAttribute('visibility', live >= 0 && Math.floor(t * 2.4) % 2 === 0 ? 'visible' : 'hidden');
    out.textContent = fmt(counting(t, R.land, R.value)); res.setAttribute('opacity', prog(t, R.land - 1.2, 0.4));
    glow.setAttribute('fill-opacity', (0.14 + (t > R.land ? 0.07 * Math.sin((t - R.land) * 3) : 0)).toFixed(3));
  } };
}

export const TEMPLATES = { growth_tree: growthTree, price_tag: priceTag, fall_and_climb: fallAndClimb, calc_panel: calcPanel };
