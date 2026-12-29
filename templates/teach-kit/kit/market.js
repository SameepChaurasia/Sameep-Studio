// The market explained with a neighbourhood: a shop cut into shares, a street auction, a queue of orders, a metro gate.
import { Board, node, prog, reveal, popIn, draw, track, rupees, lerp, clamp01, EASE, mulberry32, fmtIN } from './base.js';
import { thing, person } from './things.js';

/** shop_shares: one business becomes equal pieces. The thing is cut into cols x rows tiles; one tile is held up; tiles go to people.
 *  { item: 'shop', cols: 10, rows: 10, split_at, one: { at, label }, sell: { at, buyers: 4, label, label_at }, need: { label, at }, cut: { label, at }, keep: { label, at } (the owner keeps the left half and only the right half is sold) } */
export function shopShares(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, cols = p.cols || 10, rows = p.rows || 10;
  const size = b.portrait ? 640 : 520, ox = B.x + B.w / 2 - size / 2, oy = B.y + (b.portrait ? 60 : 40), tile = size / cols, th = size / rows, rnd = mulberry32(5);
  const art = b.defs.appendChild(node('g', { id: `${b.id}art` }));
  art.appendChild(node('rect', { x: ox, y: oy, width: size, height: size, fill: '#F6E3C5' })); art.appendChild(node('rect', { x: ox, y: oy + size * 0.86, width: size, height: size * 0.14, fill: '#D9B98A' }));
  thing(art, p.item || 'shop', ox + size / 2, oy + size * 0.5, size * 0.92);
  const buyers = p.sell ? Array.from({ length: p.sell.buyers || 4 }, (_, i, a) => { const n = p.sell.buyers || 4, x = B.x + B.w * ((i + 0.5) / n); return { x, y: B.y + B.h - 95, e: person(g, i, x, B.y + B.h - 95, b.portrait ? 170 : 150) }; }) : [];
  const tiles = [];
  for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) {
    const id = `${b.id}t${r}_${q}`, x = ox + q * tile, y = oy + r * th;
    b.defs.appendChild(node('clipPath', { id }, node('rect', { x, y, width: tile, height: th, rx: 5 })));
    const e = g.appendChild(node('g')); e.appendChild(node('use', { href: `#${b.id}art`, 'clip-path': `url(#${id})` }));
    const kept = p.keep && q < cols / 2;
    if (kept) e.appendChild(node('rect', { x: x + 1.5, y: y + 1.5, width: tile - 3, height: th - 3, rx: 5, fill: P.key, 'fill-opacity': 0.42, stroke: P.keyHi, 'stroke-width': 2, opacity: 0 }));
    tiles.push({ e, q, r, kept, cx: x + tile / 2, cy: y + th / 2, to: buyers.length && !kept ? buyers[Math.floor(rnd() * buyers.length)] : null, delay: rnd() * 0.9 });
  }
  const whole = g.appendChild(node('use', { href: `#${b.id}art` }));   // uncut before the split, whole again once every piece has an owner
  const oneT = tiles.find((t) => t.r === Math.floor(rows * 0.6) && t.q === Math.floor(cols * (p.keep ? 0.75 : 0.5))) || tiles[0];
  g.appendChild(oneT.e);
  const holdX = ox + size / 2, holdY = oy + size * 0.42;
  const one = p.one && b.chip(g, p.one.label, { x: holdX, y: holdY + 170, size: 46, maxW: B.w - 60 });
  const need = p.need && b.chip(g, p.need.label, { x: ox + size / 2, y: oy - 14, size: 44, maxW: B.w - 60 });
  const keep = p.keep && b.chip(g, p.keep.label, { x: ox + size / 2, y: oy + size + 92, size: 50, maxW: B.w - 60 });
  const cut = p.cut && b.chip(g, p.cut.label, { x: ox + size / 2, y: oy + size + 92, size: 50, maxW: B.w - 60 });
  const sellChip = p.sell && p.sell.label && b.chip(g, p.sell.label, { x: ox + size / 2, y: oy + size + 58, size: 46, color: P.gain, maxW: B.w - 60 });
  return { update(t) {
    b.tick(t);
    const back = p.sell ? prog(t, p.sell.at + 1.5, 0.7) : 0; whole.setAttribute('opacity', t < (p.split_at ?? 1) ? 1 : back.toFixed(3));
    const k = prog(t, p.split_at ?? 1, 0.9, EASE.move), gap = 13 * k;
    const lift = p.one ? prog(t, p.one.at - 0.2, 0.6) * (p.sell ? 1 - prog(t, p.sell.at - 0.35, 0.35) : 1) : 0;
    tiles.forEach((q) => {
      let x = (q.q - (cols - 1) / 2) * gap, y = (q.r - (rows - 1) / 2) * gap * 0.75 + (k > 0 ? Math.sin(t * 2 + q.q * 0.7 + q.r) * 2.2 * k : 0), s = 1, o = 1;
      if (q === oneT && lift > 0) { x = lerp(x, holdX - q.cx, lift); y = lerp(y, holdY - q.cy, lift); s = lerp(1, 170 / tile, lift); } else if (lift > 0) o = lerp(1, 0.32, lift);
      if (p.sell && q.to) { const m = prog(t, p.sell.at + q.delay, 0.8, EASE.move); x = lerp(x, q.to.x - q.cx, m); y = lerp(y, q.to.y - 10 - q.cy, m) - Math.sin(Math.PI * m) * 60; s = lerp(s, 0.25, m); if (m >= 1) o = 0; }
      q.e.setAttribute('opacity', (o * (1 - back)).toFixed(3));
      q.e.setAttribute('transform', `translate(${(q.cx + x).toFixed(1)} ${(q.cy + y).toFixed(1)}) scale(${s.toFixed(3)}) translate(${-q.cx} ${-q.cy})`);
    });
    buyers.forEach((q, i) => { popIn(q.e, t, p.sell.at - 0.5 + i * 0.08, q.x, q.y); q.e.raise(prog(t, p.sell.at + 0.1 + i * 0.1, 0.5)); });
    if (one) reveal(one.g, lift, 18);
    if (need) reveal(need.g, prog(t, need && p.need.at - 0.1, 0.45) * (1 - prog(t, (p.split_at ?? 1) - 0.1, 0.3)), 18);
    if (cut) reveal(cut.g, prog(t, p.cut.at - 0.1, 0.45) * (keep ? 1 - prog(t, p.keep.at - 0.25, 0.2) : 1), 18);
    if (keep) { const kk = prog(t, p.keep.at - 0.1, 0.5); reveal(keep.g, kk * (p.sell || p.one ? 0 : 1), 18); tiles.forEach((q) => { if (q.kept) q.e.lastChild.setAttribute('opacity', kk.toFixed(3)); }); }
    if (sellChip) reveal(sellChip.g, prog(t, (p.sell.label_at ?? p.sell.at + 1.6) - 0.1, 0.45), 18);
  } };
}

/** street_auction: one object, people around it calling prices. The price tag moves only when somebody calls.
 *  { item: 'ticket', start, calls: [{ who: 0..5, price, at }], quiet: { at, price, label }, tag_at (when the first price tag appears) } */
export function streetAuction(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, n = p.people || 5, first = p.start ?? p.calls[0].price;
  const cx = B.x + B.w / 2, iy = B.y + (b.portrait ? 235 : 170), all = [{ price: first, at: -9 }, ...p.calls, ...(p.quiet ? [{ price: p.quiet.price, at: p.quiet.at, down: true }] : [])];
  g.appendChild(node('ellipse', { cx, cy: iy + 128, rx: 250, ry: 34, fill: '#050912', opacity: 0.6 }));
  g.appendChild(node('path', { d: `M${cx - 210} ${iy + 120}h420l-34 90h-352z`, fill: '#7A4B26' })); g.appendChild(node('rect', { x: cx - 226, y: iy + 104, width: 452, height: 26, rx: 8, fill: '#A86B36' }));
  const item = thing(g, p.item || 'ticket', cx, iy, b.portrait ? 270 : 230);
  const tag = g.appendChild(node('g')); tag.appendChild(node('rect', { x: cx - 180, y: iy + 136, width: 360, height: 108, rx: 18, fill: '#FFE9B8', filter: b.shadow() }));
  const price = b.num(tag, rupees(first), { x: cx, y: iy + 214, size: 76, fill: '#3B2408', anchor: 'middle' });
  const crowdY = B.y + B.h - 130, size = b.portrait ? 200 : 190;
  const crowd = Array.from({ length: n }, (_, i) => { const x = B.x + B.w * ((i + 0.5) / n); return { x, y: crowdY + (i % 2 ? 34 : 0), e: person(g, i, x, crowdY + (i % 2 ? 34 : 0), size) }; });
  const calls = p.calls.map((c) => { const q = crowd[c.who]; return { ...c, q, chip: b.chip(g, rupees(c.price), { x: Math.min(B.x + B.w - 110, Math.max(B.x + 110, q.x)), y: q.y - size * 0.62, size: 48, num: true, color: P.gain }) }; });
  const quiet = p.quiet && b.chip(g, p.quiet.label, b.portrait ? { x: cx, y: crowdY - size * 0.72, size: 44, color: P.loss, maxW: B.w - 80 } : { x: cx + 560, y: iy + 205, size: 40, color: P.loss, maxW: 540 });
  const arrow = g.appendChild(node('path', { d: 'M0 34V-34M-26 -8L0 -36L26 -8', fill: 'none', 'stroke-width': 13, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
  return { update(t) {
    b.tick(t);
    let i = 0; all.forEach((c, k) => { if (t >= c.at - 0.05) i = k; });
    const c = all[i], k = i ? prog(t, c.at - 0.05, 0.45) : 1, v = i ? lerp(all[i - 1].price, c.price, k) : first;
    price.textContent = rupees(v); if (p.tag_at !== undefined) reveal(tag, prog(t, p.tag_at - 0.1, 0.45), 26);
    arrow.setAttribute('stroke', c.down ? P.loss : P.gain); arrow.setAttribute('opacity', i ? k : 0); arrow.setAttribute('transform', `translate(${cx + 245} ${iy + 190}) rotate(${c.down ? 180 : 0})`);
    item.setAttribute('transform', `translate(0 ${(Math.sin(t * 1.8) * 6).toFixed(2)})`);
    crowd.forEach((q, w) => {
      const mine = p.calls.filter((z) => z.who === w && t >= z.at - 0.3).pop(), silent = p.quiet && t >= p.quiet.at - 0.2;
      q.e.raise(mine && !silent ? prog(t, mine.at - 0.3, 0.35) : silent ? 1 - prog(t, p.quiet.at - 0.2, 0.4) * 1 : 0);
      if (!mine) q.e.raise(0);
      const lean = Math.sin(t * 1.5 + w * 1.9) * 3; q.e.setAttribute('transform', `translate(0 ${lean.toFixed(2)})`); q.e.setAttribute('opacity', silent ? lerp(1, 0.5, prog(t, p.quiet.at - 0.2, 0.4)) : 1);
    });
    calls.forEach((z, w) => { const next = calls[w + 1] ? calls[w + 1].at : p.quiet ? p.quiet.at : 1e9; reveal(z.chip.g, prog(t, z.at - 0.12, 0.3) * (1 - prog(t, next - 0.2, 0.2)), 18); });
    if (quiet) reveal(quiet.g, prog(t, p.quiet.at - 0.1, 0.4), 18);
  } };
}

/** order_queue: the order book as two queues at one counter. Buyers left, sellers right, cheapest seller on top; a big order eats the queue and the price climbs.
 *  { sells: [{ price, qty }] (cheapest first), buys: [{ price, qty }] (highest first), sweep: { at, label, eat: [[t, shares taken so far], ...] }, last, buys_at, sells_at (when each queue appears) } */
export function orderQueue(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, S = p.sells, Q = p.buys, rows = Math.max(S.length, Q.length);
  const topH = 210, rh = Math.min(120, (B.h - topH - 70) / rows), y0 = B.y + topH + 60, half = B.w / 2 - 14, maxQ = Math.max(...S.map((s) => s.qty), ...Q.map((s) => s.qty));
  b.panel(g, B.x + B.w / 2 - 250, B.y, 500, 170);
  b.text(g, 'last price', { x: B.x + B.w / 2, y: B.y + 48, size: 32, weight: 600, fill: P.muted, anchor: 'middle' });
  const last = b.num(g, rupees(p.last), { x: B.x + B.w / 2, y: B.y + 136, size: 86, anchor: 'middle' });
  b.text(g, 'want to buy', { x: B.x + half / 2, y: y0 - 22, size: 36, weight: 800, fill: P.gainHi, anchor: 'middle' }); b.text(g, 'want to sell', { x: B.x + B.w - half / 2, y: y0 - 22, size: 36, weight: 800, fill: P.lossHi, anchor: 'middle' });
  const row = (list, side) => list.map((s, i) => {
    const gg = g.appendChild(node('g')), left = side === 'buy', x = left ? B.x : B.x + B.w - half, y = y0 + i * rh, full = half * (0.36 + 0.64 * (s.qty / maxQ));
    gg.appendChild(node('rect', { x, y, width: half, height: rh - 14, rx: 14, fill: P.panel, stroke: P.line, 'stroke-width': 2 }));
    const bar = gg.appendChild(node('rect', { y, height: rh - 14, rx: 14, fill: left ? P.gain : P.loss, 'fill-opacity': 0.55 }));
    b.num(gg, rupees(s.price), { x: left ? x + half - 22 : x + 22, y: y + rh / 2 + 9, size: 44, anchor: left ? 'end' : 'start' });
    const qt = b.num(gg, '', { x: left ? x + 22 : x + half - 22, y: y + rh / 2 + 6, size: 34, fill: P.text, anchor: left ? 'start' : 'end' });
    return { ...s, gg, set(qty, seen = 1) { const w = full * clamp01(qty / s.qty); bar.setAttribute('width', w.toFixed(1)); bar.setAttribute('x', left ? x + half - w : x); qt.textContent = fmtIN(Math.round(qty)); gg.setAttribute('opacity', (qty <= 0 ? 0.25 : 1) * seen); } };
  });
  const buys = row(Q, 'buy'), sells = row(S, 'sell'), W = p.sweep;
  const sweep = W && b.chip(g, W.label, { x: b.portrait ? B.x + B.w / 2 : B.x + B.w * 0.83, y: b.portrait ? B.y + B.h - 6 : B.y + 104, size: 44, color: P.gain, maxW: b.portrait ? B.w - 40 : B.w * 0.32 });
  return { update(t) {
    b.tick(t);
    [[buys, p.buys_at], [sells, p.sells_at]].forEach(([list, at]) => { if (at !== undefined) list.forEach((q, i) => q.gg.setAttribute('transform', `translate(${((list === buys ? -1 : 1) * 60 * (1 - prog(t, at - 0.1 + i * 0.07, 0.5))).toFixed(1)} 0)`)); });
    const eaten = W ? track(W.eat, t, (u) => clamp01(u)) : 0; let left = eaten, lastPrice = p.last;
    const seenAt = (at, i) => (at === undefined ? 1 : prog(t, at - 0.1 + i * 0.07, 0.5));
    buys.forEach((q, i) => q.set(q.qty * (1 + 0.04 * Math.sin(t * 2.2 + i)), seenAt(p.buys_at, i)));
    sells.forEach((q, i) => { const take = Math.min(left, q.qty); if (take > 0) lastPrice = q.price; left -= take; q.set((q.qty - take) * (take ? 1 : 1 + 0.04 * Math.sin(t * 2 + i * 1.3)), seenAt(p.sells_at, i)); });
    last.textContent = rupees(lastPrice); last.setAttribute('fill', lastPrice > p.last ? P.gainHi : P.text);
    if (sweep) reveal(sweep.g, prog(t, W.at - 0.35, 0.45), 20);
  } };
}

/** metro_gate: what is allowed and what is not, as a station gate. Each card rolls up, the gate opens or stays shut, the card joins its list.
 *  { cards: [{ label, ok: true|false, in (rolls up), at (verdict) }], ok_title, ok_title_at, no_title, note: { label, at } } */
export function metroGate(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, cx = B.x + B.w / 2, gy = B.y + 40, gh = b.portrait ? 330 : 300;
  const lane = g.appendChild(node('g')); lane.appendChild(node('rect', { x: B.x, y: gy + gh - 24, width: B.w, height: 24, rx: 10, fill: P.line }));
  const cards = p.cards.map((c) => { const gg = g.appendChild(node('g', { 'data-transit': 1 })), w = b.portrait ? 330 : 380; gg.appendChild(node('rect', { x: -w / 2, y: -62, width: w, height: 124, rx: 20, fill: '#F8FAFC', filter: b.shadow() })); gg.appendChild(node('rect', { x: -w / 2, y: -62, width: 20, height: 124, rx: 8, fill: P.cool })); b.text(gg, c.label, { x: 8, y: 14, size: 42, weight: 800, fill: '#0F172A', anchor: 'middle', maxW: w - 60 }); return { ...c, gg, w }; });
  const flap = (dir) => g.appendChild(node('path', { d: `M0 -96h${dir * 92}q${dir * 18} 96 0 192h${-dir * 92}z`, fill: P.cool, 'fill-opacity': 0.55, stroke: '#BAE6FD', 'stroke-width': 4 }));
  const fl = flap(1), fr = flap(-1), post = (x) => { g.appendChild(node('rect', { x: x - 36, y: gy + 20, width: 72, height: gh - 40, rx: 18, fill: b.gradient([[0, '#64748B'], [1, '#334155']]), stroke: '#94A3B8', 'stroke-width': 3 })); return g.appendChild(node('circle', { cx: x, cy: gy + 66, r: 18 })); };
  const lamps = [post(cx - 135), post(cx + 135)];
  const mark = g.appendChild(node('path', { fill: 'none', 'stroke-width': 24, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
  const ly = gy + gh + 40, lh = B.y + B.h - ly - (p.note ? 100 : 0), col = (x, title, color) => { b.panel(g, x, ly, B.w / 2 - 14, lh, { shadow: false, stroke: color, sw: 3 }); return b.text(g, title, { x: x + B.w / 4 - 7, y: ly + 58, size: 40, weight: 800, fill: color, anchor: 'middle', maxW: B.w / 2 - 50 }); };
  const okTitle = col(B.x, p.ok_title || 'Allowed', P.gainHi); col(B.x + B.w / 2 + 14, p.no_title || 'Not allowed', P.lossHi);
  const count = { true: 0, false: 0 }, rowH = Math.min(96, (lh - 90) / Math.max(1, ...[true, false].map((o) => p.cards.filter((c) => c.ok === o).length)));
  const list = cards.map((c) => { const i = count[c.ok]++, x = c.ok ? B.x : B.x + B.w / 2 + 14, gg = g.appendChild(node('g')); b.text(gg, `${c.ok ? '✓' : '✕'}  ${c.label}`, { x: x + 28, y: ly + 124 + i * rowH, size: 37, weight: 700, maxW: B.w / 2 - 70 }); return gg; });
  const cy = gy + gh / 2 + 4, note = p.note && b.chip(g, p.note.label, { x: B.x + B.w / 2, y: B.y + B.h - 26, size: 42, maxW: B.w - 60 });
  return { update(t) {
    b.tick(t);
    if (p.ok_title_at !== undefined) okTitle.setAttribute('opacity', prog(t, p.ok_title_at - 0.1, 0.4));
    let live = -1; cards.forEach((c, i) => { if (t >= (c.in ?? c.at - 0.65) - 0.1) live = i; });
    cards.forEach((c, i) => {
      const come = prog(t, (c.in ?? c.at - 0.65) - 0.1, 0.6, EASE.move), go = prog(t, c.at + 0.45, 0.5, EASE.exit);
      const x = lerp(B.x - 260, cx - 345, come), x2 = c.ok ? lerp(x, B.x + B.w + 300, prog(t, c.at + 0.05, 0.75, EASE.move)) : lerp(x, B.x - 300, go);
      c.gg.setAttribute('transform', `translate(${x2.toFixed(1)} ${cy})`); c.gg.setAttribute('visibility', i === live ? 'visible' : 'hidden');
      reveal(list[i], prog(t, c.at + 0.4, 0.4), 0, -24);
    });
    if (note) reveal(note.g, prog(t, p.note.at - 0.1, 0.45), 18);
    const c = cards[live], said = c && t >= c.at - 0.05, open = c && c.ok ? prog(t, c.at - 0.1, 0.3) * (1 - prog(t, c.at + 0.85, 0.3)) : 0;
    fl.setAttribute('transform', `translate(${cx - 99} ${cy}) scale(${(1 - open * 0.92).toFixed(3)} 1)`); fr.setAttribute('transform', `translate(${cx + 99} ${cy}) scale(${(1 - open * 0.92).toFixed(3)} 1)`);
    const col2 = !said ? P.key : c.ok ? P.gain : P.loss; lamps.forEach((l) => { l.setAttribute('fill', col2); l.setAttribute('r', (17 + 3 * Math.sin(t * 6)).toFixed(1)); });
    if (said) { mark.setAttribute('d', c.ok ? `M${cx - 46} ${cy}l32 36l62 -76` : `M${cx - 40} ${cy - 40}l80 80M${cx + 40} ${cy - 40}l-80 80`); mark.setAttribute('stroke', col2); mark.setAttribute('opacity', (prog(t, c.at - 0.05, 0.2) * (1 - prog(t, c.at + 1, 0.25))).toFixed(3)); } else mark.setAttribute('opacity', 0);
  } };
}

export const TEMPLATES = { shop_shares: shopShares, street_auction: streetAuction, order_queue: orderQueue, metro_gate: metroGate };
