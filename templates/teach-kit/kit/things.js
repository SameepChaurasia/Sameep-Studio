// Everyday things drawn once as flat SVG (original art, 100 x 100 units, centred on 0,0): the world the viewer already knows.
import { CURRENCY, node, clamp01 } from './base.js';

const r = (x, y, w, h, fill, rx = 3, extra = {}) => node('rect', { x, y, width: w, height: h, rx, fill, ...extra });
const c = (cx, cy, rad, fill, extra = {}) => node('circle', { cx, cy, r: rad, fill, ...extra });
const p = (d, fill, extra = {}) => node('path', { d, fill, ...extra });
const word = (x, y, size, fill, text, extra = {}) => Object.assign(node('text', { x, y, 'font-size': size, fill, 'font-weight': 800, 'text-anchor': 'middle', 'font-family': "'Inter'", ...extra }), { textContent: text });

const THINGS = {
  shop: () => [r(-46, -14, 92, 58, '#C98B4E', 2), r(-40, -8, 50, 30, '#5B3A20', 2), r(-36, 10, 42, 3, '#E8C48E', 0),
    ...[-33, -22, -11, 0].map((x, i) => r(x, 0, 8, 10, ['#E4572E', '#F3A712', '#5FAD56', '#4D9DE0'][i], 2)), ...[-31, -18, -5].map((x, i) => c(x, 18, 4.5, ['#D7263D', '#F46036', '#7CB518'][i])),
    r(16, -8, 24, 52, '#7A4B26', 2), c(20, 20, 1.8, '#F3D27A'), r(-46, 24, 58, 20, '#A86B36', 1), r(-46, 24, 58, 4, '#E0AF72', 1),
    ...[0, 1, 2, 3, 4, 5, 6, 7].map((i) => p(`M${-50 + i * 12.5} -30h12.5v14a6.25 6.25 0 0 1 -12.5 0z`, i % 2 ? '#FFF6E5' : '#D64545')), r(-44, -46, 88, 17, '#23395B', 3), word(0, -33.5, 11, '#FFE9B8', 'SHOP')],
  mango: () => [p('M-4 -34c18 -8 40 6 38 32c-2 26 -26 38 -44 30c-22 -10 -26 -52 6 -62z', '#F5A623'), p('M10 -30c16 4 24 18 21 34c-2 -16 -10 -26 -21 -34z', '#E8590C', { opacity: 0.55 }), p('M-22 0c-1 10 3 18 9 22', 'none', { stroke: '#FFE08A', 'stroke-width': 5, 'stroke-linecap': 'round' }), p('M-2 -34c0 -6 2 -10 5 -13', 'none', { stroke: '#6B4423', 'stroke-width': 4 }), p('M3 -46c10 -8 22 -6 28 0c-10 7 -20 7 -28 0z', '#4CAF50')],
  seed: () => [p('M-14 6c-2 -16 10 -26 20 -24c12 2 14 20 4 30c-8 8 -22 6 -24 -6z', '#C79A5B'), p('M-6 4c2 -10 8 -16 14 -16', 'none', { stroke: '#8A6232', 'stroke-width': 3, 'stroke-linecap': 'round' })],
  shirt: () => [p('M-18 -40l-28 14l9 22l12 -5v49h50v-49l12 5l9 -22l-28 -14c-4 9 -32 9 -36 0z', '#3E7CB1'), p('M-18 -40c4 9 32 9 36 0l-5 -2c-5 6 -21 6 -26 0z', '#2A567D'), ...[-16, -2, 12].map((y) => c(0, y, 1.8, '#E8F1F8')), p('M-25 6h50v9h-50z', '#fff', { opacity: 0.14 })],
  tag: () => [p('M-40 -8l20 -20h56a6 6 0 0 1 6 6v44a6 6 0 0 1 -6 6h-56l-20 -20z', '#FFE9B8'), c(-26, 0, 5, '#7A4B26')],
  ticket: () => [p('M-46 -24h92v14a10 10 0 0 0 0 20v14h-92v-14a10 10 0 0 0 0 -20z', '#F3A712'), p('M18 -24v48', 'none', { stroke: '#8A5A00', 'stroke-width': 2.5, 'stroke-dasharray': '4 5' }), word(-13, 0, 15, '#4A2F00', 'MOVIE'), word(-13, 14, 9, '#6B4500', 'SAT 6 PM'), word(30, 4, 11, '#4A2F00', 'A7')],
  house: () => [r(-34, -6, 68, 48, '#F2D3A0', 2), p('M-44 -4l44 -36l44 36z', '#B5442E'), r(-8, 14, 18, 28, '#7A4B26', 2), r(-26, 6, 13, 13, '#6FB1D6', 2), r(16, 6, 13, 13, '#6FB1D6', 2), r(18, -38, 9, 18, '#8C3322', 1)],
  key: () => [c(-22, 0, 17, 'none', { stroke: '#F3C13A', 'stroke-width': 9 }), r(-6, -4.5, 48, 9, '#F3C13A', 2), r(24, 2, 7, 14, '#F3C13A', 1), r(35, 2, 7, 11, '#F3C13A', 1)],
  phone: () => [r(-24, -46, 48, 92, '#0B1220', 9, { stroke: '#94A3B8', 'stroke-width': 3 }), r(-19, -36, 38, 68, '#16213A', 3), p('M-15 14l9 -12l8 8l14 -24', 'none', { stroke: '#34D399', 'stroke-width': 4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }), r(-15, 20, 30, 9, '#10B981', 3)],
  coin: () => [c(0, 0, 38, '#D99A1C'), c(0, -3, 37, '#F7C948'), c(0, -3, 29, 'none', { stroke: '#C98A12', 'stroke-width': 3 }), word(0, 12, 42, '#8A5A00', CURRENCY)],
  tomato: () => [p('M0 -22c26 -10 44 8 40 30c-4 22 -22 32 -40 32s-36 -10 -40 -32c-4 -22 14 -40 40 -30z', '#E23D28'), p('M-24 0c-2 10 2 18 8 22', 'none', { stroke: '#FF9B85', 'stroke-width': 5, 'stroke-linecap': 'round' }), p('M0 -22l-18 -6l10 -4l-4 -10l12 8l12 -8l-4 10l10 4z', '#3F9142')],
  umbrella: () => [p('M-46 2a46 42 0 0 1 92 0c-8 -7 -16 -7 -23 0c-7 -7 -16 -7 -23 0c-7 -7 -16 -7 -23 0c-7 -7 -15 -7 -23 0z', '#4D9DE0'), p('M0 -42v72a8 8 0 0 1 -16 0', 'none', { stroke: '#E2E8F0', 'stroke-width': 5, 'stroke-linecap': 'round' })],
  bat: () => [p('M-6 -14h14v52a7 7 0 0 1 -14 0z', '#E7BE86', { transform: 'rotate(28)' }), r(-1.5, -46, 5, 34, '#A4452C', 2, { transform: 'rotate(28)' }), c(30, 26, 11, '#C22F2F'), p('M22 20c6 4 10 10 10 16', 'none', { stroke: '#fff', 'stroke-width': 2, 'stroke-dasharray': '2 3' })],
  bank: () => [p('M-46 -14l46 -28l46 28z', '#E2E8F0'), r(-42, -14, 84, 7, '#94A3B8', 1), ...[-34, -14, 6, 26].map((x) => r(x, -6, 9, 38, '#CBD5E1', 1)), r(-46, 33, 92, 9, '#94A3B8', 1), c(0, -24, 6, '#F3C13A')],
  globe: () => [c(0, 0, 42, '#2F7FC1'), p('M-30 -20c10 -14 24 -12 28 -4c3 8 -8 10 -6 18c1 8 -14 6 -18 -2c-2 -5 -8 -6 -4 -12zM8 4c10 -6 24 0 22 10c-2 10 -14 18 -20 14c-6 -6 -10 -18 -2 -24zM14 -32c8 2 14 8 16 14c-8 2 -18 -4 -16 -14z', '#6CC24A'), c(0, 0, 42, 'none', { stroke: '#9BD0F5', 'stroke-width': 3, opacity: 0.6 })],
  bus: () => [r(-46, -26, 92, 54, '#D64545', 8), r(-46, 8, 92, 6, '#FFF6E5', 0), ...[-38, -20, -2].map((x) => r(x, -18, 15, 18, '#BFE3F7', 3)), r(17, -18, 25, 40, '#7F1D1D', 3), r(20, -15, 8, 34, '#BFE3F7', 2), r(31, -15, 8, 34, '#BFE3F7', 2), c(-26, 30, 9, '#1C1410'), c(-26, 30, 4, '#94A3B8'), c(26, 30, 9, '#1C1410'), c(26, 30, 4, '#94A3B8'), word(-12, 24, 9, '#FFF6E5', 'CITY BUS')],
  box: () => [p('M-38 -16l38 -18l38 18v36l-38 20l-38 -20z', '#C98B4E'), p('M-38 -16l38 18l38 -18l-38 -18z', '#E0AF72'), p('M0 2v38', 'none', { stroke: '#8A5A2B', 'stroke-width': 3 }), p('M-19 -25l38 18v12l-9 -4', 'none', { stroke: '#F6E3C5', 'stroke-width': 6 })],
  doc: () => [p('M-34 -46h48l22 22v70h-70z', '#F8FAFC'), p('M14 -46l22 22h-22z', '#CBD5E1'), ...[-14, -2, 10, 22, 34].map((y, i) => r(-24, y, i % 2 ? 36 : 48, 5, '#94A3B8', 2)), r(-24, -34, 26, 8, '#2563EB', 2)],
  receipt: () => [p('M-32 -46h64v84l-8 8l-8 -8l-8 8l-8 -8l-8 8l-8 -8l-8 8l-8 -8z', '#FFF7E0'), word(0, -28, 13, '#7A4B26', 'BANK'), word(0, -14, 13, '#7A4B26', 'RECEIPT'), ...[-4, 8, 20].map((y) => r(-22, y, 44, 4, '#C9B48A', 2)), c(14, 30, 9, 'none', { stroke: '#B91C1C', 'stroke-width': 3 })],
  token: () => [c(0, 0, 40, '#B7791F'), c(0, -2, 39, '#E9B949'), c(0, -2, 31, 'none', { stroke: '#8A5A00', 'stroke-width': 3 }), word(0, 14, 46, '#6B4500', '7')],
  suitcase: () => [r(-44, -24, 88, 60, '#7C3F1D', 9), r(-44, -4, 88, 7, '#5B2C12', 0), r(-16, -40, 32, 20, 'none', 6, { stroke: '#5B2C12', 'stroke-width': 7 }), r(-32, -24, 9, 60, '#A85A2C', 0), r(23, -24, 9, 60, '#A85A2C', 0), r(-7, -6, 14, 12, '#E9B949', 2)],
  bag: () => [p('M-16 -24c-34 22 -34 66 16 66s50 -44 16 -66z', '#C79A5B'), p('M-20 -40c8 8 32 8 40 0l-6 16h-28z', '#A87B3F'), r(-18, -28, 36, 8, '#7A4B26', 3), word(0, 24, 34, '#5B3A12', CURRENCY)],
  report: () => [r(-36, -46, 72, 92, '#FFF7E0', 5, { stroke: '#C9B48A', 'stroke-width': 3 }), word(0, -26, 13, '#7A4B26', 'REPORT'), ...[-14, -2, 10].map((y) => r(-26, y, 52, 4, '#D8C69C', 2)), word(0, 38, 26, '#15803D', '90')],
  news: () => [r(-46, -36, 92, 72, '#ECE7DA', 3), word(0, -18, 14, '#1F2937', 'MORNING NEWS'), r(-38, -10, 34, 38, '#9CA3AF', 2), ...[-8, 2, 12, 22].map((y) => r(4, y, 34, 4, '#6B7280', 1))],
  jar: () => [r(-26, -28, 52, 66, '#E8A317', 10), r(-28, -42, 56, 15, '#3B2414', 4), r(-19, -18, 8, 46, '#fff', 4, { opacity: 0.35 })],
  pen: () => [p('M-8 -44h16v64l-8 22l-8 -22z', '#2563EB'), p('M-8 20h16l-8 22z', '#F2D3A0'), p('M-3 34h6l-3 8z', '#111827'), r(-8, -44, 16, 12, '#EF4444', 4)],
  scooter: () => [c(-28, 28, 13, '#1C1410'), c(-28, 28, 6, '#94A3B8'), c(30, 28, 13, '#1C1410'), c(30, 28, 6, '#94A3B8'), p('M-42 18c0 -20 10 -26 28 -26h16l6 18h14l10 -44h10l8 44c-2 6 -8 8 -14 8h-60c-8 0 -14 4 -18 0z', '#0EA5E9'), r(-38, -18, 36, 10, '#1F2937', 5), p('M30 -34h-16', 'none', { stroke: '#1F2937', 'stroke-width': 6, 'stroke-linecap': 'round' }), c(38, -14, 6, '#FDE68A')],
  kite: () => [p('M0 -44l34 38l-34 46l-34 -46z', '#EF476F'), p('M0 -44v84M-34 -6h68', 'none', { stroke: '#7F1D3A', 'stroke-width': 3 }), p('M0 40q14 8 4 14', 'none', { stroke: '#FFD166', 'stroke-width': 5 })],
  sweets: () => [r(-42, -16, 84, 46, '#E64980', 5), r(-42, -16, 84, 10, '#C2255C', 2), ...[-26, -2, 22].map((x) => c(x, -20, 14, '#F59F00')), ...[-26, -2, 22].map((x) => c(x - 4, -25, 3, '#FFE8A3'))],
  lens: () => [c(-8, -8, 27, '#BFE3F7', { stroke: '#94A3B8', 'stroke-width': 8, 'fill-opacity': 0.45 }), p('M13 13l26 26', 'none', { stroke: '#7A4B26', 'stroke-width': 12, 'stroke-linecap': 'round' })],
};

/** A thing at (x, y), `size` px wide. */
export function thing(parent, name, x, y, size) {
  if (!THINGS[name]) throw new Error(`no such thing: ${name} (have ${Object.keys(THINGS).join(', ')})`);
  const outer = parent.appendChild(node('g')), g = outer.appendChild(node('g', { transform: `translate(${x} ${y}) scale(${size / 100})` }, THINGS[name]()));
  outer.inner = g;
  return outer;
}
export const thingNames = () => Object.keys(THINGS);

const SKIN = ['#C68642', '#8D5524', '#E0AC69', '#A66A38', '#D59B63'], SHIRT = ['#4D9DE0', '#E4572E', '#5FAD56', '#9B5DE5', '#F3A712'], HAIR = ['#1C1410', '#2B1B12', '#120E0C'];
/** A person from the chest up (generic, no likeness). i picks the look; the right arm can be raised with raise(k). */
export function person(parent, i, x, y, size) {
  const skin = SKIN[i % 5], shirt = SHIRT[(i * 3 + 1) % 5], hair = HAIR[i % 3], s = size / 100;
  const outer = parent.appendChild(node('g')), g = outer.appendChild(node('g', { transform: `translate(${x} ${y}) scale(${s})` }));
  const arm = g.appendChild(node('g', {}, p('M24 24c8 -8 12 -24 14 -40', 'none', { stroke: shirt, 'stroke-width': 12, 'stroke-linecap': 'round' }), c(38.5, -22, 7, skin)));
  g.append(p('M-34 50c0 -26 14 -34 34 -34s34 8 34 34z', shirt), p('M-8 14h16v8c-4 5 -12 5 -16 0z', skin), c(0, -4, 20, skin));
  if (i % 3 === 1) g.append(p('M-22 -2c-4 -30 48 -30 44 0c4 12 2 22 -2 28c-4 -10 -4 -24 -6 -30c-10 0 -22 -4 -28 -8c0 10 -2 28 -6 38c-4 -6 -6 -16 -2 -28z', hair));
  else g.append(p('M-20 -6c-2 -26 42 -26 40 0c-3 -6 -6 -10 -8 -11c-8 3 -20 2 -26 -1c-3 2 -5 6 -6 12z', hair));
  if (i % 5 === 3) g.append(p('M-9 5c3 -3 6 -3 9 -1c3 -2 6 -2 9 1c-4 4 -14 4 -18 0z', hair));
  g.append(c(-7, -4, 2.3, '#1C1410'), c(7, -4, 2.3, '#1C1410'));
  outer.raise = (k) => { arm.setAttribute('transform', `rotate(${(110 * (1 - k)).toFixed(1)} 26 30)`); arm.setAttribute('opacity', clamp01(k * 4)); };
  outer.raise(0);
  return outer;
}
