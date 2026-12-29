#!/usr/bin/env python3
"""timing-audit: docs/DOCUMENTARY.md §3 on a shot plan — nothing flashes past.

  python tools/timing-audit/timing_audit.py <plan.csv> [--short]

Fails: a shot under its family minimum (long 2.5 s; data 4 s; photo card 3 s; document 3.5 s. Shorts 1.5 s in the
first 15 s, 2.0 s after, data 3 s); on-screen text whose hold after the entrance is under 1.0 s + 0.3 s/word;
an entrance (first [a-b s] span of the motion line) under 0.4 s. The final 2.0 s end card of a Short is exempt.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'clip-ledger'))
from clip_ledger import read_plan  # noqa: E402

DATA = {'3D DATA', 'DATA', 'CHART'}


def minimum(fam, start, short):
    if short:
        return 3.0 if fam in DATA else (1.5 if start < 15 else 2.0)
    return {'PHOTO CARD': 3.0, 'DOCUMENT': 3.5}.get(fam, 4.0 if fam in DATA else 2.5)


def entrance(motion):
    m = re.search(r'\[(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)s\]', motion or '')
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.75)


def audit(rows, short):
    errors = []
    for r in rows:
        dur, fam = r['end'] - r['start'], r['shot_family']
        if short and r is rows[-1] and 'end card' in (r.get('meaning', '') + r.get('narration_line', '')).lower():
            continue
        need = minimum(fam, r['start'], short)
        if dur < need - 0.01:
            errors.append(f"{r['id']} {fam}: {dur:.2f}s < min {need}s")
        # footage: the motion span is the clip itself; its headline is a lower third that lands in 0.6 s
        e0, e1 = (0.0, 0.6) if fam in ('FOOTAGE', 'ANIMATED PLATE') else entrance(r.get('motion'))
        if e1 - e0 < 0.4:
            errors.append(f"{r['id']}: entrance {e1 - e0:.2f}s < 0.4s")
        words = len(re.findall(r"[\w₹%$.,'-]+", r.get('on_screen_headline') or ''))
        if words:
            # a Short's hook is on frame 1 and the renderer holds it over the opening shots until it has been read
            hold = rows[-1]['end'] - r['start'] if short and r is rows[0] else dur - e1
            need_hold = 1.0 + 0.3 * words
            if hold < need_hold - 0.01:
                errors.append(f"{r['id']}: text '{r['on_screen_headline'][:40]}' holds {hold:.2f}s < {need_hold:.1f}s ({words} words)")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('plan')
    ap.add_argument('--short', action='store_true')
    a = ap.parse_args()
    short = a.short or 'shorts_plan' in Path(a.plan).name
    rows = read_plan(a.plan)
    errors = audit(rows, short)
    print(f'{Path(a.plan).name}: {len(rows)} shots')
    print('\n'.join('FAIL ' + e for e in errors) or 'PASS timing-audit')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
