// stickman_scene: named and generic stickman characters acting inside a 2D illustrated setting. Every frame is a pure
// function of t (HyperFrames seeks), so walks, gestures, mouths and props are evaluated from the JSON timeline.
//
// params: {
//   setting: 'mine' | { image: <plate or 2D background>, ground_y, wash, ground } + life: [{ type: trucks|clouds|dust|crowd|flags|birds|smoke, layer, ... }],
//   camera: { x: [from, to], zoom: [from, to] },          // design px of the ground layer; slow pans only
//   voice: { env: [0..1 per frame], fps: 30, offset: 0 }, // loudness envelope of the narration WAV (envelope.py)
//   actors: [{ id, preset, x, dir: 1|-1, scale, tag: true|false|'text', hold: prop, talk: [[a, b]], vehicle: scooter|tractor (rides it the whole shot; walk steps drive it, `speed` px/s),
//              track: [{ at, walk: x, kind: walk|run } | { at, pose, len } | { at, sit: true, desk } | { at, stand: true }
//                      | { at, face: 1|-1|0.6 (3/4 view) } | { at, handover: prop, to: id, len }] }],   // turns ease over 0.3 s
//   bubbles: [{ who, text, at, len, source }],            // only sourced quotes: `source` is required
//   objects: [{ type: 'banner', x, w, h, image?, text?, rise: [at, len] } | { type: 'chart', x, w, h, title, bars: [{ value, label, at }] }],
//   kicker, title (≤ 7 words, from the script)
// }
import { el, place, toScene, inkDefs } from './lib/ink.js';
import { gait } from './lib/gait.js';
import { figure } from './rig.js';
import { POSES, swingArms, blendArms, blendLegs, SIT_LEGS, RIDE_LEGS } from './poses.js';
import { makeProp } from './props.js';
import { buildSetting, PARALLAX, W, H } from './settings.js';
import { INK, PAPER } from './presets.js';

export { drawHead } from './rig.js';

const clamp01 = (x) => Math.min(1, Math.max(0, x));
const smooth = (x) => { x = clamp01(x); return x * x * (3 - 2 * x); };
const RAMP = 0.3;   // seconds to blend into and out of a gesture

let styled = false;
function injectStyle() {
  if (styled) return;
  styled = true;
  const css = document.createElement('style');
  css.textContent = `
.sm-tag { font: 600 22px/1 'Inter'; color: #1f1a17; background: rgba(251,246,234,0.94); padding: 7px 12px 7px 14px; border-left: 4px solid #b5532f; border-radius: 3px; box-shadow: 0 2px 8px rgba(0,0,0,0.18); }
.sm-bubble { font: 600 28px/1.25 'Inter'; color: #1f1a17; background: #fbf6ea; border: 2px solid #1f1a17; border-radius: 18px; padding: 14px 20px; white-space: normal; width: max-content; max-width: 520px; text-align: left; }
.sm-bubble::after { content: ''; position: absolute; left: 34px; bottom: -14px; border: 7px solid transparent; border-top: 9px solid #1f1a17; }
.sm-src { font: 500 16px/1 'Inter'; color: rgba(31,26,23,0.65); }
.sm-title { font: 700 52px/1.1 'Playfair'; color: #1f1a17; text-shadow: 0 2px 0 rgba(251,246,234,0.9); }
.sm-note { font: 600 22px/1.2 'Inter'; color: #7a2e1b; background: rgba(251,246,234,0.94); border-left: 4px solid #7a2e1b; padding: 8px 14px; }
.sm-kicker { font: 700 30px/1 'Inter'; letter-spacing: 0.26em; text-transform: uppercase; color: #d4af37; background: rgba(11,14,20,0.8); padding: 10px 22px 12px; border-radius: 10px; }`;
  document.head.appendChild(css);
}

/** Loudness 0..1 at time t, averaged over ±2 frames (mouths), or over ±0.3 s (gesture energy). */
function envelope(voice) {
  if (!voice || !voice.env) return () => 0;
  const { env, fps = 30, offset = 0 } = voice;
  return (t, spread = 2) => {
    const i = Math.round((t + offset) * fps);
    let s = 0, n = 0;
    for (let j = i - spread; j <= i + spread; j++) if (j >= 0 && j < env.length) { s += env[j]; n++; }
    return n ? s / n : 0;
  };
}

const TURN = 0.3;   // seconds per turn: the body narrows through a 3/4 view instead of flipping on one frame
/** Facing at t: faces are ±1 (profile) or fractional, e.g. 0.6 = a 3/4 view towards the right. */
function facing(faces, dir0, t) {
  let d = dir0;
  for (const fc of faces) {
    if (fc.at > t) break;
    const k = smooth((t - fc.at) / TURN);
    d = k >= 1 ? fc.dir : Math.sign(k < 0.5 ? d : fc.dir) * Math.max(0.35, Math.abs(d + (fc.dir - d) * k));
  }
  return d;
}

/** Walk segments, sit/stand intervals, facing and gestures solved once from an actor's track. */
function planActor(a, scale) {
  const track = [...(a.track || [])].sort((p, q) => p.at - q.at);
  const segs = [], sits = [], faces = [], gestures = [];
  let x = a.x ?? 0, dir = a.dir ?? 1, sitAt = null;
  for (const step of track) {
    if (step.walk !== undefined) {
      const g = gait({ kind: step.kind || 'walk' }), v = step.speed ?? g.speed * scale;
      const dist = step.walk - x, len = Math.abs(dist) / v;
      if (len > 0) { segs.push({ t0: step.at, t1: step.at + len, x0: x, x1: step.walk, g, v, kind: step.kind || 'walk', dir: Math.sign(dist) }); x = step.walk; dir = Math.sign(dist); faces.push({ at: step.at, dir }); }
    }
    if (step.face) faces.push({ at: step.at, dir: step.face });
    if (step.sit) sitAt = { at: step.at, desk: step.desk };
    if (step.stand && sitAt) { sits.push({ ...sitAt, end: step.at }); sitAt = null; }
    if (step.pose) gestures.push({ at: step.at, len: step.len ?? 1.6, pose: step.pose });
    if (step.handover) gestures.push({ at: step.at, len: step.len ?? 1.8, pose: 'give' });
  }
  if (sitAt) sits.push({ ...sitAt, end: Infinity });
  faces.sort((p, q) => p.at - q.at);
  return { segs, sits, faces, gestures, x0: a.x ?? 0, dir0: a.dir ?? 1 };
}

/** A banner on two bamboo poles: cloth (with an image, e.g. a photo card, and/or a line of text) hoisted up the poles
 *  over rise = [at, len]. Returns update(t). */
function sceneObject(g, o, groundY) {
  if (o.type === 'chart') return chartEasel(g, o, groundY);
  if (o.type !== 'banner') throw new Error(`unknown scene object ${o.type}`);
  const { x, w = 420, h = 260 } = o, pole = h + 170;
  ['', ''].forEach((_, i) => el('path', { d: `M${x + (i ? w : 0)} ${groundY} L${x + (i ? w : 0)} ${groundY - pole}`, stroke: 'currentColor', 'stroke-width': 5, fill: 'none' }, g));
  const cloth = el('g', {}, g);
  el('rect', { x, y: 0, width: w, height: h, fill: '#fbf6ea', stroke: 'currentColor', 'stroke-width': 3 }, cloth);
  el('rect', { x: x + 10, y: 10, width: w - 20, height: h - 20, fill: 'none', stroke: '#b5532f', 'stroke-width': 3 }, cloth);
  if (o.image) {
    const ih = h - (o.text ? 76 : 36);
    el('image', { href: o.image, decoding: 'sync', x: x + 18, y: 18, width: w - 36, height: ih, preserveAspectRatio: 'xMidYMax meet' }, cloth);
  }
  if (o.text) el('text', { x: x + w / 2, y: h - 26, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 700, 'font-size': Math.min(28, (w - 36) / (o.text.length * 0.62)), fill: '#1f1a17' }, cloth).textContent = o.text;   // caption fits the cloth
  const [at, len] = o.rise || [0, 0.001];
  return (t) => {
    const k = smooth((t - at) / len);
    const top = groundY - pole + 12, low = groundY - h - 10;   // cloth slides from just above the ground to the pole tops
    cloth.setAttribute('transform', `translate(0 ${(low + (top - low) * k).toFixed(1)})`);
  };
}

/** An easel chart an actor can point at: bars grow one by one at their `at` (the spoken number) and keep a
 *  slow rise after, so the board never sits still. o: { type: 'chart', x, w, h, title, bars: [{ value, label, at }], color } */
function chartEasel(g, o, groundY) {
  const { x, w = 360, h = 260 } = o, top = groundY - h - 150, max = Math.max(...o.bars.map((b) => b.value));
  [[x + 30, groundY, x + w * 0.3, top + h], [x + w - 30, groundY, x + w * 0.7, top + h]].forEach(([a, b, c, d]) =>
    el('path', { d: `M${a} ${b} L${c} ${d}`, stroke: 'currentColor', 'stroke-width': 5, fill: 'none' }, g));
  el('rect', { x, y: top, width: w, height: h, fill: '#fbf6ea', stroke: 'currentColor', 'stroke-width': 3, rx: 4 }, g);
  if (o.title) el('text', { x: x + w / 2, y: top + 34, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 700, 'font-size': 24, fill: INK }, g).textContent = o.title;
  const n = o.bars.length, slot = (w - 60) / n, base = top + h - 40, room = h - (o.title ? 96 : 60);
  const bars = o.bars.map((b, i) => {
    const r = el('rect', { x: x + 30 + i * slot + slot * 0.18, width: slot * 0.64, y: base, height: 0, fill: o.color || '#4f7fb0', stroke: 'currentColor', 'stroke-width': 2 }, g);
    if (b.label) el('text', { x: x + 30 + (i + 0.5) * slot, y: base + 28, 'text-anchor': 'middle', 'font-family': 'Inter', 'font-weight': 600, 'font-size': 18, fill: INK }, g).textContent = b.label;
    return { r, b };
  });
  return (t) => bars.forEach(({ r, b }) => {
    const k = smooth((t - (b.at ?? 0)) / 0.8), hh = room * (b.value / max) * (0.94 * k + 0.06 * k * smooth((t - (b.at ?? 0)) / 6));
    r.setAttribute('y', (base - hh).toFixed(1)); r.setAttribute('height', hh.toFixed(1));
  });
}

function stickmanScene(ctx, p, dur) {
  injectStyle();
  const svg = el('svg', { viewBox: ctx.portrait ? '0 0 1080 1920' : `0 0 ${W} ${H}`, preserveAspectRatio: 'xMidYMid slice' }, ctx.art);
  svg.style.color = INK;
  const ink = inkDefs(svg, 'sm');
  // portrait (Shorts, A13): the 16:9 scene is a band at 1.3x with the ground at 60 % of the frame, over a soft full-bleed
  // copy of its own setting, and the actors are pulled toward the centre, so no person, name or label leaves the frame
  const frameK = ctx.portrait ? 1.3 : 1, frameX = ctx.portrait ? (1080 - W * frameK) / 2 : 0;
  if (ctx.portrait && p.setting && p.setting.image) {
    const blur = el('filter', { id: 'sm-fill-blur' }, el('defs', {}, svg));
    el('feGaussianBlur', { stdDeviation: 18 }, blur);
    el('rect', { x: 0, y: 0, width: 1080, height: 1920, fill: PAPER }, svg);
    el('image', { href: p.setting.image, decoding: 'sync', x: -540, y: 0, width: 2160, height: 1920, preserveAspectRatio: 'xMidYMid slice', filter: 'url(#sm-fill-blur)', opacity: 0.75 }, svg);
  }
  const root = el('g', { filter: ink.filter }, svg);
  const setting = buildSetting(root, p.setting);
  const { layers, groundY } = setting;
  const frameY = ctx.portrait ? 1920 * 0.6 - groundY * frameK : 0;
  root.setAttribute('transform', `translate(${frameX} ${frameY}) scale(${frameK})`);
  if (ctx.portrait) {
    const squeeze = (x) => (x === undefined ? x : W / 2 + (x - W / 2) * 0.55);
    p = { ...p, actors: (p.actors || []).map((a) => ({ ...a, x: squeeze(a.x), track: (a.track || []).map((st) => (st.x === undefined ? st : { ...st, x: squeeze(st.x) })) })),
          objects: (p.objects || []).map((o) => (o.x === undefined ? o : { ...o, x: squeeze(o.x) })) };
  }
  const objects = (p.objects || []).map((o) => sceneObject(el('g', {}, layers.ground), o, setting.groundY));
  const actorsG = el('g', {}, layers.ground), propsG = el('g', {}, layers.ground);
  const voiceAt = envelope(p.voice);
  const stand = gait({ kind: 'walk' }).pose(0, 0);
  const actors = (p.actors || []).map((a) => {
    const scale = a.scale || 2.6;
    const furniture = el('g', {}, actorsG);
    if (a.vehicle) furniture.vehicle = makeProp(furniture, a.vehicle);
    return { a, scale, furniture, fig: figure(actorsG, a.preset), plan: planActor(a, scale), seed: (a.id || '').length * 1.37 };
  });
  const byId = new Map(actors.map((ac) => [ac.a.id, ac]));

  // props: every held prop with its holder over time
  const props = [];
  actors.forEach((ac) => { if (ac.a.hold) props.push({ g: makeProp(propsG, ac.a.hold), holders: [{ at: -1, who: ac }], type: ac.a.hold }); });
  actors.forEach((ac) => (ac.a.track || []).filter((s) => s.handover).forEach((s) => {
    const to = byId.get(s.to);
    if (!to) throw new Error(`handover to unknown actor ${s.to}`);
    to.plan.gestures.push({ at: s.at + (s.len ?? 1.8) * 0.2, len: (s.len ?? 1.8) * 0.8, pose: 'take' });
    let item = props.find((it) => it.holders[0].who === ac && it.type === s.handover);
    if (!item) { item = { g: makeProp(propsG, s.handover), holders: [{ at: s.at - 0.01, who: ac }], type: s.handover }; props.push(item); }
    item.holders.push({ at: s.at + (s.len ?? 1.8) * 0.55, who: to });
  }));
  actors.forEach((ac) => ac.plan.sits.forEach((s) => {   // chair (and desk) for every sitting interval
    s.chair = makeProp(ac.furniture, 'chair'); if (s.desk) s.deskG = makeProp(ac.furniture, 'desk');
  }));
  (p.bubbles || []).forEach((b) => { if (!b.source) throw new Error(`speech bubble "${b.text}" has no source: bubbles carry sourced quotes only`); });

  const cam = p.camera || {};
  const camAt = (t) => {
    const k = smooth(t / Math.max(0.001, dur));
    const [x0, x1] = cam.x || [0, 0], [z0, z1] = cam.zoom || [1, 1];
    return { x: x0 + (x1 - x0) * k, z: z0 + (z1 - z0) * k };
  };
  const pivot = [W / 2, H * 0.72];
  const toFrame = (x, y, c, layer = 'ground') => {   // design point on a layer -> % of the output frame
    const f = PARALLAX[layer];
    const px = (x - c.x * f - pivot[0]) * c.z + pivot[0], py = (y - pivot[1]) * c.z + pivot[1];
    return { x: ((px * frameK + frameX) / (ctx.portrait ? 1080 : W)) * 100, y: ((py * frameK + frameY) / (ctx.portrait ? 1920 : H)) * 100 };
  };

  function actorState(ac, t) {
    const { plan, a, scale } = ac;
    // position and legs
    let x = plan.x0, legs = stand, walking = null;
    for (const sg of plan.segs) {
      if (t >= sg.t1) { x = sg.x1; continue; }
      if (t >= sg.t0) { walking = sg; x = sg.x0 + sg.dir * sg.v * (t - sg.t0); legs = sg.g.pose((t - sg.t0) / sg.g.period); }
      break;
    }
    if (!walking) {
      const last = plan.segs.filter((sg) => t >= sg.t1).pop();
      if (last && t - last.t1 < 0.3) legs = blendLegs(last.g.pose((last.t1 - last.t0) / last.g.period), stand, smooth((t - last.t1) / 0.3));   // settle step
    }
    const sit = plan.sits.find((s) => t >= s.at && t < s.end + 0.5);
    let sitting = false;
    if (sit && !walking) {
      const k = t < sit.end ? smooth((t - sit.at) / 0.5) : 1 - smooth((t - sit.end) / 0.5);
      legs = blendLegs(stand, SIT_LEGS, k); sitting = k > 0.5;
    }
    if (a.vehicle) { legs = RIDE_LEGS; walking = null; }   // the vehicle carries the rider: no stride, hands on the bars
    const dir = facing(plan.faces, plan.dir0, t);
    // arms: base (walk / sit / idle) blended with the active gesture, else with talking
    const talking = (a.talk || []).some(([s, e]) => t >= s && t < e);
    let arms = a.vehicle ? POSES.ride() : walking ? swingArms(legs, walking.kind) : sitting ? POSES.sit() : POSES.idle();
    const gest = plan.gestures.find((gs) => t >= gs.at && t < gs.at + gs.len);
    if (gest) {
      const w = Math.min(smooth((t - gest.at) / RAMP), smooth((gest.at + gest.len - t) / RAMP));
      arms = blendArms(arms, POSES[gest.pose](t - gest.at, voiceAt(t, 9)), w);
    } else if (talking && !walking) {
      const s = (a.talk || []).find(([s0, e0]) => t >= s0 && t < e0);
      arms = blendArms(arms, POSES.talk(t - s[0], voiceAt(t, 9)), Math.min(smooth((t - s[0]) / RAMP), smooth((s[1] - t) / RAMP)) * 0.8);
    }
    const blinkPh = (t + ac.seed) % 3.7;
    return {
      x, dir, sitting, sit,
      state: { legs, arms, lean: arms.lean || 0, sitting, mouth: talking ? clamp01(voiceAt(t) * 1.5) : 0,
               blink: blinkPh < 0.14 ? Math.sin((Math.PI * blinkPh) / 0.14) : 0, breathe: Math.sin((2 * Math.PI * t) / 3.6 + ac.seed) },
    };
  }

  return {
    scene: null,
    update(t) {
      const c = camAt(t);
      Object.entries(layers).forEach(([name, g]) => {
        const f = PARALLAX[name];
        g.setAttribute('transform', name === 'sky' ? '' : `translate(${pivot[0]} ${pivot[1]}) scale(${c.z.toFixed(4)}) translate(${(-pivot[0] - c.x * f).toFixed(2)} ${-pivot[1]})`);
      });
      setting.life(t);
      objects.forEach((o) => o(t));
      const hands = new Map();
      actors.forEach((ac) => {
        const s = actorState(ac, t);
        place(ac.fig.g, s.x, groundY, s.dir, ac.scale);
        const pts = ac.fig.draw(s.state);
        hands.set(ac, { s, pts });
        if (ac.furniture.vehicle) {
          const [vx, vy] = toScene(s.x, groundY, s.dir, 37, 91, ac.scale);
          ac.furniture.vehicle.setAttribute('transform', `translate(${vx.toFixed(1)} ${vy.toFixed(1)}) scale(${s.dir * ac.scale} ${ac.scale})`);
        }
        ac.plan.sits.forEach((sit) => {
          const on = sit === s.sit;
          sit.chair.style.display = on ? '' : 'none';
          if (sit.deskG) sit.deskG.style.display = on ? '' : 'none';
          if (!on) return;
          const [cx, cy] = toScene(s.x, groundY, s.dir, 35, 92, ac.scale);
          sit.chair.setAttribute('transform', `translate(${cx.toFixed(1)} ${cy.toFixed(1)}) scale(${s.dir * ac.scale} ${ac.scale})`);
          if (sit.deskG) { const [dx, dy] = toScene(s.x, groundY, s.dir, 52, 84, ac.scale); sit.deskG.setAttribute('transform', `translate(${dx.toFixed(1)} ${dy.toFixed(1)}) scale(${s.dir * ac.scale} ${ac.scale})`); }
        });
        const head = toFrame(...toScene(s.x, groundY, s.dir, 41, 22, ac.scale), c);
        const feet = toFrame(s.x, groundY, c);
        if (ac.a.tag !== false) {
          const text = typeof ac.a.tag === 'string' ? ac.a.tag : ac.fig.preset.tag;
          if (text) ctx.ui.show(`tag_${ac.a.id}`, 'sm-tag', { html: text, k: clamp01(t / 0.4), x: ctx.portrait ? Math.min(78, Math.max(22, feet.x)) : feet.x, y: Math.min(ctx.portrait ? 68 : 95, feet.y + (ctx.portrait ? 3 : 4.5)), dy: 8 });
        }
        hands.get(ac).head = head;
      });
      props.forEach((pr) => {
        const holder = pr.holders.filter((h) => h.at <= t).pop() || pr.holders[0];
        const { s, pts } = hands.get(holder.who);
        const [hx, hy] = toScene(s.x, groundY, s.dir, pts.front[0], pts.front[1], holder.who.scale);
        pr.g.setAttribute('transform', `translate(${hx.toFixed(1)} ${hy.toFixed(1)}) scale(${s.dir * holder.who.scale} ${holder.who.scale})`);
      });
      (p.bubbles || []).forEach((b, i) => {
        const who = byId.get(b.who);
        const k = Math.min(smooth((t - b.at) / 0.3), smooth((b.at + (b.len ?? 3) - t) / 0.3));
        const head = hands.get(who).head;
        ctx.ui.show(`bubble_${i}`, 'sm-bubble', { html: b.text, k, x: head.x + 6, y: head.y - 9, dy: 10 });
        ctx.ui.show(`bsrc_${i}`, 'sm-src', { html: b.source, k, x: 50, y: 96 });
      });
      if (p.kicker) ctx.ui.show('kicker', 'sm-kicker', { html: p.kicker, k: clamp01(t / 0.5), x: 50, y: 7 });
      if (p.credit) ctx.ui.show('credit', 'sm-src', { html: p.credit, k: clamp01((t - 0.6) / 0.5), x: 50, y: 97 });   // photo inside the scene
      if (p.note) ctx.ui.show('note', 'sm-note', { html: p.note, k: clamp01(((p.note_at ?? 0.6) - 0.0 - t) * -2), x: 50, y: ctx.portrait ? 66.5 : 91 });   // portrait: above the captions and the Shorts UI
      if (p.title) ctx.ui.show('title', 'sm-title', { html: p.title, k: clamp01((t - 0.2) / 0.6), x: 50, y: 13 });
    },
  };
}

export const TEMPLATES = { stickman_scene: stickmanScene };
