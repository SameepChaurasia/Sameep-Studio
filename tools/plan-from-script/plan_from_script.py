#!/usr/bin/env python3
"""plan-from-script: a LOCKED script.md / shorts.md + the final voice -> shot_plan.csv and shorts_plan_S1..S8.csv in the
plan format of docs/DOCUMENTARY.md, with no LLM per row.

  python tools/plan-from-script/plan_from_script.py <episode dir> [--long-only | --shorts-only] [--out-dir script]

Per beat (VISUAL / ON-SCREEN / DATA / SFX fields): the narration is aligned word by word to the Whisper words of the final
voice (voice/words.json; Shorts: voice/shorts/words/S<n>.json, rebuilt from the paced chunks when missing or older than the Short's wav), sentences become
shots cut on word boundaries and merged up to the docs/DOCUMENTARY.md minimum for their family. Shot 1 of a beat is the
beat's VISUAL family (or its BUILD_LIST investigative EX scene); later shots are a photo card when a person with a photo is
named, 3D data when a number is said, else the best-matching real footage (episode clips, REUSE.md, library INDEX.md) under
the clip-ledger caps, else the beat family again. Motion lines come from the family's default recipe (motion-director +
MOTION_HOUSE_RULES). Also writes renders/cues.json (beat windows, sync-cues schema) and the C1 stub sections of
script/BUILD_LIST.md and visuals/CHARACTER_BIBLE.md. Afterwards run timing-audit and clip-ledger on the plans.
"""
import argparse
import csv
import difflib
import io
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO / 'tools' / 'clip-ledger'))
from clip_ledger import LONG, SHORT, WEAK  # noqa: E402

COLS = ['id', 'beat', 'start', 'end', 'dur', 'first_word', 'anchor_word', 'narration_line', 'shot_family', 'asset_paths_and_data',
        'on_screen_headline', 'legal_label', 'sfx', 'motion_status', 'motion', 'meaning', 'asset_id']
STOP = set('the a an and or of to in on at for from with by as is was were be been are it its this that these those into over under '
           'than then their his her he she they them we you your our not but so if when while who whom which what why how one two '
           'three four five six seven eight nine ten crore lakh rupees rupee billion million percent year years later'.split())

# VISUAL family in the script -> (plan family, kit)
FAMILY = [
    (r'BRAND STING|CHANNEL INTRO', ('MINIATURE', 'brand_sting')),
    (r'PHOTO', ('PHOTO CARD', 'person_reveal')),
    (r'DOCUMENT|HEADLINE|COURT ORDER|LETTER', ('DOCUMENT', 'document_3d')),
    (r'MAP', ('MAP', 'map_fly')),
    (r'MINIATURE|ASSET GRID|ISO', ('MINIATURE', 'iso_miniature')),
    (r'STICKMAN|LINE-ART|LINE ART', ('LINE-ART SCENE', 'stickman_scene')),
    (r'OWNERSHIP', ('OWNERSHIP WEB', 'ownership_web_3d')),
    (r'NETWORK', ('NETWORK GRAPH', 'ownership_web_3d')),
    (r'TIMELINE|COURT LADDER', ('3D DATA', 'timeline_3d')),
    (r'VERSUS', ('3D DATA', 'versus_split')),
    (r'MONEY', ('3D DATA', 'money_3d')),
    (r'BARS', ('3D DATA', 'bars_3d_orbit')),
    (r'FLOW|EXPLAINER|PIPELINE', ('FLOW EXPLAINER', 'anatomy_flow')),
    (r'3D DATA|DATA|CHART', ('3D DATA', None)),
    (r'FOOTAGE|ANIMATED PLATE|B-ROLL', ('FOOTAGE', None)),
]
DATA_FAMS = {'3D DATA'}
SFX = {   # one quiet cue (-24 dB) on a beat's reveal; none on the shots in between (MOTION_HOUSE_RULES)
    'DOCUMENT': 'paper_rustle', 'PHOTO CARD': 'camera_shutter', 'MAP': 'whoosh', 'MINIATURE': 'stamp', '3D DATA': 'retro_8_bit_blip',
    'FLOW EXPLAINER': 'page_turn', 'LINE-ART SCENE': 'page_turn', 'OWNERSHIP WEB': 'page_turn', 'NETWORK GRAPH': 'page_turn',
    'FOOTAGE': 'whoosh', 'END CARD': 'retro_level_up_chime'}
MOTION = {   # default motion recipe per family: [entrance] | light | camera | sound ; [hold]
    'DOCUMENT': "[0.0-0.75s] document card slides in y+24->0px, ease-out (0.16,1,0.3,1); highlighter sweeps the exact line on '{a}' | neutral top-left desk key, soft tinted shadow | gentle push 1.00->1.08 (max 1.12x) | paper rustle -24dB; [0.75-{d}s] static hold for reading",
    'PHOTO CARD': "[0.0-0.75s] photo cutout panel glides x-36->0px, name/role type 50ms stagger on '{a}', ease-out | crisp top-left key light | gentle push 1.00->1.05 | shutter click -24dB; [0.75-{d}s] calm hold inside safe margin",
    'MAP': "[0.0-0.75s] dark India/world map flies in, border lights, gold ring pops once on '{a}', arc traces route, ease-in-out | dusk top-left key | smooth arc zoom | soft map whoosh -24dB; [0.75-{d}s] label holds steady",
    'MINIATURE': "[0.0-0.75s] isometric diorama builds layer-by-layer (60ms stagger), site label lands on '{a}', ease-out | warm top-left key light, ground shadow | slow drift 1.00->1.06 | soft chime -24dB; [0.75-{d}s] meaningful idle only (vehicles, fans)",
    '3D DATA': "[0.0-0.75s] dark panel settles, bars/slices rise staggered 60ms landing on '{a}', cubic-bezier(0.16,1,0.3,1) | top-left key light, soft tinted shadow | slow orbit 8deg + push 1.00->1.08 | soft tick -24dB; [0.75-{d}s] hold values readable inside 5% margin",
    'FLOW EXPLAINER': "[0.0-0.75s] nodes stagger in 70ms, arrows/links draw toward '{a}', cubic-bezier(0.16,1,0.3,1) | steel-blue top-left key | gentle push 1.00->1.08 | soft clicks -24dB; [0.75-{d}s] hold full diagram readable",
    'OWNERSHIP WEB': "[0.0-0.75s] nodes stagger in 70ms, links draw toward '{a}', cubic-bezier(0.16,1,0.3,1) | steel-blue top-left key | gentle push 1.00->1.08 | soft clicks -24dB; [0.75-{d}s] hold full web readable",
    'LINE-ART SCENE': "[0.0-0.75s] drawn setting fades in, characters enter on a curved arc with 40ms follow-through, gesture peaks on '{a}' | warm paper top-left key | gentle pan +-24px | subtle foley -24dB; [0.75-{d}s] talk/gesture on the voice envelope",
    'FOOTAGE': "[0.0-{d}s] real-motion clip plays 1.0x speed (0.9-1.1x max), grade matches dark institutional palette | natural clip light + subtle vignette 25% | clip's own camera move | no extra sfx",
    'END CARD': "[0.0-0.5s] black-gold brand card fades in, crown emblem settles ease-out (0.16,1,0.3,1) | warm gold top-left rim | locked frame | soft brass tail -24dB; [0.5-{d}s] clean hold",
}
MOTION['NETWORK GRAPH'] = MOTION['OWNERSHIP WEB']
ROLES = [   # stickman role preset by what the line is about (public/business settings only; never a drawn likeness)
    (r'judge|bench|court|tribunal', 'judge'), (r'lawyer|counsel|advocate', 'corporate_lawyer'),
    (r'police|cbi|\bed\b|enforcement|arrest|raid|investigat', 'cbi_officer'), (r'journalist|reporter|press|media', 'journalist'),
    (r'investor|shareholder|depositor|saver', 'investor'), (r'broker|trader|stock|share', 'trader'),
    (r'bank|lender|loan', 'board_director_2'), (r'clerk|vendor|stamp|office|agent', 'clerk_1977'),
    (r'worker|employee|staff|engineer|pilot|crew', 'factory_worker'), (r'farmer|village', 'farmer'),
    (r'board|director|chairman|ceo|founder|promoter|tycoon', 'board_director_1')]


# ---------------------------------------------------------------------------------------------------- reading
def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def tokens(text):
    out = []
    for t in re.findall(r"[\w₹$£€%.,'’&-]+", text):
        n = norm(t)
        if n:
            out.append(n)
    return out


def parse_beats(text, short_tag=None):
    """[{beat, tone, narration, visual, onscreen, data, sfx}] from the two script styles (bullets or plain lines)."""
    if short_tag:
        m = re.search(rf'^## {short_tag}\b.*?(?=^## S\d|\Z)', text, re.M | re.S)
        text = m.group(0) if m else ''
    beats, cur, heading = [], None, ''
    for line in text.splitlines():
        h = re.match(r'###\s+Beat\s+(\S+)\s+[—–-]', line)   # an earlier film BUILD_LIST cites these heading numbers (14e) for [21d]
        if h:
            heading = h.group(1)
        m = re.match(r'\s*\[((?:S\d+\.)?\d+[a-z]?|S\d+\.\w+)\]\s*\[TONE:\s*([\w-]+)\]', line)
        if m:
            cur = {'beat': m.group(1), 'alias': heading, 'tone': m.group(2).lower(), 'narration': '', 'visual': '', 'onscreen': '', 'data': '', 'sfx': ''}
            beats.append(cur)
            heading = ''
            continue
        if cur is None or not line.strip() or line.startswith(('#', '---', '|', '>')):
            continue
        f = re.match(r'\s*(?:-\s*)?\**(NARRATION|VISUAL|ON-SCREEN|DATA|SFX)\**\s*:\**\s*(.*)', line)
        if f:
            key = {'ON-SCREEN': 'onscreen'}.get(f.group(1), f.group(1).lower())
            cur[key] = (cur[key] + ' ' + f.group(2)).strip()
        elif not re.match(r'\s*(?:-\s*)?\**[A-Z][A-Z -]+\**\s*:', line):
            cur['narration'] = (cur['narration'] + ' ' + line.strip()).strip()
    return [b for b in beats if b['narration']]


def voice_order(beats, voice_dir, concat='concat_chunks.txt', chunks='chunks_long.json'):
    """Beats in the order the voice speaks them (concat list x the beats of each chunk); a re-voiced insert such as an earlier film's
    14x can sit after the beat that follows it in the script."""
    c, j = voice_dir / concat, voice_dir / chunks
    if not (c.exists() and j.exists()):
        return beats
    beats_of = {x['id']: x.get('beats', []) for x in json.loads(j.read_text(encoding='utf-8'))}
    order = [b for line in c.read_text(encoding='utf-8').splitlines() if line.startswith('file')
             for b in beats_of.get(Path(line.split("'")[1]).stem, [])]
    rank = {b: i for i, b in enumerate(dict.fromkeys(order))}
    return sorted(beats, key=lambda b: rank.get(b['beat'], rank.get(b['beat'].rstrip('abcdefghx'), 10 ** 6)))


def sentences(narr):
    narr = re.sub(r'\[pause[^\]]*\]|\[energy[^\]]*\]', ' ', narr)
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z₹$"\'0-9])', narr) if s.strip()]


def read_words(path):
    out = []
    for w in json.loads(Path(path).read_text(encoding='utf-8')):
        n = norm(w['word'])
        if not n:
            continue
        if out and re.fullmatch(r'\d{3}', n) and w.get('raw', '').startswith(','):   # Whisper '53' ',000' -> '53000'
            out[-1]['n'] += n
            out[-1]['end'] = w['end']
            continue
        out.append({'n': n, 'w': w.get('raw', w['word']).strip(), 'start': w['start'], 'end': w['end']})
    return out


def ffdur(p):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def shorts_words(ep, tag):
    """voice/shorts/words/S<n>.json: the paced chunks' Whisper words offset by the chunks before them (concat_S<n>.txt)."""
    v = ep / 'voice'
    out = v / 'shorts' / 'words' / f'{tag}.json'
    if out.exists() and out.stat().st_mtime >= (v / 'shorts' / f'{tag}.wav').stat().st_mtime:   # re-assembled voice -> rebuild
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    words, chunks, off = [], [], 0.0
    for line in (v / f'concat_{tag}.txt').read_text(encoding='utf-8').splitlines():
        if not line.startswith('file'):
            continue
        wav = v / line.split("'")[1]
        d = ffdur(wav)
        wj = json.loads(wav.with_suffix('.whisper.json').read_text(encoding='utf-8'))
        for w in wj['words']:
            words.append({'word': w['word'], 'raw': w.get('raw', w['word']), 'start': round(w['start'] + off, 3), 'end': round(w['end'] + off, 3), 'chunk': wav.stem})
        chunks.append({'chunk': wav.stem, 'start': round(off, 3), 'end': round(off + d, 3), 'dur': round(d, 3), 'word_count': len(wj['words']), 'text': wj.get('text', '').strip()})
        off += d
    total = ffdur(v / 'shorts' / f'{tag}.wav')
    if abs(total - off) > 0.15:
        raise SystemExit(f'{tag}: chunks add up to {off:.2f}s but shorts/{tag}.wav is {total:.2f}s; rebuild the word JSON by hand')
    out.write_text(json.dumps(words, indent=1, ensure_ascii=False), encoding='utf-8')
    out.with_name(f'{tag}_chunks.json').write_text(json.dumps(chunks, indent=1, ensure_ascii=False), encoding='utf-8')
    return out


def align(beats, words):
    """Each script sentence -> (first word index, last word index) in the Whisper words (difflib on normalised tokens)."""
    script, owner = [], []
    for bi, b in enumerate(beats):
        b['sents'] = sentences(b['narration'])
        for si, s in enumerate(b['sents']):
            for t in tokens(s.replace('*', '')):
                script.append(t)
                owner.append((bi, si))
    heard = [w['n'] for w in words]
    pos = [None] * len(script)
    for a, b, n in difflib.SequenceMatcher(None, script, heard, autojunk=False).get_matching_blocks():
        for k in range(n):
            pos[a + k] = b + k
    known = [i for i, p in enumerate(pos) if p is not None]
    for i in range(len(pos)):   # unmatched tokens: nearest matched neighbour
        if pos[i] is None:
            prev = max((k for k in known if k < i), default=None)
            nxt = min((k for k in known if k > i), default=None)
            pos[i] = pos[prev] + 1 if prev is not None else pos[nxt] if nxt is not None else 0
    spans = defaultdict(list)
    for i, key in enumerate(owner):
        spans[key].append(min(pos[i], len(words) - 1))
    for bi, b in enumerate(beats):
        b['spans'] = [(min(spans[(bi, si)]), max(spans[(bi, si)])) if spans[(bi, si)] else None for si in range(len(b['sents']))]
    return sum(1 for p in known) / max(1, len(script))


# ---------------------------------------------------------------------------------------------------- assets
def table_rows(md):
    """Markdown table cells; a '|' inside `backticks` (BUILD_LIST motion lines) stays in its cell."""
    for line in md.splitlines():
        if line.startswith('|') and not re.match(r'\|\s*-', line):
            cells, cur, code = [], '', False
            for ch in line.strip().strip('|'):
                if ch == '`':
                    code = not code
                if ch == '|' and not code:
                    cells.append(cur)
                    cur = ''
                else:
                    cur += ch
            cells.append(cur)
            yield [c.strip().strip('`*') for c in cells]


def asset_pool(ep):
    """Footage candidates: [{path, desc, beats, ep_own, dur}] from the episode clips, REUSE.md and the library INDEX."""
    pool, seen = [], set()
    cache_file = STUDIO / 'tools' / 'plan-from-script' / 'durations.json'
    durs = json.loads(cache_file.read_text(encoding='utf-8')) if cache_file.exists() else {}

    def add(path, desc, beats='', own=False):
        p = path.replace('\\', '/').strip('`')
        if p in seen or not p.endswith('.mp4') or '/raw/' in p:
            return
        full = STUDIO / p if not Path(p).is_absolute() else Path(p)
        if not full.exists():
            full = ep / p
            if not full.exists():
                return
        seen.add(p)
        key = str(full.relative_to(STUDIO)).replace('\\', '/')
        if key not in durs:
            durs[key] = round(ffdur(full), 2)
        pool.append({'path': key, 'desc': desc + ' ' + Path(p).stem.replace('_', ' '), 'beats': beats, 'own': own, 'dur': durs[key]})

    rel = ep.relative_to(STUDIO).as_posix()
    assets_md = (ep / 'visuals' / 'ASSETS.md').read_text(encoding='utf-8') if (ep / 'visuals' / 'ASSETS.md').exists() else ''
    for clip in sorted((ep / 'visuals' / 'clips').glob('*_30fps.mp4')):
        row = next((c for c in table_rows(assets_md) if any(clip.stem.replace('_30fps', '') in x for x in c)), [])
        add(f'{rel}/visuals/clips/{clip.name}', ' '.join(row), ' '.join(row), True)
    reuse = ep / 'visuals' / 'REUSE.md'
    for cells in table_rows(reuse.read_text(encoding='utf-8') if reuse.exists() else ''):
        for c in cells:
            if c.endswith('.mp4'):
                add(c, ' '.join(x for x in cells if x != c), ' '.join(cells))
    for cells in table_rows((lib.read_text(encoding='utf-8') if (lib := STUDIO / 'library' / 'assets' / 'INDEX.md').exists() else '')):
        if cells and cells[0].startswith('library/assets/stock_video/'):
            add(cells[0], ' '.join(cells[1:2] + cells[6:7]))
    cache_file.write_text(json.dumps(durs, indent=0), encoding='utf-8')
    for a in pool:
        a['words'] = canon(tokens(a['desc']))
        a['id'] = 'vid:' + Path(a['path']).stem
    return pool


SYNONYMS = {   # canonical subject -> words that mean it in a narration line or a stock-clip description
    'airplane': 'airline aircraft airplane aeroplane plane planes jet jets flight flights aviation airport tarmac runway pilot',
    'bank': 'bank banks banker lender lenders loan loans consortium sbi',
    'court': 'court courts judge judges tribunal bench verdict hearing gavel justice',
    'stock': 'stock stocks share shares market exchange sensex nifty trading ticker investor investors',
    'money': 'money rupee rupees cash crore notes currency',
    'police': 'police arrest arrested raid raids cbi enforcement handcuff',
    'port': 'port ports ship ships cargo container containers harbour crane cranes',
    'mining': 'coal mine mines mining excavator',
    'train': 'train trains railway railways station',
    'printing': 'print printing press presses printed stamp stamps paper',
    'brewery': 'brewery breweries beer liquor whisky spirits bottling bottle bottles',
    'energy': 'solar power energy electricity grid',
    'wedding': 'wedding party celebration',
    'office': 'office offices desk boardroom meeting',
    'sign': 'sign signed signing signature pen contract deal',
}
CANON = {w: k for k, ws in SYNONYMS.items() for w in ws.split()}


def canon(words):
    return {CANON[w] if w in CANON else w[:6] for w in words if w in CANON or (len(w) > 3 and w not in STOP)}


def score(asset, query_words, beat):
    s = len(asset['words'] & query_words)
    if re.search(rf'\b(?:Beat|beats?)\s*\[?{re.escape(beat)}\]?\b|\[{re.escape(beat)}\]', asset['beats']):
        s += 3
    return s + (1 if asset['own'] and s else 0)


class Ledger:
    """clip-ledger caps while planning: an asset is free when under its cap and the spacing since its last use."""
    def __init__(self, rules, across=None, tag=None):
        """across: {asset_id: {Short tags}} shared by one episode's Shorts (a media asset in <= 3 of them)."""
        self.rules, self.uses, self.across, self.tag = rules, defaultdict(list), across, tag

    def free(self, aid, t):
        us = self.uses[aid]
        cap = self.rules['weak'] if WEAK.search(aid) else self.rules['cap']
        if self.across is not None and aid.startswith(('vid:', 'photo:')) and self.tag not in self.across[aid] and len(self.across[aid]) >= 3:
            return False
        return len(us) < cap and all(abs(t - u) >= self.rules['gap'] for u in us)

    def take(self, aid, t):
        self.uses[aid].append(t)
        if self.across is not None:
            self.across[aid].add(self.tag)


# ---------------------------------------------------------------------------------------------------- shots
NUM = re.compile(r"(?:[₹$£€]\s?)?\d[\d,]*(?:\.\d+)?\s*(?:lakh crore|crore|lakh|billion|million|bn|cr|percent|%|x)?", re.I)


def numbers(s):
    return [m.group(0).strip().rstrip(',') for m in NUM.finditer(s) if not re.fullmatch(r'(19|20)\d\d', m.group(0).strip())
            and norm(m.group(0)) not in ('0', '1')]


def years(s):
    return re.findall(r'\b(?:19|20)\d\d\b', s)


def anchor(sent):
    m = re.search(r'\*([^*]+)\*', sent)
    if m:
        return tokens(m.group(1))[-1] if tokens(m.group(1)) else ''
    nums = numbers(sent) or years(sent)
    if nums:
        return norm(nums[-1].split()[0])
    words = [w for w in tokens(sent) if w not in STOP]
    return words[-1] if words else ''


def quote_items(visual):
    return [x.strip() for x in re.findall(r'`([^`]+)`', visual) if x.strip()]


def data_string(visual, sent):
    items = quote_items(visual)
    if not items:
        nums = numbers(sent)
        return ' · '.join(nums[:4]) or (years(sent)[:1] or [''])[0]
    joiner = ' -> ' if re.search(r'→|->|then|plung|fall|drop|rise|climb|from .* to|arc|route|scrub', visual, re.I) else \
        ' vs ' if re.search(r'beside|versus|\bvs\b|against|split|compar', visual, re.I) else ' + '
    return joiner.join(items[:5])


def data_kit(text):
    """3D DATA shot without a named template: pick the chart from the numbers."""
    nums = numbers(text)
    if re.search(r'share price|stock|₹\d+(?:\.\d+)? ->|crash|plung', text, re.I) and len(nums) >= 2:
        return 'line_ribbon_3d'
    if re.search(r'%|percent', text) and len(nums) <= 2:
        return 'donut_3d'
    if len(nums) == 2 or re.search(r'\bvs\b', text):
        return 'versus_split'
    if len(nums) >= 3:
        return 'bars_3d_orbit'
    if not nums and len(years(text)) >= 2:
        return 'timeline_3d'
    return 'money_3d'


def family_of(visual):
    head = visual.split('—')[0].split(' - ')[0].upper()
    for pat, fk in FAMILY:
        if re.search(pat, head):
            return fk
    return ('FOOTAGE', None)


def claims_index(ep):
    """claim id -> {claim, source_url, status}; rows keyed by claim_id, or per-beat rows holding '[C01] text ; [C02] text'."""
    p = ep / 'script' / 'claims.csv'
    if not p.exists():
        return {}
    out = {}
    for r in csv.DictReader(io.StringIO(p.read_text(encoding='utf-8'))):
        if r.get('claim_id'):
            out[r['claim_id']] = r
            continue
        for cid, text in re.findall(r'\[([A-Z]+\d+)\]\s*([^\[]*)', r.get('claim') or ''):
            out.setdefault(cid, {'claim': text.strip(' ;'), 'source_url': r.get('source_url', ''), 'status': r.get('status', '')})
    return out


def legal_label(data_ids, claims, text):
    if re.search(r'alleg|accus|chargesheet|charged|claims?\b', text, re.I):
        return 'ALLEGED'
    st = ' '.join(claims.get(c, {}).get('status', '') for c in data_ids).lower()
    for k, lab in (('court', 'COURT RECORD'), ('alleg', 'ALLEGED'), ('report', 'REPORTED'), ('verif', 'VERIFIED')):
        if k in st:
            return lab
    return 'VERIFIED' if data_ids else ''


def data_field(data_ids, claims):
    parts = [f"[{c}] {claims[c]['claim'][:140]}" for c in data_ids if c in claims]
    urls = sorted({u.strip() for c in data_ids if c in claims for u in claims[c]['source_url'].split(';') if u.strip()})
    st = sorted({claims[c]['status'] for c in data_ids if c in claims})
    return ' ; '.join(parts) + (' | ' + ' ; '.join(urls[:3]) if urls else '') + (' | ' + '/'.join(st) if st else '') if parts else 'none'


class Planner:
    def __init__(self, ep, portrait, across=None, tag=None):
        self.ep, self.portrait = ep, portrait
        self.rel = ep.relative_to(STUDIO).as_posix()
        self.claims = claims_index(ep)
        self.pool = asset_pool(ep)
        self.photos = {p.stem: p for p in (ep / 'visuals' / 'photos').glob('*.png')}
        self.places = sorted((ep / 'visuals' / 'photos' / 'places').glob('*.*')) if (ep / 'visuals' / 'photos' / 'places').exists() else []
        plates = sorted((ep / 'visuals' / 'plates').glob('*.png'))
        self.plates = [p for p in plates if p.stem.endswith('_v') == portrait] or plates
        self.ex = self.read_ex()
        self.ledger = Ledger(SHORT if portrait else LONG, across, tag)

    def read_ex(self):
        """BUILD_LIST EX scenes (A1c investigative reveals): [{id, beats, kits, title, motion, data, words}]."""
        p = self.ep / 'script' / 'BUILD_LIST.md'
        out = []
        for cells in table_rows(p.read_text(encoding='utf-8') if p.exists() else ''):
            if len(cells) < 5 or not re.match(r'EX', cells[0]) or self.portrait:
                continue
            m = re.search(r'Beats?\s*(.*?)\)', cells[1])
            out.append({'id': cells[0], 'beats': re.findall(r'\d+[a-z]?(?:-\d+)?', m.group(1)) if m else [],
                        'kits': re.findall(r'(\w+_3d|map_fly|anatomy_flow|stickman_scene|iso_miniature|person_reveal|timeline_3d|kinetic_\w+)', cells[2]),
                        'title': re.sub(r'\(.*', '', cells[2]).strip(), 'motion': cells[3].replace('` · `', '; ').strip('`'), 'data': cells[4],
                        'words': canon(tokens(cells[1] + ' ' + cells[4])), 'nums': {norm(n) for n in numbers(cells[1] + ' ' + cells[3] + ' ' + cells[4]) + years(cells[1] + ' ' + cells[4])}})
        return out

    def map_ex(self, beats):
        """EX scene -> its beat: the BUILD_LIST beat id when the script has it, else the beat whose words and numbers match best
        (A1c lists cite pre-lock numbering such as 12c-1 or 40a). {beat: [ex, ...]}"""
        out = defaultdict(list)
        ids = {b['beat']: b['beat'] for b in beats} | {b['alias']: b['beat'] for b in beats if b.get('alias') and b['alias'] not in {x['beat'] for x in beats}}
        for ex in self.ex:
            hit = [ids[b] for b in ex['beats'] if b in ids]
            if not hit:
                def fit(b):
                    text = b['narration'] + ' ' + b['visual'] + ' ' + b['onscreen']
                    return len(ex['words'] & canon(tokens(text))) + 2 * len(ex['nums'] & {norm(n) for n in numbers(text) + years(text)})
                best = max(beats, key=fit)
                hit = [best['beat']] if fit(best) >= 4 else []
            for b in hit[:1]:
                out[b].append(ex)
        return out

    def plate_for(self, query):
        best = max(self.plates, key=lambda p: len(canon(tokens(p.stem.replace('_', ' '))) & query), default=None)
        return f'{self.rel}/visuals/plates/{best.name}' if best else ''

    def person(self, text):
        said = set(tokens(text))
        for slug in self.photos:
            parts = slug.split('_')
            if parts[-1] in said and (len(parts) == 1 or any(p in said for p in parts[:-1]) or len(parts[-1]) > 5):
                return slug
        return None

    def footage(self, query, beat, t, dur):
        # every reuse of a clip needs a stronger match than the last (meaning test beats the footage quota)
        cands = sorted(((score(a, query, beat) - len(self.ledger.uses[a['id']]), a['dur'] >= dur * 0.5, a) for a in self.pool if self.ledger.free(a['id'], t)),
                       key=lambda x: (-x[0], not x[1]))
        return cands[0][2] if cands and cands[0][0] >= 2 else None

    def built(self, fam, kit, beat, sent, visual, query, ex=None):
        """asset_paths_and_data for a built scene."""
        bg = self.plate_for(query)
        size = ' [1080x1920 vertical]' if self.portrait else ''
        kv = []
        if kit == 'person_reveal':
            slug = self.person(sent + ' ' + visual)
            if slug:
                kv.append(f"photo={self.rel}/visuals/photos/{slug}.png credit=visuals/ASSETS.md")
            else:
                name = next((x for x in quote_items(visual) if re.match(r"[A-Z][a-z]+ [A-Z]", x)), '')
                kv.append(f"name='{name}' face=monogram")
        elif kit == 'map_fly':
            stops = [x for x in quote_items(visual) if not re.search(r'\d{3,}|₹|\$', x)] or re.findall(r'\b[A-Z][a-z]{3,}(?: [A-Z][a-z]+)?', visual)[:3]
            kv.append(f"route=[{' -> '.join(stops[:4])}]")
        elif kit == 'stickman_scene':
            role = next((p for pat, p in ROLES if re.search(pat, (sent + ' ' + visual).lower())), 'professional_2000s')
            who = self.person(sent)
            kv.append(f"preset='{role}'" + (f" name='{who.replace('_', ' ').title()}'" if who else ''))
        elif kit == 'iso_miniature':
            name = next((x for x in quote_items(visual) if len(x) <= 28), '')   # a sign is a short name, never the visual description
            if name:
                kv.append(f"site='{name}'")
        elif kit == 'document_3d':
            kv.append(f"subject='{(quote_items(visual) or [sent[:60]])[0]}'")
        elif kit != 'brand_sting':
            quoted = re.findall(r'"([^"]{3,60})"', ex['motion']) if ex else []   # EX labels live in the motion line's quotes
            joiner = ' vs ' if ex and re.search(r'vs|versus|split', ex['title'] + ex['motion'], re.I) else ' -> '
            d = joiner.join(dict.fromkeys(quoted[:5])) if len(quoted) >= 2 else ex['data'] if ex else data_string(visual, sent)
            kv.append(f"data='{d.replace(chr(39), '’')}'")
        if bg and kit not in ('map_fly',):
            kv.append(f'bg={bg}')
        tag = (ex['id'] + ' | ') if ex else ''
        return f"{tag}kit:{kit}{size} " + ' '.join(kv)

    def plan_beats(self, beats, words, voice_end, prefix, start_id=1):
        rows = []
        ex_map = self.map_ex(beats)
        n = start_id
        for bi, b in enumerate(beats):
            fam0, kit0 = family_of(b['visual'])
            if re.search(r'channel intro', b['narration'] + b['visual'], re.I) or b['visual'].upper().startswith('BRAND STING'):
                fam0, kit0 = 'MINIATURE', 'brand_sting'
            data_ids = re.findall(r'\b[A-Z]{1,2}\d{2,3}\b', b['data'])
            sents = [(s, sp) for s, sp in zip(b['sents'], b['spans']) if sp]
            if not sents:
                continue
            groups = self.group(b, sents, words, fam0, beats, bi, voice_end)
            exs = list(ex_map.get(b['beat'], []))
            ex_kits = [(e, k) for e in exs for k in (e['kits'] or ['money_3d'])]
            prev_fams = [r['shot_family'] for r in rows[-2:]]
            for k, (text, t0, t1, w0) in enumerate(groups):
                dur = t1 - t0
                query = canon(tokens(text + ' ' + b['visual'] + ' ' + b['onscreen']))
                ex = None
                said_people = self.person(text)
                if k < len(ex_kits):   # investigative reveal: its built scene(s) open the beat
                    ex, kit = ex_kits[k]
                    fam = {'map_fly': 'MAP', 'document_3d': 'DOCUMENT', 'ownership_web_3d': 'NETWORK GRAPH', 'anatomy_flow': 'FLOW EXPLAINER',
                           'stickman_scene': 'LINE-ART SCENE', 'iso_miniature': 'MINIATURE', 'person_reveal': 'PHOTO CARD'}.get(kit, '3D DATA')
                elif k == 0 and fam0 != 'FOOTAGE':
                    fam, kit = fam0, kit0 or data_kit(text + ' ' + b['visual'])
                elif said_people and self.ledger.free('photo:' + said_people, t0) and 'PHOTO CARD' not in prev_fams[-1:] and dur >= 3.0:
                    fam, kit = 'PHOTO CARD', 'person_reveal'
                elif numbers(text) and dur >= (3.0 if self.portrait else 4.0) and prev_fams[-1:] != ['3D DATA']:
                    fam, kit = '3D DATA', data_kit(text)
                else:
                    fam, kit = 'FOOTAGE', None
                if fam == 'FOOTAGE' or len(prev_fams) == 2 and prev_fams[0] == prev_fams[1] == fam:
                    clip = self.footage(query, b['beat'], t0, dur)
                    if clip and not (prev_fams == ['FOOTAGE', 'FOOTAGE']):
                        fam, kit = 'FOOTAGE', None
                    else:
                        clip = None
                        if fam == 'FOOTAGE':
                            fam, kit = (fam0, kit0 or data_kit(text + ' ' + b['visual'])) if fam0 not in ('FOOTAGE', 'PHOTO CARD') else ('3D DATA' if numbers(text) else 'DOCUMENT', data_kit(text) if numbers(text) else 'document_3d')
                if kit == 'person_reveal':   # photo over its cap or too soon: the person as a named stickman, never a drawn likeness
                    slug = self.person(text + ' ' + b['visual'])
                    if slug and not self.ledger.free('photo:' + slug, t0):
                        fam, kit = 'LINE-ART SCENE', 'stickman_scene'
                anc = anchor(text) or (w0 or '')
                if fam == 'FOOTAGE':
                    asset = f"{clip['path']} (0.9-1.1x real speed) | {(quote_items(b['visual']) or [b['visual'][:60]])[0]}"
                    aid = clip['id']
                else:
                    asset = self.built(fam, kit, b['beat'], text, b['visual'], query, ex)
                    slug = self.person(text + ' ' + b['visual']) if kit == 'person_reveal' else None
                    aid = f'photo:{slug}' if slug else f"{(ex['id'].lower().replace('-', '_') + '_') if ex else ''}{kit}_b{b['beat']}_{k + 1}"
                self.ledger.take(aid, round(t0, 3))
                asset += f" | DATA: {data_field(data_ids, self.claims)}"
                sid = f'{prefix}{n:03d}'
                n += 1
                rows.append({'id': sid, 'beat': b['beat'], 'start': f'{t0:.3f}', 'end': f'{t1:.3f}', 'dur': f'{dur:.3f}', 'first_word': w0,
                             'anchor_word': anc, 'narration_line': text, 'shot_family': fam, 'asset_paths_and_data': asset, 'on_screen_headline': '',
                             'legal_label': legal_label(data_ids, self.claims, text) if fam != 'FOOTAGE' else ('ILLUSTRATIVE' if not data_ids else legal_label(data_ids, self.claims, text)),
                             'sfx': '', 'motion_status': 'MOVING',
                             'motion': (ex['motion'] if ex and ex.get('motion') else MOTION[fam]).replace('{a}', anc).replace('{d}', f'{dur:.2f}'),
                             'meaning': f"Literal {fam.lower()} for beat {b['beat']}; lands on '{anc}'", 'asset_id': aid})
                prev_fams = [r['shot_family'] for r in rows[-2:]]
            self.tidy(rows, b['beat'])
            self.place_headline(rows, b)
            first = next(r for r in rows if r['beat'] == b['beat'])
            first['sfx'] = self.sfx(first['shot_family'])
        for i, r in enumerate(rows, start_id):
            r['id'] = f'{prefix}{i:03d}'
        return rows

    def minimum(self, r):
        fam, t0 = r['shot_family'], float(r['start'])
        if self.portrait:
            return 3.0 if fam in DATA_FAMS else 1.5 if t0 < 15 else 2.0
        return {'PHOTO CARD': 3.0, 'DOCUMENT': 3.5}.get(fam, 4.0 if fam in DATA_FAMS else 2.5)

    def tidy(self, rows, beat):
        """Inside one beat: a row repeating the scene before it, or under its family minimum, joins its neighbour."""
        cap = 4.0 if self.portrait else 6.0   # same-scene merges stop here so the cut rate stays near PACING_REFERENCE
        hard = 7.0 if self.portrait else 12.0   # a row under its minimum may grow to this: a held number beats a flash

        def is_ex(r):   # an investigative EX scene keeps its look through any merge
            return r['asset_paths_and_data'].startswith('EX')

        def look(r):
            return r['asset_paths_and_data'].split(' | DATA:')[0].split(' bg=')[0]

        def merge(a, b, keep):
            """a, b adjacent (a first) -> one row with keep's look."""
            drop = b if keep is a else a
            self.ledger.uses[drop['asset_id']].remove(float(drop['start']))
            keep['narration_line'] = a['narration_line'] + ' ' + b['narration_line']
            keep['start'], keep['end'], keep['first_word'] = a['start'], b['end'], a['first_word']
            keep['dur'] = f"{float(b['end']) - float(a['start']):.3f}"
            keep['motion'] = re.sub(r'-\d+(?:\.\d+)?s\]([^\[]*)$', lambda m: f"-{float(keep['dur']):.2f}s]" + m.group(1), keep['motion'])
            rows.remove(drop)

        changed = True
        while changed:
            changed = False
            mine = [k for k, r in enumerate(rows) if r['beat'] == beat]
            for k in mine:
                r = rows[k]
                prev = rows[k - 1] if k - 1 in mine else None
                nxt = rows[k + 1] if k + 1 in mine else None
                short = float(r['dur']) < self.minimum(r) - 0.01
                if prev and (look(prev) == look(r) or short) and float(prev['dur']) + float(r['dur']) <= (hard if short else cap):
                    merge(prev, r, r if is_ex(r) and not is_ex(prev) else prev)
                elif short and nxt and float(nxt['dur']) + float(r['dur']) <= hard:
                    merge(r, nxt, r if is_ex(r) and not is_ex(nxt) else nxt)
                else:
                    continue
                changed = True
                break
        for r in rows:   # still under a data/document minimum with no room to merge: the same figures as a quicker flow card
            if r['beat'] == beat and r['shot_family'] in ('3D DATA', 'DOCUMENT') and float(r['dur']) < self.minimum(r) - 0.01:
                r['shot_family'] = 'FLOW EXPLAINER'
                r['asset_paths_and_data'] = re.sub(r"kit:\w+", 'kit:anatomy_flow', r['asset_paths_and_data'], count=1).replace(" subject='", " data='")
                r['motion'] = MOTION['FLOW EXPLAINER'].replace('{a}', r['anchor_word']).replace('{d}', f"{float(r['dur']):.2f}")
                r['meaning'] = r['meaning'].replace('3d data', 'flow explainer').replace('document', 'flow explainer')
        for r in [r for r in rows if r['beat'] == beat and float(r['dur']) < self.minimum(r) - 0.01]:
            # last resort: a flash still under its minimum joins its shorter neighbour in the beat up to 0.5 s past `hard`
            # (an episode, S4 1.53 s + 5.56 s); a longer pair is left for a hand fix that moves the cut (hand_fixes/ep12_s3.py)
            if not any(x is r for x in rows):
                continue
            k = next(i for i, x in enumerate(rows) if x is r)
            nb = [x for x in (rows[k - 1] if k else None, rows[k + 1] if k + 1 < len(rows) else None) if x and x['beat'] == beat]
            n = min(nb, key=lambda x: float(x['dur']), default=None)
            if n and float(n['dur']) + float(r['dur']) <= hard + 0.5:
                a, b = (n, r) if k and n is rows[k - 1] else (r, n)
                merge(a, b, r if is_ex(r) and not is_ex(n) else n)

    def group(self, b, sents, words, fam0, beats, bi, voice_end):
        """Sentences -> shots [(text, start, end, first word)], cut on word boundaries: a sentence longer than ~3 s (Shorts) /
        ~5 s (long) splits at its phrase breaks; pieces merge up to the base minimum (family minimums: tidy)."""
        short = self.portrait
        pieces = []
        for s, (i0, i1) in sents:
            clean = s.replace('*', '')
            long_sent = words[i1]['end'] - words[i0]['start'] > (3.0 if short else 5.0)
            parts = re.split(r'(?<=[,;:—])\s+|\s+(?=(?:and|but|while|which|because|then|so)\s)', clean) if long_sent else [clean]
            if len(parts) > 1:
                k0 = i0
                ntok = [len(tokens(p)) for p in parts]
                for p, nt in zip(parts, ntok):
                    k1 = min(i1, k0 + nt - 1)
                    pieces.append([p, k0, k1])
                    k0 = k1 + 1
                pieces[-1][2] = i1
            else:
                pieces.append([clean, i0, i1])
        shots = []
        for text, i0, i1 in pieces:
            t0 = words[i0]['start']
            if shots:
                prev = shots[-1]
                need = (1.5 if t0 < 15 else 2.0) if short else 2.5
                if t0 - prev[1] < need:
                    prev[0] += ' ' + text
                    prev[3] = i1
                    continue
            shots.append([text, t0, i0, i1])
        nxt = next((bb for bb in beats[bi + 1:] if any(bb.get('spans') or [])), None)
        beat_end = words[next(sp for sp in nxt['spans'] if sp)[0]]['start'] if nxt else voice_end
        out = []
        for k, (text, t0, i0, i1) in enumerate(shots):
            t1 = shots[k + 1][1] if k + 1 < len(shots) else beat_end
            out.append([text, t0, t1, words[i0]['w']])
        if len(out) > 1 and out[-1][2] - out[-1][1] < (1.5 if short else 2.5):   # a short tail joins the shot before
            out[-2][0] += ' ' + out[-1][0]
            out[-2][2] = out[-1][2]
            out.pop()
        if bi == 0:
            out[0][1] = 0.0
        return [tuple(x) for x in out]

    def place_headline(self, rows, b):
        """The beat's ON-SCREEN line goes on the first of its shots that can hold it (1.0 s + 0.3 s/word after the entrance)."""
        if not b['onscreen']:
            return
        if self and self.portrait and rows and rows[0]['beat'] == b['beat']:   # a Short's hook: frame 1 of shot 1, held on by the renderer
            rows[0]['on_screen_headline'] = b['onscreen']
            return
        words = len(re.findall(r"[\w₹%$.,'-]+", b['onscreen']))
        mine = [r for r in rows if r['beat'] == b['beat']]
        for r in mine:
            entrance = 0.6 if r['shot_family'] == 'FOOTAGE' else 0.75
            if float(r['dur']) - entrance >= 1.0 + 0.3 * words:
                r['on_screen_headline'] = b['onscreen']
                return
        max(mine, key=lambda r: float(r['dur']))['on_screen_headline'] = ' '.join(b['onscreen'].split()[:max(2, int((max(float(r['dur']) for r in mine) - 1.75) / 0.3))])

    def sfx(self, fam):
        d = STUDIO / 'library' / 'assets' / 'sfx' / SFX.get(fam, 'whoosh')
        f = next(iter(sorted(d.glob('*.mp3')) + sorted(d.glob('*.wav'))), None) if d.exists() else None
        return f.relative_to(STUDIO).as_posix() if f else ''


def write_plan(path, rows, title):
    fams = defaultdict(int)
    for r in rows:
        fams[r['shot_family']] += 1
    durs = [float(r['dur']) for r in rows]
    built = sum(d for r, d in zip(rows, durs) if r['shot_family'] != 'FOOTAGE')
    aids = defaultdict(int)
    for r in rows:
        aids[r['asset_id']] += 1
    buf = io.StringIO()
    buf.write(f"# {title} | Shots: {len(rows)} | Runtime: {float(rows[-1]['end']):.2f}s | Projected MOVING: 100.0% | Built: {built / sum(durs):.0%} | "
              f"Min shot: {min(durs):.2f}s | Avg: {sum(durs) / len(durs):.2f}s | Max: {max(durs):.2f}s | plan-from-script (C1)\n")
    buf.write(f"# Counts per family: {json.dumps(dict(sorted(fams.items(), key=lambda x: -x[1])))}\n")
    buf.write(f"# Top asset_id counts: {json.dumps(sorted(aids.items(), key=lambda x: -x[1])[:6])}\n")
    w = csv.DictWriter(buf, COLS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding='utf-8')


def fix_text_holds(plan):
    """An existing plan (e.g. a G1 one): each beat's headline moves to the first of its shots that can hold it, else shortens."""
    lines = plan.read_text(encoding='utf-8').splitlines(True)
    rows = list(csv.DictReader(io.StringIO(''.join(l for l in lines if not l.startswith('#')))))
    moved = 0
    for beat in dict.fromkeys(r['beat'] for r in rows):
        mine = [r for r in rows if r['beat'] == beat]
        head = next((r['on_screen_headline'] for r in mine if r['on_screen_headline']), '')
        if not head or mine[-1]['shot_family'] == 'END CARD' or (rows[0] in mine and 'shorts_plan' in plan.name):   # a Short's hook stays whole (the renderer holds it)
            continue
        before = [r['on_screen_headline'] for r in mine]
        for r in mine:
            r['on_screen_headline'] = ''
        Planner.place_headline(None, rows, {'beat': beat, 'onscreen': head})
        moved += before != [r['on_screen_headline'] for r in mine]
    out = io.StringIO()
    w = csv.DictWriter(out, list(rows[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    plan.write_text(''.join(l for l in lines if l.startswith('#')) + out.getvalue(), encoding='utf-8')
    print(f'{plan.name}: {moved} headlines moved or shortened')


def stub_section(path, marker, body):
    """Replace (or append) the C1 generated section of a markdown file; everything else in it stays."""
    old = path.read_text(encoding='utf-8') if path.exists() else f'# {path.stem}\n'
    begin, end = f'<!-- {marker} BEGIN -->', f'<!-- {marker} END -->'
    block = f'{begin}\n{body.rstrip()}\n{end}\n'
    new = re.sub(re.escape(begin) + r'.*?' + re.escape(end) + r'\n?', lambda m: block, old, flags=re.S) if begin in old else old.rstrip() + '\n\n' + block
    path.write_text(new, encoding='utf-8')


def stubs(ep, long_rows, short_rows):
    built = [r for r in long_rows + short_rows if r['shot_family'] != 'FOOTAGE']
    by_kit = defaultdict(list)
    for r in built:
        m = re.search(r'kit:(\w+)', r['asset_paths_and_data'])
        by_kit[m.group(1) if m else '?'].append(r)
    lines = ['## C1 · plan-from-script built scenes (generated; edit the plan, not this list)', '',
             f'{len(built)} built rows ({sum(1 for r in long_rows if r["shot_family"] != "FOOTAGE")} long + '
             f'{sum(1 for r in short_rows if r["shot_family"] != "FOOTAGE")} Shorts). Scene type -> rows:', '',
             '| kit | rows | first rows (id · beat · anchor) |', '|---|---|---|']
    for kit, rs in sorted(by_kit.items(), key=lambda x: -len(x[1])):
        lines.append(f"| `{kit}` | {len(rs)} | " + '; '.join(f"{r['id']}·{r['beat']}·{r['anchor_word']}" for r in rs[:6]) + ' |')
    stub_section(ep / 'script' / 'BUILD_LIST.md', 'C1-PLAN', '\n'.join(lines))
    people = sorted({re.search(r'photos/(\w+)\.png', r['asset_paths_and_data']).group(1) for r in built if re.search(r'photos/(\w+)\.png', r['asset_paths_and_data'])})
    roles = sorted({m for r in built for m in re.findall(r"preset='(\w+)'", r['asset_paths_and_data'])})
    named = sorted({m for r in built for m in re.findall(r"name='([^']+)'", r['asset_paths_and_data'])})
    bible = ['## C1 · character stub (generated)', '',
             'Rule: a real person is recognised by the licensed photo card on first appearance; stickman scenes use a generic role preset '
             'with a name tag, never a drawn likeness; public or business settings only.', '',
             '| who | how shown | source |', '|---|---|---|']
    bible += [f"| {s.replace('_', ' ').title()} | photo card (rembg cut-out) | `visuals/photos/{s}.png` · credit in visuals/ASSETS.md |" for s in people]
    bible += [f'| {n} | name tag on a generic stickman / monogram card (no licensed photo) | — |' for n in named if norm(n) not in {norm(p) for p in people}]
    bible += [f'| role `{r}` | stickman-2d preset | templates/stickman-2d/kit/presets.js |' for r in roles]
    stub_section(ep / 'visuals' / 'CHARACTER_BIBLE.md', 'C1-BIBLE', '\n'.join(bible))


def cues_json(ep, beats, words, voice_end):
    out = []
    for i, b in enumerate(beats):
        sp = [s for s in b.get('spans', []) if s]
        if not sp:
            continue
        nxt = next((bb for bb in beats[i + 1:] if any(bb.get('spans') or [])), None)
        t0 = 0.0 if not out else words[sp[0][0]]['start']
        t1 = words[next(s for s in nxt['spans'] if s)[0]]['start'] if nxt else voice_end
        out.append({'id': f"beat_{b['beat']}", 'beat': b['beat'], 'title': b['onscreen'], 'startSec': round(t0, 3), 'endSec': round(t1, 3),
                    'durationSec': round(t1 - t0, 3), 'tone': b['tone'], 'data': b['data'] or 'none', 'visualNote': b['visual']})
    (ep / 'renders').mkdir(exist_ok=True)
    (ep / 'renders' / 'cues.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--long-only', action='store_true')
    ap.add_argument('--shorts-only', action='store_true')
    ap.add_argument('--out-dir', default='script')
    ap.add_argument('--fix-text-holds', action='store_true', help='only move each beat headline in the existing plans to a shot that can hold it')
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    if a.fix_text_holds:
        for plan in [ep / 'script' / 'shot_plan.csv'] + sorted((ep / 'script').glob('shorts_plan_S*.csv')):
            fix_text_holds(plan)
        return 0
    out = ep / a.out_dir
    out.mkdir(parents=True, exist_ok=True)
    name = ep.name.split('-', 1)
    title = f"{name[0].upper()} {name[1].title() if len(name) > 1 else ''}".strip()
    long_rows, short_rows = [], []
    if not a.shorts_only:
        words = read_words(ep / 'voice' / 'words.json')
        beats = voice_order(parse_beats((ep / 'script' / 'script.md').read_text(encoding='utf-8')), ep / 'voice')
        cover = align(beats, words)
        voice_end = ffdur(ep / 'voice' / 'narration_final.wav')
        p = Planner(ep, False)
        long_rows = p.plan_beats(beats, words, voice_end, 'S')
        write_plan(out / 'shot_plan.csv', long_rows, f'{title} Long Shot Plan (1920x1080)')
        cues_json(ep, beats, words, voice_end)
        print(f'long: {len(beats)} beats, {cover:.0%} of script tokens matched, {len(long_rows)} shots')
    if not a.long_only:
        text = (ep / 'script' / 'shorts.md').read_text(encoding='utf-8')
        across = defaultdict(set)
        for n in range(1, 9):
            tag = f'S{n}'
            beats = parse_beats(text, tag)
            if not beats:
                continue
            words = read_words(shorts_words(ep, tag))
            cover = align(beats, words)
            voice_end = ffdur(ep / 'voice' / 'shorts' / f'{tag}.wav')
            p = Planner(ep, True, across, tag)
            rows = p.plan_beats(beats, words, voice_end, f'{tag}_')
            end = rows[-1]
            rows.append({'id': f'{tag}_{len(rows) + 1:03d}', 'beat': f'{tag}.END', 'start': end['end'], 'end': f"{float(end['end']) + 1.5:.3f}", 'dur': '1.500',
                         'first_word': '', 'anchor_word': 'Watch', 'narration_line': '[END CARD]', 'shot_family': 'END CARD',
                         'asset_paths_and_data': f"kit:end_card_vertical [1080x1920] bg={p.plate_for(set())} text='Watch the full story'",
                         'on_screen_headline': 'Watch the full story', 'legal_label': 'CHANNEL END CARD', 'sfx': p.sfx('END CARD'),
                         'motion_status': 'MOVING', 'motion': MOTION['END CARD'].replace('{d}', '1.50'), 'meaning': '1.5s mandatory vertical end card pointing to long video',
                         'asset_id': f'end_card_{tag.lower()}'})
            write_plan(out / f'shorts_plan_{tag}.csv', rows, f'{title} Short {tag} Shot Plan (1080x1920)')
            short_rows += rows
            print(f'{tag}: {len(beats)} beats, {cover:.0%} matched, {len(rows)} shots, {float(rows[-1]["end"]):.1f}s')
    if a.out_dir == 'script' and long_rows and short_rows:
        stubs(ep, long_rows, short_rows)
    return 0


if __name__ == '__main__':
    sys.exit(main())
