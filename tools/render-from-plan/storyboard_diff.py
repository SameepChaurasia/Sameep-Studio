#!/usr/bin/env python3
"""D1 STEP 4: what each beat's rows draw now vs what the episode's STORYBOARD.md asks for.

  python storyboard_diff.py <episode dir> [--plan script/shot_plan.csv]   -> renders/audit/storyboard_diff.md, prints a summary

STORYBOARD.md beats are '### B6–B7 @0:56 · title · `timeline_3d` → `map_fly`' headers; the templates in backticks, in
order, are the beat's scenes. A row matches when the template it draws now is one of its beat's templates.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import director  # noqa: E402

HEAD = re.compile(r'^###\s+B([\w]+)(?:\s*[–-]\s*B?([\w]+))?\s+@[\d:]+\s+·\s+(.*)$')


def beats_of(storyboard):
    """[(first beat, last beat, [templates], header line)] in storyboard order."""
    out = []
    for line in storyboard.read_text(encoding='utf-8').splitlines():
        m = HEAD.match(line)
        if m:
            out.append((m.group(1), m.group(2) or m.group(1), re.findall(r'`([a-z_0-9]+)`', m.group(3)), line.strip()))
    return out


def main():
    ep = Path(sys.argv[1]).resolve()
    plan = ep / (sys.argv[sys.argv.index('--plan') + 1] if '--plan' in sys.argv else 'script/shot_plan.csv')
    d = director.Director(ep, plan, 'shorts_plan' in plan.name)
    order = []
    for r in d.rows:
        if r['beat'] not in order:
            order.append(r['beat'])
    want = {}
    for a, b, tpls, line in beats_of(ep / 'STORYBOARD.md'):
        if a in order and b in order:
            for beat in order[order.index(a):order.index(b) + 1]:
                want[beat] = (tpls, line)
    lines, ok, bad, free = [f'# Storyboard diff — {ep.name} {plan.name}', ''], 0, 0, 0
    for r in d.rows:
        tpl, _ = d.draw(r)
        tpls = want.get(r['beat'], ([], ''))[0]
        if not tpls:
            free += 1
            continue
        hit = tpl in tpls or (tpl == 'figure_card' and any(t in ('figure_card', 'counter', 'ledger') for t in tpls))
        ok += hit
        bad += not hit
        if not hit:
            lines.append(f"- {r['id']} beat {r['beat']}: draws {tpl}, storyboard {' → '.join(tpls)} | {r['narration_line'][:70]}")
    lines.insert(2, f'{ok} rows match · {bad} differ · {free} in beats the storyboard leaves free')
    out = ep / 'renders' / 'audit' / 'storyboard_diff.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(lines[2])
    return 0


if __name__ == '__main__':
    sys.exit(main())
