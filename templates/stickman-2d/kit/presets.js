// Character presets: traits from public appearance only (hair, moustache, glasses, clothes, colours), never a likeness.
// Every named person also carries a name tag; generic roles do not. No party symbols, no party colour schemes.
export const SKIN = { light: '#ecc9a4', wheat: '#d8a679', brown: '#b5805a', deep: '#8d5d3d' };
export const INK = '#1f1a17';
export const PAPER = '#fbf6ea';
export const ACCENT = '#b5532f';   // iron-ore red-ochre: the episode accent
export const GOLD = '#d4af37';

const WHITE = '#f6f3ec', CREAM = '#efe4cc', KHAKI = '#b9a06a', BLACK = '#26231f', NAVY = '#2f3a4f', GREY = '#8d8f93';

/** outfit: shirt | kurta | safari | shirt_tie | suit | saree | police | robe | vest.  hair: short | swept | side | bald | bun | thick | shoulder.
 *  cap: police | helmet | gandhi | turban (capColor).  glasses: true | 'round'.
 *  top / bottom: garment colours; trim: second colour (saree border, stole, tie, vest stripe). */
export const PRESETS = {
  officer: { skin: 'wheat', hair: 'short', hairColor: '#1c1a19', moustache: 'thin', outfit: 'shirt_tie', top: '#dfe6ee', bottom: NAVY, trim: '#5b2a2a' },
  police: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', moustache: 'thick', outfit: 'police', top: KHAKI, bottom: KHAKI, cap: 'police' },
  judge: { skin: 'wheat', hair: 'bald', hairColor: '#cfcbc4', glasses: true, outfit: 'robe', top: BLACK, bottom: BLACK, trim: WHITE },
  mine_worker: { skin: 'deep', hair: 'short', hairColor: '#1c1a19', moustache: 'thin', outfit: 'vest', top: '#7d6f5c', bottom: '#5c5346', trim: '#e0702a', cap: 'helmet' },
  truck_driver: { skin: 'brown', hair: 'thick', hairColor: '#1c1a19', moustache: 'thick', outfit: 'shirt', top: '#5d7d8a', bottom: '#4a4038', towel: true },
  voter: { skin: 'brown', hair: 'short', hairColor: '#2a2624', moustache: 'thin', outfit: 'shirt', top: '#c9b48a', bottom: '#5c5346' },
  wedding_guest: { skin: 'wheat', hair: 'side', hairColor: '#1c1a19', moustache: 'thin', outfit: 'kurta', top: '#d9b45a', bottom: CREAM, stole: '#8e2f2a' },
  finance_customer: { skin: 'brown', hair: 'bald', hairColor: '#8a857d', moustache: 'thin', outfit: 'shirt', top: '#e6dfcf', bottom: '#6b5f4f', build: 0.96 },

  company_secretary: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', glasses: true, moustache: 'thin', outfit: 'shirt_tie', top: '#eef0f2', bottom: NAVY, trim: '#5b7a99' },
  lawyer: { skin: 'wheat', hair: 'side', hairColor: '#1c1a19', outfit: 'robe', top: BLACK, bottom: '#e8e4da', trim: WHITE },
  journalist: { skin: 'brown', hair: 'thick', hairColor: '#1c1a19', glasses: true, outfit: 'shirt', top: '#c9b48a', bottom: '#3d3a36' },
  factory_worker: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', moustache: 'thick', outfit: 'vest', top: '#5b7a99', bottom: '#3e4a5a', trim: '#c8893a', cap: 'helmet' },
  bus_conductor: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', moustache: 'thick', cap: 'turban', capColor: '#e7dcc2', outfit: 'kurta', top: KHAKI, bottom: WHITE, build: 0.96 },
  farmer: { skin: 'deep', hair: 'short', hairColor: '#2a2624', moustache: 'thick', outfit: 'vest', top: WHITE, bottom: WHITE, towel: true },

  // Recognition = hair, glasses, facial hair, clothes + name tag; the real photo card comes first (never a drawn likeness).

  clerk: { skin: 'wheat', hair: 'short', hairColor: '#1c1a19', moustache: 'thin', glasses: true, outfit: 'shirt_tie', top: '#efe8d6', bottom: '#e6dcc4', trim: '#2f3a4f' },
  family_father: { skin: 'brown', hair: 'side', hairColor: '#23201e', moustache: 'thick', outfit: 'shirt', top: '#efe4cc', bottom: '#7b95b8' },
  family_mother: { skin: 'wheat', hair: 'bun', hairColor: '#1c1a19', bindi: true, outfit: 'saree', top: '#efe4cc', bottom: '#efe4cc', trim: '#4f7fb0', female: true, build: 0.94 },
  family_young: { skin: 'wheat', hair: 'thick', hairColor: '#1c1a19', outfit: 'shirt', top: '#d6c096', bottom: '#444852' },
  customer_woman: { skin: 'wheat', hair: 'bun', hairColor: '#1c1a19', bindi: true, outfit: 'kurta', top: '#7b95b8', bottom: '#5b7a99', trim: '#efe4cc', female: true, build: 0.93 },
  bank_teller: { skin: 'wheat', hair: 'short', hairColor: '#3a3633', glasses: true, outfit: 'suit', top: '#9fb6d0', bottom: '#9fb6d0', trim: '#223f70' },
  professional: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', outfit: 'shirt', top: '#b7cceb', bottom: '#e6dcc4' },
  branch_customer: { skin: 'wheat', hair: 'short', hairColor: '#262320', outfit: 'shirt', top: '#6c86a3', bottom: '#3b3e45' },
  auto_driver: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', moustache: 'thick', outfit: 'shirt', top: '#d8c9a3', bottom: '#d8c9a3' },
  bank_guard: { skin: 'brown', hair: 'short', hairColor: '#1c1a19', moustache: 'thick', cap: 'police', capColor: '#2f3a4f', outfit: 'police', top: '#9fb6d0', bottom: '#e6dcc4' },
  construction_worker: { skin: 'deep', hair: 'short', hairColor: '#1c1a19', beard: true, outfit: 'vest', top: '#8d8f93', bottom: '#d8d2c2', trim: '#5b7a99', cap: 'helmet' },
  corporate_lawyer: { skin: 'wheat', hair: 'side', hairColor: '#1c1a19', moustache: 'thin', outfit: 'suit', top: '#4f7fb0', bottom: '#4f7fb0', trim: '#223f70' },
  bank_official: { skin: 'wheat', hair: 'bald', hairColor: '#757470', glasses: true, moustache: 'thin', outfit: 'suit', top: '#5b7a99', bottom: '#5b7a99', trim: '#2f3a4f' },
  board_director_1: { skin: 'light', hair: 'side', hairColor: '#e8e4da', glasses: true, moustache: 'thick', beardColor: '#e8e4da', outfit: 'suit', top: '#3d4f6e', bottom: '#3d4f6e', trim: '#5b7a99' },
  board_director_2: { skin: 'wheat', hair: 'bald', hairColor: '#8a857d', glasses: 'round', outfit: 'suit', top: '#c9b48a', bottom: '#c9b48a', trim: '#2f3a4f' },
  board_director_3: { skin: 'wheat', hair: 'bun', hairColor: '#2b2826', bindi: true, outfit: 'saree', top: '#f0d6bd', bottom: '#f0d6bd', trim: '#223f70', female: true, build: 0.95 },
  board_director_4: { skin: 'wheat', hair: 'shoulder', hairColor: '#1f1c1a', glasses: true, outfit: 'suit', top: '#3d434d', bottom: '#3d434d', trim: '#f2ece1', female: true, build: 0.95 },
  board_director_5: { skin: 'wheat', hair: 'side', hairColor: '#e8e4da', beard: true, moustache: 'thick', beardColor: '#e8e4da', outfit: 'suit', top: '#4f7fb0', bottom: '#4f7fb0', trim: '#2f3a4f' },
  investor: { skin: 'wheat', hair: 'short', hairColor: '#5f5e5b', glasses: true, outfit: 'suit', top: '#696d75', bottom: '#696d75', trim: '#d6e0ec' },
  trader: { skin: 'wheat', hair: 'thick', hairColor: '#3a3633', moustache: 'thick', outfit: 'shirt_tie', top: '#f6f3ec', bottom: '#2f333a', trim: '#5b7a99' },
  tv_journalist: { skin: 'wheat', hair: 'short', hairColor: '#1c1a19', beard: true, moustache: 'thick', outfit: 'suit', top: '#e6dcc4', bottom: '#e6dcc4', trim: '#4f7fb0' },
  village_shopkeeper: { skin: 'brown', hair: 'bun', hairColor: '#1c1a19', bindi: true, outfit: 'saree', top: '#f6f3ec', bottom: '#f6f3ec', trim: '#2f3a4f', female: true, build: 0.93 },
};




[['wheat', 'side', '#bdb8b0', 'suit', '#5b7a99'], ['brown', 'bald', '#8a857d', 'suit', '#4a4f57'], ['wheat', 'bun', '#3a3633', 'saree', '#5b7a99'], ['light', 'short', '#cfcbc4', 'suit', NAVY]]
  .forEach(([skin, hair, hairColor, outfit, colour], i) => {
    PRESETS[`independent_director_${i + 1}`] = { skin, hair, hairColor, glasses: i !== 2, outfit, top: colour, bottom: colour, trim: outfit === 'saree' ? '#c8893a' : '#e8e4da', female: outfit === 'saree', bindi: outfit === 'saree' };
  });

// Six neutral MLA variants: kurta + stole colours chosen to avoid any party's colours.
const MLA = [[WHITE, '#3f6f74'], [CREAM, '#7a2e3a'], ['#dfe8ee', GREY], [WHITE, '#a8742f'], ['#ece3d2', NAVY], [WHITE, '#6b7a58']];
MLA.forEach(([top, stole], i) => {
  PRESETS[`mla_generic_${i + 1}`] = { skin: ['wheat', 'brown', 'wheat', 'deep', 'brown', 'wheat'][i], hair: ['short', 'side', 'bald', 'swept', 'thick', 'short'][i],
    hairColor: i === 2 ? '#bdb8b0' : '#1c1a19', moustache: i % 3 === 1 ? 'thin' : 'thick', glasses: i === 4, outfit: 'kurta', top, bottom: WHITE, stole };
});

/** A preset id or an inline trait object (overrides on a preset: { base: 'police', moustache: null }). */
export function resolvePreset(spec) {
  if (typeof spec === 'string') {
    const p = PRESETS[spec];
    if (!p) {   // logged, never a blank scene: a generic director stands in
      console.error(`unknown stickman preset ${spec}: board_director_1 stands in`);
      return PRESETS.board_director_1;
    }
    return p;
  }
  if (spec && spec.base) return { ...resolvePreset(spec.base), ...spec };
  if (spec && spec.outfit) return spec;
  throw new Error('stickman preset missing');
}
