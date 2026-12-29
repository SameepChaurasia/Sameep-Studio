// Optional extras: bloom / depth of field on 3D shots (three.js passes), shape morphs (GSAP MorphSVG) and Lottie files as scenes.
import { THREE } from '../core.js';
import { EffectComposer } from '../../lib/teach/addons/EffectComposer.js';
import { RenderPass } from '../../lib/teach/addons/RenderPass.js';
import { UnrealBloomPass } from '../../lib/teach/addons/UnrealBloomPass.js';
import { BokehPass } from '../../lib/teach/addons/BokehPass.js';
import { OutputPass } from '../../lib/teach/addons/OutputPass.js';
import { Board, node, prog, reveal, EASE } from './base.js';

let chain = null;
/** shot.post = { bloom: 0.25 (0..0.6), dof: { focus: distance, aperture: 0.00006 } }. One composer is kept for the whole project (4 GB card). */
export function renderPost(ctx, inst, post) {
  if (!post) return false;
  const { renderer, width, height } = ctx.shared;
  if (!chain || chain.inst !== inst) {
    if (chain) chain.composer.dispose();
    const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(width, height, { type: THREE.HalfFloatType, samples: 4 }));
    composer.addPass(new RenderPass(inst.scene, inst.camera));
    if (post.dof) composer.addPass(new BokehPass(inst.scene, inst.camera, { focus: post.dof.focus, aperture: post.dof.aperture ?? 0.00006, maxblur: 0.008 }));
    if (post.bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(width / 2, height / 2), Math.min(0.6, post.bloom), 0.5, 0.82));
    composer.addPass(new OutputPass());
    chain = { inst, composer };
  }
  chain.composer.render();
  return true;
}

const script = (src) => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => no(new Error(`cannot load ${src}`)); document.head.appendChild(s); });
const lottieData = new Map();
export async function loadExtras(shots) {
  if (shots.some((s) => s.template === 'shape_morph')) { await script('lib/teach/MorphSVGPlugin.min.js'); window.gsap.registerPlugin(window.MorphSVGPlugin); }
  const files = [...new Set(shots.filter((s) => s.template === 'lottie_clip').map((s) => s.params.src))];
  if (files.length) { await script('lib/teach/lottie_svg.min.js'); for (const f of files) lottieData.set(f, await (await fetch(f)).json()); }
}

const FORMS = {
  mango: 'M50 14C72 4 96 22 94 52C92 82 72 98 48 94C16 88 8 38 50 14Z', seed: 'M50 26C66 24 78 38 76 54C74 72 62 80 48 78C32 76 26 62 30 48C34 34 40 28 50 26Z',
  candle: 'M46 4H54V24H70V76H54V96H46V76H30V24H46Z', hammer: 'M46 4H54V12H72V34H54V96H46V34H28V12H46Z', coin: 'M50 8A42 42 0 1 1 49.9 8Z', house: 'M50 8L92 44H80V92H20V44H8Z',
  tomato: 'M50 20C78 8 98 30 94 56C90 82 70 94 50 94C30 94 10 82 6 56C2 30 22 8 50 20Z',
  up: 'M50 6L88 46H64V94H36V46H12Z', down: 'M50 94L12 54H36V6H64V54H88Z', drop: 'M50 6C66 34 82 46 82 66A32 32 0 0 1 18 66C18 46 34 34 50 6Z', shield: 'M50 6L88 20V50C88 74 70 88 50 96C30 88 12 74 12 50V20Z',
  bow: 'M30 6C96 20 96 80 30 94L36 86C74 72 74 28 36 14Z', diya: 'M6 50C20 58 80 58 94 50C90 78 70 88 50 88C30 88 10 78 6 50Z', flame: 'M50 6C74 38 76 62 50 92C24 62 34 42 50 6Z', factory: 'M8 92V44L30 58V44L52 58V44L74 58V12H88V92Z',
};
/** shape_morph: one everyday shape becomes the market shape on the word that links them.
 *  { steps: [{ form | d (path on a 100 x 100 grid), label, color, at }] } */
export function shapeMorph(ctx, p, dur) {
  const b = new Board(ctx, p), P = b.P, B = b.box, g = b.layer, S = p.steps, size = b.portrait ? 600 : 460, x = B.x + B.w / 2 - size / 2, y = B.y + 30;
  const wrap = g.appendChild(node('g', { transform: `translate(${x} ${y}) scale(${size / 100})` })), d = (s) => s.d || FORMS[s.form];
  S.forEach((s) => { if (!d(s)) throw new Error(`no such form: ${s.form} (have ${Object.keys(FORMS).join(', ')})`); });
  const shape = wrap.appendChild(node('path', { d: d(S[0]), fill: P[S[0].color] || S[0].color || P.key, filter: b.shadow(3, 2) }));
  const tl = window.gsap.timeline({ paused: true });
  S.slice(1).forEach((s) => tl.to(shape, { morphSVG: { shape: d(s), type: 'rotational' }, fill: P[s.color] || s.color || P.gain, duration: 0.8, ease: 'power3.inOut' }, Math.max(0, s.at - 0.5)));
  tl.set({}, {}, dur + 1);
  const labels = S.map((s) => { const gg = g.appendChild(node('g')); b.text(gg, s.label, { x: B.x + B.w / 2, y: y + size + 110, size: 72, weight: 800, anchor: 'middle', maxW: B.w }); return gg; });
  return { update(t) {
    b.tick(t); tl.seek(Math.max(0, t));
    S.forEach((s, i) => reveal(labels[i], prog(t, s.at - 0.1, 0.4) * (S[i + 1] ? 1 - prog(t, S[i + 1].at - 0.35, 0.2) : 1), 22));
  } };
}

/** lottie_clip: a Lottie JSON (kept with its licence in library/lottie) played by time. { src, at, speed, loop, label, label_at } */
export function lottieClip(ctx, p, dur) {
  const b = new Board(ctx, p), B = b.box, holder = document.createElement('div'), size = b.portrait ? 760 : 560;
  Object.assign(holder.style, { position: 'absolute', left: `${B.x + (B.w - size) / 2}px`, top: `${B.y}px`, width: `${size}px`, height: `${size}px` });
  ctx.art.appendChild(holder);
  const anim = window.lottie.loadAnimation({ container: holder, renderer: 'svg', loop: false, autoplay: false, animationData: structuredClone(lottieData.get(p.src)) }), fps = anim.frameRate, n = anim.totalFrames;
  const chip = p.label && b.chip(b.layer, p.label, { x: B.x + B.w / 2, y: B.y + size + 90, size: 52, maxW: B.w - 40 });
  return { update(t) {
    b.tick(t); const f = Math.max(0, t - (p.at || 0)) * fps * (p.speed || 1); anim.goToAndStop(p.loop ? f % n : Math.min(n - 1, f), true);
    if (chip) reveal(chip.g, prog(t, (p.label_at ?? 0.5) - 0.1, 0.4), 18);
  } };
}

export const TEMPLATES = { shape_morph: shapeMorph, lottie_clip: lottieClip };
