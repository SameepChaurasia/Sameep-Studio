// Pose library: arm angles in degrees from straight down (positive = toward the way the figure faces); a2 bends the
// elbow further the same way. u = seconds since the pose started, g = voice loudness 0..1 (talk). Keyed, not free sines.
const wave = (u, hz) => Math.sin(2 * Math.PI * hz * u);

export const POSES = {
  idle: () => ({ front: [6, 10], back: [-6, 10] }),
  talk: (u, g) => ({ front: [26 + 16 * g, 52 + 26 * g], back: [-4, 14], lean: 2 }),
  point: () => ({ front: [84, 2], back: [-4, 12], point: true, lean: 3 }),
  point_up: () => ({ front: [148, 0], back: [-4, 12], point: true }),
  wave: (u) => ({ front: [150, 22 + 26 * wave(u, 1.7)], back: [-5, 10] }),
  shake: (u) => ({ front: [50, 36 + 7 * wave(u, 2.2)], back: [-5, 10], lean: 3 }),
  give: () => ({ front: [64, 12], back: [-5, 10], lean: 4 }),
  take: () => ({ front: [58, 18], back: [-5, 10], lean: 2 }),
  raise_hand: () => ({ front: [172, 4], back: [-4, 10] }),
  arms_folded: () => ({ front: [22, 112], back: [16, 118], backFront: true }),
  argue: (u) => { const j = Math.abs(wave(u, 1.6)); return { front: [52 + 24 * j, 28 + 26 * (1 - j)], back: [-12, 30], point: true, lean: 6 }; },
  namaste: () => ({ front: [26, 120], back: [22, 126], backFront: true, lean: 9 }),
  cheer: (u) => ({ front: [162, 14 + 10 * wave(u, 2)], back: [152, 16 + 10 * wave(u + 0.25, 2)], backFront: true }),
  placard: () => ({ front: [160, 10], back: [150, 16], backFront: true }),
  carry_file: () => ({ front: [24, 96], back: [-5, 10] }),
  sit: () => ({ front: [30, 46], back: [24, 46] }),
  // the arm rises with the gavel, then strikes 0.55 s after the pose starts (put the pose's `at` 0.55 s before the word)
  gavel: (u) => { const k = Math.min(1, Math.max(0, (u - 0.4) / 0.15)); return { front: [150 - 88 * k * k, 26 - 6 * k], back: [24, 46], lean: 5 * k }; },
  vote: () => ({ front: [172, 4], back: [-4, 10] }),
  // rubber stamp: the arm lifts, then presses down 0.55 s after the pose starts (put `at` 0.55 s before the word)
  stamp: (u) => { const k = Math.min(1, Math.max(0, (u - 0.4) / 0.12)); return { front: [118 - 66 * k, 40 + 20 * k], back: [30, 50], lean: 4 + 6 * k }; },
  ride: () => ({ front: [62, 26], back: [56, 30] }),
  sign: (u) => ({ front: [54, 70 + 7 * wave(u, 2.6)], back: [36, 58], lean: 10 }),
};

/** Arms while walking or running: each arm swings against the leg on its side. */
export function swingArms(pose, kind) {
  const s = -(pose.feet[0].ankle[0] - 40) / 12;
  return kind === 'run' ? { front: [34 * s, 86], back: [-34 * s, 86], lean: 8 } : { front: [18 * s, 12 + 6 * Math.abs(s)], back: [-18 * s, 12] };
}

export function blendArms(a, b, k) {
  if (k <= 0) return a;
  if (k >= 1) return b;
  const mix = (p, q) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k];
  return { front: mix(a.front, b.front), back: mix(a.back, b.back), lean: (a.lean || 0) + ((b.lean || 0) - (a.lean || 0)) * k,
    point: k > 0.5 ? b.point : a.point, backFront: k > 0.5 ? b.backFront : a.backFront };
}

export function blendLegs(a, b, k) {
  if (k <= 0) return a;
  if (k >= 1) return b;
  const m = (p, q) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k];
  return { hip: m(a.hip, b.hip), feet: a.feet.map((fo, i) => ({ ankle: m(fo.ankle, b.feet[i].ankle), knee: m(fo.knee, b.feet[i].knee), pitch: fo.pitch + (b.feet[i].pitch - fo.pitch) * k })) };
}

/** Riding legs (scooter / tractor seat): hip on the seat, feet on the floorboard or footrest. */
export const RIDE_LEGS = {
  hip: [37, 91],
  feet: [{ ankle: [53, 110], knee: [55, 92.4], pitch: 0 }, { ankle: [50.5, 110], knee: [52.5, 93], pitch: 0 }],
};

/** Seated legs: hip on a chair seat, thighs forward, shins down. */
export const SIT_LEGS = {
  hip: [37, 91],
  feet: [{ ankle: [58.5, 118.4], knee: [58, 92.4], pitch: 0 }, { ankle: [55.5, 118.4], knee: [55.5, 93], pitch: 0 }],
};
