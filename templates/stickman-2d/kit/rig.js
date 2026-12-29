// The figure rig: one character drawn in line-art figure space (≈95 units tall, feet on y = 120, facing +x, hip above
// x = 40) with the lib's open double-stroke limbs and shoe wedges, plus a trait layer (hair, moustache, beard, glasses,
// caps, bindi/tilak, chain, stole, outfits) and a face that blinks and talks. Head parts are plain path data so the
// same head can be drawn on a 2D canvas (photo-card fallback, family-tree nodes) with drawHead().
import { el, limb, solid, shoe, hang } from './lib/ink.js';
import { resolvePreset, SKIN, INK, PAPER, GOLD } from './presets.js';

export const REST_HIP = 73.2;   // walk preset: ankleY − 0.983 × (thigh + shin)
const UPPER = 15, FORE = 13;     // arm bones (≈0.44 × height with the hand)
const f2 = (n) => n.toFixed(2);
const P = (x, y) => `${f2(x)} ${f2(y)}`;

/** Head trait paths around head centre (cx, cy), radii (rx, ry). Order = draw order. */
export function headParts(pr, cx, cy, { mouth = 0, blink = 0 } = {}) {
  const rx = 5.6, ry = 6.6, hc = pr.hairColor || INK, skin = SKIN[pr.skin] || pr.skin || SKIN.wheat;
  const at = (deg, kx = 1, ky = 1) => { const r = (deg * Math.PI) / 180; return [cx + rx * kx * Math.cos(r), cy + ry * ky * Math.sin(r)]; };
  const parts = [];
  const add = (d, fill, stroke = null, w = 0) => parts.push({ d, fill, stroke, w });
  // bun sits behind the head
  if (pr.hair === 'bun') add(`M${P(cx - rx * 1.55, cy - ry * 0.25)} a2.9 2.9 0 1 0 0.01 0Z`, hc, INK, 0.9);
  // shoulder-length hair falls behind the head to the collar
  if (pr.hair === 'shoulder') add(`M${P(cx - rx * 0.2, cy - ry * 1.1)} Q${P(cx - rx * 1.5, cy - ry * 0.9)} ${P(cx - rx * 1.45, cy + ry * 0.6)} L${P(cx - rx * 1.25, cy + ry * 1.45)} L${P(cx - rx * 0.35, cy + ry * 1.2)} Q${P(cx - rx * 0.7, cy + ry * 0.2)} ${P(cx - rx * 0.2, cy - ry * 1.1)}Z`, hc, INK, 0.7);
  // head with a small nose at the front
  const [tx, ty] = at(-90), [ux, uy] = at(-18), [lx, ly] = at(28);
  add(`M${P(tx, ty)} A${rx} ${ry} 0 0 1 ${P(ux, uy)} L${P(cx + rx + 1.3, cy + 1.3)} L${P(lx, ly)} A${rx} ${ry} 0 1 1 ${P(tx, ty)}Z`, skin, INK, 1.2);
  add(`M${P(cx - 0.6, cy - 0.4)} q-1.6 1.2 -0.2 2.6`, null, INK, 0.8);   // ear
  // hair
  const hair = {
    short: `M${P(cx + rx * 0.9, cy - ry * 0.5)} Q${P(cx + rx * 0.6, cy - ry * 1.28)} ${P(cx - rx * 0.1, cy - ry * 1.14)} Q${P(cx - rx * 1.2, cy - ry * 0.95)} ${P(cx - rx * 1.05, cy + ry * 0.3)} L${P(cx - rx * 0.62, cy + ry * 0.26)} Q${P(cx - rx * 0.5, cy - ry * 0.52)} ${P(cx + rx * 0.9, cy - ry * 0.5)}Z`,
    swept: `M${P(cx + rx * 0.95, cy - ry * 0.55)} Q${P(cx + rx * 0.8, cy - ry * 1.45)} ${P(cx - rx * 0.2, cy - ry * 1.32)} Q${P(cx - rx * 1.3, cy - ry * 1.05)} ${P(cx - rx * 1.08, cy + ry * 0.32)} L${P(cx - rx * 0.62, cy + ry * 0.26)} Q${P(cx - rx * 0.45, cy - ry * 0.62)} ${P(cx + rx * 0.95, cy - ry * 0.55)}Z`,
    side: `M${P(cx + rx * 1.02, cy - ry * 0.42)} Q${P(cx + rx * 1.0, cy - ry * 1.2)} ${P(cx + rx * 0.1, cy - ry * 1.22)} Q${P(cx - rx * 1.22, cy - ry * 1.0)} ${P(cx - rx * 1.06, cy + ry * 0.3)} L${P(cx - rx * 0.62, cy + ry * 0.26)} Q${P(cx - rx * 0.3, cy - ry * 0.7)} ${P(cx + rx * 1.02, cy - ry * 0.42)}Z`,
    thick: `M${P(cx + rx * 1.0, cy - ry * 0.45)} Q${P(cx + rx * 0.95, cy - ry * 1.42)} ${P(cx - rx * 0.1, cy - ry * 1.36)} Q${P(cx - rx * 1.45, cy - ry * 1.15)} ${P(cx - rx * 1.15, cy + ry * 0.45)} L${P(cx - rx * 0.6, cy + ry * 0.3)} Q${P(cx - rx * 0.35, cy - ry * 0.62)} ${P(cx + rx * 1.0, cy - ry * 0.45)}Z`,
    bald: `M${P(cx - rx * 0.25, cy - ry * 0.62)} Q${P(cx - rx * 1.2, cy - ry * 0.55)} ${P(cx - rx * 1.04, cy + ry * 0.36)} L${P(cx - rx * 0.66, cy + ry * 0.28)} Q${P(cx - rx * 0.8, cy - ry * 0.28)} ${P(cx - rx * 0.25, cy - ry * 0.62)}Z`,
    shoulder: `M${P(cx + rx * 0.95, cy - ry * 0.45)} Q${P(cx + rx * 0.75, cy - ry * 1.3)} ${P(cx - rx * 0.1, cy - ry * 1.18)} Q${P(cx - rx * 1.2, cy - ry * 0.95)} ${P(cx - rx * 1.1, cy + ry * 0.5)} L${P(cx - rx * 0.62, cy + ry * 0.3)} Q${P(cx - rx * 0.45, cy - ry * 0.6)} ${P(cx + rx * 0.95, cy - ry * 0.45)}Z`,
    bun: `M${P(cx + rx * 0.95, cy - ry * 0.45)} Q${P(cx + rx * 0.7, cy - ry * 1.25)} ${P(cx - rx * 0.1, cy - ry * 1.15)} Q${P(cx - rx * 1.25, cy - ry * 0.95)} ${P(cx - rx * 1.1, cy + ry * 0.55)} L${P(cx - rx * 0.62, cy + ry * 0.3)} Q${P(cx - rx * 0.45, cy - ry * 0.55)} ${P(cx + rx * 0.95, cy - ry * 0.45)}Z`,
  };
  if (pr.hair && hair[pr.hair]) add(hair[pr.hair], hc, INK, 0.7);
  // face: eye (blinks), brow, mouth (opens with the voice)
  const ex = cx + 2.9, ey = cy - 0.9;
  add(`M${P(ex - 0.62, ey)} a0.62 ${f2(Math.max(0.12, 0.78 * (1 - blink)))} 0 1 0 1.24 0 a0.62 ${f2(Math.max(0.12, 0.78 * (1 - blink)))} 0 1 0 -1.24 0Z`, INK);
  add(`M${P(ex - 1.1, ey - 1.9)} q1.2 -0.6 2.3 -0.1`, null, pr.hair === 'bald' ? INK : hc === '#e8e4da' || hc === '#cfcbc4' ? '#7d776e' : INK, 0.75);
  if (pr.bindi) add(`M${P(cx + rx * 0.86, cy - ry * 0.46)} a0.65 0.65 0 1 0 0.01 0Z`, '#b3202a');
  if (pr.tilak) add(`M${P(cx + rx * 0.84, cy - ry * 0.62)} l0.15 1.6`, null, '#b3202a', 0.9);
  if (pr.beard) add(`M${P(cx - rx * 0.35, cy + ry * 0.2)} Q${P(cx - rx * 0.15, cy + ry * 1.12)} ${P(cx + rx * 0.66, cy + ry * 1.04)} L${P(cx + rx * 1.0, cy + ry * 0.64)} Q${P(cx + rx * 0.4, cy + ry * 0.82)} ${P(cx - rx * 0.05, cy + ry * 0.28)}Z`, pr.beardColor || hc);
  const mx = cx + 4.0, my = cy + 3.7;
  if (mouth > 0.05) add(`M${P(mx - 0.95, my)} a0.95 ${f2(0.25 + 1.25 * mouth)} 0 1 0 1.9 0 a0.95 ${f2(0.25 + 1.25 * mouth)} 0 1 0 -1.9 0Z`, '#5a2620', INK, 0.5);
  else add(`M${P(mx - 0.9, my)} q0.9 0.35 1.7 -0.15`, null, INK, 0.8);
  if (pr.moustache === 'thick') add(`M${P(cx + rx * 0.5, cy + ry * 0.36)} Q${P(cx + rx * 0.86, cy + ry * 0.2)} ${P(cx + rx * 1.17, cy + ry * 0.42)} Q${P(cx + rx * 0.98, cy + ry * 0.62)} ${P(cx + rx * 0.46, cy + ry * 0.54)}Z`, pr.beardColor || hc);
  if (pr.moustache === 'thin') add(`M${P(cx + rx * 0.6, cy + ry * 0.42)} Q${P(cx + rx * 0.9, cy + ry * 0.3)} ${P(cx + rx * 1.12, cy + ry * 0.44)} Q${P(cx + rx * 0.9, cy + ry * 0.5)} ${P(cx + rx * 0.58, cy + ry * 0.5)}Z`, pr.beardColor || hc);
  if (pr.glasses) {
    const gy = pr.glasses === 'round' ? 1.7 : 1.5;   // 'round': early-1900s round wire frames
    add(`M${P(ex - 1.7, ey)} a1.7 ${gy} 0 1 0 3.4 0 a1.7 ${gy} 0 1 0 -3.4 0Z`, 'rgba(255,255,255,0.12)', pr.glassesColor || INK, 0.7);
    add(`M${P(ex - 1.7, ey - 0.2)} L${P(cx - 0.4, cy - 0.6)}`, null, pr.glassesColor || INK, 0.6);
  }
  // caps
  if (pr.cap === 'police') {
    add(`M${P(cx - rx * 1.05, cy - ry * 0.5)} L${P(cx - rx * 0.95, cy - ry * 1.25)} L${P(cx + rx * 0.85, cy - ry * 1.3)} L${P(cx + rx * 0.95, cy - ry * 0.55)}Z`, '#b9a06a', INK, 0.8);
    add(`M${P(cx - rx * 1.05, cy - ry * 0.5)} L${P(cx + rx * 0.95, cy - ry * 0.55)} L${P(cx + rx * 1.7, cy - ry * 0.36)}`, null, INK, 1.4);
  }
  if (pr.cap === 'helmet') {
    add(`M${P(cx - rx * 1.2, cy - ry * 0.32)} Q${P(cx - rx * 0.9, cy - ry * 1.75)} ${P(cx + rx * 0.4, cy - ry * 1.5)} Q${P(cx + rx * 1.15, cy - ry * 1.15)} ${P(cx + rx * 1.15, cy - ry * 0.4)}Z`, '#e3b23c', INK, 0.9);
    add(`M${P(cx - rx * 1.35, cy - ry * 0.32)} L${P(cx + rx * 1.55, cy - ry * 0.4)}`, null, INK, 1.3);
  }
  if (pr.cap === 'turban') {   // early-1900s South Indian wrapped turban (pagdi): a rounded crown with two wrap lines
    add(`M${P(cx - rx * 1.12, cy - ry * 0.28)} Q${P(cx - rx * 1.3, cy - ry * 1.55)} ${P(cx + rx * 0.1, cy - ry * 1.62)} Q${P(cx + rx * 1.2, cy - ry * 1.5)} ${P(cx + rx * 1.02, cy - ry * 0.52)}Z`, pr.capColor || '#f3ead6', INK, 0.9);
    add(`M${P(cx - rx * 1.15, cy - ry * 0.75)} Q${P(cx, cy - ry * 1.05)} ${P(cx + rx * 1.05, cy - ry * 0.9)} M${P(cx - rx * 1.0, cy - ry * 1.18)} Q${P(cx + rx * 0.1, cy - ry * 1.42)} ${P(cx + rx * 0.95, cy - ry * 1.25)}`, null, INK, 0.5);
  }
  if (pr.cap === 'gandhi') add(`M${P(cx - rx * 1.05, cy - ry * 0.48)} L${P(cx + rx * 0.98, cy - ry * 0.6)} L${P(cx + rx * 0.55, cy - ry * 1.2)} L${P(cx - rx * 0.75, cy - ry * 1.12)}Z`, PAPER, INK, 0.8);
  return parts;
}

/** Draw a preset's head on a canvas 2D context (photo-card fallback, family-tree nodes): `size` px tall for the head. */
export function drawHead(g, preset, x, y, size) {
  const pr = resolvePreset(preset), s = size / 20;
  g.save(); g.translate(x, y); g.scale(s, s); g.translate(-42, -31);
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const part of headParts(pr, 42, 31)) {
    const path = new Path2D(part.d);
    if (part.fill) { g.fillStyle = part.fill; g.fill(path); }
    if (part.stroke) { g.strokeStyle = part.stroke; g.lineWidth = part.w; g.stroke(path); }
  }
  g.restore();
}

/** Garment and accessory paths for the body, from the solved skeleton. */
function bodyParts(pr, k) {
  const { sh, hip, hemFront, hemBack, sitting } = k;   // sh: shoulder centre; hemFront/hemBack: x at the hem line
  const top = pr.top || PAPER, w = 6.2 * (pr.build || 1), sy = sh[1] + 1;
  const parts = [];
  const add = (d, fill, stroke = INK, wd = 1.2) => parts.push({ d, fill, stroke, w: wd });
  const waistY = hip[1] - 1;
  const len = { shirt: 2, shirt_tie: 2, police: 2, vest: 2, safari: 7, suit: 8, kurta: 21, robe: 44, saree: 44 }[pr.outfit] ?? 2;
  const hemY = sitting ? Math.min(hip[1] + 4, hip[1] + len) : Math.min(116.5, hip[1] + len);
  const flare = Math.min(1, len / 20);
  const fx = Math.max(sh[0] + w - 0.5, hemFront + 2.6 * flare), bx = Math.min(sh[0] - w + 0.5, hemBack - 2.6 * flare);
  const torso = `M${P(sh[0] - w, sy)} Q${P(sh[0], sy - 2.2)} ${P(sh[0] + w, sy)} L${P(sh[0] + w - 0.6, waistY)} L${P(len > 3 ? fx : sh[0] + w - 0.4, hemY)} L${P(len > 3 ? bx : sh[0] - w + 0.6, hemY + 0.6)} L${P(sh[0] - w + 0.4, waistY)}Z`;
  if (pr.outfit === 'saree') {
    add(`M${P(sh[0] - w, sy)} Q${P(sh[0], sy - 2.2)} ${P(sh[0] + w, sy)} L${P(sh[0] + w - 0.8, waistY - 4)} L${P(sh[0] - w + 0.8, waistY - 4)}Z`, top);
    add(`M${P(sh[0] - w + 0.8, waistY - 4)} L${P(sh[0] + w - 0.6, waistY - 4)} L${P(fx, hemY)} L${P(bx, hemY + 0.6)}Z`, pr.bottom || top);
    add(`M${P(bx + 0.5, hemY - 1.6)} L${P(fx - 0.5, hemY - 2)}`, null, pr.trim || GOLD, 1.6);   // border
    add(`M${P(sh[0] - w - 0.4, sy + 0.5)} L${P(sh[0] + w - 0.2, waistY - 3)} L${P(sh[0] + w - 2.2, waistY + 1)} L${P(sh[0] - w - 2.4, hip[1] + 6)}Z`, pr.bottom || top);   // pallu over the shoulder
    add(`M${P(sh[0] - w - 0.2, sy + 1.8)} L${P(sh[0] + w - 1.2, waistY - 1.6)}`, null, pr.trim || GOLD, 1.3);
    return parts;
  }
  add(torso, top);
  if (sitting && len > 3) add(`M${P(hip[0], hip[1] - 2)} L${P(k.knee[0] + 1, k.knee[1] - 2.6)} L${P(k.knee[0] + 1, k.knee[1] + 2.4)} L${P(hip[0], hip[1] + 3)}Z`, top);   // lap
  const belt = () => add(`M${P(sh[0] - w + 0.4, waistY)} L${P(sh[0] + w - 0.6, waistY)}`, null, '#4a3524', 1.6);
  if (['shirt', 'shirt_tie', 'police', 'vest', 'safari'].includes(pr.outfit)) belt();
  if (pr.outfit === 'shirt_tie' || pr.outfit === 'suit') {
    add(`M${P(sh[0] + w - 2.2, sy + 0.4)} l1.3 0 l0.5 11 l-1.2 1.8 l-1.1 -1.8Z`, pr.trim || '#5b2a2a', INK, 0.6);
  }
  if (pr.outfit === 'suit') add(`M${P(sh[0] + w - 3.4, sy)} L${P(sh[0] + w - 0.8, sy + 9)} L${P(sh[0] + w - 0.6, waistY + 6)}`, null, INK, 0.8);
  if (pr.outfit === 'safari') {
    add(`M${P(sh[0] + w - 3.6, sy + 6)} l3 0 l0 3.2 l-3 0Z`, null, INK, 0.7);
    add(`M${P(sh[0] + w - 3.6, waistY - 7)} l3 0 l0 3.4 l-3 0Z`, null, INK, 0.7);
  }
  if (pr.outfit === 'police') add(`M${P(sh[0] - w + 0.6, sy + 0.2)} l3.4 -0.4`, null, '#6b5a2e', 1.4);
  if (pr.outfit === 'vest') add(`M${P(sh[0] - w + 0.6, sy + 4)} L${P(sh[0] + w - 0.8, sy + 4)} M${P(sh[0] - w + 0.5, sy + 12)} L${P(sh[0] + w - 0.7, sy + 12)}`, null, pr.trim || '#e0702a', 2.2);
  if (pr.outfit === 'robe') add(`M${P(sh[0] + w - 2.6, sy - 0.2)} l0.6 4.6 m0.9 -4.6 l0.5 4.4`, null, pr.trim || '#f6f3ec', 1.4);
  if (pr.outfit === 'kurta') add(`M${P(sh[0] + w - 2.3, sy - 0.4)} l0.4 7`, null, INK, 0.6);   // placket
  if (pr.stole) add(`M${P(sh[0] - w + 0.4, sy - 0.6)} Q${P(sh[0] + 1, sy - 1.8)} ${P(sh[0] + w - 1.2, sy + 0.2)} L${P(sh[0] + w - 1.6, hip[1] + 6)} L${P(sh[0] + w - 3.9, hip[1] + 6)} L${P(sh[0] + w - 3.6, sy + 2.6)}Z`, pr.stole, INK, 0.8);
  if (pr.towel) add(`M${P(sh[0] - w + 0.3, sy - 0.4)} Q${P(sh[0], sy - 2)} ${P(sh[0] + w - 1, sy)} l-0.6 3 Q${P(sh[0], sy + 1)} ${P(sh[0] - w + 1, sy + 3)}Z`, '#e8e2d2', INK, 0.7);
  if (pr.chain) add(`M${P(sh[0] - 1.8, sy - 0.8)} Q${P(sh[0] + 1.6, sy + 5.4)} ${P(sh[0] + w - 1.6, sy - 0.2)}`, null, GOLD, 0.9);
  return parts;
}

/** A character: build once in `parent`, then draw(state) every frame. */
export function figure(parent, presetSpec) {
  const pr = resolvePreset(presetSpec);
  const g = el('g', {}, parent);
  const upperBack = el('g', {}, g), legsG = el('g', {}, g), upperFront = el('g', {}, g);
  const skin = SKIN[pr.skin] || pr.skin || SKIN.wheat, sleeve = pr.top || PAPER;
  const longCover = pr.outfit === 'robe' || pr.outfit === 'saree';
  const armBack = solid(limb(upperBack, 3.7, 1.2), sleeve), handBack = el('path', { fill: skin, stroke: INK, 'stroke-width': 0.9 }, upperBack);
  const legs = [0, 1].map(() => solid(limb(legsG, 4.6, 1.2), pr.bottom || INK));
  const shoes = [0, 1].map(() => el('path', { fill: INK }, legsG));
  const pool = (parentG) => { const nodes = []; return (parts) => {
    parts.forEach((pt, i) => {
      const n = nodes[i] || (nodes[i] = el('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, parentG));
      n.setAttribute('d', pt.d); n.setAttribute('fill', pt.fill || 'none');
      n.setAttribute('stroke', pt.stroke || 'none'); n.setAttribute('stroke-width', pt.w || 0); n.style.display = '';
    });
    for (let i = parts.length; i < nodes.length; i++) nodes[i].style.display = 'none';
  }; };
  const drawBody = pool(upperFront);
  const neck = el('path', { fill: skin, stroke: INK, 'stroke-width': 1 }, upperFront);
  const drawHeadParts = pool(upperFront);
  const armBackFront = solid(limb(upperFront, 3.7, 1.2), sleeve), handBackFront = el('path', { fill: skin, stroke: INK, 'stroke-width': 0.9 }, upperFront);
  const armFront = solid(limb(upperFront, 3.7, 1.2), sleeve), handFront = el('path', { fill: skin, stroke: INK, 'stroke-width': 0.9 }, upperFront);
  const finger = el('path', { fill: 'none', stroke: INK, 'stroke-width': 1.6, 'stroke-linecap': 'round' }, upperFront);

  const hand = (node, w, ang, open) => {
    const c = hang(w, 1.4, ang);
    node.setAttribute('d', `M${P(c[0] - 1.9, c[1])} a1.9 ${open ? 2.1 : 1.8} 0 1 0 3.8 0 a1.9 ${open ? 2.1 : 1.8} 0 1 0 -3.8 0Z`);
    return c;
  };
  const arm = (lb, node, S, [a1, a2], open) => {
    const E = hang(S, UPPER, a1), W = hang(E, FORE, a1 + a2);
    lb.draw([S, E, W], [0.2, 0.2]);
    return { hand: hand(node, W, a1 + a2, open), angle: a1 + a2 };
  };

  return {
    g, preset: pr,
    /** s: { legs: { hip, feet: [{ankle, knee, pitch}] }, arms: { front: [a1,a2], back: [a1,a2], point, backFront }, lean, mouth, blink, breathe, sitting }
     *  returns figure-space hand points { front, back } for props. */
    draw(s) {
      const { hip, feet } = s.legs;
      const dy = hip[1] - REST_HIP;
      const rot = `rotate(${f2(s.lean || 0)} ${f2(hip[0])} ${f2(hip[1])})`;
      upperBack.setAttribute('transform', rot); upperFront.setAttribute('transform', rot);
      const order = feet[0].ankle[0] >= feet[1].ankle[0] ? [1, 0] : [0, 1];
      order.forEach((i, j) => {
        const fo = feet[i];
        legs[j].draw([[hip[0] + (i ? -1 : 1), hip[1]], fo.knee, fo.ankle], [0.4, 0.9]);
        shoe(shoes[j], fo.ankle, fo.pitch);
        legs[j].g.style.display = longCover && !s.sitting ? 'none' : '';
      });
      const sh = [hip[0] + 1, 43 + dy + (s.breathe || 0) * 0.35];
      const front = feet[order[1]], back = feet[order[0]];
      drawBody(bodyParts(pr, { sh, hip, hemFront: front.ankle[0], hemBack: back.ankle[0], sitting: s.sitting, knee: front.knee }));
      neck.setAttribute('d', `M${P(sh[0] - 1.4, sh[1] - 0.4)} L${P(sh[0] - 1.1, sh[1] - 6)} L${P(sh[0] + 1.6, sh[1] - 6)} L${P(sh[0] + 1.8, sh[1] - 0.6)}Z`);
      drawHeadParts(headParts(pr, sh[0] + 1.5, sh[1] - 12.6, { mouth: s.mouth || 0, blink: s.blink || 0 }));
      const A = s.arms;
      const shoulderF = [sh[0] + 1.2, sh[1] + 1.2], shoulderB = [sh[0] - 1.6, sh[1] + 1.4];
      armBack.g.style.display = A.backFront ? 'none' : ''; handBack.style.display = A.backFront ? 'none' : '';
      armBackFront.g.style.display = A.backFront ? '' : 'none'; handBackFront.style.display = A.backFront ? '' : 'none';
      const b = A.backFront ? arm(armBackFront, handBackFront, shoulderB, A.back, false) : arm(armBack, handBack, shoulderB, A.back, false);
      const fr = arm(armFront, handFront, shoulderF, A.front, !A.point);
      if (A.point) finger.setAttribute('d', `M${P(...fr.hand)} L${P(...hang(fr.hand, 4, fr.angle))}`);
      finger.style.display = A.point ? '' : 'none';
      return { front: fr.hand, back: b.hand, frontAngle: fr.angle, head: [sh[0] + 1.5, sh[1] - 12.6] };
    },
  };
}
