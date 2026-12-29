// Motion kit core: one WebGL renderer, the house look (lights, environment, materials, background) and the
// HTML text layer. Every scene is a pure function of time: build once, then update(t) for any t in any order.
import * as THREE from 'three';
import { RoomEnvironment } from '../lib/addons/RoomEnvironment.js';

export { THREE };

export const BRAND = {
  black: 0x0b0e14, gold: 0xd4af37, goldDeep: 0x9c7a1e, white: 0xf5f1e6, muted: 0x8a8f98,
  accent: 0x5b84b1, loss: 0xc0392b, gain: 0x2e8b57, slate: 0x2c3342, slateLight: 0x465066,
};

// ---------- time helpers ----------
export const clamp01 = (x) => Math.min(1, Math.max(0, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const easeInOut = (x) => { x = clamp01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const easeOut = (x) => 1 - Math.pow(1 - clamp01(x), 3);
export const easeOutExpo = (x) => { x = clamp01(x); return x === 1 ? 1 : 1 - Math.pow(2, -10 * x); };
/** 0..1 progress of t through [a, a + len], eased. */
export const span = (t, a, len, ease = easeInOut) => ease((t - a) / Math.max(1e-6, len));
export function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let r = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- number formatting ----------
export const fmtIN = (v, decimals = 0) => Number(v).toLocaleString((window.__studio?.locale || 'en-US'), { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
/** Count-up value: eased from 0 (or `from`) to `to`, keeping the decimals of the target. */
/** a count-up never shows 0 on a faded card: it runs from 60 % of the value over the last ≤ 0.8 s and lands exactly at start + len. */
export function countUp(t, start, len, to, from = to * 0.6) {
  const run = Math.min(len, 0.8);
  return lerp(from, to, span(t, start + len - run, run, easeOutExpo));
}

// ---------- renderer and shared look ----------
let shared = null;
export function getShared(canvas, width, height) {
  if (shared) return shared;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  renderer.setSize(width, height, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = height > width ? 1.65 : 1.35;   // portrait frames show more floor and desk: lift them
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envMap = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  shared = { renderer, envMap, width, height, cache: new Map() };
  return shared;
}

export function materials() {
  const c = shared.cache;
  if (!c.has('mats')) {
    c.set('mats', {
      gold: new THREE.MeshPhysicalMaterial({ color: BRAND.gold, metalness: 1, roughness: 0.27, clearcoat: 0.4, clearcoatRoughness: 0.2 }),
      goldSatin: new THREE.MeshPhysicalMaterial({ color: 0xc9a443, metalness: 0.9, roughness: 0.45 }),
      slate: new THREE.MeshStandardMaterial({ color: BRAND.slate, metalness: 0.2, roughness: 0.55 }),
      slateLight: new THREE.MeshStandardMaterial({ color: BRAND.slateLight, metalness: 0.25, roughness: 0.5 }),
      ivory: new THREE.MeshStandardMaterial({ color: 0xe9e3d3, metalness: 0.0, roughness: 0.6 }),
      accent: new THREE.MeshPhysicalMaterial({ color: BRAND.accent, metalness: 0.4, roughness: 0.35, clearcoat: 0.5 }),
      glass: new THREE.MeshPhysicalMaterial({ color: 0x9fb4cc, metalness: 0.1, roughness: 0.08, transmission: 0.6, thickness: 0.5, transparent: true, opacity: 0.85 }),
      floor: new THREE.MeshStandardMaterial({ color: 0x272c36, metalness: 0.35, roughness: 0.42 }),
    });
  }
  return c.get('mats');
}

/** Gradient sky dome: brighter warm centre so the average frame sits in the 22-60 % luma band. */
export function backdrop(scene, { top = 0x3a4252, bottom = 0x161a22, glow = 0x6b5a34, glowStrength = 0.55 } = {}) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(top) }, bottom: { value: new THREE.Color(bottom) }, glow: { value: new THREE.Color(glow) }, k: { value: glowStrength } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top; uniform vec3 bottom; uniform vec3 glow; uniform float k; varying vec3 vP;
      void main(){ float h = vP.y * 0.5 + 0.5; vec3 c = mix(bottom, top, smoothstep(0.0, 1.0, h));
        float g = pow(max(0.0, 1.0 - length(vec2(vP.x, vP.y - 0.05)) * 1.1), 2.0);
        gl_FragColor = vec4(c + glow * g * k, 1.0); }`,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), mat);
  dome.renderOrder = -10;
  scene.add(dome);
  return dome;
}

/** Key + rim + fill lights with soft shadows. */
export function studioLights(scene, { target = new THREE.Vector3(), radius = 40, warm = 1.0 } = {}) {
  const key = new THREE.DirectionalLight(0xfff1d6, 2.6 * warm);
  key.position.set(target.x + radius * 0.6, target.y + radius, target.z + radius * 0.7);
  key.target.position.copy(target);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.radius = 6;
  key.shadow.bias = -0.0004;
  const s = radius * 1.2;
  Object.assign(key.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: radius * 4 });
  const rim = new THREE.DirectionalLight(0xd4af37, 1.2);
  rim.position.set(target.x - radius, target.y + radius * 0.4, target.z - radius);
  const fill = new THREE.HemisphereLight(0xc8d2e4, 0x3a3020, 1.4);
  scene.add(key, key.target, rim, fill);
  return { key, rim, fill };
}

/** Floor with a flowing gold line grid (lines drift toward the camera: independent motion, not a camera move). */
export function goldGridFloor(scene, { size = 400, y = 0, cell = 4, speed = 1.2, opacity = 0.55 } = {}) {
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { t: { value: 0 }, cell: { value: cell }, speed: { value: speed }, op: { value: opacity }, col: { value: new THREE.Color(BRAND.gold) } },
    vertexShader: 'varying vec2 vW; void main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float t; uniform float cell; uniform float speed; uniform float op; uniform vec3 col; varying vec2 vW;
      void main(){ vec2 p = vW / cell; p.y += t * speed; vec2 g = abs(fract(p - 0.5) - 0.5) / fwidth(p);
        float line = 1.0 - min(min(g.x, g.y), 1.0); float fade = exp(-length(vW) * 0.012);
        float pulse = 0.55 + 0.45 * sin(p.y * 0.7 - t * 2.0);
        gl_FragColor = vec4(col, line * op * fade * pulse); }`,
  });
  mat.extensions = { derivatives: true };
  const base = new THREE.Mesh(new THREE.PlaneGeometry(size, size), materials().floor);
  base.rotation.x = -Math.PI / 2; base.position.y = y - 0.02; base.receiveShadow = true;
  const grid = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat);
  grid.rotation.x = -Math.PI / 2; grid.position.y = y;
  scene.add(base, grid);
  return { base, grid, update: (t) => { mat.uniforms.t.value = t; } };
}

// ---------- canvas textures (labels on 3D objects) ----------
export function labelTexture(lines, { w = 1024, h = 512, bg = null, color = '#F5F1E6', font = 'Inter', sizes = [96, 56], align = 'center', border = null } = {}) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  if (border) { g.strokeStyle = border; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28); }
  g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = color;
  const total = lines.reduce((a, _, i) => a + (sizes[i] || sizes[sizes.length - 1]) * 1.25, 0);
  let y = h / 2 - total / 2;
  lines.forEach((line, i) => {
    const s = sizes[i] || sizes[sizes.length - 1];
    g.font = `${i === 0 ? 700 : 500} ${s}px ${font}`;
    y += s * 0.625;
    g.fillText(line, align === 'center' ? w / 2 : 40, y, w - 60);
    y += s * 0.625;
  });
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return tex;
}

// ---------- HTML text layer ----------
export class UI {
  constructor(root) { this.root = root; this.items = new Map(); }
  clear() { this.root.innerHTML = ''; this.items.clear(); }
  /** Create (once) a positioned text element. pos: {x, y} in % of frame, anchor e.g. 'center' | 'left'. */
  el(id, cls, html = '') {
    let e = this.items.get(id);
    if (!e) {
      e = document.createElement('div'); e.className = 'mk ' + cls; e.innerHTML = html;
      this.root.appendChild(e); this.items.set(id, e);
    }
    return e;
  }
  /** Show/animate: opacity and a slide offset (px) from 0..1 progress, optional typed text. */
  show(id, cls, { html, typed, k = 1, x, y, dy = 24, dx = 0, scale = 1 }) {
    const e = this.el(id, cls);
    if (typed !== undefined) {
      const n = Math.round(typed.length * clamp01(k * 1.0001));
      e.textContent = typed.slice(0, n);
      e.style.opacity = n > 0 ? 1 : 0;
      e.style.transform = 'translate(-50%,-50%)';
    } else {
      if (html !== undefined && e.innerHTML !== html) e.innerHTML = html;
      e.style.opacity = clamp01(k).toFixed(3);
      e.style.transform = `translate(-50%,-50%) translate(${(dx * (1 - k)).toFixed(2)}px, ${(dy * (1 - k)).toFixed(2)}px) scale(${scale})`;
    }
    // every label stays whole inside the 5 % safe margin (centre-anchored: clamp by half its own size); in 16:9 nothing but
    // the lower third goes below 80 %, the burned-in caption band
    const box = e.parentElement, low = box && box.dataset.orient === 'landscape' && !/\bov-/.test(cls) ? 80 : 95;
    const safe = (v, size, full, hi = 95) => { const half = full ? (size / 2 / full) * 100 : 0; return Math.min(hi - half, Math.max(5 + half, v)); };
    if (x !== undefined) e.style.left = safe(x, e.offsetWidth, box && box.clientWidth) + '%';
    if (y !== undefined) e.style.top = safe(y, e.offsetHeight, box && box.clientHeight, low) + '%';
    return e;
  }
  hide(id) { const e = this.items.get(id); if (e) e.style.opacity = 0; }
}

/** Screen position (%) of a world point. */
export function toScreen(v, camera) {
  camera.updateMatrixWorld();   // the camera moved this frame; project() would otherwise use the last rendered frame's matrix
  const p = v.clone().project(camera);
  return { x: (p.x * 0.5 + 0.5) * 100, y: (-p.y * 0.5 + 0.5) * 100, behind: p.z > 1 };
}

/** Rounded-rect extruded slab (cards, plates, blocks). */
export function slabGeometry(w, h, depth, r = 0.2, bevel = 0.05) {
  const s = new THREE.Shape();
  const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 8 });
  g.translate(0, 0, -depth / 2);
  return g;
}

/** Glow sprite texture (soft radial), shared. */
export function glowTexture() {
  const c = shared.cache;
  if (!c.has('glow')) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 256;
    const g = cv.getContext('2d');
    const grd = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grd.addColorStop(0, 'rgba(255,236,170,1)'); grd.addColorStop(0.25, 'rgba(212,175,55,0.65)'); grd.addColorStop(1, 'rgba(212,175,55,0)');
    g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    c.set('glow', tex);
  }
  return c.get('glow');
}

// ---------- images (photos, plates, 2D backgrounds) ----------
// Decoded once before the first frame (engine.start), so every template can draw them synchronously at any seek time.
const images = new Map();
export const IMAGE_FILE = /\.(png|jpe?g|webp|svg)$/i;
// An image that 404s, cannot be decoded or takes over 10 s becomes a dark brand placeholder (logged), so one bad asset
// never blocks the page's buildReady; render_from_plan's preflight swaps such shots for their family fallback first.
export async function preloadImages(urls) {
  await Promise.all([...new Set(urls)].filter((u) => !images.has(u)).map(async (u) => {
    const im = new Image(); im.src = u;
    try {
      await Promise.race([im.decode(), new Promise((_, no) => setTimeout(() => no(new Error('timeout 10 s')), 10000))]);
      images.set(u, im);
    } catch (e) {
      console.error(`image fallback for ${u}: ${e.message}`);
      images.set(u, placeholder());
    }
  }));
}
function placeholder() {
  const cv = document.createElement('canvas'); cv.width = 1600; cv.height = 900;
  const g = cv.getContext('2d'), grd = g.createRadialGradient(560, 300, 40, 800, 450, 900);
  grd.addColorStop(0, '#1d222c'); grd.addColorStop(1, '#0B0E14');
  g.fillStyle = grd; g.fillRect(0, 0, 1600, 900);
  return cv;
}
export function image(url) {
  const im = images.get(url);
  if (!im) throw new Error(`image not preloaded: ${url}`);
  return im;
}

/** Smooth camera: position and look-at points eased between keyframes [{t, pos:[x,y,z], look:[x,y,z]}]. */
export function cameraPath(camera, keys, t) {
  let i = 0;
  while (i < keys.length - 2 && t > keys[i + 1].t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = a === b ? 1 : easeInOut((t - a.t) / Math.max(1e-6, b.t - a.t));
  camera.position.set(lerp(a.pos[0], b.pos[0], k), lerp(a.pos[1], b.pos[1], k), lerp(a.pos[2], b.pos[2], k));
  camera.lookAt(lerp(a.look[0], b.look[0], k), lerp(a.look[1], b.look[1], k), lerp(a.look[2], b.look[2], k));
}

export function disposeScene(scene) {
  scene.traverse((o) => {
    if (o.geometry && !o.geometry.userData.shared) o.geometry.dispose();
    const m = o.material;
    (Array.isArray(m) ? m : m ? [m] : []).forEach((mm) => {
      if (mm.userData && mm.userData.shared) return;
      if (mm.map && !mm.map.userData.shared) mm.map.dispose();
      if (!Object.values(materials()).includes(mm)) mm.dispose();
    });
  });
}

/** The standard set: backdrop, lights, flowing gold grid floor and a perspective camera. */
export function stage(ctx, { radius = 30, floorY = 0, fov = 35, grid = true, gridSpeed = 0.8, glow = 0x6b5a34, top = 0x4a5266, bottom = 0x1e232d, glowStrength = 0.32 } = {}) {
  const scene = new THREE.Scene();
  scene.environment = shared.envMap;
  scene.environmentIntensity = 0.55;
  backdrop(scene, { top, bottom, glow, glowStrength });
  scene.fog = new THREE.Fog(0x2a303c, radius * 2.2, radius * 6);
  const lights = studioLights(scene, { radius, target: new THREE.Vector3(0, floorY, 0) });
  const floor = grid ? goldGridFloor(scene, { y: floorY, speed: gridSpeed, cell: radius / 8 }) : null;
  const camera = new THREE.PerspectiveCamera(ctx.portrait ? fov * 1.65 : fov, ctx.aspect, 0.1, 3000);
  return { scene, camera, lights, floor, tick: (t) => floor && floor.update(t) };
}

/** Orbit helper: camera on a circle around `target`, angle in radians, height h, distance d. */
export function orbit(camera, target, angle, d, h) {
  camera.position.set(target.x + Math.sin(angle) * d, target.y + h, target.z + Math.cos(angle) * d);
  camera.lookAt(target);
}
