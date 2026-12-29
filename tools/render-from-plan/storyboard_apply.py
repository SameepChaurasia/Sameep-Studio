#!/usr/bin/env python3
"""D1 STEP 4: build an episode's plans from its STORYBOARD.md (P2's director storyboard).

  python storyboard_apply.py <episode dir>        (plans backed up to <ep>/_trash/plans_before_d1_<date>/ first)

Long plan: each '### B<n>[–B<m>] @t · title · `tpl` [→ `tpl2` …]' beat becomes one shot per listed template ("one scene"):
its rows are split into as many runs as it lists templates (contiguous, by time) and each run is merged into a single row
drawn by that template, with the run's whole narration so the recipe lands every figure / place / name of the beat on its
word. Beats the storyboard does not list keep the plan's rows. Shorts: the 'SHORTS — hook frame' table sets the family of
each Short's first row. The director pass (director.py --fix) runs after this for the caps and the semantic checks.
"""
import csv
import datetime as dt
import io
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from storyboard_diff import beats_of  # noqa: E402

KIT = {'bars_3d_orbit': '3D DATA', 'money_3d': '3D DATA', 'donut_3d': '3D DATA', 'line_ribbon_3d': '3D DATA', 'waterfall_3d': '3D DATA', 'versus_split': '3D DATA',
       'bar_race': '3D DATA', 'person_reveal': 'PHOTO CARD', 'iso_miniature': 'MINIATURE', 'map_fly': 'MAP', 'timeline_3d': 'FLOW EXPLAINER',
       'ownership_web_3d': 'NETWORK GRAPH', 'stickman_scene': 'LINE-ART SCENE', 'document_3d': 'DOCUMENT', 'flow_diagram': 'FLOW EXPLAINER',
       'figure_card': 'NUMBER SCENE', 'kinetic_line': 'FLOW EXPLAINER'}
TOKEN = {'flow_diagram': 'kit:flow', 'kinetic_line': 'kit:kinetic'}


def read(path):
    text = path.read_text(encoding='utf-8')
    comments = ''.join(l for l in text.splitlines(True) if l.startswith('#'))
    rows = list(csv.DictReader(io.StringIO(''.join(l for l in text.splitlines(True) if not l.startswith('#')))))
    return comments, rows


def write(path, comments, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    path.write_text(comments + buf.getvalue(), encoding='utf-8', newline='')


def backup(ep, plan):
    b = ep / '_trash' / f'plans_before_d1_{dt.date.today().isoformat()}'
    b.mkdir(parents=True, exist_ok=True)
    if not (b / plan.name).exists():
        shutil.copy2(plan, b / plan.name)


FIG = re.compile(r'`([^`(][^`]*\d[^`]*)`')
LABEL = re.compile(r'"([A-Z][A-Z0-9 :·&\'.,%-]{2,40})"')


def storyboard_data(tpl, sec):
    """The scene's data, from its storyboard beat (the narration spells numbers out, so the recipe needs them here):
    charts / figures -> its backticked figures, each with the quoted label after it ('Ordered ₹6,203 crore');
    timeline -> its year chips; network -> its quoted names; map -> its bold quoted places. '' when it gives none."""
    items = []
    if tpl == 'timeline_3d':
        items = [x for x in re.findall(r'["`]([^"`]*\b(?:1[89]|20)\d\d\b[^"`]*)["`]', sec) if len(x) <= 40]
    elif tpl in ('ownership_web_3d', 'map_fly'):
        items = re.findall(r'\*\*"([^"]{2,30})"\*\*', sec)
        hub = re.search(r'Hub "([^"]+)"', sec)
        items = ([hub.group(1)] if hub else []) + items
    else:
        for line in sec.splitlines():
            if re.search(r'Headline', line):   # the on-screen headline is the row's own, not a figure of the scene
                line = line.split('Headline')[0]
            for m in FIG.finditer(line):
                tok = m.group(1).strip()
                if re.fullmatch(r'[a-z_0-9]+', tok) or not re.search(r'[₹$£€%]|crore|lakh|million|billion', tok):
                    continue
                lab = LABEL.search(line[m.end():])
                items.append(f'{lab.group(1).title()} {tok}' if lab else tok)
    seen, out = set(), []
    for x in items:
        if x not in seen and "'" not in x:
            seen.add(x)
            out.append(x)
    sep = ' · ' if tpl == 'ownership_web_3d' else ' -> '
    return sep.join(out[:6])


def as_template(r, tpl, beat, k, sec=''):
    """The row redrawn as `tpl`: its own kit params when it already is one, else the kit token + the storyboard beat's
    data + its sourced DATA."""
    a = r['asset_paths_and_data']
    if tpl == 'clip':
        return r
    if f'kit:{tpl}' in a:   # already this template: add the storyboard's data when its kit carries none (re-runs are safe)
        sb = storyboard_data(tpl, sec)
        if sb and not re.search(r"\b(data|stops|route|diagram|nodes)=", a.split('| DATA:')[0]):
            a = a.replace(f'kit:{tpl}', f"kit:{tpl} {'stops' if tpl == 'map_fly' else 'data'}='{sb}'", 1)
    else:
        data = a.split('| DATA:', 1)[1] if '| DATA:' in a else ''
        photo = re.search(r"photo=\S+", a) if tpl == 'person_reveal' else None
        sb = storyboard_data(tpl, sec)
        kv = f" {'stops' if tpl == 'map_fly' else 'data'}='{sb}'" if sb else ''
        a = (TOKEN.get(tpl, f'kit:{tpl}') + kv + (f' {photo.group(0)}' if photo else '')) + (f' | DATA:{data}' if data else '')
    return {**r, 'shot_family': KIT.get(tpl, r['shot_family']), 'asset_paths_and_data': a, 'asset_id': f'sb:{beat}:{k}',
            'motion': '[0.1-0.6s] the scene builds; each element lands on its word', 'motion_status': 'D1 storyboard'}


def merge(run, tpl, beat, k, sec=''):
    first, last = run[0], run[-1]
    m = as_template(next((r for r in run if f'kit:{tpl}' in r['asset_paths_and_data']), first), tpl, beat, k, sec)
    return {**m, 'id': first['id'], 'start': first['start'], 'end': last['end'], 'dur': f"{float(last['end']) - float(first['start']):.3f}",
            'first_word': first['first_word'], 'anchor_word': first['anchor_word'], 'narration_line': ' '.join(r['narration_line'] for r in run),
            'on_screen_headline': next((r['on_screen_headline'] for r in run if r['on_screen_headline']), ''),
            'legal_label': next((r['legal_label'] for r in run if r['legal_label']), ''), 'meaning': first['meaning']}


def split(rows, n):
    """n contiguous runs of rows, as even in time as the row boundaries allow (every run keeps at least one row)."""
    n = min(n, len(rows))
    t0, t1 = float(rows[0]['start']), float(rows[-1]['end'])
    cuts = [t0 + (t1 - t0) * i / n for i in range(1, n)]
    runs, cur = [], []
    for r in rows:
        if cur and len(runs) < n - 1 and float(r['start']) >= cuts[len(runs)] - 0.01 and len(rows) - rows.index(r) >= n - len(runs) - 1:
            runs.append(cur)
            cur = []
        cur.append(r)
    runs.append(cur)
    while len(runs) < n:   # rows too few or too uneven: split the longest run
        i = max(range(len(runs)), key=lambda j: len(runs[j]))
        runs[i:i + 1] = [runs[i][:len(runs[i]) // 2], runs[i][len(runs[i]) // 2:]]
    return runs


def long_plan(ep):
    plan = ep / 'script' / 'shot_plan.csv'
    backup(ep, plan)
    comments, rows = read(plan)
    order = []
    for r in rows:
        if r['beat'] not in order:
            order.append(r['beat'])
    spans, text = {}, (ep / 'STORYBOARD.md').read_text(encoding='utf-8')
    for a, b, tpls, line in beats_of(ep / 'STORYBOARD.md'):
        tpls = [t for t in tpls if t in KIT or t == 'clip']
        sec = text[text.index(line):].split('\n###', 1)[0].split('\n## ', 1)[0]   # the beat's own section
        if tpls and a in order and b in order:
            spans[a] = (order[order.index(a):order.index(b) + 1], tpls, sec)
    out, i, merged = [], 0, 0
    while i < len(rows):
        beat = rows[i]['beat']
        span = spans.get(beat)
        if not span:
            out.append(rows[i])
            i += 1
            continue
        beats, tpls, sec = span
        j = i
        while j < len(rows) and rows[j]['beat'] in beats:
            j += 1
        # never merge across beats (data/parts.json cuts parts at beats): 'B6–B7 · a → b' gives B6 a and B7 b; a single
        # beat with 'a → b' splits its rows; a beat range with one template gives each beat that template
        by_beat = [[r for r in rows[i:j] if r['beat'] == b] for b in beats]
        by_beat = [g for g in by_beat if g]
        for n, group in enumerate(by_beat):
            mine = [tpls[n]] if len(by_beat) == len(tpls) else (tpls if len(by_beat) == 1 else [tpls[min(n, len(tpls) - 1)]])
            for k, (run, tpl) in enumerate(zip(split(group, len(mine)), mine)):
                out.append(merge(run, tpl, group[0]['beat'], k, sec))
                merged += len(run) - 1
        i = j
    write(plan, comments, out)
    return len(rows), len(out), merged


def shorts(ep):
    text = (ep / 'STORYBOARD.md').read_text(encoding='utf-8')
    hooks = dict(re.findall(r'^\|\s*(S\d)\s*\|.*\|\s*`([a-z_0-9]+)`\s*\|[^|]*\|\s*$', text, re.M))
    done = []
    for s, tpl in sorted(hooks.items()):
        plan = ep / 'script' / f'shorts_plan_{s}.csv'
        if not plan.exists() or tpl not in KIT:
            continue
        backup(ep, plan)
        comments, rows = read(plan)
        rows[0] = as_template(rows[0], tpl, f'{s}hook', 0)
        write(plan, comments, rows)
        done.append(f'{s}:{tpl}')
    return done


def main():
    ep = Path(sys.argv[1]).resolve()
    before, after, merged = long_plan(ep)
    print(f'{ep.name} long: {before} rows -> {after} ({merged} merged into storyboard scenes); shorts hooks: {", ".join(shorts(ep)) or "none"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
