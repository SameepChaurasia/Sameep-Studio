// Motion tokens shared by every motion-kit scene (why: docs/GOOD_VIDEOS.md; the approach was inspired by Motion Director by Pawan Joshi).
// All functions are pure functions of time so a HyperFrames frame can be seeked to any t (no per-frame state).
import { clamp01, lerp, THREE } from './core.js';

/** CSS cubic-bezier(x1, y1, x2, y2) as a JS easing of x in 0..1 (Newton on x, then y). */
export function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (s) => ((ax * s + bx) * s + cx) * s, Y = (s) => ((ay * s + by) * s + cy) * s, dX = (s) => (3 * ax * s + 2 * bx) * s + cx;
  return (x) => {
    x = clamp01(x);
    let s = x;
    for (let i = 0; i < 8; i++) {
      const d = dX(s);
      if (Math.abs(d) < 1e-6) break;
      s -= (X(s) - x) / d;
    }
    return Y(clamp01(s));
  };
}

// The skill's curves. `pop` overshoots: charts/icons only, never text, documents or photo cards (house rule: no vibration).
export const EASE = {
  enter: bezier(0.16, 1, 0.3, 1),   // land softly, 0.5-0.9 s
  exit: bezier(0.7, 0, 0.84, 0),    // leave quickly, 0.25-0.4 s
  move: bezier(0.65, 0, 0.35, 1),   // travel across the frame
  pop: bezier(0.34, 1.56, 0.64, 1),
};
export const DUR = { enter: 0.7, exit: 0.3, move: 1.0, minEnter: 0.5 };   // entrances 0.5-0.9 s
export const CSS_EASE = {
  enter: 'cubic-bezier(0.16, 1, 0.3, 1)', exit: 'cubic-bezier(0.7, 0, 0.84, 0)',
  move: 'cubic-bezier(0.65, 0, 0.35, 1)', pop: 'cubic-bezier(0.34, 1.56, 0.64, 1)',
};

/** 0..1 progress of t through [start, start + len] on a token curve. */
export const prog = (t, start, len = DUR.enter, ease = EASE.enter) => ease((t - start) / Math.max(1e-6, len));

/** Seekable spring: the step response of x'' = -k(x - 1) - c x' at time dt after release (0 -> 1). Soft 170/26, snappy 300/20. */
export function spring(dt, { k = 170, c = 26 } = {}) {
  if (dt <= 0) return 0;
  const w0 = Math.sqrt(k), z = c / (2 * w0);
  if (z >= 1) return 1 - Math.exp(-w0 * dt) * (1 + w0 * dt);   // critically / over-damped: no overshoot
  const wd = w0 * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w0 * dt) * (Math.cos(wd * dt) + (z * w0 / wd) * Math.sin(wd * dt));
}

/** Start time of item i in a staggered group (30-80 ms apart; never 10 things on one frame). */
export const stagger = (start, i, gap = 0.06) => start + i * gap;

/** Follow-through: an attached part (shadow, second line, label) runs `lag` s behind its leader and settles after it. */
export const follow = (t, start, len = DUR.enter, lag = 0.08, ease = EASE.enter) => prog(t, start + lag, len + lag * 0.5, ease);

/** Anticipation then the move: a small dip the opposite way (amount x distance, first `pre` s), then the eased travel. 0..1 (dips below 0). */
export function anticipate(t, start, len = DUR.move, amount = 0.05, pre = 0.12) {
  if (t < start) return 0;
  if (t < start + pre) return -amount * Math.sin(Math.PI * 0.5 * (t - start) / pre);
  const back = -amount * Math.cos(Math.PI * 0.5 * Math.min(1, (t - start - pre) / pre));
  return lerp(back, 1, EASE.move((t - start - pre) / Math.max(1e-6, len - pre)));
}

/** Camera push-in over the whole shot, ease in-out. House cap: 1.15 on text, documents and photo cards (pass text = true). */
export function push(t, dur, to = 1.08, { text = false } = {}) {
  const top = text ? Math.min(to, 1.15) : Math.min(to, 1.3);
  return lerp(1, top, EASE.move(t / Math.max(1e-6, dur)));
}

// One key light for the whole film: top-left. Every highlight, rim and shadow agrees with it.
export const KEY = { x: -0.6, y: -0.8 };   // screen space: light comes from up-left, shadows fall down-right

/** CSS drop-shadow for an object of `size` px lit by KEY: offset 8 %, blur 2x, 32 % opacity, tinted with the background. */
export function shadowCSS(size, { bg = '11,14,20', opacity = 0.32, lift = 1 } = {}) {
  const off = 0.08 * size * lift;
  return `drop-shadow(${(-KEY.x * off).toFixed(1)}px ${(-KEY.y * off).toFixed(1)}px ${(2 * off).toFixed(1)}px rgba(${bg},${opacity}))`;
}

/** Three.js key light from the same top-left direction (soft shadows), for scenes that do not use core.studioLights. */
export function keyLight(scene, { target = new THREE.Vector3(), radius = 40, intensity = 2.4 } = {}) {
  const key = new THREE.DirectionalLight(0xfff1d6, intensity);
  key.position.set(target.x + KEY.x * radius, target.y + radius, target.z + 0.8 * radius);
  key.target.position.copy(target);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.radius = 6;
  scene.add(key, key.target);
  return key;
}
