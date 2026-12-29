#!/usr/bin/env python3
"""Director checks on a shot plan, before anything renders (D1), and the re-plan of only the rows that fail.

  python director.py <episode dir> [--plan script/shot_plan.csv | --shorts] [--fix]

Per row, on what the row will actually draw (the render builder's own template + params):
  place   the narration names a place and the footage is tagged with a different one          -> map / miniature
  number  the anchor word is a figure and the frame never shows it (or shows another one)      -> number scene
  cash    the cash pile drawn for something that is not money ('9', '53,000 staff')             -> number scene
  mark    footage whose OCR found a watermark / logo / "AI" (watermark_scan.py)                 -> map / miniature / number
Per video (the long plan, or each Short): never 3 of a family in a row; the caps (no family over 25 % of shots, paper
cards <= 10 %, the same cash visual at most twice) are warnings since D2 (meaning beats caps). --fix re-families the failing rows in the plan (the plan is backed up to
<ep>/_trash/plans_before_d1_<date>/ first; every other row is left exactly as it is) and writes the changed ids to
renders/queue/<item>.patch so the queue re-renders only those shots. Report: renders/audit/director_<plan>.md.
"""
import argparse
import csv
import datetime as dt
import io
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / 'clip-ledger'))
sys.path.insert(0, str(HERE.parents[0] / 'timing-audit'))
import generic  # noqa: E402
import render_from_plan as rfp  # noqa: E402
import watermark_scan  # noqa: E402
from timing_audit import minimum  # noqa: E402

FAMILY = {'clip': 'footage', 'document_3d': 'paper', 'money_3d': 'cash', 'flow_diagram': 'flow', 'figure_card': 'number',
          'person_reveal': 'photo', 'place_card': 'photo', 'map_fly': 'map', 'iso_miniature': 'miniature', 'stickman_scene': 'scene',
          'timeline_3d': 'timeline', 'ownership_web_3d': 'web', 'kinetic_line': 'type', 'brand_sting': 'brand'}
CHARTS = {'donut_3d', 'bars_3d_orbit', 'line_ribbon_3d', 'bar_race', 'versus_split', 'waterfall_3d'}
CAPS = {'any': 0.25, 'paper': 0.10, 'cash': 2}
ENTRANCE = {'NUMBER SCENE': '[0.1-0.6s] label and figure enter; the count lands on the spoken figure, rule draws under it',
            'MAP': '[0.1-0.6s] map fades up; flies to the named place on its word', 'MINIATURE': '[0.1-0.6s] the site builds up; movers run through it',
            'FLOW EXPLAINER': '[0.1-0.6s] first card lands; the rest land on their words', 'KINETIC': '[0.1-0.6s] the headline types in word by word'}
SUBJECT = re.compile(r'airport|airline|aircraft|port|ship|cargo|print|press|stamp|factory|plant|mill|brewery|court|tribunal|judge|sebi|regulator|cbi|jail|prison|convict|sentenc|appeal|injunction|lawsuit|trial|bail|'
                     r'bank|lender|loan|branch|township|resort|hotel|real estate|office|headquarters|campus|exchange', re.I)
DIGITS = re.compile(r'\d[\d,]*(?:\.\d+)?')


def fam(tpl):
    return FAMILY.get(tpl, 'chart' if tpl in CHARTS else tpl)


def numbers(x, out=None):
    """Every figure shown by a shot's params (strings and numeric value/display fields)."""
    out = [] if out is None else out
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ('value', 'pct', 'delta', 'y') and isinstance(v, (int, float)):
                out.append(float(v))
            elif k not in ('at', 'land', 'src', 'photo', 'bg_image', 'plate', 'in', 'lon', 'lat', 'size', 'speed', 'count', 'r', 'h', 'z', 'x'):
                numbers(v, out)
    elif isinstance(x, list):
        for v in x:
            numbers(v, out)
    elif isinstance(x, str) and not re.search(r'\.(png|jpe?g|mp4|webp)$', x, re.I):
        out += [float(m.group(0).replace(',', '')) for m in DIGITS.finditer(x) if m.group(0).replace(',', '').replace('.', '', 1).isdigit()]
    return out


TIME = re.compile(r'(hours?|minutes?|days?|weeks?|months?|years?|decades?|th|st|nd|rd|january|february|march|april|may|june|july|august|september|october|november|december|index|client|seats?)$', re.I)
FIG = re.compile(r'([₹$])?(\d[\d,]*(?:\.\d+)?)\s*(%|percent)?\s*(lakh crore|crore|lakh|million|billion|trillion)?\s*(rupees?|dollars?)?\s*([A-Za-z-]+)?')


def key_figure(r):
    """The figure the anchor word points at, when it carries weight on screen (money, a percentage or a count of 1,000+);
    time spans, dates and index names ('18 minutes', '9th later', 'Nifty 50') are not figures to show."""
    said = re.sub(r'(\d)\s+([,.])(\d)', r'\1\2\3', r['narration_line'])
    a = DIGITS.search(re.sub(r'(\d)\s+([,.])(\d)', r'\1\2\3', r['anchor_word'] or ''))
    if not a:
        return None
    for m in FIG.finditer(said):
        num = m.group(2).rstrip('.,')
        if a.group(0).replace(',', '') not in num.replace(',', ''):
            continue
        v = float(num.replace(',', ''))
        if re.search(r'(Nifty|Fortune|Sensex|Forbes)\s*$', said[:m.start()]) or (m.group(6) and TIME.match(m.group(6)) and not m.group(4)):
            return None
        if m.group(1) or m.group(3) or m.group(4) or m.group(5) or (v >= 1000 and not re.fullmatch(r'(19|20)\d\d', num)):
            return v
    return None


def figure_text(r):
    """The key figure as the brand writes it on screen: '₹8,500 crore', '$10 million', '40,000', '13%'."""
    v = key_figure(r)
    said = re.sub(r'(\d)\s+([,.])(\d)', r'\1\2\3', r['narration_line'])
    for m in FIG.finditer(said):
        if v is not None and m.group(2).rstrip('.,') and float(m.group(2).rstrip('.,').replace(',', '')) == v:
            cur = m.group(1) or ('₹' if (m.group(5) or '').startswith('rupee') else '$' if (m.group(5) or '').startswith('dollar') else '')
            num = m.group(2).rstrip('.,')
            num = num if ',' in num or v < 1000 else (f'{v:,.0f}' if cur == '$' else generic.indian(num))
            return f"{cur}{num}{'%' if m.group(3) else ''}{' ' + m.group(4) if m.group(4) else ''}"
    return None


def same_figure(a, shown):
    return any(abs(s - a) <= max(0.02 * abs(a), 0.051) for s in shown) or any(str(int(a)) in str(int(s)) for s in shown if s >= 1000 and a >= 10)


def places_in(text):
    t = generic.norm(text)
    return {pl['name'] for pl in generic.PLACES.values() if generic.norm(pl['name']) in t or any(len(w) > 4 and w in t for w in pl['words'])}


class Director:
    def __init__(self, ep, plan, portrait):
        words = 'voice/words.json' if not portrait else f"voice/shorts/words/{re.search(r'(S\d)', plan.name).group(1)}.json"
        voice = 'voice/narration_final.wav' if not portrait else f"voice/shorts/{re.search(r'(S\d)', plan.name).group(1)}.wav"
        self.ep, self.plan, self.portrait = ep, plan, portrait
        self.b = rfp.Builder(ep, plan, ep / words, ep / voice, portrait)
        self.rows = self.b.rows

    def draw(self, r):
        """(template, params) the renderer would draw for the row now."""
        try:
            return self.b.piece_for(r)
        except Exception as e:   # a row the builder cannot draw is itself a finding
            return 'error', {'error': str(e)[:120]}

    def row_checks(self, r, tpl, p):
        out = []
        head, visual = self.b.generic.parts(r) if self.b.generic else (r['asset_paths_and_data'], '')
        media = rfp.parse_asset(r['asset_paths_and_data'])['media']
        mark = watermark_scan.flagged(self.b.path(media)) if media and media.endswith(('.mp4', '.mov', '.webm')) else ''
        if mark:   # the builder already draws such a row by its fallback; the plan still names the clip
            out.append(('mark', mark))
        if tpl == 'clip':
            src = p.get('src', '')
            said, shown = places_in(r['narration_line']), places_in(Path(src).stem.replace('_', ' ') + ' ' + visual)
            if said and shown and not said & shown:
                out.append(('place', f"says {', '.join(sorted(said))}, footage shows {', '.join(sorted(shown))}"))
        figure = key_figure(r)
        if figure is not None:
            shown = numbers(p) + numbers(r['on_screen_headline'] or '') + numbers(rfp.parse_asset(r['asset_paths_and_data'])['kv'].get('count', ''))
            if tpl not in ('error', 'brand_sting') and not same_figure(figure, shown):
                out.append(('number', f"says {figure:g}, frame shows {'nothing' if not shown else ', '.join(f'{x:g}' for x in shown[:3])}"))
        if tpl == 'money_3d' and not (p.get('prefix') or re.search(r'Cr|lakh|B$|M$', p.get('suffix', ''))):
            out.append(('cash', f"cash pile for {p.get('value')}{p.get('suffix', '')} (not money)"))
        if tpl == 'person_reveal' and (p.get('name') in ('', 'Unnamed official') or not (p.get('photo') or p.get('preset'))):
            out.append(('photo', f"photo card with no person ({p.get('name') or 'no name'})"))   # D1: 'Unnamed official' under a place line
        if tpl == 'error':
            out.append(('error', p['error']))
        return out

    def alternatives(self, r):
        """Families this row can be drawn as, best first, from what the row itself says."""
        said = r['narration_line'] + ' ' + (r['on_screen_headline'] or '')
        alts = []
        if DIGITS.search(re.sub(r'\b(19|20)\d\d\b', '', said)) and any(generic.value(m.group(0)) for m in generic.NUM.finditer(said)):
            try:   # only when the recipe really draws a figure (a date-only row falls back to a flow card and would bounce)
                figure = self.b.generic.figure(r, rfp.parse_asset(r['asset_paths_and_data'])['kv'], None)[0] == 'figure_card'
            except Exception:
                figure = False
            if figure:
                alts.append('NUMBER SCENE')
        if r['shot_family'] == 'FOOTAGE' and figure_text(r):   # keep the picture, count the figure over it
            alts.append('FOOTAGE COUNT')
        if places_in(r['narration_line']):
            alts.append('MAP')
        if SUBJECT.search(said):
            alts.append('MINIATURE')
        alts.append('FLOW EXPLAINER')
        if r['on_screen_headline'] and len(r['on_screen_headline'].split()) <= 7:   # last resort: the row's own headline as kinetic type (never cut)
            alts.append('KINETIC')
        return alts

    def refamily(self, r, family):
        """Rewrite one row to a new family: kit token + the row's own words/DATA; the footage path is dropped."""
        a = r['asset_paths_and_data']
        if family == 'FOOTAGE COUNT':   # same clip, same family; the spoken figure counts up over it
            head, _, data = a.partition('| DATA:')
            r['asset_paths_and_data'] = f"{head.rstrip(' |')} | count='{figure_text(r)}'" + (f' | DATA:{data}' if data else '')
            r['motion_status'] = 'D1 re-plan'
            return
        data = a.split('| DATA:', 1)[1] if '| DATA:' in a else ''
        _, visual = self.b.generic.parts(r)
        kit = {'NUMBER SCENE': 'kit:figure_card', 'MAP': "kit:map_fly stops='" + ' -> '.join(sorted(places_in(r['narration_line']))) + "'",
               'MINIATURE': 'kit:iso_miniature', 'FLOW EXPLAINER': 'kit:flow', 'KINETIC': 'kit:kinetic'}[family]
        r['shot_family'] = 'FLOW EXPLAINER' if family == 'KINETIC' else family
        r['asset_paths_and_data'] = ' | '.join(x for x in (kit, visual) if x) + (f' | DATA:{data}' if data else '')
        r['asset_id'] = f"d1:{family.split()[0].lower()}:{r['id']}"
        r['motion_status'] = 'D1 re-plan'
        r['motion'] = ENTRANCE[family]

    def run(self, fix):
        drawn = [(r, *self.draw(r)) for r in self.rows]
        findings = {r['id']: self.row_checks(r, tpl, p) for r, tpl, p in drawn}
        fams = [fam(tpl) for _, tpl, _ in drawn]
        n = len(fams)
        changed = {}

        slack = [0]   # the relaxed pass lets a 25 % family hold one more shot (never paper or cash)

        def cap_ok(f, fams, relax=False):
            c = Counter(fams)[f]
            return c <= (CAPS['cash'] if f == 'cash' else max(1, int(CAPS['paper'] * n)) if f == 'paper' else max(2, int(CAPS['any'] * n)) + (slack[0] if relax else 0))

        def pick(i, r, why):
            short = self.portrait
            kinds = re.findall(r'^(\w+)', why)   # 'number: …', 'cash over its cap …'
            fits = {'number': ('NUMBER SCENE', 'FOOTAGE COUNT', 'FLOW EXPLAINER'), 'cash': ('NUMBER SCENE', 'FLOW EXPLAINER'), 'place': ('MAP', 'MINIATURE')}
            allowed = set(fits.get(kinds[0], ())) if kinds and kinds[0] in fits else None   # only a family that fixes the finding
            for alt in [x for x in self.alternatives(r) if allowed is None or x in allowed]:
                f = {'NUMBER SCENE': 'number', 'FOOTAGE COUNT': 'footage', 'MAP': 'map', 'MINIATURE': 'miniature', 'FLOW EXPLAINER': 'flow', 'KINETIC': 'type'}[alt]
                trial = fams[:i] + [f] + fams[i + 1:]
                run3 = any(trial[j] == trial[j + 1] == trial[j + 2] for j in range(max(0, i - 2), min(n - 2, i + 1)))
                if cap_ok(f, trial, relax=True) and not run3 and r['end'] - r['start'] >= minimum(alt, r['start'], short) - 0.01:
                    fams[i] = f
                    changed[r['id']] = (alt, why)
                    return True
            return False

        for i, (r, tpl, p) in enumerate(drawn):   # 1) rows that say something the frame does not show
            if findings[r['id']] and not any(k == 'error' for k, _ in findings[r['id']]):
                pick(i, r, '; '.join(f'{k}: {v}' for k, v in findings[r['id']]))
        # 2) D2: caps no longer re-plan rows (they pushed good footage out for empty number cards); they are reported as warnings
        for relaxed in (0, 1):   # 3) never three of a family in a row; a Short (~35 shots, 25 % = 8) that cannot, gets one shot of slack
            slack[0] = relaxed if self.portrait else 0
            for i in range(n - 2):
                if fams[i] == fams[i + 1] == fams[i + 2] and fams[i] != 'brand':   # the middle one, else an end one
                    any(pick(j, drawn[j][0], f'3 {fams[i]} shots in a row') for j in (i + 1, i + 2, i) if drawn[j][0]['id'] not in changed)
        slack[0] = 1 if self.portrait else 0
        left = {k: v for k, v in findings.items() if v and k not in changed}
        counts = Counter(fams)
        over = [f for f in counts if not cap_ok(f, fams, relax=True) and f != 'brand']
        runs = [drawn[i][0]['id'] for i in range(n - 2) if fams[i] == fams[i + 1] == fams[i + 2] and fams[i] != 'brand']
        report = [f'# Director check — {self.plan.name} ({dt.datetime.now():%Y-%m-%d %H:%M})', '',
                  f'{n} shots · families after re-plan: ' + ', '.join(f'{k} {v} ({100 * v / n:.0f}%)' for k, v in counts.most_common()), '',
                  f'Re-planned ({len(changed)}):'] + [f'- {k} -> {alt}: {why}' for k, (alt, why) in changed.items()] + \
                 ['', f'Still failing ({len(left) + len(runs)}):'] + [f'- {k}: ' + '; '.join(f'{a}: {b}' for a, b in v) for k, v in left.items()] + \
                 [f'- 3 in a row from {x}' for x in runs] + \
                 ['', 'Warnings (D2: meaning beats caps):'] + [f'- cap: {f} {counts[f]} of {n}' for f in over]
        out = self.ep / 'renders' / 'audit' / f'director_{self.plan.stem}.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text('\n'.join(report) + '\n', encoding='utf-8')
        if fix and changed:
            self.write(changed)
        return changed, left, over, runs

    def write(self, changed):
        stamp = dt.date.today().isoformat()
        backup = self.ep / '_trash' / f'plans_before_d1_{stamp}'
        backup.mkdir(parents=True, exist_ok=True)
        if not (backup / self.plan.name).exists():
            shutil.copy2(self.plan, backup / self.plan.name)
        for r in self.rows:
            if r['id'] in changed:
                self.refamily(r, changed[r['id']][0])
        text = self.plan.read_text(encoding='utf-8')
        comments = [l for l in text.splitlines(True) if l.startswith('#')]
        body = ''.join(l for l in text.splitlines(True) if not l.startswith('#'))
        fields = next(csv.reader(io.StringIO(body)))
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        for r in self.rows:
            w.writerow({**r, 'start': f"{r['start']:.3f}", 'end': f"{r['end']:.3f}"})
        self.plan.write_text(''.join(comments) + buf.getvalue(), encoding='utf-8', newline='')
        q = self.ep / 'renders' / 'queue'
        q.mkdir(parents=True, exist_ok=True)
        if self.portrait:
            items = {re.search(r'(S\d)', self.plan.name).group(1): list(changed)}
        else:
            parts = json.loads((self.ep / 'data' / 'parts.json').read_text(encoding='utf-8'))
            beats = [r['beat'] for r in self.rows]
            items = {}
            for k, (lo, hi) in ((k, v) for k, v in parts.items() if re.fullmatch(r'\d\d', k)):
                first, last = beats.index(str(lo)), len(beats) - 1 - beats[::-1].index(str(hi))
                ids = [r['id'] for r in self.rows[first:last + 1] if r['id'] in changed]
                if ids:
                    items[f'part{k}'] = ids
        for item, ids in items.items():
            f = q / f'{item}.patch'
            old = f.read_text(encoding='utf-8').split() if f.exists() else []
            f.write_text('\n'.join(sorted(set(old) | set(ids))) + '\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--plan', default='script/shot_plan.csv')
    ap.add_argument('--shorts', action='store_true', help='every script/shorts_plan_S*.csv instead of --plan')
    ap.add_argument('--fix', action='store_true')
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    plans = sorted((ep / 'script').glob('shorts_plan_S[1-8].csv')) if a.shorts else [ep / a.plan]
    bad = 0
    for plan in plans:
        total = 0
        for _ in range(3 if a.fix else 1):   # a re-planned row is checked again as it is now drawn, until nothing changes
            changed, left, over, runs = Director(ep, plan, a.shorts or 'shorts_plan' in plan.name).run(a.fix)
            total += len(changed)
            if not changed:
                break
        bad += len(left) + len(runs)   # D2: caps are warnings; 3 in a row and the watermark rule still fail
        print(f'{ep.name} {plan.name}: re-planned {total}' + (' (written)' if a.fix and total else '') + f'; still failing {len(left)} rows, runs {len(runs)}; caps (warning) {over or "ok"}')
    return 1 if bad else 0


if __name__ == '__main__':
    assert same_figure(99, [98.8]) and same_figure(40000, [40000.0]) and not same_figure(10, [125]) and generic.norm('New York') in generic.norm('pixabay new york street')
    sys.exit(main())
