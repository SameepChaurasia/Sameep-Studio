#!/usr/bin/env python3
"""clip-ledger: repetition caps from docs/DOCUMENTARY.md §4 on a shot plan (before render) or a render spec (after).

  python tools/clip-ledger/clip_ledger.py <episode dir> [--plan script/shot_plan.csv] [--spec renders/build/part01_spec.json ...]
  python tools/clip-ledger/clip_ledger.py <episode dir> --shorts        (all shorts_plan_S*.csv + the across-Shorts rule)

Counting unit = asset_id (plan column; for a spec, the plan row's asset_id, else the clip's file stem).
Long: <= 5 uses, >= 90 s apart, weak/generic <= 2, reused footage (2nd use on) <= 30 % of runtime.
Short: <= 3 uses, >= 20 s apart, weak/generic <= 1. Across one episode's Shorts: an asset in <= 3 Shorts.
Prints every asset used more than once with its timestamps; exit 1 on any breach.
"""
import argparse
import csv
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

# Generic footage that adds little meaning on reuse (city skylines, offices, money hands, tickers, typing, crowds).
WEAK = re.compile(r'skyline|city|office|cubicle|money|rupee|cash|hands|typing|laptop|keyboard|ticker|trading_screen|crowd|traffic|abstract|generic|stock_market', re.I)
LONG = {'cap': 5, 'gap': 90.0, 'weak': 2}
SHORT = {'cap': 3, 'gap': 20.0, 'weak': 1}


def read_plan(path):
    text = ''.join(l for l in Path(path).read_text(encoding='utf-8').splitlines(True) if not l.startswith('#'))
    rows = list(csv.DictReader(io.StringIO(text)))
    for r in rows:
        r['start'], r['end'] = float(r['start']), float(r['end'])
    return rows


def uses_from_plan(rows):
    """asset_id -> [(start, end, is_footage)] in time order."""
    uses = defaultdict(list)
    for r in rows:
        aid = (r.get('asset_id') or '').strip()
        if aid:
            uses[aid].append((r['start'], r['end'], r['shot_family'] in ('FOOTAGE', 'ANIMATED PLATE')))
    return uses


def uses_from_specs(rows, specs):
    """The final: what was actually rendered. A clip shot counts by its source file, anything else by its plan row."""
    by_id = {r['id']: r for r in rows}
    uses = defaultdict(list)
    for spec in specs:
        spec = spec if isinstance(spec, dict) else json.loads(Path(spec).read_text(encoding='utf-8'))
        for s in spec['shots']:
            row = by_id.get(str(s.get('id', '')), {})
            src = (s.get('params') or {}).get('src', '')
            aid = (row.get('asset_id') or '').strip() if not src or row.get('shot_family') != 'FOOTAGE' else ''
            aid = aid or (re.sub(r'_x[\d.]+_h[\d.]+$', '', Path(src).stem) if src else s['template'] + ':' + str(s.get('id')))
            # plan times are absolute on the episode timeline (spec times restart at 0 in every part)
            a, b = (row['start'], row['end']) if row else (float(s['start']), float(s['end']))
            uses[aid].append((a, b, s['template'] == 'clip'))
    return uses


def check(uses, rules, runtime, label):
    errors, report = [], []
    reused = 0.0
    for aid, us in sorted(uses.items(), key=lambda kv: -len(kv[1])):
        us.sort()
        if len(us) > 1:
            report.append(f'  {aid}: {len(us)}x at ' + ', '.join(f'{a:.1f}s' for a, _, _ in us))
        if len(us) > rules['cap']:
            errors.append(f'{label} {aid}: {len(us)} uses > cap {rules["cap"]}')
        if WEAK.search(aid) and len(us) > rules['weak']:
            errors.append(f'{label} {aid}: weak/generic asset used {len(us)}x > {rules["weak"]}')
        for (a0, a1, _), (b0, _, _) in zip(us, us[1:]):
            if b0 - a0 < rules['gap']:
                errors.append(f'{label} {aid}: uses at {a0:.1f}s and {b0:.1f}s are {b0 - a0:.1f}s apart (< {rules["gap"]:.0f}s)'
                              + (' — back-to-back' if abs(b0 - a1) < 0.05 else ''))
        reused += sum(e - s for s, e, foot in us[1:] if foot)
    share = reused / runtime if runtime else 0
    return errors, report, share


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--plan', default='script/shot_plan.csv')
    ap.add_argument('--spec', action='append', default=[])
    ap.add_argument('--shorts', action='store_true')
    a = ap.parse_args()
    ep = Path(a.episode)
    errors = []
    if a.shorts:
        in_shorts = defaultdict(set)
        for plan in sorted((ep / 'script').glob('shorts_plan_S*.csv')):
            rows = read_plan(plan)
            label = plan.stem.split('_')[-1]
            uses = uses_from_plan(rows)
            e, rep, _ = check(uses, SHORT, rows[-1]['end'] if rows else 0, label)
            errors += e
            print(f'{label}: {len(rows)} shots, {len(uses)} assets' + ('\n' + '\n'.join(rep) if rep else ''))
            for aid in uses:
                if not aid.startswith(('ex', 'chart', 'kit', 'brand')):   # built scenes are unique per Short; only media counts
                    in_shorts[aid].add(label)
        errors += [f'{aid}: in {len(s)} Shorts ({", ".join(sorted(s))}) > 3' for aid, s in in_shorts.items() if len(s) > 3]
    else:
        rows = read_plan(ep / a.plan)
        uses = uses_from_specs(rows, [ep / s for s in a.spec]) if a.spec else uses_from_plan(rows)
        runtime = max(e for us in uses.values() for _, e, _ in us) - min(s for us in uses.values() for s, _, _ in us)
        errors, rep, share = check(uses, LONG, runtime, 'long')
        print(f'{len(uses)} assets over {runtime:.0f}s; reused footage {share:.1%} of runtime')
        print('\n'.join(rep))
        if share > 0.30:
            errors.append(f'reused footage {share:.1%} > 30% of runtime')
    print('\n'.join(['FAIL ' + e for e in errors]) or 'PASS clip-ledger')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
