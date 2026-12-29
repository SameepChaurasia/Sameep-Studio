// travel: the picture never stops at a cut. The last frame of the shot before stays on a layer above and travels on:
//   into  the camera goes into the thing in the character's hand (or the speaker), the next picture opens from there
//   out   the drawing shrinks back into the hand or head of the person who appears
//   push  both pictures move the same way, like one long wall
// A shot asks for it with travel: 'into' | 'out' | 'push' (studio.py writes it). Shots without it cut as before.
import { clamp01 } from './base.js';

const LEN = 0.5, ease = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
let layer = null;

function ghostLayer(art) {
  if (layer) return layer;
  layer = document.createElement('div');
  Object.assign(layer.style, { position: 'absolute', inset: '0', overflow: 'hidden', pointerEvents: 'none', display: 'none', zIndex: getComputedStyle(art).zIndex });
  art.after(layer);
  return layer;
}

/** Keep the finished picture of the shot that ends: its SVG, or a copy of the 3D canvas. */
export function keepLastFrame(ctx, inst, canvas) {
  const ghost = ghostLayer(ctx.art), still = document.createElement('div');
  Object.assign(still.style, { position: 'absolute', inset: '0', willChange: 'transform' });
  if (inst && inst.scene) {
    const copy = document.createElement('canvas'); copy.width = canvas.width; copy.height = canvas.height; copy.getContext('2d').drawImage(canvas, 0, 0);
    Object.assign(copy.style, { width: '100%', height: '100%', position: 'absolute', inset: '0' }); still.appendChild(copy);
  }
  [...ctx.art.children].forEach((n) => still.appendChild(n.cloneNode(true)));
  ghost.replaceChildren(still);
  return { still, from: inst && inst.focus ? inst.focus() : null };
}

export function dropGhost() { if (layer) { layer.replaceChildren(); layer.style.display = 'none'; } }

/** Move the old and the new picture. t = seconds since the cut; the end state is always the untouched new picture. */
export function travel(ctx, canvas, kind, kept, inst, t) {
  const moving = [canvas, ctx.art], ghost = ghostLayer(ctx.art), k = clamp01(t / LEN);
  ctx.art.dataset.travel = kept && k < 1 ? '1' : '';   // the layout check skips text that is on its way
  if (!kept || k >= 1) { moving.forEach((e) => { e.style.transform = ''; e.style.transformOrigin = ''; }); ghost.style.display = 'none'; return; }
  const e = ease(k), { still } = kept, W = ctx.width, H = ctx.height, set = (n, tr, at) => { n.style.transform = tr; n.style.transformOrigin = at || '50% 50%'; };
  ghost.style.display = 'block'; still.style.clipPath = 'none'; ghost.style.maskImage = ghost.style.webkitMaskImage = 'none';
  if (kind === 'push') { set(still, `translateX(${(-100 * e).toFixed(3)}%)`); moving.forEach((n) => set(n, `translateX(${(100 * (1 - e)).toFixed(3)}%)`)); return; }
  const p = (kind === 'into' ? kept.from : inst && inst.focus && inst.focus()) || { x: W / 2, y: H * 0.42 }, at = `${p.x.toFixed(0)}px ${p.y.toFixed(0)}px`;
  const far = Math.hypot(W, H);
  if (kind === 'into') {   // a round opening grows out of that point while the camera moves towards it
    const r = 30 + far * e, hole = `radial-gradient(circle at ${at}, transparent ${r.toFixed(0)}px, #000 ${(r + 3).toFixed(0)}px)`;
    ghost.style.maskImage = hole; ghost.style.webkitMaskImage = hole;
    set(still, `scale(${(1 + 1.1 * e).toFixed(4)})`, at); moving.forEach((n) => set(n, `scale(${(0.8 + 0.2 * Math.min(1, 1.5 * e)).toFixed(4)})`, at));
  } else {                 // the drawing closes to a small round picture and lands on that point
    still.style.clipPath = `circle(${(far * 0.62 * Math.pow(1 - e, 1.25)).toFixed(0)}px at ${at})`; set(still, `scale(${(1 - 0.45 * e).toFixed(4)})`, at);
    moving.forEach((n) => set(n, `scale(${(1.12 - 0.12 * e).toFixed(4)})`, at));
  }
}
