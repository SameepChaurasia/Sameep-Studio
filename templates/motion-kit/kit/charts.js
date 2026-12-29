// Data templates: donut_3d, bars_3d_orbit, line_ribbon_3d, bar_race, versus_split, money_3d, waterfall_3d.
// Every number arrives as params from the shot plan (claims.csv / DOSSIER.md), never computed here.
// Timing: give `land` (seconds from the shot start, from the Whisper word time of the spoken number) and the count-up
// ends exactly then; `at` (start time) still works for older plans.
import { THREE, BRAND, materials, stage, orbit, span, easeOut, easeOutExpo, easeInOut, lerp, clamp01, toScreen, fmtIN, countUp, labelTexture, slabGeometry, glowTexture, mulberry32 } from './core.js';

const PALETTE = [0xd4af37, 0x5b84b1, 0x9aa3b2, 0x3f8f8a, 0xb5893a, 0xe9e3d3];
const color = (c, i) => (c !== undefined ? (typeof c === 'string' ? parseInt(c.replace('#', ''), 16) : c) : PALETTE[i % PALETTE.length]);

function header(ctx, p, t) {
  if (p.kicker) ctx.ui.show('kicker', 'kicker', { html: p.kicker, k: span(t, 0.1, 0.6), x: 50, y: ctx.portrait ? 9 : 9.5 });
  if (p.title) ctx.ui.show('title', 'title', { html: p.title, k: span(t, 0.25, 0.7), x: 50, y: ctx.portrait ? 13.5 : 15.5 });
  if (p.source) ctx.ui.show('src', 'src', { html: p.source, k: span(t, 0.8, 0.6), x: 50, y: ctx.portrait ? 95 : 95 });
}

/** Chart stage without an empty grey floor (a dark panel with soft depth): a brighter sky, no floor grid,
 *  and a dark slab behind the chart (`panel`: { w, h, x, y, z }) or under it when `flat` (the donut). `p.floor: true` restores
 *  the old gold-grid floor. */
function chartStage(ctx, p, opts, panel) {
  if (p.floor === true) return stage(ctx, opts);
  const st = stage(ctx, { ...opts, grid: false, top: 0x949db4, bottom: 0x535b6c, glowStrength: 0.6 });   // sky a touch brighter (charts sat at 15-17 % mean, exposure gate 18 %)
  const slab = new THREE.Mesh(slabGeometry(panel.w, panel.h, 0.3, 0.5), materials().slateLight);
  slab.position.set(panel.x || 0, panel.y || 0, panel.z || 0);
  if (panel.flat) slab.rotation.x = -Math.PI / 2;
  slab.receiveShadow = !!panel.flat;   // upright panels take no shadow: a bar shadow there reads as a phantom bar
  st.scene.add(slab);
  return st;
}

const money = (v, p) => `${p.prefix ?? ''}${fmtIN(v, p.decimals ?? 0)}${p.suffix ?? ''}`;
/** Start time of a count-up of length `len` so it lands on item.land; else item.at, else the fallback. */
const startOf = (item, len, fallback) => (item.land !== undefined ? item.land - len : item.at ?? fallback);

// ---------------------------------------------------------------- donut_3d
/** params: { title, kicker, slices: [{ label, pct, color, land | at }], center: { big, small } } — each slice pulls out as it is named */
function donut3d(ctx, p, dur) {
  const st = chartStage(ctx, p, { radius: 18 }, { w: 16, h: 16, y: -0.35, flat: true });
  const { scene, camera } = st;
  const R = 6, r = 3.3;
  let a0 = Math.PI / 2;
  const total = p.slices.reduce((s, x) => s + x.pct, 0);
  const slices = p.slices.map((s, i) => {
    const ang = (s.pct / Math.max(100, total)) * Math.PI * 2;
    const shape = new THREE.Shape();
    shape.absarc(0, 0, R, a0, a0 + ang, false);
    shape.absarc(0, 0, r, a0 + ang, a0, true);
    const geo = new THREE.ExtrudeGeometry(shape, { depth: 1, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 3, curveSegments: 48 });
    const mat = new THREE.MeshPhysicalMaterial({ color: color(s.color, i), metalness: 0.55, roughness: 0.3, clearcoat: 0.6 });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.rotation.x = -Math.PI / 2; mesh.castShadow = true; mesh.receiveShadow = true;
    const mid = a0 + ang / 2;
    a0 += ang;
    const group = new THREE.Group(); group.add(mesh); scene.add(group);
    return { ...s, mesh, group, mid, at: startOf(s, 1.0, 0.8 + i * 0.9) };
  });
  const ghost = new THREE.Mesh(new THREE.RingGeometry(r, R, 96), new THREE.MeshStandardMaterial({ color: 0x3a4252, roughness: 0.7, side: THREE.DoubleSide }));
  ghost.rotation.x = -Math.PI / 2; ghost.position.y = 0.01; scene.add(ghost);
  const target = new THREE.Vector3(0, 2.2, ctx.portrait ? 0 : 0.6);
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      orbit(camera, target, 0.3 + t * 0.15, ctx.portrait ? 34 : 23, (ctx.portrait ? 20 : 14) - 3 * Math.min(1, t / Math.max(1, dur)));
      header(ctx, p, t);
      slices.forEach((s, i) => {
        const k = span(t, s.at, 0.9, easeOut);
        const lift = 0.15 + 0.85 * k + (s.pct > 40 ? 0.6 * k : 0);
        s.mesh.scale.set(1, 1, Math.max(0.02, lift * (0.7 + s.pct / 90)));
        const out = 0.7 * span(t, s.at + 0.2, 0.8);
        s.group.position.set(Math.cos(s.mid) * out, 0, -Math.sin(s.mid) * out);
        s.mesh.material.opacity = 1;
        const lp = new THREE.Vector3(Math.cos(s.mid) * (R + 2.2 + out), 1.4, -Math.sin(s.mid) * (R + 2.2 + out));
        const scr = toScreen(lp, camera);
        const v = countUp(t, s.at, 1.0, s.pct);
        const dec = s.decimals ?? Math.min(2, (String(s.pct).split('.')[1] || '').length);   // '70%', not '70.00%'
        ctx.ui.show(`pct${i}`, 'pct', { html: `${v.toFixed(dec)}%`, k: span(t, s.at, 0.4), x: scr.x, y: scr.y });
        ctx.ui.show(`lab${i}`, 'tag small', { html: s.label, k: span(t, s.at + 0.2, 0.5), x: scr.x, y: scr.y + 4.6 });
      });
      if (p.center) {
        const c = toScreen(new THREE.Vector3(0, 0.6, 0), camera);
        // one plated block in the hole (two bare lines sat on the ring and could not be read)
        const html = `<div>${p.center.big}</div>` + (p.center.small ? `<div class="donut-small">${p.center.small}</div>` : '');
        ctx.ui.show('cbig', 'tag gold lbl-plate', { html, k: span(t, 0.3, 0.6), x: c.x, y: c.y });
      }
    },
  };
}

// ---------------------------------------------------------------- bars_3d_orbit
/** params: { title, kicker, unit, bars: [{ label, value, display, color, land | at }], max } */
function bars3d(ctx, p, dur) {
  const st = chartStage(ctx, p, { radius: 22 }, { w: p.bars.length * (ctx.portrait ? 2.6 : 3.4) + 6, h: 11, y: 4.2, z: -2.6 });
  const { scene, camera } = st;
  const n = p.bars.length, gap = ctx.portrait ? 2.6 : 3.4, max = p.max || Math.max(...p.bars.map((b) => b.value));
  const H = 7;   // framed for the title band: the tallest bar + its value sit below the title, labels above the 5 % margin
  const bars = p.bars.map((b, i) => {
    const geo = new THREE.BoxGeometry(2, 1, 2); geo.translate(0, 0.5, 0);
    const mat = new THREE.MeshPhysicalMaterial({ color: color(b.color, i), metalness: 0.75, roughness: 0.28, clearcoat: 0.5 });
    const mesh = new THREE.Mesh(geo, mat); mesh.castShadow = true; mesh.receiveShadow = true;
    mesh.position.x = (i - (n - 1) / 2) * gap;
    const cap = new THREE.Mesh(new THREE.BoxGeometry(2.04, 0.08, 2.04), new THREE.MeshStandardMaterial({ color: 0xfff0c0, emissive: 0xd4af37, emissiveIntensity: 0.9 }));
    scene.add(mesh, cap);
    return { ...b, mesh, cap, h: Math.max(0.15, (b.value / max) * H), at: startOf(b, 2.0, 0.7 + i * 0.6) };
  });
  const target = new THREE.Vector3(0, H * 0.65, 0);
  const d1 = Math.max(ctx.portrait ? 34 : 21, n * gap * (ctx.portrait ? 2.2 : 1.1));   // closest point of the push
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      const u = Math.min(1, t / Math.max(1, dur));
      orbit(camera, target, -0.4 + t * 0.06, lerp(d1 * 1.12, d1, easeInOut(u)), 2.5 + 2 * u);   // gentle orbit + crane, push <= 1.12x
      header(ctx, p, t);
      bars.forEach((b, i) => {
        const k = span(t, b.at, 2.0, easeOutExpo);
        const h = Math.max(0.02, b.h * k);
        b.mesh.scale.y = h; b.cap.position.set(b.mesh.position.x, h + 0.04, 0);
        const top = toScreen(new THREE.Vector3(b.mesh.position.x, h + 0.9, 0), camera);
        const base = toScreen(new THREE.Vector3(b.mesh.position.x, -0.2, 1.4), camera);
        const shown = b.display ? (k > 0.98 ? b.display : money(b.value * k, p)) : money(b.value * k, p);
        ctx.ui.show(`v${i}`, 'tag gold', { html: shown, k: span(t, b.at, 0.4), x: top.x, y: Math.max(24, top.y) });
        ctx.ui.show(`l${i}`, 'tag small', { html: b.label, k: span(t, b.at - 0.2, 0.5), x: base.x, y: Math.min(91, base.y + 3) });
        if (b.usd) ctx.ui.show(`u${i}`, 'src', { html: b.usd, k: span(t, b.at + 1, 0.5), x: top.x, y: top.y + 3.6 });
      });
    },
  };
}

// ---------------------------------------------------------------- line_ribbon_3d
/** params: { title, kicker, unit, points: [{ x, y, label, display, at }], ymax } */
function lineRibbon(ctx, p, dur) {
  const st = chartStage(ctx, p, { radius: 22 }, { w: (ctx.portrait ? 12 : 22) + 6, h: 12, y: 4.6, z: -2.2 });
  const { scene, camera } = st;
  const xs = p.points.map((q) => q.x), x0 = Math.min(...xs), x1 = Math.max(...xs);
  const W = ctx.portrait ? 12 : 22, H = 8, ymax = p.ymax || Math.max(...p.points.map((q) => q.y)) * 1.1;
  const pts = p.points.map((q) => new THREE.Vector3(((q.x - x0) / (x1 - x0 || 1) - 0.5) * W, 0.3 + (q.y / ymax) * H, 0));
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
  const N = 240;
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, N, 0.12, 10, false), new THREE.MeshStandardMaterial({ color: 0xf2d27a, emissive: 0xb08a20, emissiveIntensity: 0.6, metalness: 0.6, roughness: 0.3 }));
  // area wall under the line
  const wallPos = [], wallIdx = [];
  for (let i = 0; i <= N; i++) {
    const q = curve.getPoint(i / N);
    wallPos.push(q.x, q.y, 0, q.x, 0, 0);
    if (i < N) { const k = i * 2; wallIdx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const wallGeo = new THREE.BufferGeometry();
  wallGeo.setAttribute('position', new THREE.Float32BufferAttribute(wallPos, 3)); wallGeo.setIndex(wallIdx); wallGeo.computeVertexNormals();
  const wall = new THREE.Mesh(wallGeo, new THREE.MeshPhysicalMaterial({ color: 0xc9a443, metalness: 0.3, roughness: 0.4, transparent: true, opacity: 0.38, side: THREE.DoubleSide }));
  const head = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
  head.scale.setScalar(2.2);
  const dots = pts.map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 16), materials().gold); scene.add(m); return m; });
  scene.add(tube, wall, head);
  const ats = p.points.map((q, i) => q.land ?? q.at ?? 0.8 + (i / Math.max(1, pts.length - 1)) * (dur - 2.2));   // a point appears on its word
  const totalTube = tube.geometry.index.count;
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      // progress follows the point times so each value lands on its word
      let prog = 0;
      for (let i = 0; i < pts.length - 1; i++) {
        const k = clamp01((t - ats[i]) / Math.max(0.1, ats[i + 1] - ats[i]));
        if (t >= ats[i]) prog = (i + easeInOut(k)) / (pts.length - 1);
      }
      tube.geometry.setDrawRange(0, Math.floor(totalTube * prog / 6) * 6);
      wall.geometry.setDrawRange(0, Math.floor(N * prog) * 6);
      const hp = curve.getPoint(Math.max(0.001, prog)); head.position.copy(hp);
      const look = new THREE.Vector3(lerp(-W * 0.2, W * 0.2, prog), H * 0.45, 0);
      camera.position.set(look.x + (ctx.portrait ? 2 : 5) - t * 1.1, H * 0.45 + t * 0.4, (ctx.portrait ? 30 : 21) - t * 0.9);   // a drawn-early hook line still moves
      camera.lookAt(look);
      header(ctx, p, t);
      if (p.lost) {   // a crash line: the value wiped out counts up as the line falls and lands on its spoken word
        const L = p.lost, len = 1.6, a0 = L.land !== undefined ? L.land - len : L.at ?? ats[ats.length - 1] - 0.4;
        const v = countUp(t, a0, len, L.value);
        ctx.ui.show('lost', 'tag', { html: `${L.label ?? 'Wiped out'} <span style="color:#e0604f">−${L.prefix ?? ''}${fmtIN(v, L.decimals ?? 0)}${L.suffix ?? ''}</span>`,
          k: span(t, a0, 0.5, easeOut), x: ctx.portrait ? 50 : 74, y: ctx.portrait ? 24 : 26 });
      }
      p.points.forEach((q, i) => {
        const k = span(t, ats[i], 0.5, easeOut);
        dots[i].position.copy(pts[i]); dots[i].scale.setScalar(Math.max(0.001, k));
        const s = toScreen(pts[i].clone().add(new THREE.Vector3(0, 1.1, 0)), camera);
        ctx.ui.show(`v${i}`, 'tag gold', { html: q.display ?? money(q.y, p), k, x: s.x, y: s.y });
        const b = toScreen(new THREE.Vector3(pts[i].x, -0.3, 0.5), camera);
        ctx.ui.show(`x${i}`, 'tag small', { html: q.label ?? String(q.x), k, x: b.x, y: b.y + 3 });
      });
    },
  };
}

// ---------------------------------------------------------------- bar_race
/** params: { title, kicker, unit, steps: [{ at, values: { name: number } }], colors: { name: hex }, display: { name: text } } */
function barRace(ctx, p, dur) {
  // framed first, then animated: no floor grid (a dark panel gives the depth), a gentle push only, names above their
  // bars and values clamped inside the 5 % safe margin; a bar is hidden until its own number starts to land
  const st = stage(ctx, { radius: 22, grid: false, top: 0x949db4, bottom: 0x535b6c, glowStrength: 0.6 });   // no floor: a brighter sky keeps the frame above the dark floor of qa-sync
  const { scene, camera } = st;
  const names = Object.keys(p.steps[p.steps.length - 1].values);
  const max = Math.max(...p.steps.flatMap((s) => Object.values(s.values))) * 1.08;
  const L = ctx.portrait ? 10 : 15, rowH = 2.4, x0 = -L / 2 + 2, top = 6.8;
  const midY = top - ((names.length - 1) * rowH) / 2, cx = x0 + L / 2;
  const panel = new THREE.Mesh(slabGeometry(L + 7, names.length * rowH + 2.6, 0.3, 0.5), materials().slateLight);
  panel.position.set(cx, midY, -1.4); scene.add(panel);   // no shadow on it: a bar shadow there reads as a phantom bar
  const rows = names.map((name, i) => {
    const geo = new THREE.BoxGeometry(1, 1.3, 1.3); geo.translate(0.5, 0, 0);
    const mesh = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: color(p.colors && p.colors[name], i), metalness: 0.7, roughness: 0.3, clearcoat: 0.5 }));
    mesh.castShadow = true; scene.add(mesh);
    return { name, mesh };
  });
  const valueAt = (name, t) => {
    let v = 0;
    p.steps.forEach((s, i) => {
      const prev = i ? p.steps[i - 1].values[name] || 0 : 0;
      const end = s.land ?? s.at;   // the step's values land on its word
      if (t >= end - 1.2) v = lerp(prev, s.values[name] || 0, span(t, end - 1.2, 1.2, easeInOut));
    });
    return v;
  };
  const clampX = (x) => Math.min(88, Math.max(12, x));
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      const k = Math.min(1, t / Math.max(1, dur));
      camera.position.set(cx - 0.6 + 1.2 * k, midY + 1.2, (ctx.portrait ? 30 : 23) - 1.6 * k); camera.lookAt(cx, midY, 0);   // gentle push, < 1.08x
      header(ctx, p, t);
      const vals = rows.map((r) => ({ r, v: valueAt(r.name, t) })).sort((a, b) => b.v - a.v);
      vals.forEach(({ r, v }, rank) => {
        const y = top - rank * rowH;
        r.mesh.position.set(x0, y, 0);
        r.mesh.visible = v > 1e-3;
        r.mesh.scale.x = Math.max(0.02, (v / max) * L);
        const end = toScreen(new THREE.Vector3(x0 + (v / max) * L + 0.4, y, 0.7), camera);
        const start = toScreen(new THREE.Vector3(x0, y + 1.25, 0.7), camera);
        const done = p.display && t > (p.steps[p.steps.length - 1].land ?? p.steps[p.steps.length - 1].at);
        ctx.ui.show(`v${r.name}`, 'tag gold', { html: done && p.display[r.name] ? p.display[r.name] : money(v, p), k: v > 0 ? 1 : 0, x: clampX(end.x + 6), y: end.y });
        ctx.ui.show(`n${r.name}`, 'tag', { html: r.name, k: 1, x: clampX(start.x + 11), y: start.y });
      });
    },
  };
}

// ---------------------------------------------------------------- versus_split
/** params: { title, kicker, left: { name, sub, value, display, color, land }, right: {...}, at } — each side is a coin
 *  column that builds coin by coin to its value (heights proportional), so the frame has real motion. */
function versusSplit(ctx, p, dur) {
  const st = chartStage(ctx, p, { radius: 22, glow: 0x5a3a2a }, { w: (ctx.portrait ? 3.4 : 6.2) * 2 + 8, h: 10, y: 4, z: -3.5 });
  const { scene, camera } = st;
  const sides = [p.left, p.right];
  const max = Math.max(p.left.value || 1, p.right.value || 1);
  const X = ctx.portrait ? 3.4 : 6.2, COINS = p.title ? 27 : 34, CH = 0.2;   // a top title leaves the tall tower's number room below it
  const coinGeo = new THREE.CylinderGeometry(1.5, 1.5, CH * 0.9, 64);
  const at = p.at ?? 0.8;
  const towers = sides.map((s, i) => {
    const g = new THREE.Group(); g.position.x = i ? X : -X; scene.add(g);
    const plinth = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 2.9, 0.6, 64), materials().slateLight); plinth.position.y = 0.3; plinth.receiveShadow = true; plinth.castShadow = true;
    g.add(plinth);
    const mat = new THREE.MeshPhysicalMaterial({ color: color(s.color, i ? 0 : 1), metalness: 0.9, roughness: 0.25, clearcoat: 0.6 });
    const hasValues = sides.some((x) => x.value !== undefined);
    const n = hasValues ? Math.max(1, Math.round(((s.value || 0) / max) * COINS)) : 24;
    const inst = new THREE.InstancedMesh(coinGeo, mat, n); inst.castShadow = true; g.add(inst);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(2.3, 0.05, 12, 120), materials().gold); g.add(ring);
    return { g, inst, n, ring, side: s, i };
  });
  const divider = new THREE.Mesh(new THREE.BoxGeometry(0.08, 14, 0.08), new THREE.MeshStandardMaterial({ color: 0xffe9a8, emissive: 0xd4af37, emissiveIntensity: 1.4 }));
  divider.position.y = 7; scene.add(divider);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), pos = new THREE.Vector3();
  const build = Math.max(2.2, Math.min(4.5, dur - 2.5));
  towers.forEach((tw) => { tw.start = tw.side.land !== undefined ? tw.side.land - ((tw.n - 1) / COINS) * build - 0.35 : (tw.side.at ?? at) + tw.i * 0.3; });   // last coin lands on the word
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      orbit(camera, new THREE.Vector3(0, 4.6, 0), Math.sin(t * 0.18) * 0.42, (ctx.portrait ? 34 : 24) - Math.min(t, 10) * 0.1, 4.4);   // slow push: the swinging near plinth stays off the bottom edge up to 12 s
      header(ctx, p, t);
      divider.scale.y = span(t, 0.2, 0.9);
      towers.forEach((tw, i) => {
        const s = sides[i];
        let landed = 0;
        for (let c = 0; c < tw.n; c++) {
          const tc = tw.start + (c / COINS) * build;
          const k = span(t, tc, 0.35, easeOut);
          if (k >= 1) landed = c + 1;
          pos.set(0, 0.6 + CH / 2 + c * CH + (1 - k) * 5, 0);
          q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), c * 0.37 + (1 - k) * 2);
          m4.compose(pos, q, k > 0 ? one : new THREE.Vector3(1e-4, 1e-4, 1e-4)); tw.inst.setMatrixAt(c, m4);
        }
        tw.inst.instanceMatrix.needsUpdate = true;
        const h = 0.6 + landed * CH;
        tw.ring.position.y = h + 0.3; tw.ring.rotation.set(Math.PI / 2 + Math.sin(t * 0.7 + i) * 0.15, 0, t * 0.5);
        const frac = landed / tw.n;
        const top = toScreen(new THREE.Vector3(tw.g.position.x, h + 1.6, 0), camera);
        const name = toScreen(new THREE.Vector3(tw.g.position.x, -0.3, 3), camera);
        if (s.value !== undefined) ctx.ui.show(`v${i}`, 'big', { html: frac >= 1 && s.display ? s.display : money((s.value || 0) * frac, p), k: span(t, tw.start, 0.5), x: top.x, y: Math.max(top.y, p.title ? (ctx.portrait ? 21 : 24) : 8), scale: ctx.portrait ? 0.55 : 0.62 });
        ctx.ui.show(`n${i}`, 'title lbl-plate', { html: s.name, k: span(t, 0.3 + i * 0.2, 0.7), x: name.x, y: Math.min(name.y + 3, 84), scale: ctx.portrait ? 0.7 : 0.8 });   // kept inside the frame whatever the camera angle
        if (s.sub) ctx.ui.show(`s${i}`, 'note lbl-plate', { html: s.sub, k: span(t, 0.7 + i * 0.2, 0.7), x: name.x, y: Math.min(name.y + 9, 90) });   // plates keep name and sub readable over the gold ring
      });
      ctx.ui.show('vs', 'vs-plate', { html: 'VS', k: span(t, 0.4, 0.5), x: 50, y: 50 });   // on its own plate over the divider (the line cut 'V | S')
    },
  };
}

// ---------------------------------------------------------------- money_3d
const noteTex = (() => {
  let tex = null;
  return () => {
    if (tex) return tex;
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256;
    const g = cv.getContext('2d');
    const grd = g.createLinearGradient(0, 0, 512, 256); grd.addColorStop(0, '#cfd8c4'); grd.addColorStop(1, '#a9b89a');
    g.fillStyle = grd; g.fillRect(0, 0, 512, 256);
    g.strokeStyle = 'rgba(60,80,60,0.5)'; g.lineWidth = 3;
    for (let i = 0; i < 9; i++) { g.beginPath(); g.ellipse(380, 128, 30 + i * 9, 20 + i * 7, 0, 0, Math.PI * 2); g.stroke(); }
    g.fillStyle = '#d4af37'; g.fillRect(230, 0, 52, 256);                       // paper band (generic bundle, not a real note design)
    g.fillStyle = 'rgba(40,50,40,0.55)'; g.font = '700 54px Inter'; g.fillText(window.__studio?.currency || '$', 60, 150);
    tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.userData.shared = true;
    return tex;
  };
})();

/** params: { value, prefix, suffix, usd, label, kicker, stacks (columns), layers, reveal: 'stack'|'scale', land | at } */
function money3d(ctx, p, dur) {
  const cols = p.stacks || 9, layers = p.layers || 14;
  const st = chartStage(ctx, p, { radius: 26, gridSpeed: 0.5 }, { w: cols * 1.9 + 5, h: cols * 1.0 + 5, y: -0.35, flat: true });   // no grey floor
  const { scene, camera } = st;
  const geo = new THREE.BoxGeometry(1.6, 0.34, 0.74);
  const side = new THREE.MeshStandardMaterial({ color: 0x7d8a6c, roughness: 0.85 });
  const top = new THREE.MeshStandardMaterial({ map: noteTex(), color: 0x9aa58c, roughness: 0.7 });
  const mats = [side, side, top, side, side, side];
  const count = cols * cols * layers;
  const inst = new THREE.InstancedMesh(geo, mats, count);
  inst.castShadow = true; inst.receiveShadow = true;
  scene.add(inst);
  const rnd = mulberry32(7);
  const cells = [];
  for (let gx = 0; gx < cols; gx++) for (let gz = 0; gz < cols; gz++) {
    const d = Math.hypot(gx - (cols - 1) / 2, gz - (cols - 1) / 2);
    cells.push({ x: (gx - (cols - 1) / 2) * 1.9, z: (gz - (cols - 1) / 2) * 1.0, d, h: Math.round(layers * (1 - d / (cols * 0.8)) * (0.7 + rnd() * 0.3)) });
  }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(1, 1, 1), pos = new THREE.Vector3();
  const countLen = Math.min(2.6, dur * 0.55), at = startOf(p, countLen, 0.4), build = Math.max(2, dur * 0.6);
  const lead = 0.25 * build;   // the first quarter of the stacks is already standing on frame 1 (never an empty set)
  const target = new THREE.Vector3(0, 3.4, 0);   // aimed higher, the stacks sit lower in frame (they rose over their own figure)
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      let n = 0;
      cells.forEach((c) => {
        const start = Math.min(at, 0.3) - lead + (c.d / cols) * build * 0.6;   // the stacks build from frame 1 (a late figure left an empty plate)
        for (let l = 0; l < c.h; l++) {
          const k = span(t, start + l * (build * 0.4 / layers), 0.35, easeOut);
          // a bundle grows in place and settles 0.3: full-size bundles popping in high and falling read as up/down frame
          // flow and failed qa-sync jitter
          pos.set(c.x, 0.17 + l * 0.35 + (1 - k) * 0.3, c.z);
          q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), (1 - k) * 0.4 + ((l * 7 + c.x) % 3) * 0.02);
          sc.setScalar(k > 0 ? 0.4 + 0.6 * k : 0.0001);
          m4.compose(pos, q, sc); inst.setMatrixAt(n++, m4);
        }
      });
      inst.count = n; inst.instanceMatrix.needsUpdate = true;
      const pull = p.reveal === 'scale' ? span(t, dur * 0.45, dur * 0.5) : 0;
      // 0.12 rad/s: a steady one-way orbit; at 0.06 the frame flow sat at noise level and read as jitter (qa-sync direction flips)
      orbit(camera, target, 0.5 + t * 0.12, lerp(15, 34, pull) * (ctx.portrait ? 1.5 : 1), lerp(7, 18, pull));
      const v = countUp(t, at, countLen, p.value);
      if (p.kicker) ctx.ui.show('kicker', 'kicker', { html: p.kicker, k: span(t, 0.1, 0.5), x: 50, y: 12 });
      ctx.ui.show('big', 'big lbl-plate', { html: money(v, p), k: span(t, at, 0.4), x: 50, y: ctx.portrait ? 32 : 24 });   // portrait: under the Shorts hook (17 %) and legal chip (25.5 %)
      if (p.usd) ctx.ui.show('usd', 'usd lbl-plate', { html: p.usd, k: span(t, at + 1.4, 0.6), x: 50, y: ctx.portrait ? 27.5 : 33 });
      if (p.label) ctx.ui.show('label', 'note', { html: p.label, k: span(t, at + 1.8, 0.7), x: 50, y: 86 });
    },
  };
}

// ---------------------------------------------------------------- waterfall_3d
/** params: { title, kicker, source, prefix, suffix, steps: [{ label, value (a total) | delta (a change), display, usd, note,
 *            color, land | at }] } — totals stand on the floor, changes float between the running levels, connectors link
 *  them; each bar grows and its number counts up to land on its spoken word. */
function waterfall3d(ctx, p, dur) {
  const st = stage(ctx, { radius: 24, gridSpeed: 0.5 });
  const { scene, camera } = st;
  const GROW = 1.6, H = 6, n = p.steps.length, gap = ctx.portrait ? 3.2 : 7.0;
  let level = 0;
  const bars = p.steps.map((s, i) => {
    const from = s.delta !== undefined ? level : 0, to = s.delta !== undefined ? level + s.delta : s.value;
    level = to;
    const grow = s.grow ?? GROW;   // easing scaled to the phrase: a step can grow through its whole sentence
    return { ...s, from, to, grow, x: (i - (n - 1) / 2) * gap, at: startOf(s, grow, 0.6 + i * 1.6) };
  });
  const max = Math.max(...bars.map((b) => Math.max(b.from, b.to)));
  const y = (v) => (v / max) * H;
  bars.forEach((b, i) => {
    const hex = b.color ?? (b.delta === undefined ? (i === n - 1 ? 0xc9a443 : BRAND.gold) : b.delta < 0 ? BRAND.loss : BRAND.gain);
    const geo = new THREE.BoxGeometry(2.4, 1, 2.4); geo.translate(0, 0.5, 0);
    b.mesh = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: color(hex, i), metalness: 0.7, roughness: 0.3, clearcoat: 0.5 }));
    b.mesh.castShadow = true; b.mesh.receiveShadow = true; b.mesh.position.x = b.x; scene.add(b.mesh);
    if (i < n - 1) {   // connector at this bar's end level to the next bar
      b.link = new THREE.Mesh(new THREE.BoxGeometry(gap - 2.4, 0.05, 0.05), materials().gold);
      b.link.position.set(b.x + gap / 2, y(b.to), 0); scene.add(b.link);
    }
  });
  const target = new THREE.Vector3(0, H * 0.42, 0);
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      orbit(camera, target, -0.2 + t * 0.035, (ctx.portrait ? 30 : 19) + n * 3, 3.0 + 1.5 * Math.min(1, t / Math.max(1, dur)));   // slow, shallow orbit: bars never overlap
      header(ctx, p, t);
      bars.forEach((b, i) => {
        const k = span(t, b.at, b.grow, b.grow > 2.5 ? easeInOut : easeOutExpo);   // exactly 1 at b.at + grow (= land)
        const lo = Math.min(b.from, b.to), hi = Math.max(b.from, b.to);
        const top = b.delta !== undefined && b.delta < 0 ? hi : lo + (hi - lo) * k;   // a drop eats down from the previous level
        const bottom = b.delta !== undefined && b.delta < 0 ? hi - (hi - lo) * k : lo;
        b.mesh.visible = t >= b.at; b.mesh.position.y = y(bottom); b.mesh.scale.y = Math.max(0.02, y(top) - y(bottom));
        if (b.link) b.link.scale.x = Math.max(0.001, span(t, b.at + b.grow, 0.5));
        const amount = b.delta !== undefined ? Math.abs(b.delta) : b.value;
        const shown = b.display === '' ? '' : k >= 1 && b.display ? b.display : `${b.delta < 0 ? '−' : ''}${money(amount * k, p)}`;   // display '' = no number (not in the sources)
        const head = toScreen(new THREE.Vector3(b.x, y(Math.max(b.from, b.to)) + 1.0, 0), camera);
        const base = toScreen(new THREE.Vector3(b.x, -0.2, 1.6), camera);
        ctx.ui.show(`v${i}`, b.delta < 0 ? 'tag' : 'tag gold', { html: shown, k: span(t, b.at, 0.4), x: head.x, y: head.y });
        if (b.usd) ctx.ui.show(`u${i}`, 'src', { html: b.usd, k: span(t, b.at + b.grow, 0.5), x: head.x, y: head.y + 3.6 });
        ctx.ui.show(`l${i}`, 'tag small', { html: b.label, k: span(t, b.at - 0.2, 0.5), x: base.x, y: base.y + 3 });
        if (b.note) ctx.ui.show(`n${i}`, 'src', { html: b.note, k: span(t, b.at + 0.3, 0.5), x: base.x, y: base.y + 7 });
      });
    },
  };
}

export const TEMPLATES = {
  donut_3d: donut3d, bars_3d_orbit: bars3d, line_ribbon_3d: lineRibbon, bar_race: barRace, versus_split: versusSplit, money_3d: money3d,
  waterfall_3d: waterfall3d,
};
