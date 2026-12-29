#!/usr/bin/env python3
"""render-from-plan: rows of a shot plan (shot_plan.csv / shorts_plan_S<n>.csv) -> one motion-kit spec -> MP4 with captions -> QA.

Every row becomes one piece, chosen by its shot_family and the `kit:` call in asset_paths_and_data; rows listed in the
episode's data/ex_data.json are drawn by their EX template (EX1–EX8) with each element landing on its cue word. Times come
from the Whisper words of the FINAL voice, so cuts sit where the plan put them and key moments land on their words.

  python tools/render-from-plan/render_from_plan.py <episode dir> --rows S001:S010 [--rows S020:S022] --name t1_hook
        [--plan script/shot_plan.csv] [--words voice/words.json] [--voice voice/narration_final.wav]
        [--portrait] [--draft] [--build-only] [--no-qa]
  Shorts: --plan script/shorts_plan_S1.csv --words voice/shorts/words/S1.json --voice voice/shorts/S1.wav --portrait

Writes renders/build/<name>_spec.json, _cues.json, _voice.wav; renders renders/<tests|parts|shorts>/<name>_raw.mp4,
burns captions (long: phrase captions, ASS; Shorts: word-by-word in the page) -> <name>.mp4, then the QA gate ->
renders/audit/<name>/summary.txt. Laptop rules: one render at a time, 1 worker, GPU Chrome, >= 3 GB free RAM, NVENC.
"""
import argparse
import csv
import functools
import importlib.util
import io
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'studio'))
import ffsafe  # noqa: E402

STUDIO = Path(__file__).resolve().parents[2]
KIT = STUDIO / 'templates' / 'motion-kit'
NEVER = 1e9
FPS = 30
FF = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
sys.path.insert(0, str(KIT))
import build_project  # noqa: E402


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ENVELOPE = load_module(STUDIO / 'templates' / 'stickman-2d' / 'envelope.py', 'envelope')
generic = load_module(Path(__file__).with_name('generic.py'), 'generic')
STICK_PRESETS = set(re.findall(r'^  (\w+): \{', (STUDIO / 'templates' / 'stickman-2d' / 'kit' / 'presets.js').read_text(encoding='utf-8'), re.M))
HEADER_CHARTS = {'versus_split', 'bars_3d_orbit', 'donut_3d', 'line_ribbon_3d', 'waterfall_3d', 'bar_race'}   # charts that draw p.title at the top
# char_sheets PNG -> stickman preset (mirror of CHAR_SHEET_PRESET in templates/stickman-2d/kit/presets.js)
CHAR_SHEET_PRESET = {
    'char_1977_clerk': 'clerk_1977', 'char_1977_father': 'family_1977_father', 'char_1977_mother': 'family_1977_mother',
    'char_1995_customer_woman': 'customer_woman_1995', 'char_1995_teller': 'bank_teller_1995', 'char_2000s_professional': 'professional_2000s',
    'char_auto_driver': 'auto_driver', 'char_bank_guard': 'bank_guard', 'char_construction_worker': 'construction_worker',
    'char_corporate_lawyer': 'corporate_lawyer', 'char_director_bald_glasses': 'board_director_2', 'char_director_bearded': 'board_director_5',
    'char_director_grey_hair': 'board_director_1', 'char_director_woman_saree': 'board_director_3', 'char_rbi_official': 'rbi_official',
    'char_stock_trader': 'trader', 'char_tv_journalist': 'tv_journalist', 'char_village_shopkeeper': 'village_shopkeeper',
}
# narration verb -> stickman action (first match wins); the gesture peaks on the verb's word
VERBS = [
    (r'^(sign|signed|signing|wrote|write|filed|letter)', 'sign'), (r'^(vote|voted|votes|approved|approve)', 'vote'),
    (r'^(hand|handed|gave|give|received|lend|lent|loan|loans)', 'handover'), (r'^(walk|walked|quit|left|leave|exit|resign)', 'walk_out'),
    (r'^(merge|merged|merger|deal|join|joined|partner)', 'shake'), (r'^(clash|panic|fight|argue|crash|fell|tumbled)', 'argue'),
    (r'^(grow|growth|profit|percent|margin|ratio|crore|lakh|chart|rose|doubled|record)', 'chart'), (r'^(cheer|celebrat|won|win)', 'cheer'),
]
TEXT_TEMPLATES = {'document_3d', 'bars_3d_orbit', 'bar_race', 'versus_split', 'donut_3d', 'line_ribbon_3d', 'money_3d', 'waterfall_3d',
                  'timeline_3d', 'ownership_web_3d', 'place_card', 'person_reveal', 'family_tree_anim', 'ex1_branch_bloom', 'ex2_money_machine',
                  'ex3_merger', 'ex4_letter', 'ex5_chairs', 'ex6_owners', 'ex7_home_ladder', 'ex8_ceo_pay', 'pixel_explainer'}
CHART_TIMES = {'bars_3d_orbit': 'bars', 'donut_3d': 'slices', 'bar_race': 'steps', 'line_ribbon_3d': 'points'}


def has_label(r):
    return r['legal_label'].strip().upper() not in ('', 'N/A', 'NONE')


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def ffprobe(path, entry='format=duration'):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', str(path)],
                                capture_output=True, text=True, check=True).stdout.split()[0])


# ------------------------------------------------------------------------------------------------ inputs
def read_plan(path):
    text = ''.join(l for l in path.read_text(encoding='utf-8').splitlines(True) if not l.startswith('#'))
    rows = list(csv.DictReader(io.StringIO(text)))
    for r in rows:
        r['start'], r['end'] = float(r['start']), float(r['end'])
    return rows


def read_words(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(data, dict):   # whisper-ctranslate2 (voice-captions): segments[].words[]
        data = [w for seg in data['segments'] for w in seg.get('words', [])]
    # later words.json keep the spoken spelling with case and punctuation in `raw` ('word' is lower-cased for matching)
    # D2: filter on the spoken spelling, not `word`: a lone '%' token has an empty `word` and the caption lost its % sign
    return [{'w': w.get('raw', w['word']).strip(), 'start': float(w['start']), 'end': float(w['end'])} for w in data if w.get('raw', w['word']).strip()]


class Words:
    """Whisper words with phrase lookup: a cue phrase is matched on the concatenated normalised tokens (Whisper splits
    numbers: '4' ',000' -> '4000'), and resolves to the start of the word holding the phrase's last character."""
    def __init__(self, words):
        self.words, self.text, self.owner = words, '', []
        for i, w in enumerate(words):
            n = norm(w['w'])
            self.text += n
            self.owner += [i] * len(n)

    def cue(self, phrase, a, b):
        key = norm(str(phrase))
        lo = next((k for k, i in enumerate(self.owner) if self.words[i]['start'] >= a - 0.05), len(self.owner))
        pos = self.text.find(key, lo) if key else -1
        if pos < 0 or self.words[self.owner[pos + len(key) - 1]]['start'] > b + 0.05:
            return None
        return self.words[self.owner[pos + len(key) - 1]]['start']

    def between(self, a, b):
        return [w for w in self.words if a - 0.02 <= w['start'] < b - 0.02]


def parse_asset(a):
    """asset_paths_and_data -> { ex, kit, kv: {key: value | [list]}, media: first .mp4/.png path, data: DATA text }."""
    out = {'ex': None, 'kit': None, 'kv': {}, 'media': None, 'data': ''}
    m = re.match(r'(EX\d)\s*\|', a)
    if m:
        out['ex'] = m.group(1)
    m = re.search(r'kit:(\w+)', a) or re.search(r'(?:^|\|\s*)(pixel_explainer)\b', a)
    if m:
        out['kit'] = m.group(1)
    for k, v in re.findall(r"(\w+)=(\[[^\]]*\]|'[^']*'|\S+)", a.split('| DATA:')[0]):
        out['kv'][k] = [x.strip() for x in v[1:-1].split(',')] if v.startswith('[') else v.strip("'")
    m = re.search(r'([\w/.\-]+\.(?:mp4|png))', a.split('| DATA:')[0])
    if m and not out['kit']:
        out['media'] = m.group(1)
    m = re.search(r'DATA:\s*([^|]*)', a)
    out['data'] = m.group(1).strip() if m else ''
    return out


# ------------------------------------------------------------------------------------------------ the builder
class SceneError(ValueError):
    """A hand-written scene that cannot be built as written (D2: the build fails, nothing is filled in)."""


class Builder:
    def __init__(self, ep, plan, words, voice, portrait):
        self.ep, self.plan_path, self.voice, self.portrait = ep, plan, voice, portrait
        self.rows = read_plan(plan)
        self.by_id = {r['id']: r for r in self.rows}
        self.words = Words(read_words(words))
        ex_file = ep / 'data' / 'ex_data.json'
        self.ex = json.loads(ex_file.read_text(encoding='utf-8')) if ex_file.exists() else {}
        for key in ('people', 'places', 'miniatures'):
            self.ex.setdefault(key, {})
        charts = ep / 'data' / 'charts.json'
        self.charts = json.loads(charts.read_text(encoding='utf-8')) if charts.exists() else {}
        credits = ep / 'visuals' / 'photos' / 'CREDITS.md'
        self.credits = dict(re.findall(r'^\| (\w+) \| [^|]+ \| (Photo: [^|]+?) \|', credits.read_text(encoding='utf-8'), re.M)) if credits.exists() else {}
        assets = ep / 'visuals' / 'ASSETS.md'   # later: | Name | `slug` | FOUND — … | licence | author | url |
        for name, slug, lic, author in re.findall(r'^\| ([^|`]+?) \| `(\w+)` \| FOUND[^|]*\| ([^|]+?) \| ([^|]+?) \|', assets.read_text(encoding='utf-8') if assets.exists() else '', re.M):
            self.ex['people'].setdefault(slug, {'name': re.sub(r'\s*\(.*\)$', '', name.strip()), 'sub': ''})   # "Team (A, B, C, D)" ran off the frame (an episode, S131)
            self.credits.setdefault(slug, f'Photo: {author.strip()} · {lic.strip()} · Wikimedia Commons')
        self.generic = None if ex_file.exists() else generic.Generic(self)   # later episodes: rows carry their own data
        # D2: later episodes are drawn only from hand-written scenes (script/scenes/<plan>.json, SCENE_PARAMS.md); a row
        # without one fails the build. episodes (ex_data.json) keep their own data.
        self.scenes_path = ep / 'script' / 'scenes' / f'{plan.stem}.json'
        self.scenes = None if ex_file.exists() else json.loads(self.scenes_path.read_text(encoding='utf-8')) if self.scenes_path.exists() else {}
        self.overlays = {}   # row id -> the scene's overlay (with its synced times)
        self.fallback = set()   # row ids drawn by their family FALLBACK (--fallback, after a failed gate)
        self.bad_media = {}   # row id -> [problem] for a row's own clip that is missing/broken before it is even probed
        self.cache = ep / 'renders' / 'build' / 'cache'
        self.cache.mkdir(parents=True, exist_ok=True)
        self.warnings = []
        self.miss = None   # where a cue that is not found lands (row pictures: 55 % of the shot; explainers: already shown)
        self.ex_rows = {}   # row id -> (EX, beat, entry)
        for ex, beats in self.ex.items():
            if not re.match(r'EX\d$|PIXEL$', ex):
                continue
            for beat, entries in beats.items():
                for e in entries:
                    for rid in e['rows']:
                        self.ex_rows[rid] = (ex, beat, e)

    # -- paths and people
    def path(self, rel):
        p = Path(rel)
        if p.is_absolute():
            return p
        for base in (STUDIO, self.ep):
            if (base / p).exists():
                return base / p
        return STUDIO / p

    def sprite(self, name):
        return str(self.ep / 'visuals' / 'pixel' / f'pixel_{name}.png')

    def person(self, slug):
        info = dict(self.ex['people'].get(slug, {'name': slug.replace('_', ' ').title(), 'sub': ''}))
        photo = self.ep / 'visuals' / 'photos' / f'{slug}.png'
        if photo.exists():
            info.update(photo=str(photo), credit=self.credits.get(slug, ''))
        return info

    @functools.lru_cache(None)
    def landscape(self, src):
        out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(src)],
                             capture_output=True, text=True).stdout.strip().split(',')
        return len(out) == 2 and int(out[0]) > int(out[1])

    @functools.lru_cache(None)
    def still(self, mp4):
        """A frame of an animated plate, for kit templates that take a background image."""
        src = self.path(mp4)
        png = self.ep / 'visuals' / 'plates' / (src.stem.removeprefix('i2v_') + '.png')
        if png.exists():
            return str(png)
        out = self.cache / f'{src.stem}.png'
        if not out.exists() and src.exists():
            subprocess.run(FF + ['-ss', '1.0', '-i', str(src), '-frames:v', '1', str(out)], check=True)
        return str(out) if out.exists() else None

    def long_enough(self, src, dur):
        """Footage that covers the whole shot. Real footage plays at real speed; the i2v plates (2.93 s camera drifts) are
        stretched instead: slowed with blended frames (minterpolate mi_mode=blend: cheap, no motion search) up to 2x, and
        past 2x the last frame is held, cross-fading from the moving drift. Never ping-pong. Cached in renders/build/cache."""
        room = ffprobe(src) - 0.1
        if room >= dur:
            return str(src)
        k = round(min(2.0, (dur + 0.15) / room), 3)
        hold = max(0.0, dur + 0.15 - room * k)
        out = self.cache / f'{src.stem}_x{k:g}_h{hold:.1f}.mp4'
        if not out.exists():
            vf = f'setpts={k}*PTS,minterpolate=fps=30:mi_mode=blend' + (f',tpad=stop_mode=clone:stop_duration={hold + 0.2:.2f}' if hold else '')
            ffsafe.run(FF + ['-hwaccel', 'cuda', '-i', str(src), '-vf', vf + ',format=yuv420p', '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '19',
                                 '-threads', '2', '-an', str(out)])
        return str(out)

    # -- time
    def beat_window(self, beat):
        rs = [r for r in self.rows if r['beat'] == beat]
        return rs[0]['start'], rs[-1]['end']

    def resolve(self, value, a, b, base, where):
        """A time field (see ex_data.json _doc) -> seconds on the voice timeline."""
        if value is None:
            return NEVER
        if isinstance(value, (int, float)):
            return base + value
        t = self.words.cue(value, a, b)
        if t is None:
            self.warnings.append(f'{where}: cue {value!r} not found in {a:.1f}–{b:.1f} s')
            return base - 1 if self.miss is None else self.miss
        return t

    TIMED = {'at', 'land', 'out', 'note_at', 'extra_at', 'house_at'}

    def expand(self, v):
        """pixel:/photo: paths, `person` slugs, shared lists (SLICES_*)."""
        if isinstance(v, str) and v.startswith('pixel:'):
            return self.sprite(v[6:])
        if isinstance(v, str) and v.startswith('photo:'):
            return self.person(v[6:]).get('photo')
        if isinstance(v, str) and re.fullmatch(r'[A-Z_0-9]+', v) and v in self.ex:
            return self.expand(self.ex[v])
        if isinstance(v, list):
            return [self.expand(x) for x in v]
        if isinstance(v, dict):
            out = {k: self.expand(x) for k, x in v.items() if k != 'person'}
            if 'person' in v:
                out = {**self.person(v['person']), **out}
            return out
        return v

    def timed(self, v, a, b, base, row_t0, where, key=None):
        if isinstance(v, dict):
            return {k: (self.timed(x, a, b, base, row_t0, f'{where}.{k}', '_at') if k == 'at' and isinstance(x, dict) and key != '_at'
                        else self.timed(x, a, b, base, row_t0, f'{where}.{k}', '_at' if key == '_at' else k)) for k, x in v.items()}
        if isinstance(v, list):
            return [self.timed(x, a, b, base, row_t0, f'{where}[{i}]', key) for i, x in enumerate(v)]
        if key in self.TIMED or key == '_at':
            if isinstance(v, (str, int, float)) or v is None:
                t = self.resolve(v, a, b, base, where)
                return NEVER if t >= NEVER else round(t - row_t0, 3)
        return v

    # -- pieces
    def ex_piece(self, r, ex, beat, entry):
        a, b = self.beat_window(beat)
        base = self.by_id[entry['rows'][0]]['start']
        p = self.expand(entry['params'])
        if 'slices' in p and 'slice_at' in p:   # per-slice cues for a shared slice list
            p['slices'] = [{**s, 'at': at} for s, at in zip(p['slices'], p.pop('slice_at') + [None] * 9)]
        p = self.timed(p, a, b, base, r['start'], f'{ex}/{beat}/{r["id"]}')
        run = [self.by_id[i] for i in entry['rows']]   # the camera move continues across consecutive rows of the entry
        k = entry['rows'].index(r['id'])
        j = k
        while j > 0 and abs(run[j - 1]['end'] - run[j]['start']) < 1e-3:
            j -= 1
        e = k
        while e < len(run) - 1 and abs(run[e]['end'] - run[e + 1]['start']) < 1e-3:
            e += 1
        p['t0'], p['span'] = round(r['start'] - run[j]['start'], 3), round(run[e]['end'] - run[j]['start'], 3)
        cam = (entry.get('cams') or {}).get(r['id'])
        if cam and not self.portrait:
            p['cam'] = cam
        return entry['template'], p

    def row_words(self, r):
        return self.words.between(r['start'], r['end'])

    def word_t(self, r, pattern, default=None):
        for w in self.row_words(r):
            if re.search(pattern, norm(w['w'])):
                return round(w['start'] - r['start'], 3)
        return default

    def anchor_t(self, r):
        return self.word_t(r, '^' + re.escape(norm(r['anchor_word'])) if r['anchor_word'] else '$^', round((r['end'] - r['start']) * 0.5, 3))

    def piece_for(self, r):
        """(template, params) for one plan row."""
        info = parse_asset(r['asset_paths_and_data'])
        fam, kit, kv, dur = r['shot_family'], info['kit'], info['kv'], r['end'] - r['start']
        if self.scenes is not None:
            return self.scene_piece(r)
        if r['id'] in self.ex_rows:
            return self.ex_piece(r, *self.ex_rows[r['id']])
        if self.generic and info['media'] and r['id'] not in self.fallback and media_problem(self.path(info['media'])):
            self.bad_media[r['id']] = [f"{Path(info['media']).name}: {media_problem(self.path(info['media']))}"]   # probing it would crash the build
            self.fallback.add(r['id'])
        if self.generic and r['id'] in self.fallback:
            return self.generic.fallback(r, info)
        if self.generic and r['id'] not in self.charts.get('rows', {}):
            return self.generic.piece(r, info)
        override = self.charts.get('rows', {}).get(r['id'])
        if override:
            self.miss = r['start'] + 0.55 * dur
            try:
                return override['template'], self.timed(self.expand(override['params']), r['start'] - 0.01, r['end'], r['start'], r['start'], r['id'])
            finally:
                self.miss = None
        if 'channel intro' in info['data'].lower():   # the one-line channel intro: the crown sting (brand/CHANNEL_INTRO.md)
            return 'brand_sting', {}
        if fam in ('ANIMATED PLATE', 'FOOTAGE') or (not kit and info['media'] and info['media'].endswith('.mp4')):
            return 'clip', {'src': self.long_enough(self.path(info['media']), dur)}
        if kit == 'pixel_explainer':
            sprites = [{'src': str(self.path(s)), 'at': round(min(0.25 + i * 0.6, dur * 0.55), 2)} for i, s in enumerate(kv.get('sprites', [])[:4])]
            return 'pixel_explainer', {'sprites': sprites}
        if kit == 'person_reveal':
            slug = Path(kv['photo']).stem if kv.get('photo') else self.person_in(r, info['data'])
            if not slug:
                raise KeyError(f"{r['id']}: person_reveal without photo= and no known person named in the line/DATA (add them to ex_data.json people)")
            pr = self.person(slug)
            surname = pr['name'].split()[-1]
            face = {'photo': pr['photo'], 'credit': pr.get('credit', '')} if pr.get('photo') else {'preset': pr.get('preset') or slug}   # no licensed photo: the stickman preset
            return 'person_reveal', {'name': pr['name'], 'role': pr.get('sub', ''), **face, 'sway': 1.5,
                                     'role_at': self.word_t(r, '^' + norm(surname)[:5], 0.5), **({'bg_image': self.still(kv['bg'])} if kv.get('bg') else {})}
        if kit == 'leadership_tree':
            slugs = [Path(x).stem for x in kv.get('tree', [])]
            focus = Path(kv.get('focus', '')).stem
            members = []
            for i, s in enumerate(slugs):
                pr = self.person(s)
                members.append({'id': s, 'name': pr['name'], 'sub': pr.get('sub', ''), 'gen': i, **({'parent': slugs[i - 1]} if i else {}),
                                'photo': pr.get('photo'), 'at': round(min(0.2 + 0.45 * i, dur * 0.7), 2)})
            return 'family_tree_anim', {'members': members, 'focus': [focus] if focus in slugs else [], 'kicker': 'The people', 'float': 1.6}
        if kit == 'document_3d':
            return 'document_3d', self.document(r, info)
        if kit in ('bars_3d_orbit', 'donut_3d', 'versus_split'):
            return self.chart(r, info)
        if kit == 'map_fly':
            return 'map_fly', self.map(r, kv)
        if kit == 'iso_miniature':
            m = json.loads(json.dumps(self.ex['miniatures']['campus']))
            m['labels'] = [{'text': kv.get('company', 'The company'), 'at': [10.7, 3.2, 3.2], 'in': 0.3, 'kind': 'company'}]
            place = self.place_named(r)
            if place:
                m['labels'].append({'text': place['name'], 'at': [12, 11, 0.4], 'in': 0.8})
            m['camera'] = [{**c, 't': min(c['t'], dur)} for c in m['camera']]
            return 'iso_miniature', m
        if kit == 'stickman_scene':
            return 'stickman_scene', self.stickman(r, kv)
        raise KeyError(f"{r['id']}: no recipe for family {fam!r} / kit {kit!r}")

    MEDIA = ('.png', '.jpg', '.jpeg', '.webp', '.svg', '.mp4')

    def scene_files(self, v, where):
        """Every media path in a scene's params -> an absolute path that exists (studio- or episode-relative in the file)."""
        if isinstance(v, dict):
            return {k: self.scene_files(x, f'{where}.{k}') for k, x in v.items()}
        if isinstance(v, list):
            return [self.scene_files(x, f'{where}.{i}') for i, x in enumerate(v)]
        if isinstance(v, str) and v.lower().endswith(self.MEDIA):
            p = self.path(v)
            if not p.exists():
                raise SceneError(f'{where}: file not found: {v}')
            return str(p)
        return v

    def scene_piece(self, r):
        """(template, params) of a hand-written scene, VERBATIM; `sync` puts each element on its spoken word:
        {"<dotted path>": "<word or phrase>" | ["<word>", <offset s>]} -> seconds from the shot start ("overlay.*" paths go
        to the shot's overlay). A missing scene, file or word fails the build: nothing is guessed."""
        sc = self.scenes.get(r['id'])
        if not sc:
            raise SceneError(f"{r['id']}: no scene in {self.scenes_path} (write it: docs/DOCUMENTARY.md)")
        dur = r['end'] - r['start']
        tree = {'params': self.scene_files(json.loads(json.dumps(sc['params'])), f"{r['id']}.params"),
                'overlay': json.loads(json.dumps(sc.get('overlay') or {}))}
        for key, cue in (sc.get('sync') or {}).items():
            word, shift = (cue, 0.0) if isinstance(cue, str) else cue
            t = self.words.cue(word, r['start'] - 0.01, r['end'])
            if t is None:
                raise SceneError(f"{r['id']}: sync {key} -> {word!r} is not spoken in this shot ({r['start']:.2f}-{r['end']:.2f} s): {r['narration_line']!r}")
            path = key.split('.') if key.startswith('overlay.') else ['params'] + key.split('.')
            node = tree
            for k in path[:-1]:
                node = node[int(k)] if isinstance(node, list) else node.setdefault(k, {})
            node[int(path[-1]) if isinstance(node, list) else path[-1]] = round(min(max(0.0, t - r['start'] + shift), dur - 0.3), 2)
        tpl, p = sc['template'], tree['params']
        if tpl == 'clip':
            import watermark_scan
            if watermark_scan.flagged(p['src']):   # the watermark rule holds for hand-picked footage too
                raise SceneError(f"{r['id']}: {Path(p['src']).name} carries a watermark ({watermark_scan.flagged(p['src'])})")
            src = self.generic.lifted(Path(p['src']))
            if p.get('in'):   # an excerpt must hold the whole shot as shot (a stretched copy would move the in-point)
                if ffprobe(src) - 0.1 < p['in'] + dur:
                    raise SceneError(f"{r['id']}: {Path(p['src']).name} has no {dur:.2f} s after in={p['in']}")
                p['src'] = str(src)
            else:
                p['src'] = self.long_enough(src, dur)
        if tree['overlay']:
            self.overlays[r['id']] = tree['overlay']
        return tpl, p

    def document(self, r, info):
        data = info['data']
        src = re.search(r'\(([^)]*)\)\s*$', data)
        claim = re.sub(r'\s*\([^)]*\)\s*$', '', data).strip()
        if claim.lower() in ('', 'none', 'n/a'):
            claim = r['narration_line']
        date = re.search(r'\b(\d{1,2} \w{3,9} \d{4}|\w{3,9} \d{4}|\d{4})\b', claim)
        at = self.anchor_t(r)
        key = claim.split(';')[0].strip()   # D1: the whole first claim, auto-fitted on the page (never cut)
        p = {'title': r['on_screen_headline'] or generic.short(key, 60), 'key': key, 'date': date.group(1) if date else '',
             'issuer': generic.issuer(key + ' ' + (src.group(1) if src else ''), self.ex.get('company', '')),
             'ref': f"source: {src.group(1)}" if src else '',
             'caption': 'Illustrative reconstruction' + (f" · source: {src.group(1)}" if src else ''),
             'at': {'turn': 0.15, 'highlight': max(0.4, at - 0.3), 'stamp': at + 0.3}}
        if has_label(r):
            p['stamp'] = generic.short(r['legal_label'], 28)
        return p

    def chart(self, r, info):
        """3D DATA rows: data/charts.json maps the row's DATA text (first 40 characters) to a chart; each bar lands on its cue."""
        key = info['data'][:40]
        entry = self.charts.get('data', {}).get(key)
        if not entry:
            raise KeyError(f"{r['id']}: add a chart for DATA {key!r} to data/charts.json (see RENDER_RECIPES.md, 3D DATA)")
        a, b = self.beat_window(r['beat'])
        p = self.timed(self.expand(entry['params']), r['start'] - 0.01, r['end'], r['start'], r['start'], r['id'])
        items = p.get('bars') or p.get('slices') or []
        dur = r['end'] - r['start']
        for i, it in enumerate(items):   # a bar whose number is not spoken in this row grows through the row instead of sitting still
            t = it.get('land', it.get('at'))
            if t is None or not 0 <= t <= dur - 0.3:
                it.pop('land', None)
                it['at'] = round(0.2 + (dur * 0.6) * i / max(1, len(items)), 2)
        return entry['template'], p

    def person_in(self, r, data):
        said = {norm(w['w']) for w in self.row_words(r)} | {norm(x) for x in re.findall(r'\w+', data)}
        return next((s for s, pr in self.ex['people'].items() if norm(pr['name'].split()[-1]) in said), None)

    def place_named(self, r):
        said = {norm(w['w']) for w in self.row_words(r)}
        for key, pl in self.ex['places'].items():
            if any(w in said for w in pl['words']):
                return pl
        return None

    def map(self, r, kv):
        names = [x.split('(')[0].split(':')[-1].strip() for x in re.split(r'->', ','.join(kv.get('route', [])))]
        stops = [self.ex['places'][n] for n in names if n in self.ex['places']]
        said = {norm(w['w']): w['start'] - r['start'] for w in self.row_words(r)}
        named = [(pl, min(t for w, t in said.items() if w in pl['words'])) for pl in stops if any(w in said for w in pl['words'])]
        use = named or [(pl, None) for pl in stops]
        dur = r['end'] - r['start']
        world = any(abs(pl['lon'] - 78) > 20 for pl, _ in use)
        out = []
        for i, (pl, t) in enumerate(use):
            s = {'name': pl['name'], 'lon': pl['lon'], 'lat': pl['lat'], 'at': round(t if t is not None else 0.4 + i * (dur - 0.8) / max(1, len(use)), 2)}
            if pl.get('sub'):
                s['sub'] = pl['sub']
            if pl.get('state'):
                s['state'] = pl['state']
            out.append(s)
        return {'map': 'world' if world else 'india', 'stops': out, 'night': True}

    def stickman(self, r, kv):
        dur = r['end'] - r['start']
        actors_png = [Path(x).stem for x in kv.get('actors', [])]
        presets = [CHAR_SHEET_PRESET.get(s, 'branch_customer') for s in actors_png][:3] or ['branch_customer']
        if kv.get('preset'):   # later plans: role presets; a slug that is no preset (a real person) plays a generic director
            presets = [p if p in STICK_PRESETS else 'board_director_1' for p in str(kv['preset']).split(',') if p.strip()][:2] or presets
        said = [(norm(w['w']), round(w['start'] - r['start'], 3)) for w in self.row_words(r)]
        spoken = None
        for slug in self.ex['people']:   # a named person in the line plays the lead (traits + name tag)
            sur = norm(self.ex['people'][slug]['name'].split()[-1])
            if any(w == sur for w, _ in said):
                presets, spoken = [slug] + presets[:1], self.ex['people'][slug]['name']
                break
        # a person with no drawn preset (later bibles) plays a generic director with their name tag; an unknown preset
        # throws in the page and blanks the whole scene (an episode, S052 a real name)
        presets = [x if x in STICK_PRESETS else 'board_director_1' for x in presets]
        action, verb_t = 'talk', None
        for pat, act in VERBS:
            hit = next((t for w, t in said if re.match(pat, w)), None)
            if hit is not None:
                action, verb_t = act, hit
                break
        seed = int(norm(r['id'])[1:] or 0)
        lead_x, other_x = (820, 1140) if seed % 2 else (1100, 780)
        face = 1 if lead_x < other_x else -1
        named = kv.get('name') or spoken or next((self.ex['people'][s]['name'] for s in str(kv.get('preset', '')).split(',') if s in self.ex['people']), None)
        lead = {'id': 'a', 'preset': presets[0], 'x': lead_x, 'dir': face, 'tag': named or presets[0] in self.ex['people'], 'talk': [[0, round(dur, 2)]], 'track': []}
        objects, others = [], []
        if len(presets) > 1:
            others.append({'id': 'b', 'preset': presets[1], 'x': other_x, 'dir': -face, 'track': [{'at': round(min(1.0, dur * 0.3), 2), 'face': -0.6 * face}]})
        vt = verb_t if verb_t is not None else round(dur * 0.45, 2)
        g = max(0.0, vt - 0.3)
        if action == 'sign':
            lead['track'] = [{'at': 0, 'sit': True, 'desk': True}, {'at': g, 'pose': 'sign', 'len': max(1.2, dur - g)}]
            lead['hold'] = 'letter'
        elif action == 'vote':
            lead['hold'] = 'ballot'
            lead['track'] = [{'at': g, 'pose': 'vote', 'len': 1.4}]
        elif action == 'handover' and others:
            lead['hold'] = 'file'
            lead['track'] = [{'at': max(0, g - 0.6), 'walk': (lead_x + other_x) / 2 - 60 * face}, {'at': g, 'handover': 'file', 'to': 'b', 'len': 1.6}]
        elif action == 'walk_out':
            lead['track'] = [{'at': g, 'face': -face}, {'at': g + 0.3, 'walk': lead_x - 900 * face}]
        elif action == 'shake' and others:
            lead['track'] = [{'at': max(0, g - 0.8), 'walk': other_x - 150 * face}, {'at': g, 'pose': 'shake', 'len': 1.6}]
        elif action == 'argue':
            lead['track'] = [{'at': g, 'pose': 'argue', 'len': max(1.4, dur - g - 0.2)}]
        elif action == 'chart':
            cx = lead_x + 260 * face - (180 if face < 0 else 0)
            objects.append({'type': 'chart', 'x': cx, 'w': 360, 'h': 250, 'bars': [{'value': v, 'at': round(g + 0.25 * i, 2)} for i, v in enumerate((3, 4, 6, 9))]})
            lead['track'] = [{'at': g, 'pose': 'point', 'len': max(1.4, dur - g - 0.2)}]
            others = others[:0]
        elif action == 'cheer':
            lead['track'] = [{'at': g, 'pose': 'cheer', 'len': 1.6}]
        else:   # talk: walk to the mark, turn to a 3/4 view towards the viewer, gesture on the stressed word (and again on long shots)
            lead['x'] = lead_x - 300 * face
            arrive = 1.9
            poses = ['point', 'wave', 'raise_hand']
            lead['track'] = [{'at': 0.0, 'walk': lead_x}, {'at': arrive, 'face': 0.6 * face}, {'at': max(g, arrive + 0.3), 'pose': poses[seed % 3], 'len': 1.2}]
            if dur - max(g, arrive + 0.3) > 3.2:
                lead['track'].append({'at': max(g, arrive + 0.3) + 1.8, 'pose': poses[(seed + 1) % 3], 'len': 1.2})
        mid = (lead_x + (other_x if others else lead_x)) / 2 + (130 * face if objects else 0)
        setting = kv.get('setting')
        for a in [lead] + others:
            a['scale'] = 3.2   # later: figures about a quarter of the frame tall, not specks in front of the plate
        # camera truck of 300 px (ground layer) against the plate's 0.25 parallax: real depth motion the audit can see
        params = {'setting': {'image': str(self.path(setting))} if setting else 'mine', 'actors': [lead] + others,
                  'camera': {'x': [mid - 960 - 150, mid - 960 + 150], 'zoom': [1.0, 1.07]}}   # camera.x pans from the frame centre (960)
        if objects:
            params['objects'] = objects
        return params

    # -- the spec
    def build(self, ranges, name):
        import qa_checks
        ids = [r['id'] for r in self.rows]
        segments, shots, cues, words, caps_words, t = [], [], [], [], [], 0.0
        hook_until = 0.0
        for a, b in ranges:
            sel = self.rows[ids.index(a):ids.index(b) + 1]
            T0, T1 = sel[0]['start'], sel[-1]['end']
            for r in sel:
                tpl, params = self.piece_for(r)
                start, end = round(r['start'] - T0 + t, 3), round(r['end'] - T0 + t, 3)
                shot = {'id': r['id'], 'start': start, 'end': end, 'template': tpl, 'params': params}
                if self.scenes is not None:   # R2: nothing on screen starts empty (a Short's hook is complete by 1 s)
                    qa_checks.nothing_empty(shot, self.portrait and not shots)
                if tpl == 'stickman_scene':
                    shot['params']['voice'] = {'env': ENVELOPE.envelope(str(self.voice), FPS, r['start'], r['end']), 'fps': FPS, 'offset': 0}
                if tpl == 'clip':
                    room = ffprobe(params['src']) - 0.1
                    if room < end - start:
                        self.warnings.append(f"{r['id']}: footage {Path(params['src']).name} is {room:.2f} s for a {end - start:.2f} s shot (fallback: a longer clip)")
                ov = {}
                if self.scenes is not None:   # D2: a scene's text is only what its scene says
                    ov = dict(self.overlays.get(r['id'], {}))
                    if self.portrait and not shots and ov.get('hook'):
                        hook_until = start + 1.0 + 0.3 * len(ov['hook'].split())   # held until read (DEFAULTS v3 §3)
                    elif self.portrait and shots and start < hook_until and not ov and shots[0].get('overlay', {}).get('hook'):
                        ov = {'hook': shots[0]['overlay']['hook'], 'hookY': shots[0]['overlay'].get('hookY', 17)}
                elif self.generic and tpl in HEADER_CHARTS and r['on_screen_headline'] and not (self.portrait and not shots):
                    # the chart's own top title, not a lower third over its bottom labels
                    params['title'], params['kicker'] = generic.short(r['on_screen_headline'], 44), (r['legal_label'] if has_label(r) else '')
                elif r['on_screen_headline'] and (tpl != 'brand_sting' or r['shot_family'] == 'END CARD') and \
                        not any(n.get('label') == r['on_screen_headline'] for n in params.get('nodes', [])) and tpl != 'document_3d':   # a card / a page subject that is the headline is not repeated below it (D1)
                    ov = {'title': r['on_screen_headline'], 'at': 0.3}
                    if has_label(r) and r['shot_family'] != 'END CARD':
                        ov['sub'] = r['legal_label']
                legacy = self.scenes is None
                if legacy and self.portrait and not shots and r['on_screen_headline']:
                    ov = {'hook': r['on_screen_headline'], 'hookY': 17}
                    hook_until = start + 1.0 + 0.3 * len(r['on_screen_headline'].split())   # held until read (DEFAULTS v3 §3)
                elif legacy and self.portrait and shots and start < hook_until and not r['on_screen_headline']:
                    ov = {'hook': shots[0]['overlay']['hook'], 'hookY': 17}
                cnt = generic.value(parse_asset(r['asset_paths_and_data'])['kv'].get('count', '')) if tpl == 'clip' and legacy else None
                if cnt:   # D1: footage that keeps its picture shows its spoken figure counting up, landing on the word
                    land = self.generic.when(r, parse_asset(r['asset_paths_and_data'])['kv']['count'], (end - start) * 0.45) if self.generic else (end - start) * 0.45
                    ov['count'] = {'value': cnt['value'], 'prefix': cnt['prefix'], 'suffix': cnt['suffix'], 'decimals': cnt['decimals'], 'at': round(max(0.2, land - 1.2), 2), 'len': 1.2}
                if ov:
                    shot['overlay'] = ov
                if tpl == 'brand_sting' and shots and shots[-1]['template'] == 'brand_sting' and abs(shots[-1]['end'] - start) < 1e-3:
                    shots[-1]['end'] = end   # one sting runs on through consecutive intro rows
                else:
                    shots.append(shot)
                rw = self.row_words(r)
                at = self.anchor_t(r)
                cues.append({'id': r['id'], 'beat': r['beat'], 'family': r['shot_family'], 'kind': r['shot_family'].lower(), 'template': tpl,
                             'startSec': start, 'endSec': end, 'firstWordSec': round(min(w['start'] for w in rw) - T0 + t, 3) if rw else start,   # earliest, not first listed: a chunk's Whisper tail can overrun the next chunk (an episode, S009)
                             'anchor': r['anchor_word'], 'anchorSec': round(start + at, 3), 'meaning': r['meaning'], 'narration': r['narration_line']})
            ws = self.words.between(T0, T1)
            for w in ws:
                core, tail = re.match(r'^(.*?)([.,;:?!]*)$', w['w'].strip()).groups()
                fixed = CAPTION_FIXES.get(core, core) + tail
                words.append([fixed, round(w['start'] - T0 + t, 3), round(w['end'] - T0 + t, 3)])
                caps_words.append({'w': fixed, 'start': round(w['start'] - T0 + t, 3), 'end': round(w['end'] - T0 + t, 3)})
            segments.append((T0, T1))
            t += T1 - T0
        out = self.ep / 'renders' / 'build'
        voice = out / f'{name}_voice.wav'
        inputs = sum((['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', str(self.voice)] for a, b in segments), [])
        subprocess.run(FF + inputs + ['-filter_complex', ''.join(f'[{i}:a]' for i in range(len(segments))) + f'concat=n={len(segments)}:v=0:a=1',
                                      '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(voice)], check=True)
        spec = {'width': 1080 if self.portrait else 1920, 'height': 1920 if self.portrait else 1080, 'duration': round(t, 3), 'audio': str(voice), 'shots': shots}
        breaks = sentence_breaks(cues)
        if self.portrait:   # Shorts: word-by-word in the page, same text rules as the long captions
            spec['captions'] = [{'w': x, 'start': s, 'end': e, **({'brk': True} if b else {})}
                                for x, s, e, b in caption_tokens([(w['w'], w['start'], w['end']) for w in caps_words], breaks, script_years(c['narration'] for c in cues))]
        (out / f'{name}_spec.json').write_text(json.dumps(spec, ensure_ascii=False), encoding='utf-8')
        (out / f'{name}_cues.json').write_text(json.dumps({'test': name, 'segments': segments, 'shots': cues, 'words': words, 'breaks': breaks}, indent=1, ensure_ascii=False), encoding='utf-8')
        return spec


# ------------------------------------------------------------------------------------------------ render, captions, QA
def free_gb():
    out = subprocess.run(['powershell', '-NoProfile', '-Command', '(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB'], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def kill_chrome():
    subprocess.run(['taskkill', '/F', '/IM', 'chrome-headless-shell.exe'], capture_output=True)


CHROME_GPU = '--force_high_performance_gpu --use-angle=d3d11 --enable-gpu-rasterization --ignore-gpu-blocklist'
CHUNK = 120.0      # cool mode: at most 2 min of video per render, then a cool-down
COOL_DOWN = 180


def gpu_temp():
    out = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu,utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout
    return float(out.split(',')[0]) if out.strip() else 0.0


def cpu_load():
    out = subprocess.run(['typeperf', r'\Processor(_Total)\% Processor Time', '-sc', '3'], capture_output=True, text=True).stdout
    vals = [float(x) for x in re.findall(r',"([\d.]+)"', out)]
    return sum(vals) / len(vals) if vals else 0.0


def cool_gate(label):
    """Cool mode (RENDER_RECIPES §0): GPU < 80 °C (else wait 5 min), CPU average <= 85 % (else wait 3 min), >= 3 GB free RAM."""
    for _ in range(12):
        temp, load, ram = gpu_temp(), cpu_load(), free_gb()
        if temp < 80 and load <= 85 and ram >= 3:
            print(f'  {label}: GPU {temp:.0f} °C · CPU {load:.0f} % · RAM {ram:.1f} GB -> go', flush=True)
            return
        print(f'  {label}: GPU {temp:.0f} °C · CPU {load:.0f} % · RAM {ram:.1f} GB -> waiting', flush=True)
        kill_chrome()
        time.sleep(300 if temp >= 80 else 180)


def cap(pid, children=False):
    """BelowNormal priority on logical cores 0-3 for a process (and its children)."""
    try:
        import psutil
        ps = psutil.Process(pid)
        for p in [ps] + (ps.children(recursive=True) if children else []):
            try:
                if p.nice() != psutil.BELOW_NORMAL_PRIORITY_CLASS:
                    p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
                if p.cpu_affinity() != [0, 1, 2, 3]:
                    p.cpu_affinity([0, 1, 2, 3])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    except (ImportError, Exception):
        pass


def chunks_of(shots, total):
    """Cuts on shot boundaries, each chunk <= CHUNK seconds (a single longer shot is its own chunk)."""
    cuts, start = [0.0], 0.0
    for sh in shots:
        if sh['end'] - start > CHUNK and sh['start'] > start:
            cuts.append(sh['start'])
            start = sh['start']
    return list(zip(cuts, cuts[1:] + [total]))


def render(spec_path, proj, out_mp4, draft, log, scale=1.0):
    """Cool-mode render: <= 2-min chunks, each after cool_gate, Chrome on the GPU at BelowNormal priority on 4 of the 8
    logical cores (psutil on the process and every child), 1 worker; chunks joined frame-exact (NVENC)."""
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    if scale != 1:
        spec['scale'] = scale
    parts = chunks_of(spec['shots'], spec['duration'])
    env = {**__import__('os').environ, 'HYPERFRAMES_EXTRA_CHROME_ARGS': CHROME_GPU}
    outs = []
    for k, (a, b) in enumerate(parts):
        if k:
            time.sleep(COOL_DOWN)
        cool_gate(f'chunk {k + 1}/{len(parts)}')
        sub = {**spec, 'duration': round(b - a, 3), 'shots': [{**s, 'start': round(s['start'] - a, 3), 'end': round(s['end'] - a, 3)} for s in spec['shots'] if a <= s['start'] < b]}
        if spec.get('captions'):
            sub['captions'] = [{**w, 'start': round(w['start'] - a, 3), 'end': round(w['end'] - a, 3)} for w in spec['captions'] if a <= w['start'] < b]
        wav = proj.parent / f'{proj.name}_c{k}.wav'
        subprocess.run(FF + ['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', spec['audio'], '-af', f'apad=whole_dur={b - a:.3f}', '-c:a', 'pcm_s16le', str(wav)], check=True)
        sub['audio'] = str(wav)
        shutil.rmtree(proj, ignore_errors=True)
        build_project.build(sub, proj)
        out = out_mp4 if len(parts) == 1 else proj.parent / f'{proj.name}_c{k}.mp4'
        cmd = ['node', str(STUDIO / 'node_modules' / 'hyperframes' / 'bin' / 'hyperframes.mjs'), 'render', '.', '-o', str(out), '--fps', '30', '--quality', 'draft' if draft else 'delivery',
               '--browser-gpu', '--gpu', '--workers', '1', '--low-memory-mode']
        for attempt in (1, 2):   # one retry: HyperFrames' own ffprobe can time out under load (F1: "ffprobe deadline")
            with open(log, 'a' if k or attempt > 1 else 'w', encoding='utf-8') as fh:   # no window; BelowNormal + cores 0-3 (inherited, and set again below)
                proc = subprocess.Popen(cmd, cwd=proj, stdout=fh, stderr=subprocess.STDOUT, env=env,
                                        creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
                cap(proc.pid)
                while proc.poll() is None:   # Chrome is started later by node: cap every new child too
                    cap(proc.pid, children=True)
                    time.sleep(5)
                code = proc.returncode
            kill_chrome()
            if not code:
                break
            print(f'  chunk {k + 1}/{len(parts)}: HyperFrames exit {code}' + (', retrying once' if attempt == 1 else ''), flush=True)
        wav.unlink(missing_ok=True)
        if code:
            return code
        shutil.rmtree(proj, ignore_errors=True)
        outs.append((out, round(b * 30) - round(a * 30)))
    if len(outs) > 1:
        inputs = sum((['-hwaccel', 'cuda', '-i', str(o)] for o, _ in outs), []) + ['-i', spec['audio']]
        graph = ';'.join(f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]' for i, (_, n) in enumerate(outs))
        graph += ';' + ''.join(f'[v{i}]' for i in range(len(outs))) + f"concat=n={len(outs)}:v=1:a=0[v];[{len(outs)}:a]apad=whole_dur={spec['duration']:.3f}[a]"
        ffsafe.run(FF + inputs + ['-filter_complex', graph, '-map', '[v]', '-map', '[a]', '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20',
                                      '-threads', '2', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', str(out_mp4)])
        for o, _ in outs:
            o.unlink(missing_ok=True)
    return 0


MEDIA = re.compile(r'\.(png|jpe?g|webp|svg|mp4|mov|webm)$', re.I)


@functools.lru_cache(None)
def media_problem(path):
    """Why one image/video would break a render (missing, 0 bytes, does not decode), or ''."""
    p = Path(path)
    if not p.is_file():
        return 'missing'
    if not p.stat().st_size:
        return '0 bytes'
    if p.suffix.lower() in ('.mp4', '.mov', '.webm'):
        ok = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width', '-of', 'csv=p=0', str(p)], capture_output=True, text=True)
        if ok.returncode or not ok.stdout.strip():
            return 'video does not decode'
        import watermark_scan   # D1: a clip whose OCR found a watermark/logo/"AI" mark (cached in library INDEX.md)
        return watermark_scan.flagged(p)
    if p.suffix.lower() == '.svg':
        return ''
    try:
        from PIL import Image
        with Image.open(p) as im:
            im.load()
        return ''
    except Exception as e:   # PIL raises many types for a broken file
        return f'image does not decode ({type(e).__name__})'


def preflight(spec):
    """{shot id: [problems]} for every media file a shot uses (spaces in names are made safe by build_project)."""
    def paths(v):
        if isinstance(v, dict):
            return [x for y in v.values() for x in paths(y)]
        if isinstance(v, list):
            return [x for y in v for x in paths(y)]
        return [v] if isinstance(v, str) and MEDIA.search(v) else []
    bad = {}
    for s in spec['shots']:
        found = [f'{Path(p).name}: {media_problem(p)}' for p in paths(s['params']) if media_problem(p)]
        if found:
            bad[s['id']] = found
    return bad


def patch(spec, ids, raw, stem, draft, log):
    """Re-render only the shots `ids` of an already rendered item (the item's own shot params, back to back) and splice
    them frame-exact into its raw video; the voice track of the raw stays as it is."""
    sel = [s for s in spec['shots'] if s['id'] in ids]
    if not sel:
        return 0
    shots, segs, t = [], [], 0.0
    for s in sel:
        d = s['end'] - s['start']
        shots.append({**s, 'start': round(t, 3), 'end': round(t + d, 3)})
        segs.append((s['start'], s['end']))
        t += d
    voice = stem.with_name(stem.name + '_voice.wav')
    inputs = sum((['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', spec['audio']] for a, b in segs), [])
    subprocess.run(FF + inputs + ['-filter_complex', ''.join(f'[{i}:a]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1',
                                  '-c:a', 'pcm_s16le', str(voice)], check=True)
    sub = {**spec, 'duration': round(t, 3), 'audio': str(voice), 'shots': shots}
    if spec.get('captions'):
        sub['captions'], t = [], 0.0
        for a, b in segs:
            sub['captions'] += [{**w, 'start': round(w['start'] - a + t, 3), 'end': round(w['end'] - a + t, 3)} for w in spec['captions'] if a <= w['start'] < b]
            t += b - a
    spec_path, out = stem.with_name(stem.name + '_spec.json'), stem.with_name(stem.name + '.mp4')
    spec_path.write_text(json.dumps(sub, ensure_ascii=False), encoding='utf-8')
    code = render(spec_path, stem.with_name('proj_' + stem.name), out, draft, log)
    if code:
        return code
    fr = lambda x: round(x * FPS)
    pieces, pos = [], 0
    for s, p in zip(sel, shots):
        a, b = fr(s['start']), fr(s['end'])
        if a > pos:
            pieces.append((0, pos, a))
        pieces.append((len(pieces) + 1, fr(p['start']), fr(p['start']) + b - a))   # its own input: one stream per use
        pos = b
    if pos < fr(spec['duration']):
        pieces.append((0, pos, fr(spec['duration'])))
    ins = ['-i', str(raw)]
    graph = []
    for k, (src, a, b) in enumerate(pieces):
        if src:
            ins += ['-i', str(out)]
            src = len(ins) // 2 - 1
            graph.append(f'[{src}:v]tpad=stop_mode=clone:stop=30,trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}]')
        else:
            graph.append(f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}]')
    graph = ';'.join(graph) + ';' + ''.join(f'[v{k}]' for k in range(len(pieces))) + f'concat=n={len(pieces)}:v=1:a=0[v]'
    tmp = raw.with_name(raw.stem + '_patched.mp4')
    ffsafe.run(FF + ins + ['-filter_complex', graph, '-map', '[v]', '-map', '0:a', '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20', '-threads', '2',
                           '-c:a', 'copy', str(tmp)])
    tmp.replace(raw)
    out.unlink(missing_ok=True)
    voice.unlink(missing_ok=True)
    return 0


CAPTION_FIXES = {}   # loaded from <episode>/data/caption_fixes.json: Whisper spelling -> script spelling


def group_digits(num, usd=False):
    """'8500' -> '8,500'; '147623' -> '1,47,623' (Indian grouping; '$' amounts group in thousands)."""
    whole, _, frac = num.replace(',', '').partition('.')
    if usd or len(whole) <= 3:
        out = f'{int(whole):,}'
    else:
        head, tail = whole[:-3], whole[-3:]
        out = ','.join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) + ',' + tail
    return out + ('.' + frac if frac else '')


def script_years(lines):
    """Years as the script writes them: 19xx/20xx with no comma, currency or unit after it ('in 2001', never '2000 crore')."""
    return {m.group(1) for line in lines for m in re.finditer(r'(?<![\d,.₹$])((?:19|20)\d\d)(?!\d|,\d)(?!\s*(?:%|percent|crore|lakh|million|billion|rupees|dollars))', line)}


def caption_tokens(words, breaks=(), years=None):
    """[(w, start, end)] -> [[text, start, end, brk]]: Whisper's split numbers joined ('5' ',040' -> '5,040'; 'Rs' -> '₹'),
    the brand money format ('8500 crore rupees' -> '₹8,500 crore', '10 million dollars' -> '$10 million'), digit groups
    (40000 -> 40,000; years stay), and brk on the last word before a script sentence end in `breaks` (seconds; D1: Whisper
    left 'the crown' unpunctuated and the caption ran on into 'Measure the shock')."""
    toks, last = [], 0.0
    for w, s, e in words:
        s = max(s, last)   # D2: a chunk's Whisper tail can overrun the next chunk; caption times never run backwards
        e, last = max(e, s), s
        core, tail = re.match(r'^(.*?)([.,;:?!]*)$', w.strip()).groups()
        w = CAPTION_FIXES.get(core, core) + tail
        if not w:   # a token emptied by a correction
            continue
        if toks and toks[-1][0] in ('₹', '$') and re.match(r'^\.\d', w):   # D2: 'Rs' '.58' is 'Rs. 58', not ₹.58
            w = w[1:]
        if toks and re.match(r'^[,.%][\w%]|^%|^-\w', w):
            toks[-1] = [toks[-1][0] + w, toks[-1][1], e]
        elif toks and toks[-1][0] in ('₹', '$'):
            toks[-1] = [toks[-1][0] + w, toks[-1][1], e]
        else:
            toks.append(['₹' if w in ('Rs', 'Rs.') else w, s, e])
    out, i = [], 0
    split = lambda x: re.match(r'^([₹$]?)(\d[\d,]*(?:\.\d+)?)([.,;:?!]*)$', x)
    while i < len(toks):
        text, s, e = toks[i]
        m = split(text)
        if m:   # a number: look at the words after it for its unit and currency
            cur, num, tail = m.groups()
            nxt = [re.match(r'^(.*?)([.,;:?!]*)$', toks[j][0]).groups() for j in range(i + 1, min(i + 4, len(toks)))]
            words_after = [x[0].lower() for x in nxt]
            unit, used = '', 0
            if words_after[:2] == ['lakh', 'crore'] and not tail:
                unit, used = ' lakh crore', 2
            elif words_after[:1] and words_after[0] in ('crore', 'lakh', 'million', 'billion', 'trillion') and not tail:
                unit, used = ' ' + words_after[0], 1
            if used < len(words_after) and words_after[used] in ('rupees', 'rupee', 'rs') and not (nxt[used - 1][1] if used else tail):
                cur, used = '₹', used + 1
            elif used < len(words_after) and words_after[used] in ('dollars', 'dollar') and not (nxt[used - 1][1] if used else tail):
                cur, used = '$', used + 1
            last_tail = nxt[used - 1][1] if used else tail
            if cur == '₹' and not unit and used and not last_tail and used < len(nxt) and re.fullmatch(r'\d\d', nxt[used][0]):   # D2: '6 rupees 30' -> ₹6.30
                num, last_tail, used = f'{num}.{nxt[used][0]}', nxt[used][1], used + 1
            elif not cur and not unit and not tail and nxt and re.fullmatch(r'₹\d\d', nxt[0][0]):   # '6' 'Rs 30' -> ₹6.30
                cur, num, last_tail, used = '₹', f'{num}.{nxt[0][0][1:]}', nxt[0][1], 1
            bare = num.replace(',', '')   # D2: Whisper's '2 ,001' joins to '2,001': the comma never decides year vs count
            year = not cur and not unit and re.fullmatch(r'(19|20)\d\d', bare) and (years is None or bare in years)
            digits = bare if year else num if len(bare.split('.')[0]) < 4 else group_digits(num, cur == '$')
            toks_used = toks[i:i + used + 1]
            out.append([f'{cur}{digits}{unit}{last_tail}', s, toks_used[-1][2], False])
            i += used + 1
            continue
        out.append([text, s, e, False])
        i += 1
    for b in breaks:   # a script sentence ends here: break once, after the word that ends it (D2: overlapping chunk tails made 'in' / 'days.' captions)
        ends = [k for k, tk in enumerate(out) if abs(tk[1] - b) < 0.8 and sentence_end(tk[0])]   # R2: the last word counts too
        before = [k for k, tk in enumerate(out[:-1]) if tk[1] < b]
        k = min(ends, key=lambda k: abs(out[k][2] - b)) if ends else before[-1] if before else None
        if k is not None and k < len(out) - 1:   # (out[:-1] put the break one word early: '… every evening at' | '6.')
            out[k][3] = True
    return out


def sentence_breaks(cues):
    """Script sentence ends (s): a row whose narration ends a sentence, or whose next row starts one. cues: [{narration,
    endSec}]. The burned captions and publish/captions.srt (export_publish) break at the same places (R2)."""
    return [c['endSec'] for i, c in enumerate(cues)
            if c['narration'].split() and sentence_end(c['narration'].split()[-1]) or
            (i + 1 < len(cues) and re.match(r'[A-Z]', cues[i + 1]['narration'].strip()) and not re.search(r'[,;:—-]$|\b[A-Z]\.$', c['narration'].strip())   # D2: '…official C.' | 'Achuthan' is one name
             and not re.match(r'(I|I\'\w+|[A-Z]{2,}\w*|[A-Z][a-z]+(?:\s[A-Z][a-z]+)+)\b', cues[i + 1]['narration'].strip()))]


def sentence_end(text):
    """A word that ends a sentence: '.', '?' or '!' at its end, but never an initial ('C.', 'T.N.', 'D.V.S.')."""
    return bool(re.search(r'[.?!]["”’)]*$', text)) and not re.fullmatch(r'(?:[A-Z]\.)+', text)


def caption_phrases(words, max_chars=84, breaks=(), years=None):
    """Phrase captions (PLAYBOOK A12): break at sentence/clause ends (the script's sentence ends too), pauses > 0.35 s or
    2 lines of ~42 characters; a 1-2 word clause ('In reality,') is never left alone but joins the next words."""
    toks = caption_tokens(words, breaks, years)
    out, cur = [], []
    for i, tk in enumerate(toks):
        cur.append(tk)
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        text = ' '.join(x[0] for x in cur)
        orphan = len(cur) <= 2 and re.search(r'[,;:—]$', tk[0]) and not tk[3]
        if not nxt or tk[3] or sentence_end(tk[0]) or (re.search(r'[,;:—]$', tk[0]) and len(text) > 24) or \
                (nxt[1] - tk[2] > 0.35 and not orphan) or len(text + ' ' + nxt[0]) > max_chars:
            carry = [cur.pop()] if nxt and len(cur) > 1 and re.fullmatch(r'(?:[A-Z]\.)+', tk[0]) else []   # D2: 'A.S.' goes on with 'Murty'
            if nxt and not carry and len(text + ' ' + nxt[0]) > max_chars and len(cur) > 4:   # R2: a length cut never strands a sentence's last 1-2 words
                rest = next((j for j in range(i + 1, len(toks)) if toks[j][3] or sentence_end(toks[j][0])), len(toks) - 1) - i
                if rest <= 2:
                    carry, cur = cur[-2:], cur[:-2]
            out.append((cur[0][1], max(cur[-1][2], cur[0][1] + 0.8), ' '.join(x[0] for x in cur)))
            cur = carry
    return [(s, min(e + 0.25, out[i + 1][0] if i + 1 < len(out) else e + 0.25), x) for i, (s, e, x) in enumerate(out)]


def two_lines(text, width=42):
    if len(text) <= width:
        return [text]
    cut = min(range(len(text)), key=lambda i: abs(i - len(text) / 2) if text[i] == ' ' else 1e9)
    return [text[:cut], text[cut + 1:]]


def ts(x):
    h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def burn_captions(raw, dst, cues, spec, ass_path):
    """Long video: phrase captions, 40 px Inter white on a soft dark box, bottom centre in the 5 % margin; raised above a
    lower-third headline while one is on screen."""
    caps = caption_phrases(cues['words'], breaks=cues.get('breaks', ()), years=script_years(c['narration'] for c in cues['shots']))
    ev = []
    for s, e, text in caps:   # D1: always bottom centre; lower thirds and every label sit above this band
        ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,60,," + r'\N'.join(two_lines(text)))
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: Cap,Inter,40,&H00FFFFFF,&H00FFFFFF,&H8C000000,&H00000000,0,0,0,0,100,100,0,0,3,12,0,2,96,96,60,1\n\n'
            '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    ass_path.write_text(head + '\n'.join(ev) + '\n', encoding='utf-8')
    rel = lambda p: str(p).replace('\\', '/').replace(':', r'\:')
    ffsafe.run(FF + ['-hwaccel', 'cuda', '-i', str(raw), '-vf', f"subtitles='{rel(ass_path)}':fontsdir='{rel(KIT / 'fonts')}'", '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20',
                         '-threads', '2', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(dst)])
    return len(caps)


def qa(ep, name, video, spec, cues_path, short, plan=None):
    """qa-sync (A/V, freeze, dark, flat, jitter), motion-audit per plan shot, meaning contact sheet, sync report, clipped edge
    text, chart elements that never move, explainer shots with no new element, timing-audit + clip-ledger on the rendered
    rows -> renders/audit/<name>/summary.txt."""
    sys.path.insert(0, str(Path(__file__).parent))
    import qa_checks
    return qa_checks.run(ep, name, video, spec, cues_path, short, plan)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--rows', action='append', help='S001:S010 (inclusive); repeat to join ranges')
    ap.add_argument('--part', help='01..07: the beats of data/parts.json (long plan); the name defaults to partNN')
    ap.add_argument('--all-rows', action='store_true', help='every row of --plan (a whole Short)')
    ap.add_argument('--name')
    ap.add_argument('--plan', default='script/shot_plan.csv')
    ap.add_argument('--words', default='voice/words.json')
    ap.add_argument('--voice', default='voice/narration_final.wav')
    ap.add_argument('--portrait', action='store_true')
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--review', action='store_true', help='720p review render (look tests); final renders stay 1080p')
    ap.add_argument('--build-only', action='store_true')
    ap.add_argument('--no-qa', action='store_true')
    ap.add_argument('--no-check', action='store_true', help='skip the build-time look check (headless Chrome, before rendering)')
    ap.add_argument('--fallback', default='', help='S012,S040: rows drawn by their family FALLBACK (later kit)')
    ap.add_argument('--patch', default='', help='S017,S036: re-render only these shots and splice them into the existing <name>_raw.mp4')
    args = ap.parse_args()
    try:   # cool mode: this process and everything it starts (ffmpeg, QA, Chrome) at BelowNormal on 4 of the 8 logical cores
        import psutil
        me = psutil.Process()
        me.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        me.cpu_affinity([0, 1, 2, 3])
    except (ImportError, AttributeError, OSError):
        pass
    ep = Path(args.episode).resolve()
    fixes = ep / 'data' / 'caption_fixes.json'
    if fixes.exists():
        CAPTION_FIXES.update(json.loads(fixes.read_text(encoding='utf-8')))
    b = Builder(ep, ep / args.plan, ep / args.words, ep / args.voice, args.portrait)
    b.fallback = {x.strip() for x in args.fallback.split(',') if x.strip()}
    if args.part:
        lo, hi = json.loads((ep / 'data' / 'parts.json').read_text(encoding='utf-8'))[args.part]
        beats = [r['beat'] for r in b.rows]   # plan order: later beats such as 18a or 14x are not numbers
        first, last = beats.index(str(lo)), len(beats) - 1 - beats[::-1].index(str(hi))
        ids = [r['id'] for r in b.rows[first:last + 1]]
        args.rows, args.name = [f'{ids[0]}:{ids[-1]}'], args.name or f'part{args.part}'
    if args.all_rows:
        args.rows = [f"{b.rows[0]['id']}:{b.rows[-1]['id']}"]
    if not args.rows or not args.name:
        ap.error('give --rows (or --all-rows) and --name, or --part')
    ranges = [tuple(x.split(':')) if ':' in x else (x, x) for x in args.rows]
    scenes = b.scenes is not None   # D2: hand-written scenes are never swapped for a fallback; a problem fails the build
    try:
        spec = b.build(ranges, args.name)
    except SceneError as e:
        print(f'  BUILD FAIL (scene): {e}')
        return 2
    if scenes and preflight(spec):
        print(f'  BUILD FAIL (media): {preflight(spec)}')
        return 2
    bad = {}
    for _ in range(0 if scenes else 2):   # a bad asset never stops the item: its shot is drawn by its family fallback (twice: the fallback's own setting)
        bad, b.bad_media = {**b.bad_media, **preflight(spec)}, {}
        if not bad:
            break
        with open(ep / 'FIX_LIST.md', 'a', encoding='utf-8') as f:
            f.write(''.join(f'- [{time.strftime("%Y-%m-%d %H:%M")}] **{args.name} {i}** asset preflight: {"; ".join(v)} -> family fallback\n' for i, v in bad.items()))
        print('  PREFLIGHT', bad)
        b.fallback |= set(bad)
        spec = b.build(ranges, args.name)
    if bad:
        print('  PREFLIGHT still bad after fallback (page placeholder):', bad)
    build = ep / 'renders' / 'build'
    if not args.no_check:   # D1: the look check before the GPU spends anything; a failing shot gets its family fallback now
        sys.path.insert(0, str(Path(__file__).parent))
        import qa_checks
        def phrases():   # the long video's burned-in captions, for the caption text lint
            if args.portrait:
                return None
            c = json.loads((build / f'{args.name}_cues.json').read_text(encoding='utf-8'))
            return caption_phrases(c['words'], breaks=c.get('breaks', ()), years=script_years(x['narration'] for x in c['shots']))
        script = [c['narration'] for c in json.loads((build / f'{args.name}_cues.json').read_text(encoding='utf-8'))['shots']]
        issues = qa_checks.build_check(ep, args.name, spec, args.portrait, phrases(), script)
        keep = {s['id'] for s in spec['shots'] if s['template'] in ('brand_sting', 'person_reveal', 'place_card')}   # the crown sting and a real person's photo are fixed, never swapped
        ids = {k for k in issues if not k.startswith('_')} - b.fallback - keep
        if scenes and issues:
            print(f"  BUILD CHECK FAIL: {sorted(issues)} (see renders/audit/{args.name}/build_check.md, preview.jpg)")
            return 3
        if ids:
            print('  BUILD CHECK', {k: issues[k][:2] for k in sorted(ids)}, '-> family fallback')
            b.fallback |= ids
            spec = b.build(ranges, args.name)
            issues = qa_checks.build_check(ep, args.name, spec, args.portrait, phrases())
            if args.patch:   # the shots changed now are re-rendered with the patch
                args.patch = ','.join(sorted(set(args.patch.split(',')) | ids))
        if issues:
            print(f"  BUILD CHECK still failing: {sorted(issues)} (see renders/audit/{args.name}/build_check.md)")
            with open(ep / 'FIX_LIST.md', 'a', encoding='utf-8') as f:
                f.write(''.join(f'- [{time.strftime("%Y-%m-%d %H:%M")}] **{args.name} {k}** build check: {"; ".join(v)[:300]}\n' for k, v in issues.items()))
        else:
            print('  BUILD CHECK PASS')
    print(f"{args.name}: {len(spec['shots'])} shots, {spec['duration']:.2f} s, templates {sorted({s['template'] for s in spec['shots']})}")
    for w in b.warnings:
        print('  WARN', w)
    if args.build_only:
        return 0
    kind = 'parts' if args.name.startswith('part') else 'shorts' if re.match(r'S\d', args.name) else 'tests'
    out_dir = ep / 'renders' / kind
    out_dir.mkdir(parents=True, exist_ok=True)
    raw, final = out_dir / f'{args.name}_raw.mp4', out_dir / f'{args.name}.mp4'
    t0 = time.time()
    record = build / f'{args.name}_rendered.json'   # D1: what each shot of the video was drawn with (a patch fixes every changed shot)
    key = lambda s: hashlib.sha1(json.dumps({'t': s['template'], 'p': s.get('params'), 'o': s.get('overlay'), 'd': round(s['end'] - s['start'], 2)},
                                            sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()[:16]
    drawn = json.loads(record.read_text(encoding='utf-8')) if record.exists() else None
    if args.patch and drawn is None:
        print('  no render record for this video: what is in it is unknown -> full render')
        args.patch = ''
    elif args.patch:
        changed = {s['id'] for s in spec['shots'] if drawn.get(s['id']) != key(s)}
        if changed - set(args.patch.split(',')):
            print(f"  + shots drawn differently since the render: {sorted(changed - set(args.patch.split(',')))}")
        args.patch = ','.join(sorted(set(args.patch.split(',')) | changed))
    if args.patch and raw.exists() and raw.stat().st_size:
        code = patch(spec, set(args.patch.split(',')), raw, build / f'{args.name}_patch', args.draft, build / f'{args.name}_render.log')
        if not code:
            record.write_text(json.dumps({**drawn, **{s['id']: key(s) for s in spec['shots'] if s['id'] in set(args.patch.split(','))}}, indent=0), encoding='utf-8')
    else:
        code = render(build / f'{args.name}_spec.json', build / f'proj_{args.name}', raw, args.draft, build / f'{args.name}_render.log', 2 / 3 if args.review else 1.0)
        if not code:
            record.write_text(json.dumps({s['id']: key(s) for s in spec['shots']}, indent=0), encoding='utf-8')
    if code:
        print(f'  render exit {code}; last lines of {build / (args.name + "_render.log")}')
        print(''.join((build / f'{args.name}_render.log').read_text(encoding='utf-8', errors='replace').splitlines(True)[-10:]))
        return code
    cues = json.loads((build / f'{args.name}_cues.json').read_text(encoding='utf-8'))
    if args.portrait:   # word-by-word captions are already in the page; re-mux AAC 48 kHz
        subprocess.run(FF + ['-i', str(raw), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(final)], check=True)
    else:
        n = burn_captions(raw, final, cues, spec, build / f'{args.name}.ass')
        print(f'  {n} captions burned')
    print(f'  rendered in {(time.time() - t0) / 60:.1f} min -> {final}')
    if not args.no_qa:
        qa(ep, args.name, final, spec, build / f'{args.name}_cues.json', args.portrait, b.plan_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
