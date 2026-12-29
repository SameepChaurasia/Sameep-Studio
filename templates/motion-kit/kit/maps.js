// map_fly: dark extruded India (datameet states) or world (Natural Earth) map with thin gold borders.
// The camera flies in to a place, the place's state rises and turns gold, a glow ring expands once, a pin drops
// and the label types in. With several stops, gold route arcs draw from stop to stop with a moving marker.
import { THREE, BRAND, materials, backdrop, studioLights, span, easeInOut, easeOut, lerp, clamp01, cameraPath, toScreen, glowTexture } from './core.js';
import india from '../data/india_states.js';
import world from '../data/world.js';

const PROJ = {
  india: { lon0: 80, lat0: 22, kx: Math.cos((22 * Math.PI) / 180), s: 1 },
  world: { lon0: 60, lat0: 20, kx: 1, s: 0.42 },
};
const project = (p, lon, lat) => [(lon - p.lon0) * p.kx * p.s, (lat - p.lat0) * p.s];   // shape space: x east, y north
const world3 = (p, lon, lat, h = 0) => { const [x, y] = project(p, lon, lat); return new THREE.Vector3(x, h, -y); };

function shapesFor(polys, p) {
  return polys.map((rings) => {
    const shape = new THREE.Shape(rings[0].map(([lo, la]) => new THREE.Vector2(...project(p, lo, la))));
    rings.slice(1).forEach((hole) => shape.holes.push(new THREE.Path(hole.map(([lo, la]) => new THREE.Vector2(...project(p, lo, la))))));
    return shape;
  });
}

function outlineSegments(polys, p, h) {
  const pts = [];
  polys.forEach((rings) => rings.forEach((ring) => {
    for (let i = 0; i < ring.length - 1; i++) {
      pts.push(world3(p, ...ring[i], h), world3(p, ...ring[i + 1], h));
    }
  }));
  return new THREE.BufferGeometry().setFromPoints(pts);
}

/** Flat ribbon along a polyline in the XZ plane (country border that reads at 1080p). */
function ribbon(points, width) {
  const pos = [], idx = [];
  for (let i = 0; i < points.length; i++) {
    const a = points[Math.max(0, i - 1)], b = points[Math.min(points.length - 1, i + 1)];
    const dx = b.x - a.x, dz = b.z - a.z, len = Math.hypot(dx, dz) || 1;
    const nx = (-dz / len) * width / 2, nz = (dx / len) * width / 2;
    const q = points[i];
    pos.push(q.x + nx, q.y, q.z + nz, q.x - nx, q.y, q.z - nz);
    if (i < points.length - 1) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
}

/** The static map, built once per kind and shared across shots. */
function baseMap(shared, kind) {
  const key = 'map_' + kind;
  if (shared.cache.has(key)) return shared.cache.get(key);
  const p = PROJ[kind];
  const group = new THREE.Group();
  const states = new Map();
  const H = kind === 'india' ? 0.55 : 0.35;
  const land = new THREE.MeshStandardMaterial({ color: kind === 'world' ? 0x7a879f : 0x66738b, metalness: 0.2, roughness: 0.48 });
  const side = new THREE.MeshStandardMaterial({ color: 0x2a303c, metalness: 0.3, roughness: 0.6 });
  const near = new THREE.MeshStandardMaterial({ color: 0x3a4250, metalness: 0.2, roughness: 0.62 });
  [land, side, near].forEach((m) => (m.userData.shared = true));
  const regions = kind === 'india' ? india.states.map((s) => ({ name: s.name, polys: s.polys, center: s.center }))
    : world.countries.map((c) => ({ name: c.name, polys: c.polys }));
  regions.forEach((r) => {
    const geo = new THREE.ExtrudeGeometry(shapesFor(r.polys, p), { depth: H, bevelEnabled: false, curveSegments: 1 });
    geo.userData.shared = true;
    const mesh = new THREE.Mesh(geo, [land, side]);
    mesh.rotation.x = -Math.PI / 2;
    mesh.castShadow = true; mesh.receiveShadow = true;
    group.add(mesh);
    states.set(r.name, { mesh, polys: r.polys, center: r.center });
  });
  if (kind === 'india') {  // neighbours, low and darker, for context
    world.countries.filter((c) => c.name !== 'India' && c.polys.some((rings) => rings[0].some(([lo, la]) => lo > 58 && lo < 104 && la > 2 && la < 40)))
      .forEach((c) => {
        const geo = new THREE.ExtrudeGeometry(shapesFor(c.polys, p), { depth: 0.18, bevelEnabled: false, curveSegments: 1 });
        geo.userData.shared = true;
        const mesh = new THREE.Mesh(geo, [near, side]);
        mesh.rotation.x = -Math.PI / 2; mesh.receiveShadow = true;
        group.add(mesh);
      });
  }
  const borderMat = new THREE.LineBasicMaterial({ color: BRAND.gold, transparent: true, opacity: 0.75 });
  borderMat.userData.shared = true;
  regions.forEach((r) => {
    const g = outlineSegments(r.polys, p, H + 0.012); g.userData.shared = true;
    group.add(new THREE.LineSegments(g, borderMat));
  });
  const outlineMat = new THREE.MeshBasicMaterial({ color: 0xe6c55a, side: THREE.DoubleSide });
  outlineMat.userData.shared = true;
  const indiaPolys = world.countries.find((c) => c.name === 'India').polys;
  indiaPolys.forEach((rings) => {
    const pts = rings[0].map(([lo, la]) => world3(p, lo, la, H + 0.02));
    if (pts.length < 20) return;
    const g = ribbon(pts, kind === 'india' ? 0.12 : 0.1); g.userData.shared = true;
    group.add(new THREE.Mesh(g, outlineMat));
  });
  const value = { group, states, p, H };
  shared.cache.set(key, value);
  return value;
}

/** Ocean plane with drifting lat/long lines (slow, so the sea itself moves under a still camera). */
function ocean(scene, size, kind) {
  const mat = new THREE.ShaderMaterial({
    uniforms: { t: { value: 0 }, col: { value: new THREE.Color(kind === 'world' ? 0x5a86a4 : 0x4a7390) }, line: { value: new THREE.Color(BRAND.gold) } },
    vertexShader: 'varying vec2 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xz; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: `uniform float t; uniform vec3 col; uniform vec3 line; varying vec2 vW;
      void main(){ vec2 p = vW / 5.0 + vec2(t * 0.06, t * 0.03); vec2 g = abs(fract(p - 0.5) - 0.5) / fwidth(p);
        float l = 1.0 - min(min(g.x, g.y), 1.0); float wave = 0.5 + 0.5 * sin(vW.x * 0.08 + vW.y * 0.05 + t * 0.9);
        vec3 c = col * (0.85 + 0.3 * wave) + line * l * 0.22; gl_FragColor = vec4(c, 1.0); }`,
  });
  mat.extensions = { derivatives: true };
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat);
  m.rotation.x = -Math.PI / 2; m.position.y = -0.02; m.receiveShadow = false;
  scene.add(m);
  return mat;
}

/**
 * params: { map: 'india'|'world', stops: [{ name, sub, lon, lat, state, color (state highlight, hex), dy (label offset, %), at }],
 *           zoom: number (camera height at a stop), wide: number (camera height for the overview),
 *           night: true (dim key light, darker sky), dive: { at } (one stop: the camera drops into the pin from `at` to the end) }
 * One stop: fly in from the overview. Several stops: overview, then arcs between stops in order.
 */
export function mapFly(ctx, params, dur) {
  const scene = new THREE.Scene();
  const kind = params.map || 'india';
  const base = baseMap(ctx.shared, kind);
  scene.add(base.group);
  backdrop(scene, params.night ? { top: 0x1c2233, bottom: 0x0b0e14, glow: 0x4a3a1c, glowStrength: 0.3 } : { top: 0x5a6680, bottom: 0x2a3240, glow: 0x6b5a34, glowStrength: 0.4 });
  const lights = studioLights(scene, { radius: kind === 'india' ? 40 : 90 });
  const sea = ocean(scene, kind === 'india' ? 400 : 1200, kind);
  const camera = new THREE.PerspectiveCamera(ctx.portrait ? 52 : 34, ctx.aspect, 0.1, 2000);
  const p = base.p;
  const stops = params.stops.map((s, i) => ({ ...s, v: world3(p, s.lon, s.lat, base.H), at: s.at ?? (i === 0 ? 0.6 : 0.6 + i * Math.max(1.6, (dur - 1.5) / params.stops.length)) }));
  const fit = ctx.portrait ? 1.4 : 1;   // portrait: start closer, less dark sea in a tall frame
  const wide = (params.wide || (kind === 'india' ? 46 : 120)) * fit;
  const zoom = (params.zoom || (kind === 'india' ? 13 : 30)) * fit;

  // state highlight materials (per shot)
  const hl = stops.map((s) => {
    const st = s.state && base.states.get(s.state);
    if (s.state && !st) console.warn(`map_fly: no outline for ${s.state}; the pin flies without a highlight`);
    if (!st) return null;
    const mat = new THREE.MeshPhysicalMaterial({ color: 0x56627a, metalness: 0.6, roughness: 0.35 });
    const mesh = new THREE.Mesh(st.mesh.geometry, [mat, st.mesh.material[1]]);
    mesh.rotation.x = -Math.PI / 2; mesh.castShadow = true;
    scene.add(mesh);
    return { mesh, mat, to: new THREE.Color(s.color || 0xc9a443) };
  });
  const slate = new THREE.Color(0x56627a);

  // per-stop ring, glow, pin
  const markers = stops.map((s) => {
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 96), new THREE.MeshBasicMaterial({ color: 0xf2d27a, transparent: true, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }));
    ring.rotation.x = -Math.PI / 2;
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    const pin = new THREE.Group();
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.2, 12), materials().gold);
    stem.position.y = 0.6;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 24, 16), materials().gold);
    head.position.y = 1.25; head.castShadow = true;
    pin.add(stem, head);
    scene.add(ring, glow, pin);
    return { ring, glow, pin };
  });

  // route arcs between consecutive stops
  const arcs = stops.slice(1).map((s, i) => {
    const a = stops[i].v, b = s.v;
    const mid = a.clone().add(b).multiplyScalar(0.5);
    mid.y += a.distanceTo(b) * 0.28 + 0.5;
    const curve = new THREE.QuadraticBezierCurve3(a.clone().setY(a.y + 0.05), mid, b.clone().setY(b.y + 0.05));
    const geo = new THREE.TubeGeometry(curve, 120, kind === 'india' ? 0.07 : 0.16, 8, false);
    const tube = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xe8c45c, emissive: 0x8a6a18, emissiveIntensity: 0.8, metalness: 0.7, roughness: 0.3 }));
    const runner = new THREE.Mesh(new THREE.SphereGeometry(kind === 'india' ? 0.22 : 0.5, 24, 16), new THREE.MeshBasicMaterial({ color: 0xfff1c2 }));
    const runnerGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    scene.add(tube, runner, runnerGlow);
    return { curve, tube, runner, runnerGlow, total: geo.index.count, start: stops[i].at + 0.9, end: s.at };
  });

  // camera keys: overview -> each stop (single) or overview framing all stops (route)
  const center = stops.reduce((acc, s) => acc.add(s.v), new THREE.Vector3()).multiplyScalar(1 / stops.length);
  const spread = Math.max(...stops.map((s) => s.v.distanceTo(center)), 1);
  const keys = [];
  if (stops.length === 1) {
    const s = stops[0].v;
    const c0 = world3(p, kind === 'india' ? 80 : 60, kind === 'india' ? 22 : 20, 0);
    keys.push({ t: 0, pos: [c0.x, wide, c0.z + wide * 0.55], look: [c0.x, 0, c0.z] });
    if (params.dive) {   // fly in, hold on the pin, then drop into it (the next shot opens from there)
      keys.push({ t: Math.min(params.dive.at - 0.2, Math.max(0.8, stops[0].at)), pos: [s.x + zoom * 0.15, zoom, s.z + zoom * 0.75], look: [s.x, 1.2, s.z + 1.5] });
      keys.push({ t: params.dive.at, pos: [s.x + zoom * 0.1, zoom * 0.85, s.z + zoom * 0.62], look: [s.x, 1.0, s.z + 1.2] });
      keys.push({ t: dur, pos: [s.x, zoom * 0.45, s.z + zoom * 0.35], look: [s.x, 0.6, s.z] });   // a floor height; at 2.2 the camera ended inside the pin (a yellow frame)
    } else {
      keys.push({ t: Math.min(dur * 0.55, 3.2), pos: [s.x + zoom * 0.15, zoom, s.z + zoom * 0.75], look: [s.x, 1.2, s.z + 1.5] });
      keys.push({ t: dur, pos: [s.x - zoom * 0.25, zoom * 0.82, s.z + zoom * 0.7], look: [s.x, 1.2, s.z + 1.5] });
    }
  } else {
    const h = Math.max(zoom * 1.6, spread * 2.3) * fit;
    keys.push({ t: 0, pos: [center.x + h * 0.25, h * 1.25, center.z + h * 0.8], look: [center.x, 0, center.z] });
    keys.push({ t: dur, pos: [center.x - h * 0.2, h, center.z + h * 0.65], look: [center.x, 0, center.z] });
  }

  const gapY = ctx.portrait ? 2 : 3;   // % of frame between the pin head and the label plate
  return {
    scene, camera,
    update(t) {
      sea.uniforms.t.value = t;
      cameraPath(camera, keys, t);
      const placed = [];   // label boxes (% of frame) already set this frame: a neighbour steps up instead of stacking on them
      stops.forEach((s, i) => {
        const k = span(t, s.at - 0.3, 1.1);
        const h = hl[i];
        if (h) { h.mesh.scale.z = 1 + 1.2 * k; h.mat.color.copy(slate).lerp(h.to, k); }
        const top = h ? base.H * (1 + 1.2 * k) : base.H;
        const m = markers[i];
        const ringK = clamp01((t - s.at) / 1.6);           // expands once, never repeats
        m.ring.position.set(s.v.x, top + 0.03, s.v.z);
        m.ring.scale.setScalar(0.3 + ringK * (kind === 'india' ? 3.2 : 7));
        m.ring.material.opacity = t < s.at ? 0 : (1 - ringK) * 0.95;
        m.glow.position.set(s.v.x, top + 0.4, s.v.z);
        m.glow.scale.setScalar((kind === 'india' ? 2.2 : 5) * span(t, s.at, 0.6));
        m.glow.material.opacity = 0.9 * span(t, s.at, 0.6);
        const drop = span(t, s.at - 0.2, 0.7, easeOut);
        m.pin.position.set(s.v.x, top + (1 - drop) * 6, s.v.z);
        m.pin.scale.setScalar((kind === 'india' ? 1 : 2.4) * (drop > 0 ? 1 : 0));
        const scr = toScreen(new THREE.Vector3(s.v.x, top + 1.6, s.v.z), camera);
        // name and sub in one plated block above the pin (it sat on the pin and the pin cut its sub), whole from the
        // start (a typed name was still 'New Yo' at the 90 % frame), kept in the frame by ui.show's safe margin
        const lk = span(t, s.at, 0.5);
        const dive = params.dive ? 1 - span(t, params.dive.at, 0.4) : 1;   // labels clear as the camera drops in
        const lx = ctx.portrait ? Math.min(78, Math.max(22, scr.x)) : scr.x;   // portrait: a name near the edge stays whole
        const html = `<div class="map-name">${s.name}</div>` + (s.sub ? `<div class="map-sub">${s.sub}</div>` : '');
        const e = ctx.ui.show(`name${i}`, 'map-label lbl-plate', { html, k: lk * dive, x: lx, y: 50, dy: 12 });
        const hh = (e.offsetHeight / ctx.height) * 50, hw = (e.offsetWidth / ctx.width) * 50;
        let y = scr.y - gapY - hh + (s.dy || 0);
        for (const b of placed) if (Math.abs(b.x - lx) < b.hw + hw && Math.abs(b.y - y) < b.hh + hh) y = b.y - b.hh - hh - 1;
        if (lk * dive > 0.05) placed.push({ x: lx, y, hw, hh });
        ctx.ui.show(`name${i}`, 'map-label lbl-plate', { html, k: lk * dive, x: lx, y, dy: 12 });
      });
      arcs.forEach((a) => {
        const k = span(t, a.start, Math.max(0.6, a.end - a.start - 0.2), easeInOut);
        a.tube.geometry.setDrawRange(0, Math.floor(a.total * k / 6) * 6);
        const head = a.curve.getPoint(Math.max(0.001, k));
        a.runner.position.copy(head); a.runnerGlow.position.copy(head);
        const vis = k > 0 && k < 1 ? 1 : 0;
        a.runner.visible = vis === 1;
        a.runnerGlow.scale.setScalar(kind === 'india' ? 1.6 : 4); a.runnerGlow.material.opacity = vis;
      });
      lights.key.intensity = params.night ? 1.1 : 2.6;
    },
  };
}
