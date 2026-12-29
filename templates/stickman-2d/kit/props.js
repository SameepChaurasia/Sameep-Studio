// Props, drawn around their grip point (0, 0) in figure units, ink on paper with one flat colour.
// Held props follow a hand; 'garland' and 'helmet' sit on the body. Placard text is optional and comes from the script.
import { el } from './lib/ink.js';
import { INK, PAPER, ACCENT, GOLD } from './presets.js';

const shape = (g, d, fill, w = 1) => el('path', { d, fill, stroke: INK, 'stroke-width': w, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, g);

export const PROPS = {
  file: (g) => { shape(g, 'M-2 -1 L9 -1 L9 13 L-2 13Z', '#d8b46a'); shape(g, 'M-2 -1 L2 -3 L6 -3 L7 -1', '#d8b46a', 0.8); shape(g, 'M0 4 L7 4 M0 7 L6 7', 'none', 0.5); },
  bag_cash: (g) => {
    shape(g, 'M-1 0 Q-6 4 -6 12 Q-6 18 2 18 Q10 18 10 12 Q10 4 5 0Z', '#a8946a');
    shape(g, 'M-2 1 L6 1', 'none', 1.4);
    shape(g, 'M-3 9 L1 6 L4 9 Z', '#7e9a63', 0.6); shape(g, 'M2 8 L6 5 L8 8 Z', '#7e9a63', 0.6);
  },
  gold_bar: (g) => { shape(g, 'M-4 0 L8 0 L10 5 L-6 5Z', GOLD); shape(g, 'M-3 1.4 L6 1.4', 'none', 0.5); },
  letter: (g) => { shape(g, 'M-3 -2 L9 -2 L9 13 L-3 13Z', '#fbf6ea', 0.8); shape(g, 'M-1 2 L7 2 M-1 5 L7 5 M-1 8 L4 8', 'none', 0.45); },   // a letter handed over
  ballot: (g) => { shape(g, 'M-2 -4 L8 -4 L8 4 L-2 4Z', '#efe4cc', 0.8); shape(g, 'M0 0 L2 2 L6 -2', 'none', 0.7); },   // a vote card
  phone: (g) => { shape(g, 'M-1 -6 L3 -6 L3 2 L-1 2Z', '#2b2b2b', 0.8); },
  sapling: (g) => {   // a small potted sapling (a wedding return gift): clay pot, stem, four leaves
    shape(g, 'M-3.5 -2 L3.5 -2 L2.6 4 L-2.6 4Z', '#b5532f', 0.8);
    shape(g, 'M0 -2 L0 -11', 'none', 0.9);
    [[-1, -6, -4.5, -8], [1, -7, 4.5, -9.5], [-0.5, -9.5, -3.5, -12.5], [0.5, -10.5, 3, -13.5]].forEach(([x0, y0, x1, y1]) =>
      shape(g, `M${x0} ${y0} Q${(x0 + x1) / 2} ${y1 - 1.6} ${x1} ${y1} Q${(x0 + x1) / 2 + 0.8} ${y0} ${x0} ${y0}Z`, '#6f8f4e', 0.6));
  },
  placard: (g, text) => {
    shape(g, 'M0 4 L0 -22', 'none', 1.4);
    shape(g, 'M-12 -36 L12 -36 L12 -21 L-12 -21Z', PAPER, 1.1);
    shape(g, 'M-10.5 -34.5 L10.5 -34.5 L10.5 -22.5 L-10.5 -22.5Z', 'none', 0.5).setAttribute('stroke', ACCENT);
    if (text) {
      const t = el('text', { x: 0, y: -26.6, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 700, 'font-size': 4.6, fill: INK }, g);
      t.textContent = text;
    }
  },
  gavel: (g) => { shape(g, 'M0 0 L10 -6', 'none', 1.6); shape(g, 'M7 -11 L14 -7 L12 -3.5 L5 -7.5Z', '#7a4f2c'); },
  garland: (g) => {   // around the neck: a loop of marigold beads
    for (let i = 0; i <= 12; i++) {
      const a = Math.PI * (0.1 + 0.8 * (i / 12));
      el('circle', { cx: (Math.cos(a) * 6.5).toFixed(2), cy: (Math.sin(a) * 11).toFixed(2), r: 1.5, fill: i % 2 ? '#e39b2d' : '#d9701f', stroke: INK, 'stroke-width': 0.4 }, g);
    }
  },
  helmet: (g) => { shape(g, 'M-6 2 Q-5 -7 2 -7 Q8 -6 8 2Z', '#e3b23c'); shape(g, 'M-7 2 L9.5 2', 'none', 1.2); },
  letter: (g) => { shape(g, 'M-1 -2 L9 -2 L9 11 L-1 11Z', PAPER, 0.9); shape(g, 'M1 2 L7 2 M1 4.5 L7 4.5 M1 7 L5 7', 'none', 0.45); },   // resignation letter
  rubber_stamp: (g) => { shape(g, 'M-1.5 -9 a2.4 2.4 0 1 1 4.8 0 L2.4 -5 L-0.6 -5Z', '#7a4f2c', 0.8); shape(g, 'M-3 -5 L5 -5 L5 -2 L-3 -2Z', '#b23a48', 0.8); },
  scooter: (g) => {   // a plain step-through scooter, no badge
    shape(g, 'M-20 16 Q-22 4 -10 2 L4 2 Q6 14 18 14 L22 -4 L26 -4 L24 18 L-16 20Z', '#c8893a');
    shape(g, 'M-12 -1 L4 -1 L4 2 L-12 2Z', '#3b3a38', 0.8);
    shape(g, 'M22 -4 L20 -16 M16 -17 L24 -15', 'none', 1.3);
    [[-13, 20.4], [23, 20.4]].forEach(([x, y]) => { el('circle', { cx: x, cy: y, r: 7, fill: '#2b2b2b', stroke: INK, 'stroke-width': 1 }, g); el('circle', { cx: x, cy: y, r: 2.4, fill: '#bdb8b0' }, g); });
  },
  tractor: (g) => {   // a plain farm tractor, no badge: big rear wheel under the seat, small front wheel
    shape(g, 'M-8 2 L8 2 L8 12 L42 12 L42 -2 L14 -4 L12 2', '#2e3a6e');
    shape(g, 'M14 -4 L42 -2 L42 12 L14 12Z', '#2e3a6e');
    shape(g, 'M-6 -1 L6 -1 L6 2 L-6 2Z', '#3b3a38', 0.8);
    shape(g, 'M30 -4 L30 -14 M27 -14 L34 -16', 'none', 1.3);
    shape(g, 'M18 -14 L24 -14 L24 -4', 'none', 1.4);
    el('circle', { cx: -4, cy: 13.4, r: 14, fill: '#2b2b2b', stroke: INK, 'stroke-width': 1.2 }, g); el('circle', { cx: -4, cy: 13.4, r: 5, fill: '#c8893a' }, g);
    el('circle', { cx: 36, cy: 20.4, r: 7, fill: '#2b2b2b', stroke: INK, 'stroke-width': 1 }, g); el('circle', { cx: 36, cy: 20.4, r: 2.6, fill: '#c8893a' }, g);
  },
  chair: (g) => { shape(g, 'M-9 0 L7 0 M-8 0 L-8 28 M6 0 L6 28 M-8 0 L-9 -28', 'none', 1.3); },
  desk: (g) => { shape(g, 'M0 0 L34 0 L34 3 L0 3Z', '#b88d5a'); shape(g, 'M2 3 L2 36 M32 3 L32 36', 'none', 1.3); shape(g, 'M6 -1 L18 -1 L18 -3 L6 -3Z', PAPER, 0.7); },
};

/** Build one prop group (once); the template moves it with a transform each frame. */
export function makeProp(parent, type, text) {
  if (!PROPS[type]) throw new Error(`unknown prop ${type}`);
  const g = el('g', {}, parent);
  PROPS[type](g, text);
  return g;
}
