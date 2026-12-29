// Real-physics scenes (Rapier). The simulation runs once while the scene is built and every pose is stored, so any frame can be
// drawn in any order and a render looks the same twice.
import { THREE, stage, slabGeometry, toScreen, materials, fmtIN } from '../core.js';
import { THEMES, themeOf, lerp, clamp01, prog, mulberry32, track, EASE } from './base.js';

let RAPIER = null;
export async function loadPhysics() {
  if (RAPIER) return;
  RAPIER = (await import('../../lib/teach/rapier.mjs')).default;
  await RAPIER.init();
}

const FPS = 60;
/** Step `seconds` of a world once and keep every body's pose. `spawn(time)` may add bodies at fixed times. */
function bake(world, seconds, spawnList) {
  const tracks = [], steps = Math.ceil(seconds * FPS) + 2, queue = [...spawnList].sort((a, b) => a.at - b.at);
  world.timestep = 1 / FPS;
  for (let f = 0; f < steps; f++) {
    while (queue.length && queue[0].at * FPS <= f) { const q = queue.shift(); tracks.push({ body: q.make(), mesh: q.mesh, from: f, poses: [] }); }
    world.step();
    for (const k of tracks) { const p = k.body.translation(), r = k.body.rotation(); k.poses.push(p.x, p.y, p.z, r.x, r.y, r.z, r.w); }
  }
  const a = new THREE.Quaternion(), b = new THREE.Quaternion();
  return (t) => tracks.forEach((k) => {
    const f = t * FPS - k.from, n = k.poses.length / 7, i = Math.min(n - 1, Math.max(0, Math.floor(f))), j = Math.min(n - 1, i + 1), u = clamp01(f - i), P = k.poses;
    k.mesh.visible = f >= 0;
    k.mesh.position.set(lerp(P[i * 7], P[j * 7], u), lerp(P[i * 7 + 1], P[j * 7 + 1], u), lerp(P[i * 7 + 2], P[j * 7 + 2], u));
    a.set(P[i * 7 + 3], P[i * 7 + 4], P[i * 7 + 5], P[i * 7 + 6]); b.set(P[j * 7 + 3], P[j * 7 + 4], P[j * 7 + 5], P[j * 7 + 6]);
    k.mesh.quaternion.slerpQuaternions(a, b, u);
  });
}

const hex = (P, c, d) => new THREE.Color(P[c] || c || P[d]);
/** The house stage on the same background as the 2D boards (so cuts between them match): no floor line, only soft shadows. */
function setup(ctx, p, radius) {
  const P = THEMES[themeOf(p)], s = stage(ctx, { radius, fov: 32, grid: false }), cv = document.createElement('canvas');
  cv.width = 270; cv.height = Math.round(270 / ctx.aspect);
  const g = cv.getContext('2d'), sky = g.createRadialGradient(135, cv.height * 0.42, 0, 135, cv.height * 0.42, Math.max(cv.width, cv.height) * 0.75);
  sky.addColorStop(0, P.bg0); sky.addColorStop(1, P.bg1); g.fillStyle = sky; g.fillRect(0, 0, cv.width, cv.height);
  s.scene.children.find((o) => o.renderOrder === -10).visible = false; s.scene.fog = null;
  s.scene.background = new THREE.CanvasTexture(cv); s.scene.background.colorSpace = THREE.SRGBColorSpace;
  s.scene.environmentIntensity = 0.42; s.lights.fill.intensity = 0.55; s.lights.key.intensity = 2.1; s.lights.rim.intensity = 0.5;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), new THREE.ShadowMaterial({ opacity: 0.4 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; s.scene.add(floor);
  return { ...s, P };
}
const label = (ctx, id, cls, o) => ctx.ui.show(id, cls, o);

/** coin_jars: amounts as coins falling into glass jars, one coin = a fixed sum, so the jars compare honestly.
 *  { head, coin: '1 coin = ₹10,000', jars: [{ label, count, value: '₹21,058', at (first coin), land (value word) }] } */
export function coinJars(ctx, p, dur) {
  const n = p.jars.length, gap = ctx.portrait ? 5.2 : 7.6, R = 1.6, s = setup(ctx, p, 26), { scene, camera, P } = s;
  const world = new RAPIER.World({ x: 0, y: -30, z: 0 }), rnd = mulberry32(p.seed ?? 4), M = materials();
  world.createCollider(RAPIER.ColliderDesc.cuboid(60, 0.5, 60).setTranslation(0, -0.5, 0).setFriction(0.8));
  const H = Math.max(6, ...p.jars.map((j) => 2 + j.count * 0.4)), coinGeo = new THREE.CylinderGeometry(1.02, 1.02, 0.36, 40), rim = new THREE.TorusGeometry(R, 0.1, 12, 64), list = [];
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xbfdcff, transparent: true, opacity: 0.09, roughness: 0.05, metalness: 0, side: THREE.DoubleSide, depthWrite: false });
  const xs = p.jars.map((_, i) => (i - (n - 1) / 2) * gap);
  p.jars.forEach((j, i) => {
    const x = xs[i], wall = new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 64, 1, true), glass); wall.position.set(x, H / 2, 0); wall.renderOrder = 5; scene.add(wall);
    const ring = new THREE.Mesh(rim, M.glass); ring.rotation.x = Math.PI / 2; ring.position.set(x, H, 0); scene.add(ring);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 0.2, 64), M.glass); base.position.set(x, 0.1, 0); scene.add(base);
    for (let k = 0; k < 20; k++) { const a = (k / 20) * Math.PI * 2, q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -a); world.createCollider(RAPIER.ColliderDesc.cuboid(0.15, H * 1.6, 0.34).setTranslation(x + Math.cos(a) * (R + 0.1), H * 1.6, Math.sin(a) * (R + 0.1)).setRotation(q).setFriction(0.1)); }
    const every = Math.min(0.14, 1.9 / j.count);
    for (let c = 0; c < j.count; c++) {
      const mesh = new THREE.Mesh(coinGeo, M.gold); mesh.castShadow = mesh.receiveShadow = true; scene.add(mesh);
      const px = x + (rnd() - 0.5) * 0.5, pz = (rnd() - 0.5) * 0.5, tilt = (rnd() - 0.5) * 0.5;
      list.push({ at: j.at + c * every, mesh, make: () => { const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(px, H + 5, pz).setRotation(new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, 0, tilt))).setAngularDamping(1.2).setCcdEnabled(true)); world.createCollider(RAPIER.ColliderDesc.cylinder(0.18, 1.02).setFriction(0.5).setRestitution(0.12).setDensity(4), b); return b; } });
    }
  });
  const pose = bake(world, dur + 0.2, list), look = new THREE.Vector3(0, H * (ctx.portrait ? 0.5 : 0.66), 0), D = ctx.portrait ? Math.max(12 + n * 6.6, 14 + H * 2.1) : 20 + H * 2.1;
  world.free();
  return { scene, camera, update(t) {
    pose(t); list.forEach((q) => { if (q.mesh.position.y > H + 1.9) q.mesh.visible = false; }); const a = lerp(-0.13, 0.13, EASE.move(t / dur));
    camera.position.set(Math.sin(a) * D, H * 0.62 + 4, Math.cos(a) * D); camera.lookAt(look);
    if (p.head) label(ctx, 'head', 'tk-head', { html: p.head, k: prog(t, 0.05, 0.5), x: 50, y: ctx.portrait ? 12 : 8 });
    if (p.source) label(ctx, 'src', 'tk-source', { html: p.source, k: 1, x: 50, y: ctx.portrait ? 68.5 : 79 });
    if (p.coin) label(ctx, 'coin', 'tk-note', { html: p.coin, k: prog(t, 0.3, 0.5), x: 50, y: ctx.portrait ? 17.5 : 15 });
    p.jars.forEach((j, i) => {
      const top = toScreen(new THREE.Vector3(xs[i], H + 1.5, 0), camera), bot = toScreen(new THREE.Vector3(xs[i], -1.4, 1.5), camera);
      label(ctx, `v${i}`, 'tk-num', { html: j.value, k: prog(t, j.land - 0.1, 0.4), x: top.x, y: top.y }); label(ctx, `l${i}`, 'tk-label', { html: j.label, k: prog(t, j.at - 0.25, 0.4), x: bot.x, y: bot.y });
    });
  } };
}

/** seesaw: many small weights against a few heavy ones. Real masses on a real plank, so the heavier side wins by itself.
 *  { head, drops: [{ side: 'left'|'right', count, size, weight (each), color, at, label }], tags: [{ label, at, out }] } */
export function seesaw(ctx, p, dur) {
  const s = setup(ctx, p, 24), { scene, camera, P } = s, world = new RAPIER.World({ x: 0, y: -26, z: 0 }), rnd = mulberry32(p.seed ?? 9), M = materials(), list = [], len = 9.5, py = 3.2;
  world.createCollider(RAPIER.ColliderDesc.cuboid(60, 0.5, 60).setTranslation(0, -0.5, 0));
  const pivot = new THREE.Mesh(new THREE.ConeGeometry(2, py, 4), M.slateLight); pivot.rotation.y = Math.PI / 4; pivot.position.y = py / 2 - 0.15; pivot.castShadow = true; scene.add(pivot);
  const plank = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ color: 0xc98b4e, roughness: 0.6 }), add = (geo, x, y) => { const m = new THREE.Mesh(geo, wood); m.position.set(x, y, 0); m.castShadow = m.receiveShadow = true; plank.add(m); };
  add(new THREE.BoxGeometry(len * 2, 0.4, 5), 0, 0); [-len, len].forEach((x) => add(new THREE.BoxGeometry(0.35, 1.5, 5), x, 0.75)); [-0.9, 0.9].forEach((x) => add(new THREE.BoxGeometry(0.3, 1.1, 5), x, 0.55)); scene.add(plank);
  const anchor = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(0, py, 0)), board = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, py, 0).setAngularDamping(3.5));
  [[len, 0.2, 2.5, 0, 0], [0.17, 0.75, 2.5, -len, 0.75], [0.17, 0.75, 2.5, len, 0.75], [0.15, 0.55, 2.5, -0.9, 0.55], [0.15, 0.55, 2.5, 0.9, 0.55]].forEach(([a, b, c, x, y]) => world.createCollider(RAPIER.ColliderDesc.cuboid(a, b, c).setTranslation(x, y, 0).setFriction(0.9).setDensity(1.4), board));
  [-2.7, 2.7].forEach((z) => world.createCollider(RAPIER.ColliderDesc.cuboid(len + 1, 20, 0.1).setTranslation(0, 22, z).setFriction(0)));   // unseen side walls keep the weights on the plank
  const hinge = RAPIER.JointData.revolute({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 1 }); hinge.limitsEnabled = true; hinge.limits = [-0.2, 0.2]; world.createImpulseJoint(hinge, anchor, board, true);
  list.push({ at: 0, mesh: plank, make: () => board });
  p.drops.forEach((d) => {
    const mat = new THREE.MeshPhysicalMaterial({ color: hex(P, d.color, 'cool'), roughness: 0.4, clearcoat: 0.4 }), z = d.size, geo = slabGeometry(z, z, z, z * 0.12, z * 0.04), every = Math.min(0.09, 1.5 / d.count);
    for (let i = 0; i < d.count; i++) {
      const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; scene.add(m);
      const x = (d.side === 'left' ? -1 : 1) * (d.count === 1 ? len * 0.56 : lerp(2, len - 1.6, rnd())), zz = d.count === 1 ? 0 : (rnd() - 0.5) * (4.4 - z), y = py + (d.count === 1 ? 5 : 8) + z;
      list.push({ at: d.at - 0.75 + i * every, mesh: m, make: () => { const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x, y, zz).setAngularDamping(d.count === 1 ? 6 : 0.4).setCcdEnabled(true)); world.createCollider(RAPIER.ColliderDesc.cuboid(z / 2, z / 2, z / 2).setMass(d.weight).setFriction(1.2).setRestitution(0.05), b); return b; } });
    }
  });
  const pose = bake(world, dur + 0.2, list), look = new THREE.Vector3(0, 4.4, 0), D = ctx.portrait ? 41 : 34;
  world.free();
  return { scene, camera, update(t) {
    pose(Math.max(0, t)); const a = lerp(0.2, -0.1, EASE.move(t / dur)); camera.position.set(Math.sin(a) * D, 9.5, Math.cos(a) * D); camera.lookAt(look);
    if (p.head) label(ctx, 'head', 'tk-head', { html: p.head, k: prog(t, 0.05, 0.5), x: 50, y: ctx.portrait ? 12 : 8 });
    p.drops.forEach((d, i) => { const q = toScreen(new THREE.Vector3((d.side === 'left' ? -1 : 1) * len * 0.55, py + (d.label_y ?? 6.4), 0), camera); label(ctx, `d${i}`, 'tk-label', { html: d.label, k: prog(t, d.at - 0.1, 0.4), x: q.x, y: q.y }); });
(p.tags || []).forEach((q, i) => label(ctx, `tag${i}`, 'tk-num', { html: q.label, k: prog(t, q.at - 0.1, 0.4) * (q.out ? 1 - prog(t, q.out - 0.2, 0.2) : 1), x: 50, y: ctx.portrait ? 60 : 74 }));
  } };
}

export const TEMPLATES = { coin_jars: coinJars, seesaw };
export const PHYSICS = new Set(Object.keys(TEMPLATES));
