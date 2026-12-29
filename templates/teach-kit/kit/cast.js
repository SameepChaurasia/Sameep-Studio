// The cast: characters and the places they live in (original drawings, no likeness to anybody). One scene, story_stage, plays them.
// boy · grandma · girl · uncle · bull (buyers) · bear (sellers). Add your own cast member with one more entry in CAST.
import { Board, node, prog, reveal, popIn, track, lerp, clamp01, EASE } from './base.js';
import { thing } from './things.js';

const P = (d, fill, extra = {}) => node('path', { d, fill, ...extra }), C = (cx, cy, r, fill, extra = {}) => node('circle', { cx, cy, r, fill, ...extra });
const E = (cx, cy, rx, ry, fill, extra = {}) => node('ellipse', { cx, cy, rx, ry, fill, ...extra }), R = (x, y, width, height, fill, rx = 4, extra = {}) => node('rect', { x, y, width, height, rx, fill, ...extra });
const LINE = (d, stroke, w, extra = {}) => P(d, 'none', { stroke, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...extra });
const words = (x, y, size, fill, text, extra = {}) => Object.assign(node('text', { x, y, 'font-size': size, fill, 'font-weight': 800, 'text-anchor': 'middle', 'font-family': "'Inter'", ...extra }), { textContent: text });
const DARK = '#1C1410', TORSO = 'M-196 470c-6 -190 -10 -300 90 -326c46 -14 166 -14 212 0c100 26 96 136 90 326z';
const face = (skin, shade, rx = 112, ry = 116) => [R(-34, 84, 68, 62, shade, 20), E(-rx, 10, 19, 27, shade), E(rx, 10, 19, 27, shade), E(0, 0, rx, ry, skin), E(-62, 44, 24, 14, '#E0714F', { opacity: 0.2 }), E(62, 44, 24, 14, '#E0714F', { opacity: 0.2 })];

const CAST = {
  boy: { size: 1, skin: '#C68642', sleeve: '#0EA5A4', brow: DARK,
    body: () => [P(TORSO, '#0EA5A4'), P('M-86 132c20 48 152 48 172 0c-26 -16 -146 -16 -172 0z', '#0F766E'), LINE('M-26 176v64M26 176v64', '#CCFBF1', 7), P('M-92 330h184v90c-50 20 -134 20 -184 0z', '#0D9488')],
    head: () => face('#C68642', '#A66A38'),
    hair: () => [P('M-120 -14c-18 -134 92 -156 148 -132c64 -6 118 52 98 132c-14 -34 -30 -48 -50 -54c-50 22 -118 16 -152 -10c-22 12 -36 32 -44 64z', DARK)] },
  grandma: { size: 0.92, skin: '#D59B63', sleeve: '#4F46E5', brow: '#B8B8B8',
    behind: () => [C(0, -118, 48, '#D7D9DD'), LINE('M-26 -128c14 16 38 16 52 0', '#B4B8BE', 6)],
    body: () => [P(TORSO, '#4F46E5'), P('M-104 146c20 170 130 260 296 324h-388c-6 -190 -10 -290 92 -324z', '#E11D48'), LINE('M-100 148c22 160 126 256 286 318', '#F6C453', 14), LINE('M-70 142c30 40 110 40 140 0', '#F6C453', 8)],
    head: () => [...face('#D59B63', '#B67C48'), LINE('M-78 30c-8 10 -8 20 -2 28M78 30c8 10 8 20 2 28', '#A8713F', 4, { opacity: 0.7 }), C(0, -50, 9, '#B91C1C')],
    hair: () => [P('M-116 -8c-14 -122 66 -138 116 -138s130 16 116 138c-12 -46 -56 -76 -112 -88c-60 10 -106 40 -120 88z', '#E3E5E8'), LINE('M0 -144v44', '#B4B8BE', 5)],
    over: () => [C(-46, 8, 37, 'none', { stroke: '#7A4B1E', 'stroke-width': 7 }), C(46, 8, 37, 'none', { stroke: '#7A4B1E', 'stroke-width': 7 }), LINE('M-10 4c6 -6 14 -6 20 0', '#7A4B1E', 7), C(-112, 42, 7, '#F6C453'), C(112, 42, 7, '#F6C453')] },
  girl: { size: 0.95, skin: '#B87333', sleeve: '#F97316', brow: DARK,
    behind: () => [P('M-122 -20c-14 -150 258 -150 244 0c6 90 2 130 -10 176c-26 22 -198 22 -224 0c-12 -46 -16 -86 -10 -176z', '#24150E')],
    body: () => [P(TORSO, '#F97316'), P('M-46 136l46 78l46 -78z', '#B87333'), LINE('M-50 134l50 84l50 -84', '#FED7AA', 9), LINE('M0 220v230', '#C2410C', 6), ...[260, 320, 380].map((y) => C(0, y, 7, '#FED7AA'))],
    head: () => face('#B87333', '#94591F', 106, 114),
    hair: () => [P('M-112 -4c-22 -130 60 -146 112 -146s134 16 112 146c-8 -62 -40 -92 -78 -104c-34 34 -96 48 -146 104z', '#24150E')],
    over: () => [C(-106, 44, 9, '#FED7AA'), C(106, 44, 9, '#FED7AA')] },
  uncle: { size: 1, skin: '#CE9457', sleeve: '#166534', brow: DARK,
    body: () => [P(TORSO, '#166534'), P('M-60 134l60 116l60 -116z', '#CE9457'), P('M-60 132l-34 20l48 74l46 28zM60 132l34 20l-48 74l-46 28z', '#14532D'), LINE('M-46 150c10 74 82 74 92 0', '#FCD34D', 11), C(0, 208, 15, '#FCD34D'), ...[290, 350, 410].map((y) => C(0, y, 7, '#BBF7D0'))],
    head: () => face('#CE9457', '#A9713A', 116, 114),
    hair: () => [P('M-118 -10c-16 -110 40 -146 128 -146c80 0 122 58 108 146c-8 -40 -20 -62 -40 -76c-60 10 -130 0 -170 -12c-14 20 -22 48 -26 88z', '#15100D'), LINE('M-70 -118c50 -18 104 -18 150 4', '#3F3128', 6)],
    over: () => [P('M-50 44c14 -14 34 -14 50 -4c16 -10 36 -10 50 4c-14 14 -36 12 -50 4c-14 8 -36 10 -50 -4z', '#15100D'), P('M-66 -104h54c4 26 -10 38 -28 38s-30 -14 -26 -38zM12 -104h54c4 24 -8 38 -26 38s-32 -12 -28 -38z', '#111827', { stroke: '#FCD34D', 'stroke-width': 4 }), LINE('M-12 -98h24', '#FCD34D', 6)] },
  bull: { size: 1.08, skin: '#A8622D', sleeve: '#A8622D', brow: '#4A2509', animal: true,
    behind: () => [LINE('M-86 -84c-70 -10 -96 -56 -84 -112', '#F3E7D0', 34), LINE('M86 -84c70 -10 96 -56 84 -112', '#F3E7D0', 34)],
    body: () => [P(TORSO, '#A8622D'), P('M-120 170c20 -20 44 -30 60 -40c10 60 110 60 120 0c20 10 40 20 60 40l30 300h-300z', '#059669'), words(0, 340, 64, '#D1FAE5', 'BUY')],
    head: () => [E(-128, -26, 40, 21, '#8A4C1E', { transform: 'rotate(18 -128 -26)' }), E(128, -26, 40, 21, '#8A4C1E', { transform: 'rotate(-18 128 -26)' }), E(0, 0, 114, 118, '#A8622D'), E(0, 66, 84, 56, '#E3B98B'), E(-28, 42, 10, 8, '#5B2F10'), E(28, 42, 10, 8, '#5B2F10')],
    hair: () => [P('M-46 -96c6 -34 86 -34 92 0c-10 26 -30 14 -46 30c-16 -16 -36 -4 -46 -30z', '#5B2F10')] },
  bear: { size: 1.08, skin: '#5B6478', sleeve: '#5B6478', brow: '#1F2533', animal: true,
    behind: () => [C(-88, -88, 42, '#4A5266'), C(88, -88, 42, '#4A5266'), C(-88, -88, 22, '#8C95A9'), C(88, -88, 22, '#8C95A9')],
    body: () => [P(TORSO, '#5B6478'), P('M-120 170c20 -20 44 -30 60 -40c10 60 110 60 120 0c20 10 40 20 60 40l30 300h-300z', '#DC2626'), words(0, 340, 60, '#FEE2E2', 'SELL')],
    head: () => [E(0, 0, 120, 114, '#5B6478'), E(0, 62, 66, 48, '#C9CFDB'), E(0, 34, 24, 16, '#1F2533')],
    hair: () => [] },
};
// a mood is a row of numbers, so faces blend: eye rx, ry, pupil, look x, look y, brow lift, brow tilt, mouth width, curve, open, sweat, head drop
const MOOD = {
  calm: [23, 22, 11, 0, 4, 0, 0, 36, 10, 0, 0, 0], happy: [24, 20, 12, 0, 2, 8, 4, 52, 30, 8, 0, -4], laugh: [26, 7, 6, 0, 0, 14, 8, 58, 30, 30, 0, -8], greedy: [28, 27, 14, 0, -6, 14, -4, 56, 32, 22, 0, -6],
  smug: [26, 13, 10, 8, 0, 8, 1, 46, 26, 0, 0, -4], shock: [32, 37, 7, 0, 0, 32, -6, 26, -6, 46, 1, -12], dead: [26, 5, 5, 0, 3, -2, 0, 40, 0, 0, 0, 14], sad: [24, 19, 12, 0, 10, 10, -14, 38, -20, 0, 0, 16],
  think: [22, 18, 11, 8, -10, 8, -5, 26, -4, 0, 0, 2], stern: [23, 15, 11, 0, 2, -8, 12, 34, -8, 0, 0, 0], worried: [25, 25, 10, 0, 4, 14, -16, 32, -14, 0, 1, 6] };
// both hands, measured from the head: [left x, y, right x, y]
const POSE = { rest: [-150, 372, 150, 372], show: [-150, 372, 262, 196], show_left: [-262, 196, 150, 372], up: [-150, 372, 214, -96], shrug: [-262, 178, 262, 178], cheer: [-232, -112, 232, -112], phone: [-56, 292, 56, 292],
  chin: [-120, 340, 46, 122], stop: [-150, 372, 206, 70], hold: [-150, 372, 176, 250], hold_left: [-176, 250, 150, 372], stop_left: [-206, 70, 150, 372], both: [-120, 258, 120, 258], head: [-128, -70, 128, -70], pull_left: [-300, 250, -170, 270], pull_right: [170, 270, 300, 250] };

const SWAP = { show: 'show_left', show_left: 'show', hold: 'hold_left', stop: 'stop_left' };

function actor(parent, who) {
  const k = CAST[who]; if (!k) throw new Error(`no such character: ${who} (have ${Object.keys(CAST).join(', ')})`);
  const g = parent.appendChild(node('g')), body = g.appendChild(node('g', {}, k.body())), headG = g.appendChild(node('g')), armsG = g.appendChild(node('g'));
  if (k.behind) { const back = node('g', {}, k.behind()); g.insertBefore(back, body); g.back = back; }
  headG.append(...k.head());
  const eyes = [-44, 44].map((x) => ({ x, e: headG.appendChild(E(x, 6, 1, 1, '#fff')), pu: headG.appendChild(C(x, 6, 1, DARK)) }));
  headG.append(...k.hair());
  eyes.forEach((e) => { e.br = headG.appendChild(LINE('', k.brow, 11)); });
  const mouth = headG.appendChild(node('path', { stroke: '#5B2A1A', 'stroke-width': 9, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' })), sweat = headG.appendChild(P('M100 -44c12 18 14 34 0 36c-14 -2 -12 -18 0 -36z', '#7DD3FC'));
  if (k.over) headG.append(...k.over());
  const arms = [-1, 1].map((s) => { const up = armsG.appendChild(LINE('', k.sleeve, 62)), low = armsG.appendChild(LINE('', k.animal ? k.skin : k.skin, 38)), item = armsG.appendChild(node('g')), hand = armsG.appendChild(C(0, 0, 31, k.skin)); return { s, up, low, hand, item, lift: 80 }; });
  return { g, size: k.size, arms, set(t, m, pose, talk, seed) {
    const blink = Math.abs(((t + seed) % 3.1) - 1.5) < 0.07 && m[1] > 9 ? 0.12 : 1, my = k.animal ? 74 : 60;
    eyes.forEach((e, q) => { const dir = q ? 1 : -1, by = -36 - m[5]; e.e.setAttribute('rx', m[0]); e.e.setAttribute('ry', Math.max(2, m[1] * blink)); e.pu.setAttribute('r', Math.min(m[2], Math.max(1.5, m[1] * blink))); e.pu.setAttribute('cx', e.x + m[3]); e.pu.setAttribute('cy', 6 + m[4] * Math.min(1, m[1] / 22)); e.br.setAttribute('d', `M${e.x - 27} ${by + dir * m[6]}Q${e.x} ${by - 10} ${e.x + 27} ${by - dir * m[6]}`); });
    const w = m[7], cv = m[8], op = Math.max(m[9], talk * 24); mouth.setAttribute('d', op > 3 ? `M${-w} ${my}Q0 ${my + cv * 0.6} ${w} ${my}Q0 ${my + cv + op * 1.6} ${-w} ${my}Z` : `M${-w} ${my}Q0 ${my + cv} ${w} ${my}`); mouth.setAttribute('fill', op > 3 ? '#5B2A1A' : 'none');
    sweat.setAttribute('opacity', m[10]); sweat.setAttribute('transform', `translate(0 ${(((t + seed) * 30) % 46).toFixed(1)})`);
    const breath = Math.sin((t + seed) * 2.1) * 4, hy = (breath + m[11] - talk * 4).toFixed(2), tilt = (Math.sin((t + seed) * 0.9) * 2).toFixed(2);
    headG.setAttribute('transform', `translate(0 ${hy}) rotate(${tilt})`); if (g.back) g.back.setAttribute('transform', `translate(0 ${hy}) rotate(${tilt})`); body.setAttribute('transform', `translate(0 ${(breath * 0.4).toFixed(2)})`);
    arms.forEach((a, i) => {
      const sx = a.s * 158, sy = 196, hx = pose[i * 2], hyy = pose[i * 2 + 1] + breath, dx = hx - sx, dy = hyy - sy, L = Math.hypot(dx, dy) || 1, bend = Math.sqrt(Math.max(0, 150 * 150 - Math.min(L, 298) ** 2 / 4)), ex = (sx + hx) / 2 + a.s * bend * Math.abs(dy / L) + (dx / L) * 6, ey = (sy + hyy) / 2 + bend * Math.abs(dx / L) * 0.9;
      a.up.setAttribute('d', `M${sx} ${sy}L${ex.toFixed(1)} ${ey.toFixed(1)}`); a.low.setAttribute('d', `M${ex.toFixed(1)} ${ey.toFixed(1)}L${hx.toFixed(1)} ${hyy.toFixed(1)}`); a.hand.setAttribute('cx', hx.toFixed(1)); a.hand.setAttribute('cy', hyy.toFixed(1)); a.item.setAttribute('transform', `translate(${hx.toFixed(1)} ${(hyy - a.lift).toFixed(1)})`); });
  } };
}

// ---- places: painted once, full frame; W x H frame, G = floor line behind the characters
const lit = (n) => (Math.sin(n * 12.9898) * 43758.5453) % 1;
const skyline = (W, G, col, win, h0, step, seed) => { const out = []; for (let x = -20, i = 0; x < W; i++) { const w = step * (0.8 + 0.5 * Math.abs(lit(i + seed))), h = h0 * (0.6 + 0.7 * Math.abs(lit(i * 3 + seed))); out.push(R(x, G - h, w + 2, h + 4, col, 2)); for (let y = G - h + 34; y < G - 40; y += 58) for (let q = x + 22; q < x + w - 34; q += 52) if (Math.abs(lit(q * 0.7 + y + seed)) > 0.55) out.push(R(q, y, 22, 28, win, 2, { opacity: 0.75 })); x += w; } return out; };
const jars = (x0, x1, y, n, seed) => Array.from({ length: n }, (_, i) => { const w = (x1 - x0) / n, x = x0 + i * w, h = 74 + 26 * Math.abs(lit(i + seed)), col = ['#D9480F', '#E8A317', '#5C940D', '#1971C2', '#A61E4D', '#E8D3A2'][Math.floor(Math.abs(lit(i * 7 + seed)) * 6)]; return [R(x + 8, y - h, w - 16, h, col, 10, { opacity: 0.92 }), R(x + 8, y - h - 10, w - 16, 16, '#3B2414', 4), R(x + 16, y - h + 12, 8, h - 30, '#fff', 4, { opacity: 0.25 })]; }).flat();
const PLACE = {
  shop: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#2A1A12'], [0.35, '#5A3820'], [1, '#2A1A12']]), 0), ...[0.3, 0.42, 0.54, 0.66].map((f) => G * f + 60).flatMap((y, i) => [...jars(30, W - 30, y, Math.round(W / 108), i * 11 + 3), R(0, y, W, 18, '#8A5A33', 2), R(0, y + 18, W, 8, '#3B2414', 0)]),
    ...[0.2, 0.8].flatMap((f) => [LINE(`M${W * f} 0V${G * 0.2}`, '#1C120B', 6), C(W * f, G * 0.2 + 20, 120, '#FFD27A', { opacity: 0.13 }), C(W * f, G * 0.2 + 20, 24, '#FFE3A3')])],
  lane: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#121B3D'], [0.45, '#3D2C5E'], [0.68, '#B4533C'], [1, '#2A1A12']]), 0), C(W * 0.78, G * 0.42, 62, '#FFD8A0', { opacity: 0.9 }), ...skyline(W, G, '#1B1A33', '#FFC46B', G * 0.42, 190, 4), ...skyline(W, G, '#2A2140', '#FFB24D', G * 0.27, 230, 17),
    LINE(`M-20 ${G * 0.36}Q${W * 0.3} ${G * 0.47} ${W * 0.55} ${G * 0.38}T${W + 20} ${G * 0.36}`, '#0E0D1C', 5), ...Array.from({ length: Math.round(W / 90) }, (_, i) => C(45 + i * 90, G * (0.405 + 0.018 * Math.sin(i * 1.4)), 9, ['#FFD166', '#EF476F', '#06D6A0'][i % 3]))],
  home: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#1E2A3F'], [1, '#33415C']]), 0), R(W * 0.08, G * 0.3, 250, 300, '#0B1530', 10, { stroke: '#8FA3C4', 'stroke-width': 12 }), C(W * 0.08 + 175, G * 0.3 + 85, 38, '#FFE9B8'), LINE(`M${W * 0.08 + 125} ${G * 0.3}v300M${W * 0.08} ${G * 0.3 + 150}h250`, '#8FA3C4', 8),
    R(W * 0.62, G * 0.32, 300, 200, '#7A4B26', 8), R(W * 0.62 + 16, G * 0.32 + 16, 268, 168, '#F2D3A0', 4), P(`M${W * 0.62 + 30} ${G * 0.32 + 170}l80 -90l50 50l40 -34l70 74z`, '#5FAD56'), C(W * 0.62 + 220, G * 0.32 + 58, 20, '#F59E0B'), R(-20, G - 230, W + 40, 260, '#6B2F3A', 60), R(-20, G - 120, W + 40, 200, '#7F3A47', 30)],
  terrace: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#1D4E89'], [0.5, '#5FA8D3'], [0.72, '#FFD9A0'], [1, '#2A1A12']]), 0), ...skyline(W, G, '#7A6A7E', '#FFE3A3', G * 0.2, 160, 9), ...[[0.2, 0.34, '#EF476F'], [0.62, 0.28, '#FFD166'], [0.86, 0.4, '#06D6A0']].flatMap(([x, y, c]) => [P(`M${W * x} ${G * y}l44 52l-44 62l-44 -62z`, c), LINE(`M${W * x} ${G * y + 114}q30 120 -40 240`, '#fff', 2, { opacity: 0.5 })]), R(0, G - 90, W, 120, '#B9785A', 0), ...Array.from({ length: Math.ceil(W / 80) }, (_, i) => R(i * 80 + 4, G - 84, 72, 40, '#A4664A', 3))],
  cafe: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#141A2B'], [0.5, '#2A2233'], [1, '#1A1210']]), 0), ...Array.from({ length: 11 }, (_, i) => Array.from({ length: Math.ceil(W / 170) + 1 }, (_, j) => R(j * 170 - (i % 2 ? 85 : 0), G * 0.2 + i * 62, 162, 54, lit(i * 9 + j) > 0 ? '#4A2F33' : '#432A2E', 4, { opacity: 0.55 }))).flat(),
    R(W * 0.06, G * 0.3, W * 0.4, G * 0.34, '#0B1226', 12, { stroke: '#8A5A33', 'stroke-width': 14 }), ...Array.from({ length: 16 }, (_, i) => C(W * 0.09 + (Math.abs(lit(i)) * W * 0.34), G * 0.33 + Math.abs(lit(i * 5 + 2)) * G * 0.27, 5 + Math.abs(lit(i * 3)) * 12, ['#FFC46B', '#38BDF8', '#F87171', '#FDE68A'][i % 4], { opacity: 0.55 })),
    P(`M${W * 0.62} ${G * 0.42}h110v44a44 44 0 0 1 -44 44h-22a44 44 0 0 1 -44 -44zM${W * 0.62 + 110} ${G * 0.42 + 12}h20a18 18 0 0 1 0 40h-20`, 'none', { stroke: '#FF8A5B', 'stroke-width': 9, 'stroke-linejoin': 'round' }), LINE(`M${W * 0.62 + 34} ${G * 0.4}q-14 -22 0 -40t0 -36M${W * 0.62 + 74} ${G * 0.4}q-14 -22 0 -40t0 -36`, '#FF8A5B', 7), C(W * 0.62 + 55, G * 0.42 + 20, 150, '#FF8A5B', { opacity: 0.09 }),
    ...[0.18, 0.5, 0.86].flatMap((f) => [LINE(`M${W * f} 0V${G * 0.17}`, '#0B0F1A', 5), C(W * f, G * 0.17 + 22, 110, '#FFD27A', { opacity: 0.12 }), P(`M${W * f - 40} ${G * 0.17 + 14}l24 -34h32l24 34z`, '#0B0F1A'), C(W * f, G * 0.17 + 20, 17, '#FFE3A3')])],
  class: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#26352E'], [1, '#3B4A3F']]), 0), R(W * 0.06, G * 0.27, W * 0.88, G * 0.4, '#7A4B26', 10), R(W * 0.06 + 18, G * 0.27 + 18, W * 0.88 - 36, G * 0.4 - 36, '#14352A', 4), R(W * 0.3, G * 0.67, W * 0.4, 14, '#E8D3A2', 4), LINE(`M${W * 0.11} ${G * 0.62}h${W * 0.2}M${W * 0.11} ${G * 0.59}h${W * 0.13}`, '#DDEBDD', 5, { opacity: 0.35 })],
  bank: (b, W, H, G) => [R(0, 0, W, H, b.gradient([[0, '#2B2A26'], [0.5, '#5E5743'], [1, '#26231B']]), 0), P(`M${W * 0.04} ${G * 0.36}L${W / 2} ${G * 0.24}L${W * 0.96} ${G * 0.36}z`, '#B9AE8E'), R(W * 0.05, G * 0.36, W * 0.9, 34, '#9C9173', 0), ...[0.1, 0.28, 0.46, 0.64, 0.82].map((f) => R(W * f, G * 0.36 + 34, W * 0.07, G * 0.6, '#CFC5A6', 4)), ...[0.1, 0.28, 0.46, 0.64, 0.82].map((f) => R(W * f + W * 0.045, G * 0.36 + 34, W * 0.025, G * 0.6, '#9C9173', 2, { opacity: 0.6 }))],
};

/** story_stage: the cast plays the line. Everything lands on its word.
 *  { place: 'shop'|'lane'|'home'|'terrace'|'cafe'|'bank', cast: [{ who, x: 0..1, in, out, from: 'left'|'right' }], moods: [{ who, mood, at }], acts: [{ who, pose, at, item, item_out }],
 *    says: [{ who, text, at, out }], props: [{ thing, x, y (0..1 of the picture), size, at, out, label, path: [[t, x, y], ..] }], look: [{ on: who|'all', at }], walk: [{ who, x, at }], counter: true, dim: 0..1 }
 *  moods: calm happy laugh greedy smug shock dead sad think stern worried · poses: rest show show_left up shrug cheer phone chin stop hold both head pull_left pull_right */
export function storyStage(ctx, p, dur) {
  const b = new Board(ctx, { ...p, backdrop: 'plain', head: undefined, source: undefined }), { W, H } = b, port = b.portrait, G = port ? 1345 : 905, world = b.layer.appendChild(node('g')), T = b.P;
  world.append(...PLACE[p.place || 'lane'](b, W, H, G)); if (p.dim) world.appendChild(R(0, 0, W, H, '#060B16', 0, { opacity: p.dim }));
  const n = p.cast.length, base = port ? [1.12, 0.98, 0.72, 0.56][Math.min(3, n - 1)] : [0.92, 0.88, 0.8, 0.72][Math.min(3, n - 1)], slots = [[0.5], [0.27, 0.73], [0.18, 0.5, 0.82], [0.13, 0.38, 0.63, 0.88]][Math.min(3, n - 1)];
  const behind = world.appendChild(node('g')), crew = p.cast.map((c, i) => { const a = actor(world, c.who), s = base * (c.scale || 1) * a.size; return { ...c, a, s, x: (c.x ?? slots[i]) * W, y: G + 24 - 440 * s, seed: i * 1.37 }; }), by = Object.fromEntries(crew.map((c) => [c.who, c]));
  const need = (who, what) => { if (!by[who]) throw new Error(`${what}: ${who} is not in this shot's cast`); return by[who]; };
  // a hand that would leave the frame is mirrored to the inside
  const inside = (c, pose) => { const q = POSE[pose]; if (!q || !SWAP[pose] || n === 1) return pose; const out = pose.endsWith('left') ? c.x + q[0] * c.s < 60 : c.x + q[2] * c.s > W - 60; return out ? SWAP[pose] : pose; };
  const acts = (p.acts || []).map((q) => ({ ...q, pose: q.pose && inside(need(q.who, 'acts'), q.pose) }));
  crew.forEach((c) => { c.items = acts.filter((q) => q.who === c.who && q.item).map((q) => { const arm = c.a.arms[q.pose.endsWith('left') ? 0 : 1], size = q.size || 150; arm.lift = size * 0.42 + 22; return { ...q, el: thing(arm.item, q.item, 0, 0, size) }; }); });
  // floor: characters stand behind the counter or the dark edge the captions sit on
  const floor = world.appendChild(node('g')); if (!p.counter) floor.append(R(-20, G - 26, W + 40, H, b.gradient([[0, { lane: '#3A2B4A', home: '#4B2A33', terrace: '#8E5E47', cafe: '#3B2A22', class: '#5B4331', bank: '#6E6651', shop: '#3B2414' }[p.place || 'lane']], [1, '#120D0A']]), 0), R(-20, G - 26, W + 40, 8, '#fff', 0, { opacity: 0.12 }));
  if (p.counter) floor.append(R(-20, G - 70, W + 40, H, '#7A4B26', 0), R(-20, G - 70, W + 40, 26, '#C98B4E', 0), R(-20, G - 44, W + 40, 10, '#3B2414', 0), ...Array.from({ length: Math.ceil(W / 180) }, (_, i) => R(i * 180 + 14, G - 14, 152, H, '#6B4020', 6)));
  const shade = b.layer.appendChild(R(0, G - 40, W, H - G + 40, b.gradient([[0, '#050912', 0], [0.18, '#050912', 0.5], [0.6, '#050912', 0.72], [1, '#050912', 0.9]]), 0)), top = b.layer.appendChild(R(0, 0, W, port ? 430 : 230, b.gradient([[0, '#050912', 0.86], [0.6, '#050912', 0.6], [1, '#050912', 0]]), 0));
  const props = (p.props || []).map((q) => { const front = !q.behind, layer = (front ? world : behind).appendChild(node('g')), size = q.size || 190, inner = layer.appendChild(node('g')); thing(inner, q.thing, 0, 0, size); const lab = q.label && b.chip(layer, q.label, { x: 0, y: size * 0.62 + 34, size: q.label_size || 40, color: T[q.color] || T.key }); return { ...q, layer, inner, lab, size }; });
  if (p.head) b.headline(p.head, p.head_at ?? 0.1); if (p.source) { b.sourceLine(p.source); const e = b.layer.lastChild; e.setAttribute('transform', 'translate(0 -30)'); e.setAttribute('fill', '#E2E8F0'); e.setAttribute('stroke', '#050912'); e.setAttribute('stroke-width', 9); e.setAttribute('paint-order', 'stroke'); }
  const says = (p.says || []).map((q, i) => { need(q.who, 'says'); const g = b.layer.appendChild(node('g')), plate = g.appendChild(node('path', { fill: '#FFFDF6', stroke: '#0B1220', 'stroke-width': 4, 'stroke-linejoin': 'round' })), maxW = port ? (n > 1 ? 560 : 760) : 520, tx = b.text(g, q.text, { size: port ? 50 : 42, weight: 700, fill: '#111827', anchor: 'middle', maxW, lines: 3 }), box = tx.getBBox(), next = (p.says || [])[i + 1]; return { ...q, g, plate, tx, w: box.width + 64, h: box.height + 48, dy: -box.y - box.height / 2, out: q.out ?? (next ? next.at : dur + 1) }; });
  const tags = (p.tags || []).map((q) => ({ ...q, chip: b.chip(b.layer, q.label, { x: W / 2, y: (port ? 420 : 270) + (q.row || 0) * 92, size: q.size || 50, color: T[q.color] || T.key, maxW: W - 160 }) }));
  const step = (list, who, key, first, t, len) => { let prev = first, cur = first, at = -9; for (const q of list || []) if (q.who === who && q[key] && t >= q.at - 0.08) { prev = cur; cur = q[key]; at = q.at - 0.08; } return [prev, cur, prog(t, at, len, EASE.move)]; };
  const mix = (A, Z, k) => A.map((v, i) => lerp(v, Z[i], k)), moodOf = (m) => { if (!MOOD[m]) throw new Error(`no such mood: ${m}`); return MOOD[m]; }, reach = n > 1 ? 0.76 : 1, poseOf = (m) => { if (!POSE[m]) throw new Error(`no such pose: ${m}`); return /^(show|hold|stop|shrug)/.test(m) ? POSE[m].map((v, i) => (i % 2 ? v : v * (Math.abs(v) > 160 ? reach : 1))) : POSE[m]; };   // side by side, hands stay on their own half
  const follow = p.look || (n > 1 && n < 4 && !p.props ? (p.says || []).flatMap((q) => [{ on: q.who, at: q.at, zoom: 1.15 }, ...(q.out !== undefined && q.out < dur - 0.8 && !(p.says || []).some((w) => w !== q && Math.abs(w.at - q.out) < 1.2) ? [{ on: 'all', at: q.out }] : [])]) : []);   // no camera written: it leans towards whoever speaks
  const q0 = (q) => q.out - 0.2;
  const cams = [{ on: 'all', at: -9 }, ...follow].map((q) => { if (q.on === 'all') return { at: q.at, z: 1, x: W / 2, y: H / 2 }; const c = need(q.on, 'look'), z = q.zoom || (n > 1 ? 1.28 : 1.12); return { at: q.at, z, x: c.x, y: c.y + 120 * c.s }; });
  let view = { z: 1, ox: 0, oy: 0 }, last = 0;
  const focus = () => {   // the thing in a hand, else the speaker, else the first person: where the next picture opens
    const c = crew.find((w) => w.items.some((q) => +q.el.getAttribute('opacity') > 0.9)) || by[(says.filter((q) => last >= q.at).pop() || {}).who] || crew[0], held = c.items.find((q) => +q.el.getAttribute('opacity') > 0.9), arm = held && c.a.arms[held.pose.endsWith('left') ? 0 : 1], m = arm && /translate\(([-\d.]+) ([-\d.]+)\)/.exec(arm.item.getAttribute('transform'));
    const x = c.now + (m ? m[1] * c.s : 0), y = c.y + (m ? m[2] * c.s : -40 * c.s); return { x: x * view.z + view.ox, y: y * view.z + view.oy };
  };
  return { focus, update(t) {
    last = t; if (b.head) reveal(b.head.g, prog(t, b.head.at, 0.6), 18);
    let i = 0; cams.forEach((q, k) => { if (t >= q.at - 0.1) i = k; });
    const A = cams[Math.max(0, i - 1)], Z = cams[i], k = prog(t, Z.at - 0.1, 0.7, EASE.move), z = lerp(A.z, Z.z, k) * (1 + 0.012 * Math.min(1, t / Math.max(dur, 4))), aim = port ? 0.47 * H : 0.48 * H;
    let ox = W / 2 - lerp(A.x, Z.x, k) * z, oy = lerp(A.z === 1 ? H / 2 : aim, Z.z === 1 ? H / 2 : aim, k) - lerp(A.y, Z.y, k) * z; ox = Math.min(0, Math.max(W - W * z, ox)); oy = Math.min(0, Math.max(H - H * z, oy));
    view = { z, ox, oy };
    world.setAttribute('transform', `translate(${ox.toFixed(2)} ${oy.toFixed(2)}) scale(${z.toFixed(4)})`);
    crew.forEach((c) => {
      const talkNow = says.find((q) => q.who === c.who && t >= q.at && t < Math.min(q.out, q.at + 0.5 + q.text.length * 0.055)), talk = talkNow ? 0.35 + 0.65 * Math.abs(Math.sin((t - talkNow.at) * 11)) : 0;
      const [ma, mz, mk] = step(p.moods, c.who, 'mood', c.mood || 'calm', t, 0.22), [pa, pz, pk] = step(acts, c.who, 'pose', c.pose || 'rest', t, 0.34);
      const mood = mix(moodOf(ma), moodOf(mz), mk), heard = says.find((q) => q.who !== c.who && t >= q.at - 0.1 && t < q.out); if (heard) mood[3] += 9 * Math.sign(by[heard.who].x - c.x) * prog(t, heard.at - 0.1, 0.25) * (1 - prog(t, q0(heard), 0.2));
      c.a.set(t, mood, mix(poseOf(pa), poseOf(pz), pk), talk, c.seed);
      const side = (c.from || (c.x < W / 2 ? 'left' : 'right')) === 'left' ? -1 : 1, away = (c.in !== undefined ? 1 - prog(t, c.in - 0.25, 0.55, EASE.move) : 0) + (c.out !== undefined ? prog(t, c.out - 0.1, 0.55, EASE.exit) : 0), walks = [[-9, c.x], ...(p.walk || []).filter((q) => q.who === c.who).map((q) => [q.at + 0.9, q.x * W])];
      let wx = c.x; (p.walk || []).filter((q) => q.who === c.who).forEach((q) => { wx = lerp(wx, q.x * W, prog(t, q.at, 0.9, EASE.move)); });
      c.now = wx + side * away * (W * 0.75); const moving = (away > 0.01 && away < 0.99) || (p.walk || []).some((q) => q.who === c.who && t > q.at && t < q.at + 0.9), hop = moving ? Math.abs(Math.sin(t * 13)) * 16 : 0, jump = mz === 'shock' && mk < 1 ? Math.sin(mk * Math.PI) * 26 : 0;
      c.a.g.setAttribute('transform', `translate(${c.now.toFixed(2)} ${(c.y - hop - jump).toFixed(2)}) scale(${c.s.toFixed(4)})`);
      c.items.forEach((q) => popIn(q.el, t, q.at, 0, 0)); c.items.forEach((q, m) => { const later = acts.filter((w) => w.who === c.who && w.at > q.at).map((w) => w.at), end = q.item_out ?? (later.length ? Math.min(...later) : dur + 9); if (t >= end) q.el.setAttribute('opacity', 0); });
    });
    props.forEach((q) => { const gone = q.out !== undefined ? 1 - prog(t, q.out - 0.1, 0.25) : 1, px = q.path ? track(q.path.map((w) => [w[0], w[1]]), t) : q.x, py = q.path ? track(q.path.map((w) => [w[0], w[2]]), t) : q.y; popIn(q.inner, t, q.at ?? -9, 0, 0); q.layer.setAttribute('transform', `translate(${(px * W).toFixed(2)} ${(py * G).toFixed(2)})`); q.layer.setAttribute('opacity', (gone * clamp01((t - (q.at ?? -9)) / 0.14)).toFixed(3)); });
    says.forEach((q) => {
      const c = by[q.who], hx = c.now * z + ox, hy = (c.y - 165 * c.s) * z + oy, minY = (port ? (p.head ? 400 : 372) : 236) + q.h / 2, y = Math.max(minY, Math.min(hy - 60 - q.h / 2, G - 520)), x = Math.min(W - 40 - q.w / 2, Math.max(40 + q.w / 2, hx)), l = x - q.w / 2, r = x + q.w / 2, u = y - q.h / 2, d = y + q.h / 2, tail = Math.min(r - 60, Math.max(l + 60, hx + (x > hx ? 34 : -34) * (Math.abs(x - hx) > 20 ? 1 : 0)));
      q.plate.setAttribute('d', `M${l + 26} ${u}H${r - 26}Q${r} ${u} ${r} ${u + 26}V${d - 26}Q${r} ${d} ${r - 26} ${d}H${tail + 26}L${tail} ${d + 40}L${tail - 22} ${d}H${l + 26}Q${l} ${d} ${l} ${d - 26}V${u + 26}Q${l} ${u} ${l + 26} ${u}Z`);
      const ty = y + q.dy; q.tx.setAttribute('transform', `translate(${x.toFixed(1)} ${ty.toFixed(1)})`);
      const on = prog(t, q.at - 0.12, 0.25) * (1 - prog(t, q.out - 0.15, 0.15)); q.g.setAttribute('opacity', on.toFixed(3)); q.g.setAttribute('visibility', on < 0.02 ? 'hidden' : 'visible'); });
    tags.forEach((q) => reveal(q.chip.g, prog(t, q.at - 0.1, 0.3) * (q.out ? 1 - prog(t, q.out - 0.2, 0.2) : 1), 16));
  } };
}

export const castNames = () => Object.keys(CAST);
export { actor, MOOD, POSE };   // for scenes that borrow one character (lesson.js)
export const TEMPLATES = { story_stage: storyStage };
