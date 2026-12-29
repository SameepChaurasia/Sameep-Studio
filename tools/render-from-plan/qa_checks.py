"""QA gate for one render-from-plan output (an earlier film qa_test, generalised): qa-sync (A/V, freeze, dark, flat, jitter),
motion-audit per plan shot (long or short profile), the meaning contact sheet (VISUAL_PRINCIPLES §6: a frame every 3 s with
the words spoken around it), the sync report (each cut vs its first word), clipped edge text (5 % margin), chart elements
that never move, and explainer shots where nothing new lands. Writes <episode>/renders/audit/<name>/ and summary.txt.
"""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'studio'))
import ffsafe  # noqa: E402

import numpy as np
from PIL import Image, ImageDraw, ImageFont


TOOLS = Path(__file__).resolve().parents[1]
TEXT_TEMPLATES = {'document_3d', 'bars_3d_orbit', 'bar_race', 'versus_split', 'donut_3d', 'line_ribbon_3d', 'money_3d', 'waterfall_3d',
                  'timeline_3d', 'ownership_web_3d', 'place_card', 'person_reveal', 'family_tree_anim', 'ex1_branch_bloom', 'ex2_money_machine',
                  'ex3_merger', 'ex4_letter', 'ex5_chairs', 'ex6_owners', 'ex7_home_ladder', 'ex8_ceo_pay', 'pixel_explainer'}
CHART_TIMES = {'bars_3d_orbit': 'bars', 'donut_3d': 'slices', 'bar_race': 'steps', 'line_ribbon_3d': 'points'}
NEVER = 1e8


def probe(path, entry):
    return subprocess.run(['ffprobe', '-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', str(path)], capture_output=True, text=True).stdout.split()


def grab(video, t, w, h, gray=False):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', str(video), '-frames:v', '1', '-vf', f'scale={w}:{h}' + (',format=gray' if gray else ''),
                          '-f', 'rawvideo', '-pix_fmt', 'gray' if gray else 'rgb24', '-'], capture_output=True).stdout
    return raw if len(raw) == w * h * (1 if gray else 3) else None


def meaning_sheet(video, words, out, portrait):
    dur = float(probe(video, 'format=duration')[0])
    times = [round(0.5 + 3 * i, 2) for i in range(int((dur - 0.5) // 3) + 1)]
    (W, H), CAP = ((270, 480) if portrait else (480, 270)), 50
    cols = 9 if portrait else 5
    font = ImageFont.load_default(15)
    sheet = Image.new('RGB', (cols * W, -(-len(times) // cols) * (H + CAP)), '#14110f')
    draw = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        raw = grab(video, t, W, H)
        x, y = (i % cols) * W, (i // cols) * (H + CAP)
        if raw:
            sheet.paste(Image.frombytes('RGB', (W, H), raw), (x, y))
        said = ' '.join(w for w, s, e in words if s < t + 1.5 and e > t - 1.5)
        draw.text((x + 6, y + H + 4), f'{t:6.1f}s', fill='#f2d27a', font=font)
        draw.text((x + 6, y + H + 24), re.sub(r'\s+', ' ', said)[:W // 8] or '(no narration)', fill='#efe6d2', font=font)
    sheet.save(out, quality=85)
    return len(times)


def clipped_text(video, spec, portrait):
    """Text cut at the frame edge: share of rows/columns whose outermost 14 px hold 2+ sharp strokes, on the closest frame
    of each text shot (85 % in). Clean layouts score 0."""
    w, h = (540, 960) if portrait else (960, 540)
    bad = []
    for sh in spec['shots']:
        if sh['template'] not in TEXT_TEMPLATES:
            continue
        raw = grab(video, sh['start'] + 0.85 * (sh['end'] - sh['start']), w, h, gray=True)
        if not raw:
            continue
        f = np.frombuffer(raw, np.uint8).reshape(h, w).astype(np.int16)
        gx, gy = np.abs(np.diff(f, axis=1)) > 50, np.abs(np.diff(f, axis=0)) > 50
        score = max((gx[:, :14].sum(1) >= 2).mean(), (gx[:, -14:].sum(1) >= 2).mean(), (gy[-14:, :].sum(0) >= 2).mean(), (gy[:14, :].sum(0) >= 2).mean())
        if score > 0.01:
            bad.append(f"{sh['id']} ({score:.3f})")
    return bad


def times_in(v, key=None, out=None):
    """Every element time in a params tree (at / land / out / *_at and the values of an `at` map)."""
    out = [] if out is None else out
    if isinstance(v, dict):
        for k, x in v.items():
            times_in(x, '_at' if key == '_at' or (k == 'at' and isinstance(x, dict)) else k, out)
    elif isinstance(v, list):
        for x in v:
            times_in(x, key, out)
    elif isinstance(v, (int, float)) and key and (key in ('at', 'land', 'out', '_at') or key.endswith('_at')):
        out.append(v)
    return out


def is_time(key):
    return bool(key) and (key in ('at', 'land', 'out', '_at') or key.endswith('_at'))


def retime(v, f, key=None):
    """Apply f to every element time in a params tree, in place (the same times times_in reads)."""
    items = v.items() if isinstance(v, dict) else enumerate(v) if isinstance(v, list) else []
    for k, x in list(items):
        kk = ('_at' if key == '_at' or (k == 'at' and isinstance(x, dict)) else k) if isinstance(v, dict) else key
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            if is_time(kk):
                v[k] = f(x)
        else:
            retime(x, f, kk)


# R2: nothing on screen starts empty. The elements each card/chart draws; the first lands by FIRST_BY, and a Short's hook
# shot is complete by HOOK_BY (figure_card instead gets the kit's hook mode: the final number from frame 1).
ELEMENTS = {'bars_3d_orbit': 'bars', 'donut_3d': 'slices', 'line_ribbon_3d': 'points', 'waterfall_3d': 'steps', 'bar_race': 'steps',
            'timeline_3d': 'events', 'flow_diagram': 'nodes', 'figure_card': 'rows', 'ownership_web_3d': 'edges', 'map_fly': 'stops'}
FIRST_BY, HOOK_FIRST_BY, HOOK_BY, LINE_SECOND_BY = 0.4, 0.1, 1.0, 0.9   # a line chart draws its first segment at once too
HOOK_KEEP = {'stickman_scene', 'iso_miniature', 'clip', 'figure_card', 'brand_sting'}   # their own motion is the picture


def elements(shot):
    """[(item dict, time key)] of the timed elements a card or chart draws."""
    p = shot.get('params') or {}
    items = [p.get('left'), p.get('right')] if shot['template'] == 'versus_split' else p.get(ELEMENTS.get(shot['template'], ''), [])
    return [(it, 'land' if 'land' in it else 'at') for it in items if isinstance(it, dict) and isinstance(it.get('land', it.get('at')), (int, float))]


def nothing_empty(shot, hook):
    """Builder (R2): the hook shot of a Short is squeezed so its whole visual is there by 1 s; elsewhere the first element
    of a card or chart lands by 0.4 s instead of leaving an empty panel until its word."""
    p = shot['params']
    if hook and shot['template'] == 'figure_card':
        p['hook'] = True
    elif hook and shot['template'] == 'document_3d':   # the page is open on frame 1; highlight and stamp stay on their words
        p.setdefault('at', {})['turn'] = -0.7
    elif hook and shot['template'] not in HOOK_KEEP:
        # a chart draws its elements within 1 s; its other cues (a 'lost' count, a total) keep their words, so the shot
        # still moves after the hook is read (an episode, S2_001 squeezed whole was STILL for 5 s)
        els = elements(shot)
        late = max([it[k] for it, k in els] if els else times_in(p), default=0)
        if late > HOOK_BY:
            f = lambda x: round(x * HOOK_BY / late, 2)
            if els:
                for it, k in els:
                    it[k] = f(it[k])
            else:
                retime(p, f)
    els = sorted(elements(shot), key=lambda e: e[0][e[1]])
    for (it, k), by in zip(els, [HOOK_FIRST_BY if hook else FIRST_BY] + ([LINE_SECOND_BY] if shot['template'] == 'line_ribbon_3d' else [])):
        it[k] = min(it[k], by)


def empty_at(shot, t, hook):
    """Build check (R2): '' or why the card/chart is (partly) empty t s into the shot."""
    times = [it[k] for it, k in elements(shot)]
    if times and min(times) > t - 0.05:
        return f"empty {shot['template']} at {t:.1f} s (first element at {min(times):.2f} s)"
    if hook and t >= HOOK_BY and times and max(times) > HOOK_BY and shot['template'] not in HOOK_KEEP:
        return f"hook {shot['template']} not complete at {t:.1f} s (last element at {max(times):.2f} s)"
    p = shot.get('params') or {}
    if hook and shot['template'] == 'figure_card' and p.get('mode', 'counter') == 'counter' and not p.get('hook'):
        return 'hook figure_card without the final number from frame 1'
    return ''


SOURCE_RX = [(re.compile(r'wikipedia', re.I), 'cites Wikipedia (name the original: filing, order, judgment, newspaper + date)'),
             (re.compile(r'\bas reported\b(?!\s+(?:by|in)\s+[A-Z])', re.I), '"as reported" without who reported it')]
PATH_KEYS = {'src', 'image', 'bg_image', 'photo', 'href', 'setting'}


def unsourced_text(shot):
    """On-screen text that cites Wikipedia or an unnamed report (R2/R3)."""
    bad = []

    def walk(v, key=None):
        if isinstance(v, dict):
            for k, x in v.items():
                if k not in PATH_KEYS:
                    walk(x, k)
        elif isinstance(v, list):
            for x in v:
                walk(x, key)
        elif isinstance(v, str):
            bad.extend(f'{what}: "{v[:70]}"' for rx, what in SOURCE_RX if rx.search(v))
    walk(shot.get('params') or {})
    walk(shot.get('overlay') or {})
    return bad


def still_elements(spec):
    """Charts: a bar/slice whose land/at falls outside its shot never moves. Explainers: a shot where nothing lands."""
    bad = []
    for sh in spec['shots']:
        dur, p = sh['end'] - sh['start'], sh['params']
        for it in p.get(CHART_TIMES.get(sh['template'], ''), []):
            t = it.get('land', it.get('at')) if isinstance(it, dict) else None
            if t is not None and not 0 <= t <= dur - 0.3:
                bad.append(f"{sh['id']} lands at {t:.2f} s of {dur:.2f} s")
        if sh['template'].startswith('ex') or sh['template'] == 'pixel_explainer':
            if not any(-0.5 <= t <= dur - 0.2 for t in times_in(p) if t < NEVER):
                bad.append(f"{sh['id']} ({sh['template']}): no element lands inside the shot")
    return bad


def plan_gates(spec, plan, short):
    """docs/DOCUMENTARY.md gates on the rows this render drew: timing-audit (§3) and clip-ledger (§4, on what was rendered)."""
    for tool in ('timing-audit', 'clip-ledger'):
        sys.path.insert(0, str(TOOLS / tool))
    import clip_ledger
    import timing_audit
    rows = clip_ledger.read_plan(plan)
    ids = {s['id'] for s in spec['shots']}
    timing = timing_audit.audit([r for r in rows if r['id'] in ids], short)
    uses = clip_ledger.uses_from_specs(rows, [spec])
    span = max((e for us in uses.values() for _, e, _ in us), default=0) - min((s for us in uses.values() for s, _, _ in us), default=0)
    ledger, _, share = clip_ledger.check(uses, clip_ledger.SHORT if short else clip_ledger.LONG, span, 'render')
    return timing + ledger, share


EARLY, EARLY_HOOK = (0.6,), (0.3, 1.0, 2.0)   # s into a shot: build_check samples (R2)
LONG_CAPTION_BAND = [22, 82, 78, 96]   # % of frame: the burned-in phrase captions (2 lines, bottom centre)
CAPTION_LINT = [(re.compile(r'\b(?:in|by|since|from|until|till|of|year|january|february|march|april|may|june|july|august|september|october|november|december)\s+(?:1,9|2,0)\d\d\b', re.I), 'year with a comma'),
                (re.compile(r'\d\s+,\d'), 'split number'),(re.compile(r'(?<![\d,.])(?!(?:19|20)\d\ds?\b)\d{4,}(?![\d,])'), 'number without digit groups'),
                (re.compile(r'\b(crore|lakh|million|billion)\s+rupees\b|\d\s+rupees\b', re.I), 'rupees spelled out (brand: ₹8,500 crore)'),
                (re.compile(r'\d\s*(million|billion)?\s+dollars\b', re.I), 'dollars spelled out (brand: $1 billion)')]


def caption_lint(texts):
    """Caption groups -> problems: split numbers, ungrouped digits, spelled-out currency, 1-2 word clause orphans."""
    bad = []
    for i, x in enumerate(texts):
        for rx, what in CAPTION_LINT:
            if rx.search(x):
                bad.append(f'{what}: "{x}"')
        if len(x.split()) <= 2 and re.search(r'[,;:]$', x) and (i == 0 or re.search(r'[.?!]$', texts[i - 1])):   # a clause alone at a sentence start ('In reality,')
            bad.append(f'orphan: "{x}"')
    return bad


def lost_percent(texts, script):
    """A figure the script only ever says as a percentage, shown in a caption without its % sign ('Almost 99 of')."""
    num = r'(?<![\d.,])(\d+(?:,\d+)*(?:\.\d+)?)(?!,?\d)'   # a whole figure: '2,700' is never read as '2'
    pct = {m.group(1) for line in script for m in re.finditer(num + r'\s*(?:%|percent)', line)}
    plain = {m.group(1) for line in script for m in re.finditer(num + r'(?![.\d]*\s*(?:%|percent))', line)}
    return [f'lost %: "{x}"' for x in texts for n in sorted(pct - plain) if re.search(rf'(?<![\d.,]){re.escape(n)}(?![\d.]|,\d|\s*%|\s*percent)', x)]


TEXT_KEYS = {'title', 'sub', 'label', 'display', 'name', 'role', 'text', 'big', 'small', 'kicker', 'headline', 'key', 'stamp', 'hook'}
NUMBER_KEYS = {'display', 'big', 'text'}   # keys that may hold a bare figure


def duplicate_text(shot):
    """The same words twice in one shot ('544 / 544', a lower third repeating the card) or a bare number used as a label."""
    bad = []

    def texts(d, prefix):
        own = [(prefix + k, v.strip()) for k, v in d.items() if k in TEXT_KEYS and isinstance(v, str) and v.strip()]   # numbers are times/values, not text
        return own + [(f'{prefix}{k}.{c}', str(v[c]).strip()) for k, v in d.items() if isinstance(v, dict) for c in ('text', 'display') if str(v.get(c, '')).strip()]

    def check(pairs):
        seen = {}
        for k, v in pairs:
            n = re.sub(r'[^a-z0-9]', '', v.lower())
            if k.split('.')[-1] not in NUMBER_KEYS and re.fullmatch(r'[₹$]?[\d,.]+%?', v) and not re.fullmatch(r'(19|20)\d\d', v):   # a year is a label
                bad.append(f'bare number as {k}: "{v}"')
            if n and n in seen:
                bad.append(f'same text twice: {seen[n]} = {k} "{v}"')
            seen.setdefault(n, k)

    def walk(v, where):
        if isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f'{where}{i}.')
        elif isinstance(v, dict):
            if where:
                check(texts(v, where))
            for k, x in v.items():
                if isinstance(x, (dict, list)):
                    walk(x, f'{where}{k}.')

    p, o = shot.get('params') or {}, shot.get('overlay') or {}
    check(texts(p, '') + texts(o, 'overlay.'))   # the shot's top-level text and its overlay read together
    walk(p, '')
    return bad


def background_key(s):
    """What fills the frame behind a shot: its footage, its miniature layout or its setting plate."""
    p = s.get('params') or {}
    if s['template'] == 'clip':
        return 'footage ' + re.sub(r'(_lift[\d.]+|_x[\d.]+_h[\d.]+)+$', '', Path(p['src']).stem)
    if s['template'] == 'iso_miniature':
        return 'miniature ' + json.dumps(sorted((q.get('type', ''), q.get('sign', '')) for q in p.get('pieces', [])))
    setting = p.get('setting')
    bg = p.get('bg_image') or (setting.get('image') if isinstance(setting, dict) else None)
    return f'plate {Path(bg).name}' if bg else None


def slow_shots(spec):
    """A shot over 8 s must bring a new element at least every 3 s."""
    bad = []
    for s in spec['shots']:
        d = s['end'] - s['start']
        if d <= 8:
            continue
        ts = sorted({0.0, d} | {t for t in times_in(s.get('params') or {}) + times_in(s.get('overlay') or {}) if 0 <= t <= d})
        gap = max(b - a for a, b in zip(ts, ts[1:]))
        if gap > 3:
            bad.append((s['id'], f'slow: {d:.1f} s shot with {gap:.1f} s and nothing new'))
    return bad


def lower_third_dark(frame, portrait):
    """Mean brightness (0-1) behind the start of the lower-third title on a preview frame (its plate must read dark)."""
    with Image.open(frame) as im:
        w, h = im.size
        box = (0.09, 0.805, 0.30, 0.828) if portrait else (0.09, 0.68, 0.30, 0.73)   # the title line's own band
        crop = im.convert('L').crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
        return np.asarray(crop).mean() / 255


def short_groups(words):
    """The page's caption groups for a Short (same rules as engine.js captionGroups)."""
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end = w.get('brk') or re.search(r'[.?!]$', w['w'])
        if end or not nxt or (nxt['start'] - w['end'] > 0.35 and not (len(cur) <= 2 and re.search(r'[,;:]$', w['w']))
                              and not (nxt.get('brk') or re.search(r'[.?!]$', nxt['w']))):   # R2: no lone last word
            chunks.append(cur)
            cur = []
    groups = []
    for c in chunks:
        n, i = -(-len(c) // 4), 0
        for k in range(n):
            size = round((len(c) - i) / (n - k) + 1e-9)
            groups.append(' '.join(x['w'] for x in c[i:i + size]))
            i += size
    return groups


def build_check(ep, name, spec, short, phrases=None, script=None):
    """Before rendering (D1): build the page, open it in headless Chrome and measure every shot at 55 % and 90 % — text
    cut/overflowing/outside the frame, captions on other text (long: the burned-in caption band), text on text, canvas
    text the kit could not fit (a document stamp over its text included) — plus the caption text lint (D2: years with a
    comma, a lost %), the same text twice in a shot or a bare number as a label, a lower third on a light background,
    the same background more than 3 times, 3 shots of one family in a row, and a shot over 8 s with nothing new for 3 s.
    Writes renders/audit/<name>/build_check.md and preview.jpg (the 90 % frame of every shot, before the GPU spends
    anything). -> {shot id: [problems]}"""
    sys.path.insert(0, str(TOOLS.parent / 'templates' / 'motion-kit'))
    import build_project
    out = ep / 'renders' / 'audit' / name
    out.mkdir(parents=True, exist_ok=True)
    proj = build_project.build(spec, ep / 'renders' / 'build' / f'look_{name}')
    frames = out / 'preview_frames'
    frames.mkdir(exist_ok=True)
    samples, early = [], []
    for i, s in enumerate(spec['shots']):
        d = s['end'] - s['start']
        samples.append({'id': s['id'], 't': round(s['start'] + 0.55 * d, 3)})
        samples.append({'id': s['id'], 't': round(s['start'] + 0.9 * d, 3), 'png': str(frames / f"{s['id']}.jpg")})
        for e in (EARLY_HOOK if short and i == 0 else EARLY):   # R2: the first moments of a shot, where an empty card shows
            if e < d - 0.1:
                early.append((s, e, frames / f"{s['id']}_e{e:.1f}.jpg"))
                samples.append({'id': s['id'], 't': round(s['start'] + e, 3), 'png': str(early[-1][2])})
    jobs = out / 'look_jobs.json'
    jobs.write_text(json.dumps({'width': spec['width'], 'height': spec['height'], 'captionZone': None if short else LONG_CAPTION_BAND, 'samples': samples}), encoding='utf-8')
    res = out / 'look_result.json'
    r = subprocess.run(['node', str(Path(__file__).with_name('look.mjs')), str(proj), str(jobs), str(res)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    issues = {}
    if r.returncode or not res.exists():
        issues['_page'] = [f'look check did not run: {(r.stderr or r.stdout).strip()[-300:]}']
    else:
        quick = {(s['id'], round(s['start'] + e, 3)) for s, e, _ in early}   # mid-entrance frames: looked at, not layout-checked
        for x in json.loads(res.read_text(encoding='utf-8')):
            for i in x['issues']:
                if (x['id'], x['t']) in quick and i['kind'] != 'kit error':
                    continue
                msg = f"{i['kind']}: {i['text']}"
                if msg not in issues.setdefault(x['id'], []):
                    issues[x['id']].append(msg)
        issues = {k: v for k, v in issues.items() if v}
    for s, e, _ in early:
        why = empty_at(s, e, short and s is spec['shots'][0])
        if why:
            issues.setdefault(s['id'], []).append(why)
    for s in spec['shots']:
        found = duplicate_text(s) + unsourced_text(s)
        if (s.get('overlay') or {}).get('title') and (frames / f"{s['id']}.jpg").exists() and lower_third_dark(frames / f"{s['id']}.jpg", short) > 0.5:
            found.append('lower third on a light background (unreadable)')
        if found:
            issues.setdefault(s['id'], []).extend(found)
    for sid, msg in slow_shots(spec):
        issues.setdefault(sid, []).append(msg)
    keys = Counter(k for k in map(background_key, spec['shots']) if k)
    if any(n > 3 for n in keys.values()):
        issues['_backgrounds'] = [f'{k[:90]} in {n} shots (max 3)' for k, n in keys.items() if n > 3]
    from director import fam
    sh = spec['shots']
    runs = [c['id'] for a, b, c in zip(sh, sh[1:], sh[2:]) if fam(a['template']) == fam(b['template']) == fam(c['template'])]
    if runs:
        issues['_in_a_row'] = [f'3 {fam(x["template"])} shots in a row ending at {x["id"]}' for x in sh if x['id'] in runs]
    kinetic = sum(s['template'] == 'kinetic_line' for s in sh)
    if short and kinetic > 3:   # R3: a Short shows people, documents, numbers and places, not lines of text
        issues['_kinetic'] = [f'{kinetic} kinetic_line shots (max 3 per Short)']
    texts = short_groups(spec.get('captions') or []) if short else [p for _, _, p in (phrases or [])]
    lint = caption_lint(texts) + lost_percent(texts, script or [])
    if lint:
        issues['_captions'] = lint
    preview_sheet(spec, frames, out / 'preview.jpg', short, issues, early)
    lines = [f'# Build check — {name}', '', f"{len(spec['shots'])} shots · {sum(1 for k in issues if not k.startswith('_'))} with layout problems · "
             f"{len(lint)} caption problems", ''] + [f'- **{k}**: ' + '; '.join(v)[:400] for k, v in issues.items()]
    (out / 'build_check.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return issues


def preview_sheet(spec, frames, dst, portrait, issues, early=()):
    """The 90 % frame of every shot, then (R2) a second strip: the early frames (hook 0.3/1/2 s, every other shot 0.6 s)."""
    W, H = (216, 384) if portrait else (384, 216)
    cols, CAP, BAR = (8 if portrait else 5), 22, 30
    tiles = [(s['id'], f"{s['id']} {s['template']}", frames / f"{s['id']}.jpg") for s in spec['shots']]
    late = [(s['id'], f"{s['id']} @{e:.1f}s", f) for s, e, f in early]
    rows = lambda n: -(-n // cols) * (H + CAP)
    sheet = Image.new('RGB', (cols * W, rows(len(tiles)) + (BAR + rows(len(late)) if late else 0)), '#14110f')
    draw, font = ImageDraw.Draw(sheet), ImageFont.load_default(13)

    def grid(items, y0):
        for i, (sid, cap, f) in enumerate(items):
            x, y = (i % cols) * W, y0 + (i // cols) * (H + CAP)
            if f.exists():
                sheet.paste(Image.open(f).convert('RGB').resize((W, H)), (x, y))
            bad = sid in issues
            draw.text((x + 4, y + H + 3), cap[:W // 7], fill='#e0705f' if bad else '#f2d27a', font=font)
            if bad:
                draw.rectangle([x, y, x + W - 1, y + H - 1], outline='#e0705f', width=3)
    grid(tiles, 0)
    if late:
        y = rows(len(tiles))
        draw.text((8, y + 8), 'EARLY FRAMES (R2: nothing starts empty) - hook 0.3 / 1.0 / 2.0 s, every other shot 0.6 s', fill='#f2d27a', font=ImageFont.load_default(16))
        grid(late, y + BAR)
    sheet.save(dst, quality=85)


def run(ep, name, video, spec, cues_path, short, plan=None):
    out = ep / 'renders' / 'audit' / name
    out.mkdir(parents=True, exist_ok=True)
    proxy = out / f'{name}_proxy.mp4'   # every check reads a small proxy (audio copied: A/V checks unchanged)
    scale = '540:960' if short else '960:540'
    ffsafe.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-hwaccel', 'cuda', '-i', str(video), '-vf', f'scale={scale}:flags=area', '-threads', '2', '-c:v', 'h264_nvenc', '-preset', 'p4',
                    '-cq', '23', '-c:a', 'copy', str(proxy)])
    cues = json.loads(Path(cues_path).read_text(encoding='utf-8'))
    words = [tuple(w) for w in cues['words']]
    q = subprocess.run([sys.executable, str(TOOLS / 'qa-sync' / 'qa_sync.py'), str(proxy), str(cues_path), '--profile', 'none'] + (['--min-shot', '1.5'] if short else []), capture_output=True, text=True)
    m = subprocess.run([sys.executable, str(TOOLS / 'motion-audit' / 'motion_audit.py'), str(proxy), '--shots', str(cues_path), '--profile', 'short' if short else 'long',
                        '--out', str(out)], capture_output=True, text=True)
    frames = meaning_sheet(proxy, words, out / 'meaning.jpg', short)
    sync = [{'id': c['id'], 'cut': c['startSec'], 'first_word': c['firstWordSec'], 'cut_vs_first_word': round(c['startSec'] - c['firstWordSec'], 3),
             'anchor': c['anchor'], 'anchor_at': c['anchorSec']} for c in cues['shots']]
    (out / 'sync.json').write_text(json.dumps(sync, indent=1, ensure_ascii=False), encoding='utf-8')
    v_dur, a_dur = float(probe(proxy, 'format=duration')[0]), float(probe(proxy, 'stream=duration')[-1])
    qa_md = proxy.with_name(proxy.stem + '_qa.md')
    if qa_md.exists():
        qa_md.replace(out / 'qa_sync.md')
    summary = out / f'{proxy.stem}_motion_summary.md'
    summary = summary.read_text(encoding='utf-8') if summary.exists() else m.stdout
    moving = re.search(r'[Mm]eaningful MOVING[^\n]*', summary) or re.search(r'MOVING[^\n]*', summary)
    clipped, still = clipped_text(proxy, spec, short), still_elements(spec)
    late = [s for s in sync if s['id'] != cues['shots'][0]['id'] and abs(s['cut_vs_first_word']) > 0.2]
    n = len(cues['shots'])
    lines = [f"{name}: {v_dur:.2f}s (audio {a_dur:.2f}) · {n} shots · {n / max(1e-6, v_dur) * 60:.1f} cuts/min · qa-sync exit {q.returncode} · motion-audit exit {m.returncode} · "
             f"{moving.group(0) if moving else 'MOVING ?'} · {frames} meaning frames",
             f"   cuts > 0.2 s off their first word: {[s['id'] for s in late] or 'none'}",
             f"   clipped edge text: {clipped or 'none'} · still chart/explainer elements: {still or 'none'} -> {'FAIL' if clipped or still else 'PASS'}",
             '   qa-sync: ' + ' | '.join(l.strip() for l in q.stdout.splitlines() if re.search(r'PASS|FAIL|❌', l))[:900]]
    if plan:
        gate_errors, share = plan_gates(spec, plan, short)
        lines.append(f"   timing-audit + clip-ledger (reused footage {share:.0%}): {'; '.join(gate_errors)[:900] or 'none'} -> {'FAIL' if gate_errors else 'PASS'}")
    print('\n'.join(lines))
    (out / 'summary.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return lines
