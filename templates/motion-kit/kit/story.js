// Story templates: person_reveal, ownership_web_3d, timeline_3d, document_3d, boardroom_vote, kinetic_line, family_tree_anim.
import { THREE, BRAND, materials, stage, orbit, span, easeOut, easeOutExpo, easeInOut, lerp, clamp01, toScreen, labelTexture, slabGeometry, glowTexture, cameraPath, mulberry32, fmtIN, countUp, image } from './core.js';
import { drawHead } from './stickman/stickman.js';

// ---------------------------------------------------------------- context background
/** What sits behind a card or a headline: the setting from the shot plan (p.bg_image: a plate, a 2D background or a
 *  still of the place, dimmed and softened) or, without one, a clean dark panel with soft depth. Never abstract geometry
 *  (rings, cubes, coins, monoliths were retired: VISUAL_PRINCIPLES §1). Returns update(t). */
/** The setting's dim factor: a bright still is halved, a dark one (night gate) only dimmed to a
 *  ~30 % mean so the shot clears the exposure gate. */
function plateDim(im) {
  try {
    const c = document.createElement('canvas'); c.width = 32; c.height = 18;
    const g = c.getContext('2d'); g.drawImage(im, 0, 0, 32, 18);
    const d = g.getImageData(0, 0, 32, 18).data;
    let sum = 0;
    for (let i = 0; i < d.length; i += 4) sum += 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2];
    const mean = sum / (d.length / 4) / 255;
    return Math.min(1.1, Math.max(0.6, 0.38 / Math.max(mean, 0.05))).toFixed(2);   // aim 0.38 (0.3 and a 0.85 cap read as underexposed in qa-sync)
  } catch (e) {
    return 0.5;
  }
}

function contextBackground(ctx, scene, camera, p) {
  if (!p.bg_image) {
    const panel = new THREE.Mesh(slabGeometry(ctx.portrait ? 36 : 34, ctx.portrait ? 64 : 17, 0.4, 0.8, 0.1), materials().slate);   // 9:16 panel 22 x 30 left a black strip under person cards
    panel.position.set(0, ctx.portrait ? 6 : 4.5, -9); panel.receiveShadow = true; scene.add(panel);
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), transparent: true, opacity: 0.22, depthWrite: false }));
    glow.position.set(-3, 7, -8.5); glow.scale.set(26, 16, 1); scene.add(glow);
    return () => {};
  }
  const [w, h] = ctx.portrait ? [1080, 1920] : [1920, 1080];
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'), im = image(p.bg_image);
  const s = Math.max(w / im.naturalWidth, h / im.naturalHeight);
  g.filter = `blur(5px) brightness(${plateDim(im)}) saturate(0.85)`;
  g.drawImage(im, (w - im.naturalWidth * s) / 2, (h - im.naturalHeight * s) / 2, im.naturalWidth * s, im.naturalHeight * s);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  // 9:16 frames are shifted down 10 % (engine setViewOffset): 1.06 left a black strip at the bottom, 1.3 covers it
  const dist = 60, fh = 2 * dist * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * (ctx.portrait ? 1.3 : 1.06);
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(fh * camera.aspect, fh), new THREE.MeshBasicMaterial({ map: tex, fog: false, depthWrite: false }));
  plane.position.z = -dist; plane.renderOrder = -1;
  camera.add(plane); scene.add(camera);   // fills the frame whatever the camera does; the subject in front moves over it
  return (t) => plane.scale.setScalar(1 + 0.035 * t);   // slow push-in on the setting (0.012 read as STILL under a kinetic line)
}

// ---------------------------------------------------------------- person_reveal
/** Card face: the rembg cut-out photo standing on a warm panel, or (no usable CC/PD photo) the person's stickman preset head. */
function portraitTexture(p) {
  const cv = document.createElement('canvas'); cv.width = 768; cv.height = 960;
  const g = cv.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 960); grd.addColorStop(0, '#4a4136'); grd.addColorStop(1, '#1f1b17');
  g.fillStyle = grd; g.fillRect(0, 0, 768, 960);
  if (p.photo) {
    const im = image(p.photo), s = Math.min(700 / im.naturalWidth, 890 / im.naturalHeight);
    const pw = im.naturalWidth * s, ph = im.naturalHeight * s;
    g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 40; g.shadowOffsetY = 12;
    g.drawImage(im, (768 - pw) / 2, 960 - ph, pw, ph);   // cut-out stands on the bottom edge of the card
    g.shadowColor = 'transparent';
  } else {
    g.fillStyle = '#efe6d2'; g.beginPath(); g.arc(384, 430, 300, 0, Math.PI * 2); g.fill();
    drawHead(g, p.preset, 384, 450, 560);
  }
  g.strokeStyle = '#d4af37'; g.lineWidth = 6; g.strokeRect(26, 26, 716, 908);
  g.lineWidth = 2; g.strokeRect(44, 44, 680, 872);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return tex;
}

/** params: { name, role, years, photo (rembg cut-out PNG) + credit ("Photo: Author · CC BY-SA 4.0 · Wikimedia Commons"),
 *            or preset (stickman preset id) when no usable photo exists; bg_image (the setting); tree: { parent, children } } */
function personReveal(ctx, p, dur) {
  if (!p.photo && !p.preset) throw new Error(`person_reveal ${p.name}: a named person needs a photo or a stickman preset`);
  if (p.photo && !p.credit) throw new Error(`person_reveal ${p.name}: a photo needs its credit line`);
  const st = stage(ctx, { radius: 20, grid: false });
  const { scene, camera } = st;
  const bg = contextBackground(ctx, scene, camera, p);
  const card = new THREE.Group();
  const slab = new THREE.Mesh(slabGeometry(5.2, 6.5, 0.3, 0.25, 0.06), [materials().goldSatin, materials().gold]);
  slab.castShadow = true;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 6.0), new THREE.MeshStandardMaterial({ map: portraitTexture(p), roughness: 0.55 }));
  face.position.z = 0.22;
  card.add(slab, face);
  card.position.y = 4.3;
  scene.add(card);
  // family-tree node: parent -> person -> children, drawn as discs and gold links
  const tree = new THREE.Group(); scene.add(tree);
  const nodes = [];
  const mk = (label, x, y, main) => {
    const d = new THREE.Mesh(new THREE.CylinderGeometry(main ? 0.42 : 0.3, main ? 0.42 : 0.3, 0.14, 48), main ? materials().gold : materials().slateLight);
    d.rotation.x = Math.PI / 2; d.position.set(x, y, 0); tree.add(d); nodes.push({ d, label, main });
    return d.position.clone();
  };
  const tx = ctx.portrait ? 0 : 7.2, ty = ctx.portrait ? 12.2 : 1.4;   // portrait: the tree sits above the card, clear of the name
  tree.position.set(tx, ty, 1);
  const links = [];
  const me = p.tree ? mk(p.name, 0, 0, true) : null;   // the mini tree only when the plan gives one
  if (p.tree && p.tree.parent) links.push([mk(p.tree.parent, 0, 1.8, false), me]);
  (p.tree && p.tree.children || []).forEach((c, i, arr) => links.push([me, mk(c, (i - (arr.length - 1) / 2) * 2.2, -1.8, false)]));
  const linkMeshes = links.map(([a, b]) => {
    const curve = new THREE.LineCurve3(a, b);
    const m = new THREE.Mesh(new THREE.TubeGeometry(curve, 8, 0.04, 8, false), materials().gold);
    tree.add(m); return m;
  });
  const enter = 0.2;
  const lead = p.hook ? 1.6 : 0;   // hook (a Short's first shot): entrance and name already complete at 0.3 s, sway and camera still move
  const drop = p.hook && ctx.portrait ? 1.1 : 0;   // ... and the photo sits fully below the hook banner
  return {
    scene, camera,
    update(t) {
      st.tick(t); bg(t);
      const a = t + lead;
      const k = span(a, enter, 1.4, easeOutExpo);
      const cx = ctx.portrait ? 0 : -4.2;
      card.position.x = lerp(cx - 7, cx, k);
      card.position.y = ctx.portrait ? 6.6 - drop : 4.1;
      const amp = (p.photo ? 1 : 1.8) * (ctx.portrait ? 1.8 : 1) * (p.sway ?? 1);   // sway: a short card that must read as MOVING turns wider   // a preset head is a flat drawing with little texture: it needs a wider swing to read as motion; portrait Shorts cut 2 s excerpts after the entrance
      card.rotation.y = lerp(-1.1, 0.28, k) + Math.sin(t * 1.15) * 0.18 * amp;   // the card keeps turning against the setting
      card.rotation.x = Math.sin(t * 0.85) * 0.07 * amp;
      card.position.y += Math.sin(t * 1.45) * 0.18 * amp;
      camera.position.set(lerp(1.8, -0.6, t / dur), ctx.portrait ? 5 : 4.8, (ctx.portrait ? 27 - t * 0.8 : 20.5 - t * 0.3));
      camera.lookAt(0.6, ctx.portrait ? 3.8 : 3.6, 0);
      nodes.forEach((n, i) => {
        const kk = span(t, 1.4 + i * 0.25, 0.6, easeOut);
        n.d.scale.setScalar(Math.max(0.001, kk));
        const s = toScreen(tree.position.clone().add(n.d.position).add(new THREE.Vector3(0, -0.8, 0)), camera);
        ctx.ui.show(`node${i}`, 'p-node', { html: n.label, k: kk, x: s.x, y: s.y });
      });
      linkMeshes.forEach((m, i) => { m.scale.setScalar(1); m.visible = t > 1.6 + i * 0.25; });
      const nx = ctx.portrait ? 50 : 53, ny = ctx.portrait ? 50 + drop * 4.3 : 27;   // 9:16 name block ends above the caption band (61 %)
      ctx.ui.show('name', 'p-name', { typed: p.name, k: span(a, 0.7, 0.9, (x) => x), x: nx, y: ny });
      ctx.ui.show('role', 'p-role', { typed: p.role || '', k: span(a, p.role_at ?? 1.4, 0.9, (x) => x), x: nx, y: ny + (ctx.portrait ? 4.2 : 7.5) });   // role_at: types out on its word
      if (p.years) ctx.ui.show('years', 'p-years', { typed: p.years, k: span(a, 2.0, 0.6, (x) => x), x: nx, y: ny + (ctx.portrait ? 7.6 : 13) });
      ['name', 'role', 'years'].forEach((id) => { const e = ctx.ui.items.get(id); if (e) { e.style.transform = ctx.portrait ? 'translate(-50%,-50%)' : 'translate(0,-50%)'; } });
      const nameEl = ctx.ui.items.get('name');
      if (nameEl && p.name.length > 16) nameEl.style.fontSize = `${Math.round(Math.max(44, 72 * 16 / p.name.length))}px`;   // long names stay inside the frame
      if (p.credit) ctx.ui.show('credit', 'src', { html: p.credit, k: span(a, 1.2, 0.6), x: ctx.portrait ? 50 : 28, y: ctx.portrait ? 45 + drop * 4.3 : 9 });   // clear of the lower third and the caption band
    },
  };
}

// ---------------------------------------------------------------- place_card
/** A real place: its photo framed as a card over a softened copy of itself, with the place name, the credit and an
 *  optional rubber stamp. params: { image, credit, name, sub, title (≤ 7 words, from the script), stamp, stamp_at } */
function placeCard(ctx, p, dur) {
  if (!p.image || !p.credit) throw new Error('place_card needs image and credit');
  const st = stage(ctx, { radius: 20, grid: false });
  const { scene, camera } = st;
  const bg = contextBackground(ctx, scene, camera, { bg_image: p.image });
  const [cw, ch] = ctx.portrait ? [6.4, 4.3] : [9.6, 6.4];
  const cv = document.createElement('canvas'); cv.width = 1536; cv.height = 1024;
  const g = cv.getContext('2d'), im = image(p.image);
  const sc = Math.max(1536 / im.naturalWidth, 1024 / im.naturalHeight);
  g.drawImage(im, (1536 - im.naturalWidth * sc) / 2, (1024 - im.naturalHeight * sc) / 2, im.naturalWidth * sc, im.naturalHeight * sc);
  g.strokeStyle = '#d4af37'; g.lineWidth = 10; g.strokeRect(20, 20, 1496, 984);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const card = new THREE.Group();
  const slab = new THREE.Mesh(slabGeometry(cw + 0.3, ch + 0.3, 0.25, 0.2, 0.05), [materials().goldSatin, materials().gold]);
  slab.castShadow = true;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(cw, ch), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.5 }));
  face.position.z = 0.2;
  card.add(slab, face); scene.add(card);
  const stampAt = p.stamp_at ?? Math.max(1.2, dur * 0.6);
  return {
    scene, camera,
    update(t) {
      st.tick(t); bg(t);
      const k = span(t, 0.05, 1.1, easeOutExpo);
      card.position.set(lerp(9, ctx.portrait ? 0 : 1.2, k), lerp(-3, ctx.portrait ? 5.6 : 4.4, k), 0);
      const sway = ctx.portrait ? 0.3 : 0.16;   // portrait Shorts: a clearer turn so a 2 s excerpt after the entrance still moves
      card.rotation.y = lerp(0.9, -0.16, k) + sway * Math.sin(t * 0.8);     // keeps turning against the drifting setting
      card.rotation.x = lerp(-0.3, 0.05, k) + 0.06 * Math.sin(t * 1.0);
      card.position.y += 0.15 * Math.sin(t * 1.2);
      camera.position.set(lerp(-1.2, 1.0, t / dur), ctx.portrait ? 5.6 : 4.6, (ctx.portrait ? 23 - t * 0.9 : 17 - t * 0.35));
      camera.lookAt(ctx.portrait ? 0 : 0.6, ctx.portrait ? 5.2 : 4.2, 0);
      if (p.title) ctx.ui.show('title', 'title', { html: p.title, k: span(t, 0.5, 0.7), x: 50, y: ctx.portrait ? 14 : 7 });
      if (p.name) ctx.ui.show('pname', 'tag gold', { html: p.name, k: span(t, 0.8, 0.6), x: ctx.portrait ? 50 : 56, y: ctx.portrait ? 60 : 72 });   // portrait: above the Shorts captions (74 %); D2 landscape: above the caption band (82 %+)
      if (p.sub) ctx.ui.show('psub', 'src', { html: p.sub, k: span(t, 1.1, 0.6), x: ctx.portrait ? 50 : 56, y: ctx.portrait ? 63.5 : 77.5 });
      if (p.stamp) { const sk = span(t, stampAt, 0.18); ctx.ui.show('stamp', 'stamp-wrap', { html: `<div class="stamp">${p.stamp}</div>`, k: sk, dy: 0, scale: 1.6 - 0.6 * sk, x: ctx.portrait ? 50 : 62, y: ctx.portrait ? 51 : 58 }); }
      ctx.ui.show('credit', 'src', { html: p.credit, k: span(t, 1.0, 0.6), x: 50, y: 96 });
    },
  };
}

// ---------------------------------------------------------------- light_reveal
/** A dark room found by a torch: the setting image stays almost black except where the beam falls; the beam sweeps in
 *  from `from` and settles on `focus`, dust drifts in it, and engraved letters appear one by one at letters_at.
 *  params: { image, from: [x, y], focus: [x, y] (design px of 1920x1080), settle (s), letters: 'GJR', letters_at: [s..],
 *            letters_pos: [x, y], letters_size, radius } */
function lightReveal(ctx, p, dur) {
  if (!p.image || !p.focus) throw new Error('light_reveal needs image and focus');
  const NS = 'http://www.w3.org/2000/svg';
  const mk = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); Object.entries(attrs).forEach(([a, v]) => e.setAttribute(a, v)); parent.appendChild(e); return e; };
  const svg = mk('svg', { viewBox: ctx.portrait ? '420 0 1080 1080' : '0 0 1920 1080', preserveAspectRatio: 'xMidYMid slice' }, ctx.art);
  const defs = mk('defs', {}, svg);
  const rg = mk('radialGradient', { id: 'lr-spot' }, defs);
  [['0', 1], ['0.55', 0.75], ['1', 0]].forEach(([o, a]) => mk('stop', { offset: o, 'stop-color': '#fff', 'stop-opacity': a }, rg));
  const lg = mk('linearGradient', { id: 'lr-cone', x1: '0', y1: '0', x2: '1', y2: '1' }, defs);
  [['0', 0.0], ['0.7', 0.10], ['1', 0.16]].forEach(([o, a]) => mk('stop', { offset: o, 'stop-color': '#ffe7b0', 'stop-opacity': a }, lg));
  const mask = mk('mask', { id: 'lr-mask', maskUnits: 'userSpaceOnUse', x: 0, y: 0, width: 1920, height: 1080 }, defs);
  mk('rect', { x: 0, y: 0, width: 1920, height: 1080, fill: '#000' }, mask);
  const spot = mk('ellipse', { fill: 'url(#lr-spot)' }, mask);
  const R = p.radius || 300;
  mk('image', { href: p.image, x: 0, y: 0, width: 1920, height: 1080, preserveAspectRatio: 'xMidYMid slice', style: 'filter:brightness(0.46) saturate(0.75)' }, svg);
  const lit = mk('g', { mask: 'url(#lr-mask)' }, svg);
  mk('image', { href: p.image, x: 0, y: 0, width: 1920, height: 1080, preserveAspectRatio: 'xMidYMid slice', style: 'filter:brightness(1.12) saturate(1.1) sepia(0.15)' }, lit);
  const cone = mk('path', { fill: 'url(#lr-cone)' }, svg);
  const src = p.source || [-260, -220];
  const rnd = mulberry32(7);
  const motes = Array.from({ length: 46 }, () => ({ u: rnd() * 2 - 1, v: rnd() * 2 - 1, sp: 6 + rnd() * 14, ph: rnd() * 6.28, r: 1 + rnd() * 2.2, e: mk('circle', { fill: '#fff4d6' }, svg) }));
  const letters = (p.letters || '').split('');
  const [lx, ly] = p.letters_pos || p.focus;
  const size = p.letters_size || 64;
  const glyphs = letters.map((ch, i) => {
    const x = lx + (i - (letters.length - 1) / 2) * size * 0.95;
    const gg = mk('g', {}, svg);
    mk('text', { x, y: ly + 2, 'text-anchor': 'middle', 'font-family': 'Playfair, serif', 'font-weight': 700, 'font-size': size, fill: '#3a1d0e', opacity: 0.8 }, gg).textContent = ch;   // the cut
    mk('text', { x, y: ly, 'text-anchor': 'middle', 'font-family': 'Playfair, serif', 'font-weight': 700, 'font-size': size, fill: '#f1cf68', stroke: '#8a5a17', 'stroke-width': 1.2 }, gg).textContent = ch;
    return gg;
  });
  const at = p.letters_at || letters.map((_, i) => 0.8 + i * 0.2);
  const settle = p.settle ?? Math.min(dur * 0.55, 2.2);
  const [fx, fy] = p.focus, [sx, sy] = p.from || [p.focus[0] - 620, p.focus[1] - 120];
  return {
    scene: null,
    update(t) {
      const k = easeInOut(clamp01(t / settle));
      const wob = 1 - 0.65 * k;                       // a hand-held torch: wanders while searching, steadier once it finds the chair
      const cx = lerp(sx, fx, k) + wob * 26 * Math.sin(t * 2.3) + wob * wob * 7 * Math.sin(t * 5.1);   // the fast hand shake fades once the torch settles (QA reads it as jitter)
      const cy = lerp(sy, fy, k) + wob * 18 * Math.cos(t * 1.9) + wob * wob * 5 * Math.sin(t * 4.3);
      const r = R * (0.92 + 0.06 * Math.sin(t * 1.7));
      spot.setAttribute('cx', cx.toFixed(1)); spot.setAttribute('cy', cy.toFixed(1));
      spot.setAttribute('rx', (r * 1.25).toFixed(1)); spot.setAttribute('ry', r.toFixed(1));
      const ang = Math.atan2(cy - src[1], cx - src[0]) + Math.PI / 2;
      const ex = Math.cos(ang) * r * 1.1, ey = Math.sin(ang) * r * 1.1;
      cone.setAttribute('d', `M${src[0]} ${src[1]} L${(cx + ex).toFixed(1)} ${(cy + ey).toFixed(1)} L${(cx - ex).toFixed(1)} ${(cy - ey).toFixed(1)}Z`);
      motes.forEach((m) => {   // dust inside the beam, drifting up
        const yy = cy + m.v * r - ((t * m.sp + m.ph * 40) % (2 * r)) + r;
        const xx = cx + m.u * r * 1.1 + 6 * Math.sin(t * 0.9 + m.ph);
        const d = Math.hypot((xx - cx) / (r * 1.25), (yy - cy) / r);
        m.e.setAttribute('cx', xx.toFixed(1)); m.e.setAttribute('cy', yy.toFixed(1)); m.e.setAttribute('r', m.r);
        m.e.setAttribute('opacity', (Math.max(0, 1 - d) * 0.55).toFixed(3));
      });
      glyphs.forEach((gg, i) => {
        const near = clamp01(1.4 - Math.hypot(lx - cx, ly - cy) / r);
        gg.setAttribute('opacity', (span(t, at[i], 0.25) * (0.35 + 0.65 * near)).toFixed(3));
      });
    },
  };
}

// ---------------------------------------------------------------- ownership_web_3d
/** params: { nodes: [{ id, label, sub, level, x, color }], edges: [{ from, to, label, at }], focus: [{ at, node }], kicker, title } */
function ownershipWeb(ctx, p, dur) {
  const st = stage(ctx, { radius: 26, gridSpeed: 0.6, floorY: -0.6 });
  const { scene, camera } = st;
  const LV = 4.2, XS = ctx.portrait ? 3.6 : 5.6;
  const pos = new Map();
  const blocks = p.nodes.map((n, i) => {
    const w = n.w || 4.2;
    const mat = n.color === 'trust' ? materials().gold : n.color === 'listed' ? materials().accent : materials().slateLight;
    const b = new THREE.Mesh(slabGeometry(w, 1.6, 2.2, 0.18, 0.06), mat);
    b.castShadow = true; b.receiveShadow = true;
    const v = new THREE.Vector3(n.x * XS, n.level * LV + 0.8, (n.z || 0) * 3);
    b.position.copy(v);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.94, 1.4), new THREE.MeshBasicMaterial({ map: labelTexture([n.label, n.sub || ''].filter(Boolean), { w: 1024, h: 340, sizes: [92, 54], color: n.color === 'trust' ? '#1b1f27' : '#F5F1E6' }), transparent: true }));
    face.position.set(0, 0, 1.18); b.add(face);
    scene.add(b);
    pos.set(n.id, v);
    return { n, b, v, at: n.at ?? -0.35 + i * 0.12 };   // the structure is already rising on frame 1
  });
  const beams = p.edges.map((e, i) => {
    const a = pos.get(e.from), b = pos.get(e.to);
    const mid = a.clone().add(b).multiplyScalar(0.5); mid.z += 1.6;
    const curve = new THREE.QuadraticBezierCurve3(a, mid, b);
    const geo = new THREE.TubeGeometry(curve, 64, 0.09, 10, false);
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xf2d27a, emissive: 0xb08a20, emissiveIntensity: 1.0, metalness: 0.6, roughness: 0.3 }));
    scene.add(m);
    const pulses = [0, 0.33, 0.66].map(() => {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
      s.scale.setScalar(1.1); scene.add(s); return s;
    });
    return { e, m, curve, total: geo.index.count, pulses, at: e.at ?? 1 + i * 0.5 };
  });
  const focus = (p.focus && p.focus.length ? p.focus : [{ at: 0, node: p.nodes[0].id }]).map((f) => ({ ...f, v: pos.get(f.node) }));
  // the camera is fitted to the boxes' bounds (a fixed 30-unit view cut wide or 3-level charts in 16:9 and left 9:16
  // boxes ~5 px tall); the overview frames every box, a focus move stays far enough to keep most of the chart
  const xs = blocks.flatMap((b) => [b.v.x - (b.n.w || 4.2) / 2, b.v.x + (b.n.w || 4.2) / 2]), ys = blocks.flatMap((b) => [b.v.y - 0.8, b.v.y + 0.8]);
  const allC = new THREE.Vector3((Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2, 0);
  const tanV = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)), tanH = tanV * camera.aspect;
  const fitD = Math.max((Math.max(...xs) - Math.min(...xs)) / 2 / tanH * 1.65, (Math.max(...ys) - Math.min(...ys)) / 2 / tanV * 1.75) + 1.5;   // vertical room for the kicker
  const view = (x, y, d) => ({ pos: [x + d * 0.06, y + d * 0.14, allC.z + d], look: [x, y + d * tanV * 0.08, allC.z] });   // look a little high: the chart sits below the kicker
  const keys = [{ t: 0, ...view(allC.x, allC.y, fitD) }];
  // a focus drifts a third of the way toward its node and in 8 %: every box stays in frame (a close-up cut its neighbours)
  focus.forEach((f) => keys.push({ t: f.at + 0.8, ...view(allC.x + (f.v.x - allC.x) / 3, allC.y + (f.v.y - allC.y) / 3, fitD * 0.92) }));
  keys.push({ t: dur, pos: [keys[keys.length - 1].pos[0] - 3, keys[keys.length - 1].pos[1] + 1, keys[keys.length - 1].pos[2] + 2], look: keys[keys.length - 1].look });
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      cameraPath(camera, keys, t);
      camera.position.x += t * 0.3; camera.position.z -= t * 0.15;   // steady dolly: near and far blocks separate (gentler, it carried wide charts out of frame)
      if (p.kicker) ctx.ui.show('kicker', 'kicker', { html: p.kicker, k: span(t, 0.1, 0.5), x: 50, y: 8 });
      blocks.forEach((b) => {
        const k = span(t, b.at, 0.7, easeOut);
        b.b.position.set(b.v.x, b.v.y + (1 - k) * -3, b.v.z);
        b.b.scale.setScalar(Math.max(0.001, k));
      });
      beams.forEach((bm, i) => {
        const k = span(t, bm.at, 0.9);
        bm.m.geometry.setDrawRange(0, Math.floor(bm.total * k / 6) * 6);
        bm.pulses.forEach((s, j) => {
          const ph = ((t - bm.at - 0.9) * 0.55 + j / 3) % 1;
          const live = t > bm.at + 0.9;
          s.visible = live;
          if (live) s.position.copy(bm.curve.getPoint(ph));   // money flows up: edges are listed child -> holder
        });
        if (bm.e.label) {
          const s = toScreen(bm.curve.getPoint(0.5), camera);
          ctx.ui.show(`e${i}`, 'pct', { html: bm.e.label, k: span(t, bm.at + 0.5, 0.5), x: s.x, y: s.y, scale: 0.8 });
        }
      });
    },
  };
}

// ---------------------------------------------------------------- timeline_3d
/** params: { events: [{ year, label, at }], kicker, title } */
function timeline3d(ctx, p, dur) {
  // no empty grey floor: a brighter sky and a dark slab under the rail; `floor: true` restores the gold grid
  const st = stage(ctx, p.floor === true ? { radius: 26, gridSpeed: 0.9 } : { radius: 26, grid: false, top: 0x949db4, bottom: 0x535b6c, glowStrength: 0.6 });
  const { scene, camera } = st;
  // each card carries its year and its own label on the face (no floating labels to stack up); the camera frames the
  // last 3 landed cards (2 in 9:16) square on, so every card in frame is whole
  const SP = 7.6, CW = 6.4, CHT = 4.0, WIN = ctx.portrait ? 2 : 3;
  const ev = p.events.map((e, i) => ({ ...e, x: i * SP, at: e.at ?? 0.6 + i * Math.max(1.2, (dur - 1.4) / p.events.length) }));
  const centre = ev.map((_, i) => { const a = Math.max(0, i - WIN + 1), b = Math.min(ev.length - 1, a + WIN - 1); return (ev[a].x + ev[b].x) / 2; });
  const dist = ctx.portrait ? 26 : 22.5;
  const len = (ev.length - 1) * SP;
  if (p.floor !== true) {
    const slab = new THREE.Mesh(slabGeometry(len + 26, 12, 0.3, 0.5), materials().slateLight);
    slab.rotation.x = -Math.PI / 2; slab.position.set(len / 2, -0.3, 0); slab.receiveShadow = true; scene.add(slab);
  }
  const rail = new THREE.Mesh(new THREE.BoxGeometry(len + 30, 0.16, 0.3), new THREE.MeshStandardMaterial({ color: 0xf2d27a, emissive: 0x9c7a1e, emissiveIntensity: 0.8, metalness: 0.7, roughness: 0.3 }));
  rail.position.set(len / 2, 0.4, 0); scene.add(rail);
  const pulse = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
  pulse.scale.setScalar(2.4); scene.add(pulse);
  const cards = ev.map((e) => {
    const g = new THREE.Group(); g.position.set(e.x, 0, 0); scene.add(g);
    const node = new THREE.Mesh(new THREE.SphereGeometry(0.42, 32, 16), materials().gold); node.position.y = 0.45; node.castShadow = true;
    const lines = wrapWords(e.card || e.label || '', 17);
    if (lines.length > 3) kitIssue(`timeline label needs ${lines.length} lines (max 3 of ~17 chars): ${e.label}`);
    const card = new THREE.Mesh(slabGeometry(CW, CHT, 0.2, 0.18, 0.04), [materials().slateLight, materials().gold]);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(CW - 0.3, CHT - 0.3), new THREE.MeshBasicMaterial({ map: labelTexture([String(e.year), ...lines], { w: 1024, h: 640, sizes: [124, 96], color: '#F2D27A' }), transparent: true }));
    face.position.z = 0.16; card.add(face); card.castShadow = true;
    g.add(node, card);
    return { e, g, node, card };
  });
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      let cx = centre[0];
      ev.forEach((e, i) => { if (i && t >= e.at - 1.0) cx = lerp(centre[i - 1], centre[i], span(t, e.at - 1.0, 0.9)); });
      camera.position.set(cx + Math.sin(t * 0.35) * 0.5, 3.4 + Math.sin(t * 0.25) * 0.3, dist - Math.min(t, 8) * 0.08); camera.lookAt(cx, ctx.portrait ? 2.0 : 2.2, 0);   // cards above the lower third (16:9) / the caption band (9:16)
      pulse.position.set(((t * 6) % (len + 18)) - 9, 0.5, 0.1);
      if (p.kicker) ctx.ui.show('kicker', 'kicker', { html: p.kicker, k: span(t, 0.1, 0.5), x: 50, y: 9 });
      cards.forEach((c, i) => {
        const k = i === 0 ? span(t, Math.min(0, c.e.at - 1.0), 0.9, easeOutExpo) : span(t, c.e.at - 1.0, 0.9, easeOutExpo);
        c.card.position.set(0, lerp(-2.5, 3.2, k), lerp(3, 0, k));
        c.card.rotation.set(lerp(-1.2, -0.04, k), 0, 0);
        c.card.visible = k > 0.001;
        c.node.scale.setScalar(0.5 + 0.5 * span(t, c.e.at - 0.3, 0.4));
      });
    },
  };
}

// ---------------------------------------------------------------- document_3d
function paperTexture(p, page) {
  const W = 1536, H = 2048;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  const grd = g.createLinearGradient(0, 0, W, H); grd.addColorStop(0, '#e2d7bd'); grd.addColorStop(1, '#c9ba96');
  g.fillStyle = grd; g.fillRect(0, 0, W, H);
  const rnd = mulberry32(11 + page);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(120,100,60,${rnd() * 0.05})`; g.fillRect(rnd() * W, rnd() * H, 2, 2); }   // paper fibre
  // D1 letterhead page: issuer, reference and date, subject, the key claim in full (auto-fitted, never cut) and only a few
  // light ruled lines as body (never invented wording). Anything that cannot fit is reported to the build-time look check.
  const M = 170, maxW = W - 2 * M;
  g.fillStyle = '#1f2a44'; g.textAlign = 'center';
  // no imitation letterhead of a real body (it could pass as a real record): the header says what this is, the
  // issuer is a plain "From:" line
  fitLine(g, 'RECONSTRUCTED SUMMARY · NOT THE ORIGINAL', W / 2, 150, W - 260, 700, 50, 30, 'Playfair');
  g.strokeStyle = '#1f2a44'; g.lineWidth = 4; g.beginPath(); g.moveTo(M - 40, 205); g.lineTo(W - M + 40, 205); g.stroke();
  g.lineWidth = 1.5; g.beginPath(); g.moveTo(M - 40, 217); g.lineTo(W - M + 40, 217); g.stroke();
  g.fillStyle = '#3a3a3a'; g.font = '500 36px Inter';
  const from = [p.issuer && `From: ${p.issuer}`, p.ref && `Ref: ${p.ref}`].filter(Boolean).join(' · ');
  if (from) { g.textAlign = 'left'; fitLine(g, from, M, 300, maxW * 0.62, 500, 36, 22, 'Inter'); }
  if (p.date) { g.textAlign = 'right'; g.font = '500 36px Inter'; g.fillText(`Date: ${p.date}`, W - M, 300); }
  g.textAlign = 'left'; g.fillStyle = '#1a1a1a';
  const subj = fitBlock(g, `Subject: ${p.title || ''}`, M, 400, maxW, 600, [50, 46, 42, 38, 34], 2);
  g.fillStyle = 'rgba(40,40,40,0.13)';
  let y = subj.bottom + 70;
  for (let r = 0; r < 3; r++, y += 62) g.fillRect(M, y, (0.6 + rnd() * 0.35) * maxW, 12);
  g.fillStyle = '#121212';
  // quote marks only for the source's exact words (`quote: true`); a summary stays unquoted
  const keyText = p.quote ? `“${p.key}”` : p.key;
  const key = page === 1 ? fitBlock(g, keyText, M, y + 70, maxW, 600, [74, 68, 62, 56, 50, 46, 42, 40], 4, 6) : { lines: [], bottom: y };
  // the stamp lands in its own clear band under the key lines, never on text
  const stampY = page === 1 && p.stamp ? key.bottom + 250 : null;
  if (stampY && stampY + 210 > H - (p.signature ? 300 : 130)) kitIssue(`document stamp has no clear room under the key line: ${p.stamp}`);
  y = key.bottom + 60 + (stampY ? 420 : 0);
  g.fillStyle = 'rgba(40,40,40,0.13)';
  for (let r = 0; r < 4 && y < H - 300; r++, y += 62) g.fillRect(M, y, (0.5 + rnd() * 0.4) * maxW, 12);
  if (page === 1 && p.signature) { g.font = 'italic 600 54px Playfair'; g.fillStyle = '#1e2a4a'; g.textAlign = 'right'; g.fillText(p.signature, W - 180, H - 230); }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16;
  const keyTop = key.lines.length ? key.lines[0].y - key.size * 0.85 : 760, keyBottom = key.lines.length ? key.lines[key.lines.length - 1].y + key.size * 0.3 : keyTop + 80;
  return { tex, keyTop, keyH: keyBottom - keyTop, lines: key.lines, size: key.size || 60, subjTop: 120, W, H, stampY };
}
const kitIssue = (m) => (window.__kitIssues = window.__kitIssues || []).push(m);
/** Words wrapped into lines of about `chars` characters (the whole text; the caller reports too many lines). */
function wrapWords(text, chars) {
  const out = [''];
  String(text).split(/\s+/).filter(Boolean).forEach((w) => {
    const last = out[out.length - 1];
    if (last && (last + ' ' + w).length > chars) out.push(w); else out[out.length - 1] = last ? last + ' ' + w : w;
  });
  return out.filter(Boolean);
}
/** One line, shrunk from `size` to `min` until it fits maxW (reported when it never does). */
function fitLine(g, text, x, y, maxW, weight, size, min, family) {
  let s = size;
  do { g.font = `${weight} ${s}px ${family}`; s -= 2; } while (g.measureText(text).width > maxW && s >= min);
  if (g.measureText(text).width > maxW + 1) kitIssue(`document line does not fit: ${text}`);
  g.fillText(text, x, y);
}
/** A wrapped block at the largest size whose lines fit `lines` (else `most` at the smallest); the whole text, never cut. */
function fitBlock(g, text, x, y, maxW, weight, sizes, lines, most = lines) {
  const split = (s) => {
    g.font = `${weight} ${s}px Inter`;
    const out = [''];
    String(text || '').split(/\s+/).filter(Boolean).forEach((w) => {
      const test = out[out.length - 1] ? out[out.length - 1] + ' ' + w : w;
      if (g.measureText(test).width > maxW && out[out.length - 1]) out.push(w); else out[out.length - 1] = test;
    });
    return out;
  };
  let size = sizes[sizes.length - 1], ls = split(size);
  for (const s of sizes) { const l = split(s); if (l.length <= lines) { size = s; ls = l; break; } }
  g.font = `${weight} ${size}px Inter`;
  if (ls.length > most || ls.some((l) => g.measureText(l).width > maxW + 1)) kitIssue(`document text does not fit: ${String(text).slice(0, 80)}`);
  const lh = size * 1.28, out = ls.map((l, i) => { g.fillText(l, x, y + i * lh); return { y: y + i * lh, w: g.measureText(l).width }; });
  return { lines: out, size, bottom: y + (ls.length - 1) * lh + size * 0.3 };
}
function stampTexture(text, colorHex = '#a3201a') {
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 420;
  const g = cv.getContext('2d');
  g.strokeStyle = colorHex; g.fillStyle = colorHex; g.lineWidth = 16;
  g.strokeRect(30, 30, 964, 360); g.lineWidth = 5; g.strokeRect(58, 58, 908, 304);
  g.font = '800 120px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 512, 212, 860);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
function woodTexture() {
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 1024;
  const g = cv.getContext('2d');
  g.fillStyle = '#4a3322'; g.fillRect(0, 0, 1024, 1024);
  const rnd = mulberry32(5);
  for (let i = 0; i < 140; i++) {
    g.strokeStyle = `rgba(${30 + rnd() * 40},${18 + rnd() * 22},${8 + rnd() * 12},${0.25 + rnd() * 0.35})`;
    g.lineWidth = 1 + rnd() * 4; g.beginPath();
    const y = rnd() * 1024; g.moveTo(0, y);
    for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 10 + rnd() * 4);
    g.stroke();
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(3, 2);
  return tex;
}

/** params: { title, title2, date, key, keyRow, signature, stamp, stampColor, redact, at: { turn, highlight, stamp, redact } } */
function document3d(ctx, p, dur) {
  const scene = new THREE.Scene();
  scene.environment = ctx.shared.envMap; scene.environmentIntensity = 0.5;
  scene.background = new THREE.Color(0x2a221a);
  const camera = new THREE.PerspectiveCamera(ctx.portrait ? 50 : 32, ctx.aspect, 0.1, 200);
  const desk = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), new THREE.MeshPhysicalMaterial({ map: woodTexture(), roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.3 }));
  desk.rotation.x = -Math.PI / 2; desk.receiveShadow = true; scene.add(desk);
  const lamp = new THREE.SpotLight(0xffe2b0, 300, 60, 0.6, 0.7, 1.6); lamp.position.set(-6, 16, 6); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.radius = 5;
  const fill = new THREE.HemisphereLight(0xd8deea, 0x3a2a18, 0.55);
  scene.add(lamp, lamp.target, fill);
  const at = { turn: 0.5, highlight: 1.8, stamp: 3.0, redact: 3.8, ...(p.at || {}) };
  const pages = [paperTexture(p, 1), paperTexture(p, 0)];   // [under page with the key line, top page]
  at.stamp = Math.max(at.stamp, at.highlight + 0.45 * pages[0].lines.length + 0.3);   // the key is read before the stamp falls
  if (p.stamp && at.stamp > dur - 0.8) kitIssue(`document stamp "${p.stamp}" would land ${at.stamp.toFixed(1)} s into a ${dur.toFixed(1)} s shot (highlight earlier or drop the stamp)`);
  const PW = 6, PH = 8;
  const mkPage = (tex, y) => {
    const geo = new THREE.PlaneGeometry(PW, PH, 48, 1);
    geo.translate(PW / 2, 0, 0);   // hinge on the left edge
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, side: THREE.DoubleSide }));
    m.rotation.x = -Math.PI / 2; m.position.set(-PW / 2, y, 0); m.castShadow = true; m.receiveShadow = true;
    m.userData.base = geo.attributes.position.array.slice();
    scene.add(m); return m;
  };
  const under = mkPage(pages[0].tex, 0.02);
  const top = mkPage(pages[1].tex, 0.045);
  // highlighter: one bar per wrapped key line, as long as that line (page-space -> world), swept line by line
  const pg = pages[0], kTop = pg.keyTop / pg.H, kH = pg.keyH / pg.H;
  const hlW = PW * 0.8, hlZ = -PH / 2 + (kTop + kH / 2) * PH;
  const hls = pg.lines.map((ln) => {
    const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0.5, 0, 0);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0xffd84a, transparent: true, opacity: 0.42, depthWrite: false }));
    m.rotation.x = -Math.PI / 2;
    m.position.set(-PW / 2 + ((170 - 12) / pg.W) * PW, 0.03, -PH / 2 + ((ln.y - pg.size * 0.32) / pg.H) * PH);
    m.userData.w = Math.min(((ln.w + 24) / pg.W) * PW, PW * (1 - (2 * (170 - 12)) / pg.W));   // never past the page's right margin onto the desk
    m.scale.set(0.001, ((pg.size * 1.15) / pg.H) * PH, 1);
    scene.add(m); return m;
  });
  const stampZ = pg.stampY ? -PH / 2 + (pg.stampY / pg.H) * PH : hlZ + (kH * PH) / 2 + 1.0;   // its clear band under the key line, so one frame holds both
  const cz = p.stamp ? (hlZ + stampZ) / 2 : hlZ + 0.4;
  let stamp = null;
  if (p.stamp) {
    stamp = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.3), new THREE.MeshBasicMaterial({ map: stampTexture(p.stamp, p.stampColor), transparent: true, opacity: 0.85, depthWrite: false }));
    stamp.rotation.x = -Math.PI / 2; scene.add(stamp);
  }
  let bar = null;
  if (p.redact) {
    const g = new THREE.PlaneGeometry(1, 0.34); g.translate(0.5, 0, 0);
    bar = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x0b0b0b })); bar.rotation.x = -Math.PI / 2; scene.add(bar);
  }
  const curl = (mesh, k) => {   // page turn: rotate about the left edge with a travelling bend
    const a = mesh.geometry.attributes.position, b = mesh.userData.base;
    const ang = Math.PI * easeInOut(k);
    for (let i = 0; i < a.count; i++) {
      const x = b[i * 3], y = b[i * 3 + 1];
      const u = x / PW;
      const bend = Math.sin(Math.PI * u) * Math.sin(ang) * 0.9;
      const r = x;
      a.setXYZ(i, r * Math.cos(ang), y, r * Math.sin(ang) + bend);
    }
    a.needsUpdate = true; mesh.geometry.computeVertexNormals();
  };
  // caption "Illustrative reconstruction · source: …": first part is the badge line, the rest its source line
  const [, ...rest] = String(p.caption || '').split(/\s+·\s+/);
  const src = rest.join(' · ');
  const badge = `Illustrative reconstruction${src ? `<span>${src.charAt(0).toUpperCase()}${src.slice(1)}</span>` : ''}`;
  return {
    scene, camera,
    update(t) {
      // opens on the letterhead and subject, glides down to the key lines (and stamp) by the time the highlight
      // starts; full page width in frame, push <= 1.15x on text
      const u = easeInOut(Math.min(1, t / dur)), d = lerp(ctx.portrait ? 15 : 8.1, ctx.portrait ? 15 / 1.15 : 8.1 / 1.05, u);   // 16:9 pushes 1.05x, the subject line stays in frame
      const z0 = ctx.portrait ? cz - 0.6 : Math.max(-PH / 2 + 2.1, cz - 1.9), g = easeInOut(Math.min(1, t / Math.max(0.8, at.highlight + 0.4)));
      const z = lerp(z0, cz, g);
      camera.position.set(lerp(0.3, -0.3, u), d * 0.93, z + d * 0.37);
      camera.lookAt(0, 0, z);
      lamp.target.position.set(0, 0, 0);
      curl(top, span(t, at.turn, 0.7, (x) => x));   // 0.7 s turn (1.3 s left a blank cover sheet on screen at 0.6 s)
      top.visible = span(t, at.turn, 0.7, (x) => x) < 0.995;
      hls.forEach((m, i) => { m.scale.x = Math.max(0.001, m.userData.w * span(t, at.highlight + i * 0.45, 0.7, (x) => Math.min(1, Math.max(0, x)))); });   // clamped (an unclamped sweep kept growing onto the desk)
      if (stamp) {
        const k = span(t, at.stamp, 0.35, easeOut);
        stamp.position.set(0.25, 0.05 + (1 - k) * 1.2, stampZ);   // a short drop (from 4 units up it swept over the key line)
        stamp.rotation.z = -0.18 + (1 - k) * 0.3;
        stamp.scale.setScalar(lerp(1.08, 0.85, k)); stamp.visible = t >= at.stamp;
      }
      if (bar) { bar.position.set(-PW / 2 + PW * 0.1, 0.035, hlZ + kH * PH * 0.9); bar.scale.x = Math.max(0.001, hlW * 0.7 * span(t, at.redact, 0.8)); }
      if (p.kicker) ctx.ui.show('kicker', 'kicker lbl-plate', { html: p.kicker, k: span(t, 0.1, 0.5), x: 50, y: ctx.portrait ? 6.5 : 76 });   // on a plate; 16:9 below the key lines (at the top it sat on the subject line)
      ctx.ui.show('docfade', 'doc-fade', { html: '', k: 1 });   // soft top/bottom edge fade, no page line cut sharp by the frame
      ctx.ui.show('badge', 'doc-badge', { html: badge, k: 1 });   // every reconstruction says so from frame 1, fixed corner on a dark plate
    },
  };
}

// ---------------------------------------------------------------- boardroom_vote
function cityTexture() {
  const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 512;
  const g = cv.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 512); grd.addColorStop(0, '#3b4a66'); grd.addColorStop(1, '#a07a4a');
  g.fillStyle = grd; g.fillRect(0, 0, 2048, 512);
  const rnd = mulberry32(21);
  for (let i = 0; i < 90; i++) {
    const w = 30 + rnd() * 80, h = 120 + rnd() * 330, x = rnd() * 2048;
    g.fillStyle = `rgba(${20 + rnd() * 20},${24 + rnd() * 20},${36 + rnd() * 20},0.9)`; g.fillRect(x, 512 - h, w, h);
    for (let k = 0; k < 40; k++) { if (rnd() < 0.5) { g.fillStyle = `rgba(255,${200 + rnd() * 50},${120 + rnd() * 60},${0.4 + rnd() * 0.5})`; g.fillRect(x + 4 + rnd() * (w - 10), 512 - h + 6 + rnd() * (h - 12), 4, 6); } }
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = THREE.RepeatWrapping;
  return tex;
}

/** params: { title, kicker, seats: [{ name, vote, at }], tally: true } */
function boardroomVote(ctx, p, dur) {
  const scene = new THREE.Scene();
  scene.environment = ctx.shared.envMap; scene.environmentIntensity = 0.6;
  scene.background = new THREE.Color(0x232833);
  const camera = new THREE.PerspectiveCamera(ctx.portrait ? 56 : 36, ctx.aspect, 0.1, 300);
  const n = p.seats.length;
  const L = Math.max(10, n * 2.6);
  const wood = new THREE.MeshPhysicalMaterial({ map: woodTexture(), color: 0x6a4a32, roughness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.15 });
  const table = new THREE.Mesh(new THREE.BoxGeometry(L, 0.25, 4.2), wood); table.position.y = 2.4; table.castShadow = true; table.receiveShadow = true;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(120, 80), new THREE.MeshStandardMaterial({ color: 0x3a3029, roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true;
  const cityTex = cityTexture();
  const windowWall = new THREE.Mesh(new THREE.PlaneGeometry(L * 3.2, 9), new THREE.MeshBasicMaterial({ map: cityTex }));
  windowWall.position.set(0, 4.5, -9);
  const mullionMat = new THREE.MeshStandardMaterial({ color: 0x15181e, metalness: 0.6, roughness: 0.4 });
  for (let i = -6; i <= 6; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.12, 9, 0.12), mullionMat); m.position.set(i * L * 0.25, 4.5, -8.9); scene.add(m); }
  scene.add(table, floor, windowWall);
  const leather = new THREE.MeshPhysicalMaterial({ color: 0x1e1a18, roughness: 0.45, clearcoat: 0.3, sheen: 0.4 });
  const brass = materials().gold;
  const seats = p.seats.map((s, i) => {
    const x = (i - (n - 1) / 2) * (L / n);
    const chair = new THREE.Group(); chair.position.set(x, 0, -3.2);
    const seat = new THREE.Mesh(slabGeometry(1.5, 1.5, 0.3, 0.2, 0.05), leather); seat.rotation.x = -Math.PI / 2; seat.position.y = 1.6;
    const back = new THREE.Mesh(slabGeometry(1.5, 2.4, 0.3, 0.25, 0.05), leather); back.position.set(0, 3.0, -0.75);
    [seat, back].forEach((m) => { m.castShadow = true; chair.add(m); });
    scene.add(chair);
    const plate = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.42, 0.42), brass); plate.castShadow = true;
    const plateFace = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.36), new THREE.MeshBasicMaterial({ map: labelTexture([s.name], { w: 1024, h: 216, sizes: [100], color: '#1b1408' }), transparent: true }));
    plateFace.position.z = 0.215; plate.add(plateFace);
    scene.add(plate);
    const card = new THREE.Group(); scene.add(card);
    const vote = (s.vote || '').toUpperCase();
    const front = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.7), new THREE.MeshStandardMaterial({ map: labelTexture([vote || '—'], { w: 512, h: 680, sizes: [200], bg: vote === 'YES' ? '#2e8b57' : vote === 'NO' ? '#c0392b' : '#5a6070', color: '#F5F1E6' }) }));
    const backFace = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.7), new THREE.MeshStandardMaterial({ map: labelTexture(['VOTE'], { w: 512, h: 680, sizes: [140], bg: '#e9e3d3', color: '#9c7a1e', border: '#d4af37' }) }));
    backFace.rotation.y = Math.PI; front.position.z = 0.01; backFace.position.z = -0.01;
    card.add(front, backFace); card.position.set(x, 3.5, 0.5);
    return { s, x, plate, card, vote, at: s.at ?? 0.8 + i * 0.6 };
  });
  const pend = [];
  for (let i = 0; i < 3; i++) {
    const l = new THREE.PointLight(0xffd9a0, 60, 14, 1.8); l.position.set((i - 1) * L * 0.33, 6.5, 0.8); scene.add(l); pend.push(l);
    const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.7, 0.4, 32, 1, true), new THREE.MeshStandardMaterial({ color: 0xd4af37, emissive: 0xffc870, emissiveIntensity: 0.8, side: THREE.DoubleSide, metalness: 0.8, roughness: 0.3 }));
    shade.position.set((i - 1) * L * 0.33, 6.9, 0.8); scene.add(shade);
  }
  const key = new THREE.DirectionalLight(0xfff0d8, 2.2); key.position.set(6, 14, 10); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5;
  Object.assign(key.shadow.camera, { left: -L, right: L, top: 12, bottom: -12 });
  scene.add(key, new THREE.HemisphereLight(0xc8d2e4, 0x3a2a18, 1.1));
  return {
    scene, camera,
    update(t) {
      cityTex.offset.x = t * 0.004;
      const sweep = lerp(-L * 0.35, L * 0.35, easeInOut(t / dur));
      camera.position.set(sweep, 5.6, (ctx.portrait ? 18 : 11.5)); camera.lookAt(sweep * 0.6, 3.1, 0);
      if (p.kicker) ctx.ui.show('kicker', 'kicker', { html: p.kicker, k: span(t, 0.1, 0.5), x: 50, y: 8 });
      if (p.title) ctx.ui.show('title', 'title', { html: p.title, k: span(t, 0.3, 0.6), x: 50, y: 14, scale: 0.85 });
      let yes = 0, no = 0;
      seats.forEach((s, i) => {
        const drop = span(t, s.at - 0.6, 0.5, easeOut);
        s.plate.position.set(s.x, 2.73 + (1 - drop) * 3, 1.5); s.plate.visible = drop > 0;
        s.plate.rotation.x = -0.25;
        const flip = span(t, s.at, 0.6);
        s.card.rotation.y = Math.PI * (1 - flip);
        s.card.visible = !!s.vote && t > s.at - 0.9;
        s.card.position.y = 3.5 + 0.2 * span(t, s.at - 0.9, 0.4);
        if (flip > 0.5) { if (s.vote === 'YES') yes++; else if (s.vote === 'NO') no++; }
      });
      if (p.tally !== false) ctx.ui.show('tally', 'tally', { html: `<span class="yes">YES ${yes}</span> &nbsp; <span class="no">NO ${no}</span>`, k: span(t, 0.5, 0.5), x: 50, y: 88 });
    },
  };
}

// ---------------------------------------------------------------- kinetic_line
/** params: { headline: the script's own on-screen line, ≤ 7 words (never words cut from the narration), gold: [words],
 *            at: [word times], sub, count: { value, prefix, suffix, decimals, land (the spoken number's time), len },
 *            bg_image: the setting behind the line (else a clean dark panel) } */
function kineticLine(ctx, p, dur) {
  if (p.text !== undefined) throw new Error('kinetic_line: `text` was retired (it was filled from narration words); pass a script-written `headline`');
  const headline = String(p.headline || '').trim();
  const words = headline ? headline.split(/\s+/) : [];
  if (!words.length && !p.count) throw new Error('kinetic_line needs a headline or a count');
  if (words.length > 7) throw new Error(`kinetic_line headline over 7 words: "${headline}"`);
  const st = stage(ctx, { radius: 24, grid: false });
  const { scene, camera } = st;
  const bg = contextBackground(ctx, scene, camera, p);
  const gold = new Set((p.gold || []).map((w) => w.toUpperCase()));
  const fitSize = Math.round(Math.min(ctx.portrait ? 92 : 104, 1500 / Math.max(1, headline.length * 0.7)));
  const ats = [];   // given word times, else 0.22 s after the previous word
  words.forEach((_, i) => ats.push(p.at && p.at[i] !== undefined ? p.at[i] : i ? ats[i - 1] + 0.22 : 0.25));
  return {
    scene, camera,
    update(t) {
      st.tick(t); bg(t);
      camera.position.set(t * 0.12, 5, (ctx.portrait ? 30 : 21) - t * 0.8); camera.lookAt(t * 0.12, 5, -9);   // push + slight truck, one direction (0.25 read as STILL)
      if (p.count) {
        const c = p.count, len = c.len || 1.8, ca = c.land !== undefined ? c.land - len : c.at ?? 0.3;   // the count lands on the spoken number
        const v = countUp(t, ca, len, c.value);
        const shown = t >= ca + len ? c.value : v;
        ctx.ui.show('kin', 'kin', { html: `<span class="kin-word g">${c.prefix ?? ''}${fmtIN(shown, c.decimals ?? 0)}${c.suffix ?? ''}</span> ${headline ? `<span class="kin-word">${headline}</span>` : ''}`, k: clamp01((t - ca) / 0.3), x: 50, y: 47 });
      } else {
        const html = words.map((w, i) => {
          const k = span(t, ats[i], 0.45, easeOutExpo);
          const cls = gold.has(w.replace(/[^\w₹%]/g, '').toUpperCase()) ? 'kin-word g' : 'kin-word';
          return `<span class="${cls}" style="opacity:${k.toFixed(3)};transform:translateY(${((1 - k) * 40).toFixed(1)}px)">${w}</span>`;
        }).join(' ');
        const e = ctx.ui.show('kin', 'kin', { html, k: 1, x: 50, y: 47 });
        e.style.fontSize = fitSize + 'px';   // one line inside the title-safe width
      }
      if (p.sub) ctx.ui.show('sub', 'note', { html: p.sub, k: span(t, (ats[ats.length - 1] ?? 0.3) + 0.4, 0.6), x: 50, y: ctx.portrait ? 62 : 64 });
    },
  };
}

// ---------------------------------------------------------------- family_tree_anim
/** A photo circle (rembg cut-out on cream, gold ring) or, without a usable photo, the stickman preset head. */
function nodeTexture(m) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 512;
  const g = cv.getContext('2d');
  g.save(); g.beginPath(); g.arc(256, 256, 236, 0, Math.PI * 2); g.clip();
  g.fillStyle = '#efe6d2'; g.fillRect(0, 0, 512, 512);
  if (m.photo) {
    const im = image(m.photo), s = Math.max(472 / im.naturalWidth, 472 / im.naturalHeight) * (m.zoom || 1.25);
    g.drawImage(im, 256 - (im.naturalWidth * s) / 2, 20 - (m.top || 0) * s, im.naturalWidth * s, im.naturalHeight * s);   // head near the top of a cut-out
  } else {
    drawHead(g, m.preset, 256, 280, 400);
  }
  g.restore();
  g.strokeStyle = '#d4af37'; g.lineWidth = 18; g.beginPath(); g.arc(256, 256, 238, 0, Math.PI * 2); g.stroke();
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return tex;
}

/** params: { members: [{ id, name, sub, parent, gen, x?, at?, spouse?: id, side?: { to, label }, photo?, preset?, zoom?, top? }]
 *            (every member needs a photo or a preset), focus: [ids], kicker, at: { gen: seconds }, frame: 'all', dist }
 *  Branch by branch: each generation grows at its time, or each member at its own `at` (its name's word). A child of a
 *  couple hangs from the middle of the couple's line; `side` draws a dashed link with a relation label ("friend"). */
function familyTree(ctx, p, dur) {
  const members = p.members || [];
  if (!members.length) throw new Error('family_tree_anim needs members');
  members.forEach((m) => { if (!m.photo && !m.preset) throw new Error(`family_tree_anim ${m.name}: photo or stickman preset required`); });
  const st = stage(ctx, { radius: 26, grid: false, top: 0x4a4136, bottom: 0x1f1b17, glowStrength: 0.4 });
  const { scene, camera } = st;
  const GY = ctx.portrait ? (p.members && p.members.length >= 4 ? 2.8 : 4.0) : (p.members && p.members.length >= 4 ? 2.35 : 4.0), XS = ctx.portrait ? 2.1 : 2.7;
  const gens = [...new Set(members.map((m) => m.gen))].sort((a, b) => a - b);
  const from = gens[0], upto = gens[gens.length - 1];
  const genAt = (g) => (p.at && p.at[g] !== undefined ? p.at[g] : 0.4 + ((g - from) / (upto - from + 1)) * (dur - 1.2));
  const focus = new Set(p.focus || []);
  const pos = new Map();
  gens.forEach((g) => {   // x given, else spread evenly across the generation
    const row = members.filter((m) => m.gen === g);
    row.forEach((m, i) => pos.set(m.id, new THREE.Vector3((m.x ?? i - (row.length - 1) / 2) * XS, 18 - g * GY, 0)));
  });
  const treeG = new THREE.Group(); scene.add(treeG);   // swings slowly in depth: a walk around the tree, not a flat pan
  const byId = new Map(members.map((m) => [m.id, m]));
  const appear = (m) => m.at ?? genAt(m.gen);
  const radius = (m) => (focus.has(m.id) ? 1.05 : 0.85);
  const tube = (curve, r = 0.05) => { const geo = new THREE.TubeGeometry(curve, 40, r, 8, false); return { mesh: new THREE.Mesh(geo, materials().gold), total: geo.index.count }; };
  const extra = [];   // couple lines and dashed side links
  members.forEach((m) => {
    if (m.spouse && byId.has(m.spouse)) {
      const a = pos.get(m.spouse).clone().add(new THREE.Vector3(radius(byId.get(m.spouse)), 0, 0)), b = pos.get(m.id).clone().add(new THREE.Vector3(-radius(m), 0, 0));
      const l = tube(new THREE.LineCurve3(a, b), 0.06); treeG.add(l.mesh); extra.push({ ...l, at: Math.max(appear(m), appear(byId.get(m.spouse))) });
    }
    if (m.side && byId.has(m.side.to)) {
      const a = pos.get(m.side.to), b = pos.get(m.id), mid = a.clone().add(b).multiplyScalar(0.5).add(new THREE.Vector3(0, -1.9, 0.2));
      const curve = new THREE.QuadraticBezierCurve3(a, mid, b);
      const dashes = Array.from({ length: 9 }, (_, i) => { const l = tube(new THREE.LineCurve3(curve.getPoint(i / 9 + 0.02), curve.getPoint((i + 0.55) / 9)), 0.035); treeG.add(l.mesh); return l.mesh; });
      extra.push({ dashes, at: appear(m), label: m.side.label, mid: curve.getPoint(0.5) });
    }
  });
  const coupleMid = (id) => {
    const m = byId.get(id), sp = m && (m.spouse ? byId.get(m.spouse) : members.find((x) => x.spouse === id));
    return sp ? pos.get(id).clone().add(pos.get(sp.id)).multiplyScalar(0.5) : null;
  };
  const items = members.map((m) => {
    const disc = new THREE.Group(); disc.position.copy(pos.get(m.id)); treeG.add(disc);
    const r = focus.has(m.id) ? 1.05 : 0.85;
    const back = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.04, r * 1.04, 0.16, 64), materials().gold);
    back.rotation.x = Math.PI / 2; back.castShadow = true;
    const face = new THREE.Mesh(new THREE.CircleGeometry(r, 64), new THREE.MeshBasicMaterial({ map: nodeTexture(m), toneMapped: false }));
    face.position.z = 0.09;
    disc.add(back, face);
    let link = null;
    if (m.parent && pos.has(m.parent)) {
      const up = members.find((x) => x.id === m.parent);   // links leave the parent below its name (or a couple's line), org-chart style
      const mid = coupleMid(m.parent);
      const a = mid ? mid.clone() : pos.get(m.parent).clone().add(new THREE.Vector3(0, -((focus.has(up.id) ? 1.05 : 0.85) + (up.sub ? 1.5 : 1.0)), 0)), b = pos.get(m.id);
      const curve = new THREE.CubicBezierCurve3(a, new THREE.Vector3(a.x, (a.y + b.y) / 2, -0.1), new THREE.Vector3(b.x, (a.y + b.y) / 2, -0.1), b);
      const geo = new THREE.TubeGeometry(curve, 40, 0.05, 8, false);
      link = { mesh: new THREE.Mesh(geo, materials().gold), total: geo.index.count };
      treeG.add(link.mesh);
    }
    return { m, disc, link };
  });
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(80, 50), materials().slate); wall.position.set(0, 8, -3); wall.receiveShadow = true; scene.add(wall);
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      let g = from;
      gens.forEach((k) => { if (t >= genAt(k) - 0.4) g = k; });
      const ang = -0.12 + t * 0.04, dist = p.dist || (ctx.portrait ? (gens.length >= 4 ? 35 : 28) : (gens.length >= 4 ? 32 : 21));
      let yy;
      if (p.frame === 'all' || gens.length >= 4) yy = 18 - ((from + upto) / 2) * GY + lerp(0.4, -0.4, t / dur);   // whole tree nicely framed inside safe margin
      else {
        const yPrev = 18 - Math.max(from, g - 1) * GY, yNow = 18 - g * GY + 0.5;
        yy = lerp(yPrev, yNow, span(t, genAt(g) - 0.6, 1.0));
      }
      camera.position.set(Math.sin(ang) * dist, yy - 1.2, Math.cos(ang) * dist);
      camera.lookAt(0, yy + 0.6, 0);
      treeG.rotation.y = (p.frame === 'all' || gens.length >= 4) ? 0.32 * Math.sin(t * 0.65) : 0;
      treeG.updateMatrixWorld(true);
      extra.forEach((x, j) => {
        const k = span(t, x.at - 0.3, 0.6);
        if (x.mesh) x.mesh.geometry.setDrawRange(0, Math.floor(x.total * k / 6) * 6);
        if (x.dashes) x.dashes.forEach((d, i) => { d.visible = k * x.dashes.length > i; });
        if (x.label) { const sp = toScreen(x.mid.clone().applyMatrix4(treeG.matrixWorld), camera); ctx.ui.show(`side${j}`, 'src', { html: x.label, k: span(t, x.at, 0.5), x: sp.x, y: sp.y }); }
      });
      items.forEach(({ m, disc, link }, i) => {
        const at = m.at ?? genAt(m.gen) + i * 0.05;
        const k = span(t, at, 0.6, easeOut);   // the node grows after its branch has reached it
        disc.scale.setScalar(Math.max(0.001, k));
        disc.visible = k > 0.001;   // no shadow of a node that has not grown yet
        disc.lookAt(camera.position);
        if (k > 0.001) {   // visible nodes float independently while spoken about so long holds never score STILL
          disc.userData.base = disc.userData.base || disc.position.clone();
          const f = (p.float ?? 1) * (focus.has(m.id) ? 1.1 : 0.65);
          disc.position.y = disc.userData.base.y + 0.28 * f * Math.sin(t * 1.7 + i * 1.1) * k;
          disc.rotateZ(0.20 * f * Math.sin(t * 1.25 + i * 1.7) * k);
        }
        if (link) link.mesh.geometry.setDrawRange(0, Math.floor(link.total * span(t, at - 0.5, 0.6) / 6) * 6);
        const s = toScreen(disc.position.clone().add(new THREE.Vector3(0, -((focus.has(m.id) ? 1.05 : 0.85) + 0.4), 0)).applyMatrix4(treeG.matrixWorld), camera);
        ctx.ui.show(`n${i}`, focus.has(m.id) ? 'tag gold small' : 'tag small', { html: m.name, k, x: s.x, y: s.y });
        if (m.sub) ctx.ui.show(`y${i}`, 'src', { html: m.sub, k, x: s.x, y: s.y + 3.2 });
      });
      if (p.kicker) ctx.ui.show('kicker', 'kicker', { html: p.kicker, k: Math.min(span(t, 0.1, 0.5), 1 - span(t, genAt(from + 1) + 0.6, 0.5)), x: 50, y: 8 });   // safe margin
      if (p.credit) ctx.ui.show('credit', 'src', { html: p.credit, k: span(t, 0.8, 0.5), x: 50, y: 94 });   // inside 5 % margin
    },
  };
}

// ---------------------------------------------------------------- brand_sting
/** The channel's crown: band, five points and jewels assemble in gold, then the name settles beneath. */
function brandSting(ctx, p, dur) {
  const st = stage(ctx, { radius: 20, gridSpeed: 0.7, glowStrength: 0.45 });
  const { scene, camera } = st;
  const crown = new THREE.Group(); crown.position.set(0, 5.6, 0); scene.add(crown);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.2, 1.0, 96, 1, true), materials().gold);
  band.material.side = THREE.DoubleSide; crown.add(band);
  const parts = [];
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const spike = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.8, 4), materials().gold);
    spike.position.set(Math.sin(a) * 2.3, 1.35, Math.cos(a) * 2.3); spike.rotation.y = a;
    const jewel = new THREE.Mesh(new THREE.SphereGeometry(0.24, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xf5f1e6, metalness: 0.1, roughness: 0.05, clearcoat: 1 }));
    jewel.position.set(Math.sin(a) * 2.3, 2.35, Math.cos(a) * 2.3);
    crown.add(spike, jewel); parts.push(spike, jewel);
  }
  return {
    scene, camera,
    update(t) {
      st.tick(t);
      orbit(camera, new THREE.Vector3(0, 5.2, 0), Math.sin(t * 0.3) * 0.3, ctx.portrait ? 22 : 15, 1.6);
      const k = span(t, 0.1, 1.2, easeOutExpo);
      band.scale.set(1, Math.max(0.001, k), 1);
      crown.rotation.y = t * 0.45;
      parts.forEach((m, i) => { const kk = span(t, 0.4 + i * 0.06, 0.6, easeOut); m.scale.setScalar(Math.max(0.001, kk)); });
      ctx.ui.show('name', 'title', { html: p.name || 'YOUR CHANNEL', k: span(t, 0.9, 0.8), x: 50, y: ctx.portrait ? 52 : 66, scale: 1.1 });   // name + tagline above the caption bands
      ctx.ui.show('line', 'kicker', { html: p.tagline || '', k: span(t, 1.4, 0.8), x: 50, y: ctx.portrait ? 57 : 73 });
    },
  };
}

export const TEMPLATES = {
  brand_sting: brandSting,
  person_reveal: personReveal, place_card: placeCard, light_reveal: lightReveal, ownership_web_3d: ownershipWeb, timeline_3d: timeline3d, document_3d: document3d,
  boardroom_vote: boardroomVote, kinetic_line: kineticLine, family_tree_anim: familyTree,
};
