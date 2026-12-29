// teach-kit: everyday-world teaching scenes. Registered in motion-kit/kit/engine.js.
import { TEMPLATES as CANDLES } from './candles.js';
import { TEMPLATES as MONEY } from './money.js';
import { TEMPLATES as MARKET } from './market.js';
import { TEMPLATES as MIND } from './mind.js';
import { TEMPLATES as WORLD, PHYSICS, loadPhysics } from './world.js';
import { TEMPLATES as EXTRAS, loadExtras, renderPost } from './fx.js';
import { TEMPLATES as ENDCARD } from './endcard.js';
import { TEMPLATES as STAGE } from './cast.js';
import { TEMPLATES as COUNTS } from './counts.js';
import { makeReplay } from './replay.js';

export { renderPost };

const FONT_SAMPLE = 'Aa0₹%+−';
export async function prepareTeach(shots) {
  if (!shots.some((s) => s.template in TEMPLATES)) return;   // projects without a teach-kit scene stay exactly as they were
  // text is measured while a scene is built, so the faces must be loaded before the first shot, not on first paint
  await Promise.all(['500 40px Inter', '800 40px Inter', '700 40px "JetBrains Mono"', '700 40px Playfair'].map((f) => document.fonts.load(f, FONT_SAMPLE)));
  if (shots.some((s) => PHYSICS.has(s.template))) await loadPhysics();
  await loadExtras(shots);
}
const SCENES = { ...CANDLES, ...MONEY, ...MARKET, ...MIND, ...WORLD, ...EXTRAS, ...ENDCARD, ...STAGE, ...COUNTS };
export const TEMPLATES = { ...SCENES, replay: makeReplay(SCENES) };
