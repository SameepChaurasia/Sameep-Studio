// teach-kit: the replay. The explanation part for grown-up viewers, told like match analysis: the key moment of this very video
// rewinds, runs again in slow motion, stops, and is marked with rings and lines while the narrator takes it apart.
import { Board, node, prog, lerp, clamp01, EASE, fmtIN } from './base.js';

const WHITE = '#F8FAFC', RED = '#EF4444', REWIND = 0.6;

/** replay
 *  { of: "first words of the earlier line" (studio.py puts that shot in here as `scene`), name, meaning, meaning_at,
 *    from: where the tape stops after the rewind (0..1), tape: [[t, 0..1], ...]  where the earlier shot stands at that moment (0 its start, 1 its end); between two points it runs evenly
 *    marks: [{ x, y, r (0..1 of the picture), label, at, out, side: 'left'|'right'|'up'|'down', color }], line: { text, at } }
 *  The camera leans in on the mark that is being spoken about. `line` lands word by word (studio.py adds the times). */
export const makeReplay = (scenes) => function replay(ctx, p, dur) {
  const { width: W, height: H, portrait: port } = ctx, world = document.createElement('div'), source = p.scene;
  Object.assign(world.style, { position: 'absolute', inset: '0', transformOrigin: '0 0', willChange: 'transform' }); world.dataset.transit = '1';   // checked in its own shot
  ctx.art.appendChild(world);
  const inner = scenes[source.template](Object.assign(Object.create(ctx), { art: world }), source.params, source.length);

  world.querySelectorAll(':scope > svg').forEach((e) => Object.assign(e.style, { position: 'absolute', inset: '0', width: '100%', height: '100%', display: 'block' }));

  const b = new Board(Object.assign(Object.create(ctx), { art: { appendChild: (svg) => ctx.art.appendChild(svg) } }), { theme: p.theme, backdrop: 'plain' }), { svg, layer: g, P } = b, S = port ? 1 : 0.82;
  svg.querySelectorAll('rect').forEach((r) => { if (r.parentNode === svg) r.remove(); });   // no background: the replay shows through
  Object.assign(svg.style, { position: 'absolute', inset: '0', width: '100%', height: '100%' });
  // a dark film with a soft hole of light over the mark
  const hole = node('radialGradient', { id: `${b.id}hole`, gradientUnits: 'userSpaceOnUse', cx: W / 2, cy: H / 2, r: 300 }, node('stop', { offset: 0.55, 'stop-color': '#000' }), node('stop', { offset: 1, 'stop-color': '#fff' }));
  b.defs.append(hole, node('mask', { id: `${b.id}m` }, node('rect', { width: W, height: H, fill: `url(#${b.id}hole)` })));
  const shade = node('rect', { width: W, height: H, fill: '#030712', mask: `url(#${b.id}m)` }), veil = node('rect', { width: W, height: H, fill: '#030712' }), tears = node('g');
  for (let i = 0; i < 9; i++) tears.append(node('rect', { x: 0, width: W, height: 3 + (i * 7) % 22, fill: '#fff', opacity: 0.1 + ((i * 5) % 4) * 0.06 }));
  g.append(shade, tears, node('rect', { width: W, height: port ? 430 : 200, fill: b.gradient([[0, '#030712', 0.95], [0.72, '#030712', 0.8], [1, '#030712', 0]]) }));

  // the broadcast frame: REPLAY, speed, a bar that shows where the tape stands
  const top = port ? 112 : 46, L = port ? 64 : 90, R = W - L, tag = g.appendChild(node('g')), dot = tag.appendChild(node('circle', { cx: L + 14, cy: top - 11, r: 11, fill: RED }));
  b.text(tag, 'REPLAY', { x: L + 38, y: top, size: 34, weight: 800, spacing: 4 }); const speed = b.num(tag, '0.5×', { x: R, y: top, size: 34, fill: P.keyHi, anchor: 'end' });
  const bar = top + 24; tag.append(node('rect', { x: L, y: bar, width: R - L, height: 6, rx: 3, fill: '#fff', opacity: 0.22 })); const done = tag.appendChild(node('rect', { x: L, y: bar, height: 6, rx: 3, fill: RED })), head = tag.appendChild(node('circle', { cy: bar + 3, r: 11, fill: '#fff' }));
  const title = g.appendChild(node('g'));
  if (p.name) b.text(title, p.name, { x: W / 2, y: top + 116 * S, size: 74 * S, weight: 800, fill: P.keyHi, anchor: 'middle', maxW: W - 130 });
  const meaning = g.appendChild(node('g')); if (p.meaning) b.text(meaning, p.meaning, { x: W / 2, y: top + 182 * S, size: 45 * S, weight: 700, anchor: 'middle', maxW: W - 120, lines: 2 });

  const marks = (p.marks || []).map((m, i, all) => {
    const e = g.appendChild(node('g')), color = P[m.color] || P.keyHi, ring = node('ellipse', { fill: 'none', stroke: color, 'stroke-width': 9, pathLength: 1, 'stroke-linecap': 'round' }), link = node('path', { fill: 'none', stroke: color, 'stroke-width': 7, pathLength: 1, 'stroke-linecap': 'round' });
    e.append(ring, link); const chip = b.chip(e, m.label, { x: 0, y: 0, size: 48 * S, color, maxW: W * 0.72 }), box = chip.tx.getBBox();
    return { ...m, e, ring, link, chip, bw: box.width + 32, bh: box.height + 14, out: m.out ?? all[i + 1]?.at ?? p.line?.at ?? dur };
  });
  const words = p.line ? p.line.words || p.line.text.split(' ').map((w, i, a) => ({ w, at: p.line.at + (i / a.length) * (dur - p.line.at) * 0.7 })) : [], rows = [], size = 104 * S, lineG = g.appendChild(node('g'));
  if (words.length) {
    g.insertBefore(veil, lineG); let row = [], width = 0; const most = W - (port ? 130 : 420);
    for (const q of words) { q.el = b.text(lineG, q.w, { y: 0, size, weight: 800 }); q.len = q.el.getComputedTextLength(); if (row.length && width + 26 + q.len > most) { rows.push([row, width]); row = []; width = 0; } width += (row.length ? 26 : 0) + q.len; row.push(q); }
    rows.push([row, width]); const y0 = (port ? H * 0.42 : H * 0.5) - ((rows.length - 1) * size * 1.14) / 2;
    rows.forEach(([r, w], i) => { let x = W / 2 - w / 2; r.forEach((q) => { q.x = x; q.y = y0 + i * size * 1.14; x += q.len + 26; }); });
    words.at(-1).el.setAttribute('fill', P.keyHi);
  } else veil.remove();

  const lineAt = p.line ? p.line.at : Infinity, tape = [[0, 1], [REWIND, p.from ?? 0], ...(p.tape || [[Math.min(lineAt, dur), 1]])];
  const at = (t) => { for (let i = 1; i < tape.length; i++) if (t < tape[i][0]) return lerp(tape[i - 1][1], tape[i][1], clamp01((t - tape[i - 1][0]) / Math.max(0.01, tape[i][0] - tape[i - 1][0]))); return tape.at(-1)[1]; };
  const aim = (m) => (m ? { z: m.zoom || 1.22, x: m.x, y: m.y } : { z: 1.04, x: 0.5, y: 0.5 });
  return {
    focus: () => ({ x: 0.5, y: 0.5 }),
    update(t) {
      const k = at(t); inner.update(k * source.length);
      // camera: ease to the mark being spoken about, back out for the line
      const i = t >= lineAt - 0.15 ? -1 : marks.reduce((a, m, j) => (t >= m.at - 0.2 ? j : a), -1), since = i < 0 ? (t >= lineAt - 0.15 ? lineAt - 0.15 : 0) : marks[i].at - 0.2, from = aim(i > 0 ? marks[i - 1] : i < 0 && t >= lineAt - 0.15 ? marks.at(-1) : null), to = aim(marks[i]), q = EASE.move(clamp01((t - since) / 0.55));
      const z = lerp(from.z, to.z, q), cx = lerp(from.x, to.x, q) * W, cy = lerp(from.y, to.y, q) * H, tx = Math.min(0, Math.max(W - W * z, W / 2 - cx * z)), ty = Math.min(0, Math.max(H - H * z, H * (port ? 0.43 : 0.5) - cy * z));
      const shake = t < REWIND ? Math.sin(t * 190) * 9 : 0; world.style.transform = `translate(${(tx + shake).toFixed(1)}px,${ty.toFixed(1)}px) scale(${z.toFixed(4)})`;
      world.style.filter = `saturate(${t < REWIND ? 0.25 : 0.82}) contrast(1.06) brightness(0.92)`;
      const to2 = (m) => [m.x * W * z + tx, m.y * H * z + ty];
      tears.setAttribute('opacity', t < REWIND ? 1 : 0); [...tears.children].forEach((r, n) => r.setAttribute('y', (((n * 397 + t * 5200) % H)).toFixed(0)));
      dot.setAttribute('opacity', t % 1 < 0.6 ? 1 : 0.25); done.setAttribute('width', ((R - L) * k).toFixed(1)); head.setAttribute('cx', (L + (R - L) * k).toFixed(1)); speed.textContent = t < REWIND ? '◀◀' : Math.abs(at(t + 0.1) - at(t - 0.1)) < 0.002 ? 'PAUSE' : '0.5×';
      title.setAttribute('opacity', prog(t, REWIND - 0.1, 0.3)); meaning.setAttribute('opacity', prog(t, (p.meaning_at ?? REWIND) - 0.1, 0.3));
      const lit = i >= 0 ? prog(t, marks[i].at - 0.1, 0.35) : 0; shade.setAttribute('opacity', (0.62 * lit).toFixed(3));
      if (i >= 0) { const [x, y] = to2(marks[i]); hole.setAttribute('cx', x); hole.setAttribute('cy', y); hole.setAttribute('r', (marks[i].r * W * z * 1.5).toFixed(0)); }
      marks.forEach((m, j) => {
        const on = j === i ? prog(t, m.at - 0.1, 0.4) : 0; m.e.setAttribute('opacity', j === i ? 1 : 0); if (j !== i) return;
        const [x, y] = to2(m), r = m.r * W * z, ry = (m.ry ?? m.r) * W * z, gap = 56, low = port ? 1285 : H - 130, high = port ? 400 : 190; let d = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] }[m.side || 'down'];
        if (d[1] > 0 && y + ry + gap + m.bh > low) d = [0, -1]; if (d[1] < 0 && y - ry - gap - m.bh < high) d = y + ry + gap + m.bh <= low ? [0, 1] : [0, 0];   // the label stays between the title and the captions, else inside the ring
        m.ring.setAttribute('cx', x); m.ring.setAttribute('cy', y); m.ring.setAttribute('rx', r); m.ring.setAttribute('ry', ry); m.ring.setAttribute('stroke-dasharray', '1 1'); m.ring.setAttribute('stroke-dashoffset', 1 - on);
        const ex = x + d[0] * (r + gap), ey = y + d[1] * (ry + gap); m.link.setAttribute('d', `M${x + d[0] * r} ${y + d[1] * ry}L${ex} ${ey}`); m.link.setAttribute('stroke-dasharray', '1 1'); m.link.setAttribute('stroke-dashoffset', 1 - clamp01(on * 2 - 1));
        const lx = Math.min(W - 40 - m.bw / 2, Math.max(40 + m.bw / 2, ex + d[0] * m.bw / 2)), ly = Math.min(low - 12, d[0] || d[1] ? ey + (d[1] > 0 ? m.bh * 0.78 : d[1] < 0 ? -m.bh * 0.2 : m.bh * 0.3) : y + m.bh * 0.3); m.chip.g.setAttribute('transform', `translate(${lx.toFixed(1)} ${ly.toFixed(1)})`); m.chip.g.setAttribute('opacity', clamp01(on * 2 - 1).toFixed(2));
      });
      if (words.length) {
        const v = prog(t, lineAt - 0.2, 0.35); veil.setAttribute('opacity', (0.86 * v).toFixed(3)); title.setAttribute('opacity', (+title.getAttribute('opacity') * (1 - v)).toFixed(3)); meaning.setAttribute('opacity', (+meaning.getAttribute('opacity') * (1 - v)).toFixed(3));
        words.forEach((w) => { const o = prog(t, w.at - 0.08, 0.22), s = lerp(1.18, 1, EASE.out ? EASE.out(o) : o); w.el.setAttribute('opacity', o.toFixed(3)); w.el.setAttribute('transform', `translate(${(w.x + w.len / 2).toFixed(1)} ${w.y.toFixed(1)}) scale(${s.toFixed(3)}) translate(${(-w.len / 2).toFixed(1)} 0)`); });
      }
    },
  };
};
