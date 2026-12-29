"""Kit recipes: one plan row -> (template, params) from the row itself (its kit, kv, labels, DATA and narration),
for episodes without data/ex_data.json and data/charts.json. Every scene type is built once here and reused
by every episode; numbers come only from the row (which came from claims.csv / the locked script).

Each recipe lands its key element on the spoken word (Whisper time of the number or name inside the row); a chart with
no number to show falls back to a flow card of its labels, a map with no known place to a flow card of its route.
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'studio'))
import ffsafe  # noqa: E402


PLACES = json.loads((Path(__file__).with_name('places.json')).read_text(encoding='utf-8'))
ALIAS = {'anatomy_flow': 'flow', 'flow_explainer': 'flow', 'pipeline': 'flow', 'document': 'document_3d', 'miniature': 'iso_miniature',
         'map': 'map_fly', 'line': 'stickman_scene', 'line_art_scene': 'stickman_scene', 'bars_3d': 'bars_3d_orbit', 'kinetic_flip': 'kinetic',
         'end_card_vertical': 'end_card', '3d_data': 'data', 'figure_card': 'figure', 'ledger': 'figure', 'counter': 'figure'}
FAMILY_KIT = {'DOCUMENT': 'document_3d', 'PHOTO CARD': 'person_reveal', 'MAP': 'map_fly', 'MINIATURE': 'iso_miniature', '3D DATA': 'data',
              'FLOW EXPLAINER': 'flow', 'LINE-ART SCENE': 'stickman_scene', 'NETWORK GRAPH': 'ownership_web_3d', 'OWNERSHIP WEB': 'ownership_web_3d',
              'END CARD': 'end_card', 'NUMBER SCENE': 'figure'}
NUM = re.compile(r"([₹$£€])?\s?(\d[\d,]*(?:\.\d+)?)\s*(lakh crore|crore|cr\b|lakh|billion|bn\b|b\b|million|mn\b|m\b|%|percent|×|x\b|mw\b|mtpa\b|ha\b|acres?\b|km\b)?", re.I)
UNIT = {'lakh crore': ' lakh Cr', 'crore': ' Cr', 'cr': ' Cr', 'lakh': ' lakh', 'billion': 'B', 'bn': 'B', 'b': 'B', 'million': 'M', 'mn': 'M',
        'm': 'M', '%': '%', 'percent': '%', '×': '×', 'x': '×', 'mw': ' MW', 'mtpa': ' MTPA', 'ha': ' ha', 'acre': ' acres', 'acres': ' acres', 'km': ' km'}


def short(s, n):
    """A label of at most n characters that is never cut mid-word (D1): the part before ' = ', ' (', ' - ', ': ' or ', ' if
    that fits, else whole words up to n. Every on-screen label goes through this instead of s[:n]."""
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    if len(s) <= n:
        return s
    for sep in (' = ', ' (', ' — ', ' - ', ': ', '; ', ', '):
        head = s.split(sep)[0].strip()
        if 2 < len(head) <= n:
            return head
    out = ''
    for w in s.split(' '):
        if len((out + ' ' + w).strip()) > n:
            break
        out = (out + ' ' + w).strip()
    return out.rstrip(' ,;:—-(') or s.split(' ')[0]


ISSUERS = [(r'\bSEBI\b|sebi\.gov', 'Securities and Exchange Board of India'), (r'\bSEC\b|sec\.gov', 'U.S. Securities and Exchange Commission'),
           (r'\bPCAOB\b|pcaobus', 'Public Company Accounting Oversight Board'), (r'\bCBI\b|cbi\.gov', 'Central Bureau of Investigation'),
           (r'\bRBI\b|rbi\.org', 'Reserve Bank of India'), (r'World Bank|worldbank', 'The World Bank'), (r'\bICAI\b', 'Institute of Chartered Accountants of India'),
           (r'\bED\b|Enforcement Directorate', 'Directorate of Enforcement'), (r'\bSFIO\b', 'Serious Fraud Investigation Office'),
           (r'Company Law Board|\bCLB\b|\bNCLT\b|\bMCA\b', 'Ministry of Corporate Affairs'), (r'\bNSE\b|nseindia', 'National Stock Exchange of India'),
           (r'\bBSE\b|bseindia', 'BSE Ltd'), (r'\bOCCRP\b|occrp', 'OCCRP'), (r'Income Tax|\bCBDT\b', 'Income Tax Department')]


def issuer(text, ep_company=''):
    """Who a document is from, by what the claim itself names (a court as the claim names it): the letterhead line."""
    court = re.search(r"((?:Special |Sessions |City Civil |High |Supreme |District |Bombay |Delhi |Madras |Calcutta |Andhra Pradesh |US |U\.S\. )*Court(?: of [A-Z][\w.]*(?: [A-Z][\w.]*)*)?)", text)
    for pat, name in ISSUERS:
        if re.search(pat, text):
            return name
    if court:
        return court.group(1).strip()
    return ep_company or 'Public record'


def indian(num):
    """'147623' -> '1,47,623' (lakh grouping), decimals kept."""
    whole, _, frac = num.replace(',', '').partition('.')
    head, tail = whole[:-3], whole[-3:]
    out = (','.join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) + ',' if head else '') + tail
    return out + ('.' + frac if frac else '')


def joined(s):
    """Whisper-split figures in a narration line joined back: '5 ,361' -> '5,361', '1 .5' -> '1.5'."""
    return re.sub(r'(\d)\s+([,.])(\d)', r'\1\2\3', s or '')


def norm(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())


def split_top(s, seps=(r'\s*->\s*', r'\s*→\s*', r'\s*↔\s*', r'\s*<->\s*', r'\s+vs\.?\s+', r'\s+\+\s+', r'\s*·\s*', r'\s*;\s*')):
    """Split on the first separator kind present outside brackets: (items, kind)."""
    depth, plain = 0, ''
    for ch in s:   # brackets masked so '(₹544 vs ₹6.30)' stays inside its item
        depth += ch in '([{'
        depth -= ch in ')]}'
        plain += ch if depth == 0 else '\0'
    for sep, kind in zip(seps, ('chain', 'chain', 'chain', 'chain', 'versus', 'sum', 'list', 'list')):
        cuts = [m.span() for m in re.finditer(sep, plain, re.I)]
        if cuts:
            out, a = [], 0
            for x0, x1 in cuts:
                out.append(s[a:x0])
                a = x1
            out.append(s[a:])
            return [x.strip(" '`") for x in out if x.strip(" '`")], kind
    return ([s.strip(" '`")] if s.strip(" '`") else []), 'single'


def value(s):
    """First meaningful number in s -> {value, prefix, suffix, display, label} (currency first, then units, then any non-year)."""
    if re.fullmatch(r"\s*(\d{1,2}\s+)?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\.?\s+(19|20)\d\d\s*", s, re.I):
        return None   # a date is a label ('7 JAN 2009'), never a count
    found = []
    for m in NUM.finditer(s):
        raw = m.group(2).replace(',', '')
        try:
            v = float(raw)
        except ValueError:
            continue
        cur, unit = m.group(1) or '', (m.group(3) or '').lower()
        year = not cur and not unit and re.fullmatch(r'(19|20)\d\d', raw)
        rank = 0 if cur else 1 if unit else 3 if year else 2
        found.append((rank, m, v, cur, unit))
    if not found:
        return None
    rank, m, v, cur, unit = min(found, key=lambda x: x[0])
    if rank == 3:
        return None
    suffix = UNIT.get(unit, '')
    label = re.sub(r'\([^)]*\)', '', s[:m.start()] + ' ' + s[m.end():])
    label = re.sub(r'\s+', ' ', label).strip(' :—-–=~,.<>+|/')
    tail = re.sub(r'^[^:]{0,26}:\s*', '', label).strip(' :—-–=~,.<>+|/')   # 'Two-Pan Scale: + Fake Profit' -> 'Fake Profit'
    label = tail if len(tail) > 3 else label
    dec = len(m.group(2).split('.')[1]) if '.' in m.group(2) else 0
    digits = m.group(2) if ',' in m.group(2) or v < 1000 else (f'{v:,.{dec}f}' if cur == '$' else indian(m.group(2)))   # D1: ₹7,000 Cr, never ₹7000 Cr
    return {'value': v, 'prefix': cur, 'suffix': suffix, 'decimals': dec, 'display': f"{cur}{digits}{suffix}", 'label': short(label, 42)}


FOOTAGE_MOTION = Path(__file__).with_name('footage_motion.json')   # cache: clip path -> motion-audit says MOVING


def footage_moves(src, dur):
    """Stock footage whose only motion is a camera pan/zoom renders as a STILL shot (motion-audit discounts camera motion):
    such a clip is drawn by its family fallback from the first render, not after a failed gate. Only the seconds the shot
    shows are judged (a clip can move later than its first 4 s)."""
    cache = json.loads(FOOTAGE_MOTION.read_text(encoding='utf-8')) if FOOTAGE_MOTION.exists() else {}
    key = f'{Path(src).resolve()}|{dur:.1f}'
    if key not in cache:
        tmp = Path(tempfile.gettempdir()) / 'footage_audit'
        tmp.mkdir(exist_ok=True)
        seg = tmp / 'segment.mp4'
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-t', f'{dur:.2f}', '-i', str(src), '-vf', 'scale=640:-2', '-an',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', str(seg)], check=True)
        audit = Path(__file__).resolve().parents[1] / 'motion-audit' / 'motion_audit.py'
        cache[key] = subprocess.run([sys.executable, str(audit), str(seg), '--profile', 'clip', '--out', str(tmp)], capture_output=True).returncode == 0
        FOOTAGE_MOTION.write_text(json.dumps(cache, indent=1), encoding='utf-8')
    return cache[key]


class Generic:
    def __init__(self, b):
        self.b = b

    # -- what the row says
    def parts(self, r):
        a = r['asset_paths_and_data']
        head = a.split('| DATA:')[0]
        segs = [x.strip() for x in head.split(' | ')]
        visual = ' | '.join(x for x in segs if not re.match(r'(EX[\w-]*|kit:|library/|channels/)', x))
        return head, visual

    def items(self, r, kv):
        """(items, kind): data='…' / diagram / nodes / text kv first, else the backtick labels of the visual note, else the line's numbers."""
        _, visual = self.parts(r)
        for key in ('data', 'diagram', 'nodes', 'text', 'route', 'stops'):
            v = kv.get(key)
            if v:
                v = ' -> '.join(v) if isinstance(v, list) else v
                got = split_top(v)
                labels = [x for x in got[0] if not re.match(r'\s*File:', x)]   # a Commons file reference is an asset, never a label
                if labels:
                    return labels, got[1]
        ticks = re.findall(r'`([^`]+)`', visual)
        if ticks:
            kind = 'chain' if re.search(r'→|->|then|plung|fall|drop|rise|climb|route|arc', visual, re.I) else 'versus' if re.search(r'\bvs\b|versus|beside|split', visual, re.I) else 'list'
            return ticks[:5], kind
        nums = [m.group(0) for m in NUM.finditer(joined(r['narration_line'])) if value(m.group(0))]
        return nums[:4], 'list'

    def whens(self, r, items):
        """Cue of each item in order, each searched after the one before (two '100's are two moments, not one)."""
        out, after = [], 0.0
        for it in items:
            t = self.when(r, it, None, after)
            out.append(t)
            if t is not None:
                after = t + 0.05
        return out

    def when(self, r, s, default=None, after=0.0):
        """Seconds from the row start at which s (its number, else its most distinctive word) is spoken in the row."""
        v = value(s)
        keys = []
        if v:
            whole = norm(str(int(v['value'])) if v['value'] == int(v['value']) else str(v['value']))
            keys.append(whole)
        keys += sorted({w for w in re.findall(r'[A-Za-z]{5,}', s)}, key=len, reverse=True)[:2]
        for k in keys:
            t = self.b.words.cue(k, r['start'] - 0.01 + after, r['end'])
            if t is not None:   # said in the last 1.6 s: land a little early so the value still holds 1.5 s before the cut
                return round(min(max(0.3, t - r['start']), max(0.6, r['end'] - r['start'] - 1.6)), 2)
        return default

    def stagger(self, r, n, i):
        dur = r['end'] - r['start']
        return round(0.4 + i * min(0.9, (dur * 0.55) / max(1, n)), 2)

    # -- recipes
    def piece(self, r, info):
        fam, kv = r['shot_family'], info['kv']
        kit = ALIAS.get(info['kit'], info['kit']) or FAMILY_KIT.get(fam)
        dur = r['end'] - r['start']
        if fam in ('FOOTAGE', 'ANIMATED PLATE') or (not info['kit'] and info['media'] and info['media'].endswith('.mp4')):
            tpl, p = self.clip(r, info)
            if footage_moves(p['src'], r['end'] - r['start']):
                return tpl, p
            self.b.warnings.append(f"{r['id']}: footage {Path(p['src']).name} has camera motion only (motion-audit STILL) -> family fallback")
            return self.fallback(r, info)
        if kit == 'end_card' or 'channel intro' in info['data'].lower() or kit == 'brand_sting':
            return 'brand_sting', {}
        bg = self.b.still(kv['bg']) if kv.get('bg', '').endswith('.mp4') else str(self.b.path(kv['bg'])) if kv.get('bg') else None
        if kit == 'person_reveal':
            return self.person(r, kv, bg)
        if kit == 'document_3d':
            p = self.b.document(r, {**info, 'data': self.claim_text(info['data'])})
            if kv.get('subject') and not r['on_screen_headline']:
                p['title'] = kv['subject']
            return 'document_3d', p
        if kit == 'map_fly':
            return self.map(r, kv)
        if kit == 'iso_miniature':
            return 'iso_miniature', self.miniature(r, kv, dur)
        if kit == 'stickman_scene':
            kv = dict(kv)
            if bg and not kv.get('setting'):
                kv['setting'] = kv['bg']
            return 'stickman_scene', self.b.stickman(r, kv)
        if kit == 'kinetic':   # 'N O R T H <-> S O U T H' -> 'NORTH ↔ SOUTH'
            text = kv.get('text')
            head = re.sub(r'↔', ' ↔ ', text.replace(' ', '').replace('<->', '↔')) if text else r['on_screen_headline']
            return 'kinetic_line', {'headline': ' '.join(head.split()[:7]), **({'bg_image': bg} if bg else {})}
        if kit == 'flow':
            return self.flow(r, kv, bg)
        if kit == 'figure':
            return self.figure(r, kv, bg)
        if kit == 'ownership_web_3d':
            return self.web(r, kv)
        if kit == 'timeline_3d':
            return self.timeline(r, kv)
        return self.chart(r, kv, kit, bg)

    def fallback(self, r, info):
        """The family FALLBACK (a shot that failed its gate twice): footage -> the subject's iso miniature; a photo card -> the
        person as a named generic figure; a flow card -> the claim as a document; everything else -> a flow card of its labels."""
        fam, kv = r['shot_family'], info['kv']
        bg = str(self.b.path(kv['bg'])) if kv.get('bg') and not kv['bg'].endswith('.mp4') else None
        if fam in ('FOOTAGE', 'ANIMATED PLATE'):
            return 'iso_miniature', self.miniature(r, kv, r['end'] - r['start'])
        if fam == 'PHOTO CARD':
            slug = Path(kv.get('photo', '')).stem
            name = self.b.ex['people'].get(slug, {}).get('name') or kv.get('name') or ''
            return 'stickman_scene', self.b.stickman(r, {'preset': 'board_director_1', **({'name': name} if name else {}), **({'setting': kv['bg']} if kv.get('bg') else {})})
        if fam == 'FLOW EXPLAINER':
            return 'document_3d', self.b.document(r, {**info, 'data': self.claim_text(info['data'])})
        return self.flow(r, kv, bg)

    def clip(self, r, info):
        src = self.lifted(self.b.path(info['media']))
        p = {'src': self.b.long_enough(src, r['end'] - r['start'])}
        if self.b.portrait and self.b.landscape(src):
            p['panel'] = True
        return 'clip', p

    def lifted(self, src):
        """Night footage under ~26 % mean brightness fails the exposure gate once framed (a portrait panel on a dark surround
        reads ~5 points darker; an episode, S1_008 at 17 %): a cached copy with gamma lifted to ~30 % (blacks kept)."""
        lum = []
        for at in (0.5, 1.5, 2.5):
            raw = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', str(at), '-i', str(src), '-frames:v', '1', '-vf', 'scale=64:36,format=gray',
                                  '-f', 'rawvideo', '-'], capture_output=True).stdout
            if raw:
                lum.append(sum(raw) / len(raw) / 255)
        mean = sum(lum) / len(lum) if lum else 1
        if mean >= 0.26:
            return src
        gamma = round(min(2.6, max(1.1, math.log(max(mean, 0.02)) / math.log(0.30))), 2)   # eq: out = in^(1/gamma) -> mean ~30 %
        out = self.b.cache / f'{src.stem}_lift{gamma:g}.mp4'
        if out.exists():
            return out
        ffsafe.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(src), '-vf', f'eq=gamma={gamma}:saturation=1.05,format=yuv420p',
                        '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '19', '-an', str(out)])
        return out

    def plate(self, r):
        """The episode plate whose name shares most words with the row (a flow card never sits on a flat dark frame)."""
        plates = sorted((self.b.ep / 'visuals' / 'plates').glob('*.png'))
        plates = [x for x in plates if x.stem.endswith('_v') == self.b.portrait] or plates
        said = set(re.findall(r'[a-z]{4,}', (r['narration_line'] + ' ' + r['asset_paths_and_data'].split('| DATA:')[0]).lower()))
        score = lambda x: len(set(x.stem.lower().split('_')) & said)
        best = max(plates, key=score, default=None)
        if best is not None and not score(best):   # D1: no plate fits -> spread rows over the plates (one jail gate behind every figure read as one image)
            best = plates[sum(map(ord, r['id'])) % len(plates)]
        return str(best) if best else None

    @staticmethod
    def lift(path, cache={}):
        """Brightness factor for a dark setting plate behind cards (an episode, S032/S033 night plate read as underexposed):
        a plate whose mean is under ~34 % is lifted toward it, at most 2.2x."""
        if not path:
            return 1.0
        if path not in cache:
            try:
                from PIL import Image, ImageStat
                with Image.open(path) as im:
                    cache[path] = ImageStat.Stat(im.convert('L').resize((64, 36))).mean[0] / 255
            except Exception:
                cache[path] = 0.34
        return round(min(2.2, max(1.0, 0.34 / max(cache[path], 0.05))), 2)

    def claim_text(self, data):
        """DATA field -> the first claim without its [C01] tag, with its source domain in brackets (document recipe)."""
        first = re.split(r'\s;\s|\s\|\s', data)[0]
        first = re.sub(r'^\[[A-Z]+\d+\]\s*', '', first).strip()
        url = re.search(r'https?://(?:www\.)?([^/\s]+)', data)
        return first + (f' ({url.group(1)})' if url else '')

    def person(self, r, kv, bg):
        slug = Path(kv['photo']).stem if kv.get('photo') else None
        if slug and (self.b.ep / 'visuals' / 'photos' / f'{slug}.png').exists():
            pr = self.b.person(slug)
            face = {'photo': pr['photo'], 'credit': pr.get('credit', '')}
            name = pr['name']
        else:   # no licensed photo: a generic figure with the name; never a drawn likeness
            name = kv.get('name') or (self.b.person_in(r, r['asset_paths_and_data']) or '').replace('_', ' ').title() or 'Unnamed official'
            face = {'preset': 'board_director_1'}
            pr = {'sub': ''}
        surname = norm(name.split()[-1])[:5]
        return 'person_reveal', {'name': name, 'role': pr.get('sub', ''), **face, 'sway': 1.5,
                                 'role_at': self.b.word_t(r, '^' + surname, 0.5) if surname else 0.5, **({'bg_image': bg} if bg else {})}

    def place(self, text):
        t = norm(text)
        for key, pl in PLACES.items():
            if norm(key) in t or any(w in t for w in pl['words'] if len(w) > 3):
                return pl
        return None

    def map(self, r, kv):
        items, _ = self.items(r, {k: v for k, v in kv.items() if k in ('route', 'stops')})
        stops, seen = [], set()
        said = norm(r['narration_line'])   # multi-word places ('New York') match on the joined line
        spoken = sorted((said.find(w), pl) for pl in PLACES.values() for w in [norm(pl['name'])] + [x for x in pl['words'] if len(x) > 4] if w in said)
        for pl in [self.place(it) for it in items] + [pl for _, pl in spoken]:
            if pl and pl['name'] not in seen:
                seen.add(pl['name'])
                stops.append(pl)
        if not stops:
            return self.flow(r, kv, None)   # fallback: the route as a card chain
        dur = r['end'] - r['start']
        world = any(abs(pl['lon'] - 78) > 20 or abs(pl['lat'] - 22) > 16 for pl in stops)
        out = []
        for i, pl in enumerate(stops[:4]):
            at = self.when(r, pl['name'], None)
            if at is None:
                at = next((round(w['start'] - r['start'], 2) for w in self.b.row_words(r) if norm(w['w']) in pl['words'] or norm(w['w']) == norm(pl['name'])), None)
            s = {'name': pl['name'], 'lon': pl['lon'], 'lat': pl['lat'], 'at': at if at is not None else round(0.4 + i * (dur - 0.8) / max(1, len(stops)), 2)}
            in_india = 68 < pl['lon'] < 98 and 6 < pl['lat'] < 37
            state = ('India' if in_india else pl.get('state')) if world else (pl.get('state') if in_india else None)   # world map: countries only
            if state:
                s['state'] = state
            out.append(s)
        out.sort(key=lambda s: s['at'])
        p = {'map': 'world' if world else 'india', 'stops': out, 'night': True}
        if len(out) == 1:
            p['dive'] = {'at': max(0.6, dur - 2.0)}
        return 'map_fly', p

    def flow(self, r, kv, bg):
        items, kind = self.items(r, kv)
        if not items:
            items, kind = [r['on_screen_headline'] or short(r['narration_line'], 60)], 'single'
        nodes = []
        cues = self.whens(r, items[:4 if self.b.portrait else 5])
        for i, it in enumerate(items[:4 if self.b.portrait else 5]):
            v = value(it)
            nd = {'label': short(v['label'] if v and v['label'] else it, 60)}
            if v:
                nd.update({k: v[k] for k in ('value', 'prefix', 'suffix', 'decimals')})
                if v['value'] >= 1e6 or not v['label']:
                    nd['display'] = v['display']
            cue = cues[i] if cues[i] is not None else self.stagger(r, len(items), i)
            nd['at'] = round(max(0.3, cue - 1.0), 2) if v and cues[i] is not None else cue   # the card is in before its number lands on the word
            nodes.append(nd)
        mode = {'versus': 'versus', 'sum': 'sum'}.get(kind, 'chain')
        p = {'nodes': nodes, 'mode': mode}
        if mode == 'sum':
            vals = [n.get('value') for n in nodes]
            if all(v is not None for v in vals) and len({n.get('prefix') for n in nodes}) == 1 and len({n.get('suffix') for n in nodes}) == 1:
                p['total'] = {'value': sum(vals), 'prefix': nodes[0].get('prefix', ''), 'suffix': nodes[0].get('suffix', ''), 'label': 'in all'}
        bg = bg or self.plate(r)
        if bg:
            p['bg_image'], p['bg_lift'] = bg, self.lift(bg)
        return 'flow_diagram', p

    def figure(self, r, kv, bg):
        """NUMBER SCENE (D1): one figure, one idea. Three or more like figures -> a ledger page; else the spoken (anchor)
        figure counts up on its word, with a comparison only from the row itself (its USD bracket or its second figure)."""
        items, _ = self.items(r, kv)
        said = joined(r['narration_line'])
        date = re.compile(r'(\b\d{1,2}\s*(?:st|nd|rd|th)?\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2}\b)', re.I)
        text = said + ' ' + joined(r['on_screen_headline'] or '')
        days = [d.span() for d in date.finditer(text)]   # D1: a day of a date ('7 Jan 2009') is never a figure
        vals = [(it, value(it)) for it in items if not date.search(it)] + \
               [(m.group(0), value(m.group(0))) for m in NUM.finditer(text) if not any(a <= m.start() < b for a, b in days)]
        vals = [(it, v) for it, v in vals if v]
        if not vals:
            return self.flow(r, kv, bg)
        seen, uniq = set(), []
        for it, v in vals:
            if (v['value'], v['suffix']) not in seen:
                seen.add((v['value'], v['suffix']))
                uniq.append((it, v))
        bg = bg or self.plate(r)
        like = [(it, v) for it, v in uniq if v['suffix'] == uniq[0][1]['suffix'] and v['prefix'] == uniq[0][1]['prefix']]
        money = lambda v: bool(v['prefix']) or v['suffix'].strip() in ('Cr', 'lakh Cr', 'lakh', 'B', 'M')
        if kv.get('mode') == 'ledger' or (len(like) >= 3 and money(like[0][1])):   # a ledger holds money, never plain counts
            land = self.whens(r, [it for it, _ in like[:5]])
            rows = [{'label': short(v['label'] or it, 28), 'display': v['display'], 'at': l if l is not None else self.stagger(r, len(like), i)} for i, ((it, v), l) in enumerate(zip(like[:5], land))]
            return 'figure_card', {'mode': 'ledger', 'title': short(r['on_screen_headline'] or kv.get('title', ''), 48), 'rows': rows, **({'bg_image': bg} if bg else {})}
        anchor = norm(r['anchor_word'] or '')
        hero = next(((it, v) for it, v in uniq if anchor and anchor in norm(it)), uniq[0])
        it, v = hero
        if not (v['prefix'] or v['suffix'].strip() or v['value'] >= 1000 or kv.get('mode')):   # D1: '26' (a day, an age) is no figure to count
            return self.flow(r, kv, bg)
        m = re.search(re.escape(re.sub(r'[^\d.,]', '', it)) + r'\s*(lakh crore|crore|lakh|million|billion)?\s*(rupees|dollars)?', said)
        prefix = v['prefix'] or ('₹' if m and m.group(2) == 'rupees' else '$' if m and m.group(2) == 'dollars' else '')
        words = re.search(re.escape(m.group(0)) + r"\s+((?:[A-Za-z'-]+\s?){1,4})", said) if m else None
        label = v['label'] or (words.group(1).strip() if words else '') or r['on_screen_headline'] or ''
        p = {'mode': 'counter', 'value': v['value'], 'prefix': prefix, 'suffix': v['suffix'], 'decimals': v['decimals'],
             'display': prefix + v['display'].lstrip('₹$') if prefix and not v['display'].startswith(prefix) else v['display'], 'label': short(label, 40)}
        usd = re.search(r'\(~?(\$[\d.,]+\s?(?:[BMK]|billion|million)?)[^)]*\)', it + ' ' + kv.get('data', ''))
        other = next(((i2, v2) for i2, v2 in uniq if v2 is not v and v2['value'] != v['value'] and v2['prefix'] == v['prefix'] and v2['suffix'] == v['suffix']), None) \
            if (v['prefix'] or v['suffix'].strip()) else None   # same unit as the hero; a bare count gets no 'vs 7'
        if usd:
            p['compare'] = {'text': f"≈ {usd.group(1).replace('B', ' billion').replace('M', ' million').strip()}"}
        elif other:
            p['compare'] = {'text': f"vs {other[1]['display']}" + (f" {short(other[1]['label'], 30)}" if other[1]['label'] else ''), 'value': other[1]['value']}
        land = self.when(r, it)
        if land is not None:
            p['land'] = land
        if bg:
            p['bg_image'], p['bg_lift'] = bg, self.lift(bg)
        return 'figure_card', p

    def chart(self, r, kv, kit, bg):
        items, kind = self.items(r, kv)
        vals = [(it, value(it)) for it in items]
        vals = [(it, v) for it, v in vals if v]
        if kit == 'data':   # G1 Shorts 'kit:3d_data': pick the chart from what the numbers are
            kit = 'line_ribbon_3d' if kind == 'chain' and len(vals) >= 2 else 'versus_split' if len(vals) == 2 else 'bars_3d_orbit' if len(vals) >= 3 \
                else 'donut_3d' if vals and vals[0][1]['suffix'] == '%' else 'money_3d'
        if not vals:
            return self.flow(r, kv, bg)
        land = self.whens(r, [it for it, _ in vals])
        dur = r['end'] - r['start']
        base = {'kicker': ''}   # the row's headline is the shot overlay; the chart carries no second title
        if kit == 'donut_3d':
            pct = [(it, v) for it, v in vals if v['suffix'] == '%'][:5]
            if not pct:
                kit = 'bars_3d_orbit'
            else:
                slices = [{'label': v['label'] or it, 'pct': v['value'], **({'land': l} if l else {'at': self.stagger(r, len(pct), i)})} for i, ((it, v), l) in enumerate(zip(pct, land))]
                rest = 100 - sum(s['pct'] for s in slices)
                if rest > 0.5:
                    slices.append({'label': 'Others', 'pct': round(rest, 2), 'at': slices[-1].get('land', slices[-1].get('at', 0.5)) + 0.3, 'color': '#4a4f5a'})
                return 'donut_3d', {**base, 'slices': slices, 'center': {'big': vals[0][1]['display'], 'small': short(vals[0][1]['label'] or '', 24)}}
        if kit == 'versus_split' and len(vals) >= 2:
            (a, va), (b2, vb) = vals[:2]
            side = lambda v, l, i: {'name': short(v['label'] or ('Before' if i == 0 else 'After'), 28), 'value': v['value'], 'display': v['display'], **({'land': l} if l else {})}
            return 'versus_split', {**base, 'left': side(va, land[0], 0), 'right': side(vb, land[1], 1), 'prefix': va['prefix'], 'suffix': va['suffix']}
        if kit == 'line_ribbon_3d' and len(vals) >= 2:
            pts = [{'x': i, 'y': v['value'], 'label': short(v['label'] or it, 18), 'display': v['display'], **({'land': l} if l else {})} for i, ((it, v), l) in enumerate(zip(vals, land))]
            p = {**base, 'points': pts, 'prefix': vals[0][1]['prefix'], 'suffix': vals[0][1]['suffix']}
            first, last = vals[0][1]['value'], vals[-1][1]['value']
            if last < first:   # a crash: the drop counts up as a percentage, landing with the last point
                p['lost'] = {'label': 'Fall', 'value': round(100 * (first - last) / first, 1), 'suffix': '%', 'decimals': 1, **({'land': land[-1]} if land[-1] else {})}
            return 'line_ribbon_3d', p
        if kit == 'waterfall_3d' and len(vals) >= 2:
            steps = [{'label': short(v['label'] or it, 20), 'delta': v['value'], 'display': v['display'], **({'land': l} if l else {})} for (it, v), l in zip(vals, land)]
            total = sum(v['value'] for _, v in vals)
            steps.append({'label': 'Total', 'value': total, 'display': f"{vals[0][1]['prefix']}{total:,.0f}{vals[0][1]['suffix']}", 'at': round(min(dur - 1.6, (steps[-1].get('land') or 1.5) + 0.8), 2)})
            return 'waterfall_3d', {**base, 'steps': steps, 'prefix': vals[0][1]['prefix'], 'suffix': vals[0][1]['suffix']}
        if kit in ('bars_3d_orbit', 'versus_split', 'line_ribbon_3d', 'waterfall_3d') and len(vals) >= 2:
            same = [(it, v, l) for (it, v), l in zip(vals, land) if v['suffix'] == vals[0][1]['suffix'] and v['prefix'] == vals[0][1]['prefix']]
            if len(same) >= 2:   # bars only compare like with like (same currency and unit)
                bars = [{'label': short(v['label'] or it, 18), 'value': v['value'], 'display': v['display'], **({'land': l} if l else {})} for it, v, l in same[:6]]
                return 'bars_3d_orbit', {**base, 'bars': bars, 'prefix': same[0][1]['prefix'], 'suffix': same[0][1]['suffix']}
            return self.flow(r, kv, bg)
        it, v = vals[0]   # money_3d: one hero number, and only for money (D1: one cash pile for '9', '90%', '53,000 staff')
        if v['suffix'] == '%':
            return 'donut_3d', {**base, 'slices': [{'label': short(v['label'] or it, 24), 'pct': v['value'], **({'land': land[0]} if land[0] else {'at': 0.6})},
                                                   {'label': 'Others', 'pct': round(max(0.0, 100 - v['value']), 2), 'at': (land[0] or 0.6) + 0.3, 'color': '#4a4f5a'}],
                                'center': {'big': v['display'], 'small': short(v['label'] or '', 24)}}
        if not (v['prefix'] or v['suffix'].strip() in ('Cr', 'lakh Cr', 'lakh', 'B', 'M')):
            return self.figure(r, kv, bg)
        p = {'value': v['value'], 'prefix': v['prefix'], 'suffix': v['suffix'], 'label': short(v['label'] or r['on_screen_headline'] or '', 40), 'kicker': ''}
        if land[0]:
            p['land'] = land[0]
        usd = re.search(r'\(~?\$[\d.,]+\s?[BMK]?[^)]*\)', it)
        if usd:
            p['usd'] = usd.group(0).strip('()~')
        return 'money_3d', p

    def timeline(self, r, kv):
        items, _ = self.items(r, kv)
        events = []
        for i, it in enumerate(items[:5]):
            m = re.search(r'(\d{1,2}\s+\w{3,9}\s+)?((?:19|20)\d\d)', it)
            year = (m.group(0) if m else it.split()[0])[:11]
            label = short(re.sub(re.escape(m.group(0)) if m else '^$', '', it).strip(' :—-–(),'), 40) or short(it, 40)
            events.append({'year': year, 'label': label, 'at': self.when(r, m.group(2) if m else it, self.stagger(r, len(items), i))})
        if len(events) < 2:
            return self.flow(r, kv, None)
        return 'timeline_3d', {'events': events, 'kicker': ''}

    def web(self, r, kv):
        items, kind = self.items(r, kv)
        if len(items) < 2:
            return self.flow(r, kv, None)
        items = items[:6]
        nodes, edges = [], []
        status = kv.get('status', '')
        if kind == 'chain':   # money moves along the chain, bottom to top
            for i, it in enumerate(items):
                nodes.append({'id': f'n{i}', 'label': short(it, 28), 'level': i, 'x': (-1) ** i * 0.6 if i else 0})
            edges = [{'from': f'n{i}', 'to': f'n{i + 1}', 'label': status, 'at': self.when(r, items[i + 1], self.stagger(r, len(items), i + 1))} for i in range(len(items) - 1)]
        else:   # a hub and the parties around it
            nodes.append({'id': 'hub', 'label': short(items[0], 28), 'level': 1, 'x': 0})
            spokes = items[1:]
            for i, it in enumerate(spokes):
                nodes.append({'id': f's{i}', 'label': short(it, 28), 'level': 0, 'x': round((i - (len(spokes) - 1) / 2) * 1.4, 2)})
                edges.append({'from': f's{i}', 'to': 'hub', 'label': status, 'at': self.when(r, it, self.stagger(r, len(spokes), i))})
        return 'ownership_web_3d', {'nodes': nodes, 'edges': edges, 'focus': [{'at': 0, 'node': nodes[0]['id']}], 'kicker': ''}

    # iso miniature scenes by subject: offices, ports, airports, factories, printing presses, banks, courts, townships
    def miniature(self, r, kv, dur):
        text = (kv.get('site', '') + ' ' + r['narration_line'] + ' ' + self.parts(r)[1]).lower()
        site = kv.get('site', '')
        if len(site) > 28:   # older plans put the visual description here: keep only a short backtick name, else no sign
            site = next((x for x in re.findall(r'`([^`]+)`', self.parts(r)[1]) if len(x) <= 28), '')
        ground = [{'from': [-3, -3], 'to': [22, 15]}]
        pieces, paths, movers = [], {}, []
        if re.search(r'airport|airline|aircraft|jet|plane|flight|tarmac', text):
            pieces += [{'type': 'runway', 'at': [0, 8], 'size': [18, 1.6]}, {'type': 'building', 'at': [3, 2], 'size': [5.5, 2, 1.4], 'sign': 'TERMINAL', 'lit': True},
                       {'type': 'aircraft', 'at': [11.5, 4.8]}, {'type': 'aircraft', 'at': [15, 4.8], 'livery': '#5b84b1'}]
            paths['taxi'] = [[-2, 8.8], [21, 8.8]]
            movers.append({'type': 'plane', 'path': 'taxi', 'speed': 1.6, 'count': 1})
            cam = [8, 6]
        elif re.search(r'port|ship|cargo|container|harbour|jetty|terminal|coal', text):
            ground.append({'from': [13, -3], 'to': [22, 15], 'water': True})
            pieces += [{'type': 'jetty', 'at': [11, 3], 'size': [3, 1]}, {'type': 'crane', 'at': [12, 2]}, {'type': 'crane', 'at': [12, 6]},
                       {'type': 'stockpile', 'at': [8, 2], 'r': 1, 'h': 1.1}, {'type': 'office', 'at': [3, 3], 'sign': short(site.upper(), 18) or 'PORT'}]
            paths['sea'] = [[16, 14], [16, -3]]
            paths['road'] = [[0, 9], [12, 9]]
            movers += [{'type': 'ship', 'path': 'sea', 'speed': 0.5, 'count': 1}, {'type': 'truck', 'path': 'road', 'speed': 1.2, 'count': 2}]
            cam = [9, 5]
        elif re.search(r'print|press|stamp paper|stamps|security press|nashik', text):
            pieces += [{'type': 'building', 'at': [1, 1], 'size': [7, 4, 1.6], 'sign': short(site.upper(), 20) or 'PRESS', 'roof': 'gable'},
                       {'type': 'printing_press', 'at': [9, 5], 'sign': 'STAMP PAPER'}, {'type': 'printing_press', 'at': [9, 8]}]
            paths['road'] = [[-2, 11], [20, 11]]
            movers.append({'type': 'truck', 'path': 'road', 'speed': 1.0, 'count': 1, 'loaded': False})
            cam = [9, 6]
        elif re.search(r'factory|plant|mill|brewery|bottling|cement|power|refinery|spinning', text):
            pieces += [{'type': 'assembly', 'at': [2, 2]}, {'type': 'building', 'at': [8, 2], 'size': [3, 2.2, 1.6], 'sign': short(site.upper(), 18) or 'PLANT'},
                       {'type': 'smoke', 'at': [9, 3], 'z': 1.8}, {'type': 'stockpile', 'at': [13, 7], 'r': 0.9, 'h': 1, 'color': '#9aa3b2'}]
            paths['road'] = [[-2, 10], [20, 10]]
            movers.append({'type': 'truck', 'path': 'road', 'speed': 1.2, 'count': 2})
            cam = [8, 5]
        elif re.search(r'court|tribunal|judge|sebi|regulator|cbi|jail|prison|tihar|convict|sentenc|appeal|injunction|lawsuit|trial|bail', text):
            jail = re.search(r'jail|prison|tihar', text)
            pieces += [{'type': 'jail' if jail else 'courthouse', 'at': [4, 3], 'sign': short(site.upper(), 18) or ('JAIL' if jail else 'COURT')},
                       {'type': 'office', 'at': [10, 3], 'sign': 'REGULATOR' if 'sebi' in text else 'RECORDS'}]
            paths['road'] = [[-2, 9], [20, 9]]
            movers.append({'type': 'jeep' if jail else 'car', 'path': 'road', 'speed': 1.0, 'count': 1})
            cam = [8, 5]
        elif re.search(r'bank|lender|loan|deposit|branch', text):
            pieces += [{'type': 'bank', 'at': [3, 3], 'sign': short(site.upper(), 14) or 'BANK'}, {'type': 'bank', 'at': [8, 3]}, {'type': 'office', 'at': [13, 3]}]
            paths['road'] = [[-2, 8.5], [20, 8.5]]
            movers += [{'type': 'car', 'path': 'road', 'speed': 1.2, 'count': 2}, {'type': 'people', 'path': 'road', 'speed': 0.4, 'count': 3}]
            cam = [8, 5]
        elif re.search(r'township|city|villa|resort|hotel|real estate|land|aamby|valley|tower', text):
            pieces += [{'type': 'building', 'at': [2, 2], 'size': [2, 2, 3.2], 'lit': True}, {'type': 'building', 'at': [6, 2], 'size': [2, 2, 2.4], 'lit': True},
                       {'type': 'house', 'at': [10, 6]}, {'type': 'house', 'at': [12, 6]}, {'type': 'tree', 'at': [9, 9]}, {'type': 'tree', 'at': [14, 9]},
                       {'type': 'office', 'at': [11, 1], 'sign': short(site.upper(), 18) or 'HQ'}]
            paths['road'] = [[-2, 10], [20, 10]]
            movers.append({'type': 'car', 'path': 'road', 'speed': 1.0, 'count': 2})
            cam = [8, 5]
        else:   # an office campus (software, headquarters, holding company)
            pieces += [{'type': 'office', 'at': [3, 2], 'size': [3.4, 2, 2.2], 'sign': short(site.upper(), 18) or 'HQ'},
                       {'type': 'building', 'at': [9, 2], 'size': [2.4, 2, 1.6], 'lit': True}, {'type': 'tree', 'at': [2, 7]}, {'type': 'tree', 'at': [8, 7]}]
            paths['walk'] = [[0, 8], [14, 8]]
            movers.append({'type': 'people', 'path': 'walk', 'speed': 0.5, 'count': 4})
            cam = [7, 4]
        anchor = self.b.anchor_t(r)
        # frame the pieces, not the whole yard: ground = their bounds + 2.5 tiles, camera on their centre
        xs = [q['at'][0] for q in pieces] + [q['at'][0] + (q.get('size') or [2])[0] for q in pieces]
        ys = [q['at'][1] for q in pieces] + [q['at'][1] + (q.get('size') or [2, 2])[1] for q in pieces]
        cam = [round((min(xs) + max(xs)) / 2, 2), round((min(ys) + max(ys)) / 2, 2)]
        ground[0] = {'from': [min(xs) - 2.5, min(ys) - 2.5], 'to': [max(xs) + 2.5, max(ys) + 3.5]}
        spread = max(max(xs) - min(xs), max(ys) - min(ys), 1)   # D1: a small site fills the frame instead of floating in an empty yard
        z = (1.2 if self.b.portrait else 1.5) * min(1.6, max(1.0, 13 / spread))
        labels = [{'text': site, 'at': [cam[0], cam[1] - 1.5, 2.8], 'in': round(max(0.4, min(anchor, dur - 1.6)), 2), 'kind': 'company'}] if site else []
        return {'ground': ground, 'pieces': pieces, 'paths': paths, 'movers': movers, 'labels': labels,
                'camera': [{'t': 0, 'at': [cam[0] - 1.2, cam[1] + 0.6], 'zoom': z * 0.92}, {'t': round(dur, 2), 'at': cam, 'zoom': z}]}
