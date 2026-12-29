#!/usr/bin/env python3
"""plan_resync (D2): re-time a shot plan to the voice's current Whisper words, and cut rows at hand-chosen words.

  python tools/render-from-plan/plan_resync.py <episode dir> [--plan script/shot_plan.csv] [--words voice/words.json]
         [--voice voice/narration_final.wav] [--splits script/scenes/splits.json] [--write]

Each row starts at the Whisper start of its first narration word (the plan's words aligned to the voice's words as one
sequence); a row ends where the next starts, the last row at the end of the voice. splits.json
{"<row id>": ["<phrase>", ...]} cuts that row where each phrase begins: the new rows are <id>b, <id>c … with the row's
other fields copied (the shot itself is written in script/scenes/). "_merge": [[id, next id, ...]] first joins rows
under 2.5 s into one (the first id). Timing only: it never chooses a picture.
Without --write it reports rows that moved, the shot lengths and the average; --write backs the plan up to
<ep>/_trash/plans_before_d2/ first.
"""
import argparse
import csv
import difflib
import io
import json
import re
import shutil
import statistics
import subprocess
from pathlib import Path


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def merge_rows(rows, merges):
    """[[first id, next id, ...]] -> one row under the first id with the lines joined (a row under 2.5 s joins its neighbour)."""
    groups, gone, out = {g[0]: g for g in merges}, set(), []
    for r in rows:
        if r['id'] in gone:
            continue
        g = groups.get(r['id'], [r['id']])
        out.append({**r, 'narration_line': ' '.join(x['narration_line'] for x in rows if x['id'] in g)})
        gone |= set(g[1:])
    return out


def split_rows(rows, splits):
    out, done = [], {r['id'] for r in rows}
    for r in rows:
        cuts = [] if r['id'] + 'b' in done else splits.get(r['id'], [])   # already cut by an earlier run
        line, pieces = r['narration_line'], []
        for phrase in cuts:
            at = line.lower().find(phrase.lower())
            if at <= 0:
                raise SystemExit(f"{r['id']}: split phrase {phrase!r} is not inside its line {line!r}")
            pieces.append(line[:at].strip())
            line = line[at:]
        pieces.append(line.strip())
        for k, text in enumerate(pieces):
            out.append({**r, 'id': r['id'] + ('' if k == 0 else 'bcdefg'[k - 1]), 'narration_line': text,
                        'first_word': text.split()[0] if text else r['first_word']})
    return out


def retime(rows, words, voice_end):
    toks, owner = [], []
    for i, r in enumerate(rows):
        for x in [] if re.fullmatch(r'\[.*\]', r['narration_line'].strip()) else r['narration_line'].split():   # '[END CARD]' is not spoken
            if norm(x):
                toks.append(norm(x))
                owner.append(i)
    sm = difflib.SequenceMatcher(None, toks, [norm(w['raw']) for w in words], autojunk=False)
    match = {a + k: b + k for a, b, size in sm.get_matching_blocks() for k in range(size)}
    starts = []
    for i in range(len(rows)):
        mine = [k for k, o in enumerate(owner) if o == i]
        hit = next((k for k in mine if k in match), None)
        if not mine and i:   # a silent row ('[END CARD]'): it starts when the previous row's last word ends
            said = [match[k] for k, o in enumerate(owner) if o == i - 1 and k in match]
            starts.append(max(starts[-1] + 0.5, words[said[-1]]['end'] + 0.05) if said else starts[-1] + 0.5)
            continue
        if hit is None:
            raise SystemExit(f"{rows[i]['id']}: none of its words are in the voice: {rows[i]['narration_line']!r}")
        j = max(0, match[hit] - (hit - mine[0]))   # words before the first matched one are assumed one-to-one
        starts.append(0.0 if i == 0 else words[j]['start'])
    silent_tail = not any(o == len(rows) - 1 for o in owner)   # a Short's end card plays after the voice, for its own length
    if silent_tail:
        starts[-1] = voice_end
    for i, r in enumerate(rows):
        end = starts[i + 1] if i + 1 < len(rows) else voice_end + (float(r['dur']) if silent_tail else 0)
        if end <= starts[i]:
            raise SystemExit(f"{r['id']}: re-timed to {starts[i]:.2f}-{end:.2f} s (alignment out of order)")
        r['start'], r['end'], r['dur'] = f'{starts[i]:.3f}', f'{end:.3f}', f'{end - starts[i]:.3f}'
    return sm.ratio()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--plan', default='script/shot_plan.csv')
    ap.add_argument('--words', default='voice/words.json')
    ap.add_argument('--voice', default='voice/narration_final.wav')
    ap.add_argument('--splits', default='script/scenes/splits.json')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    plan = ep / a.plan
    text = plan.read_text(encoding='utf-8')
    comments = [l for l in text.splitlines(True) if l.startswith('#')]
    body = ''.join(l for l in text.splitlines(True) if not l.startswith('#'))
    fields = next(csv.reader(io.StringIO(body)))
    rows = list(csv.DictReader(io.StringIO(body)))
    old = {r['id']: float(r['start']) for r in rows}
    splits_file = ep / a.splits
    splits = json.loads(splits_file.read_text(encoding='utf-8')) if splits_file.exists() else {}
    rows = split_rows(merge_rows(rows, splits.get('_merge', [])), {k: v for k, v in splits.items() if not k.startswith('_')})
    data = json.loads((ep / a.words).read_text(encoding='utf-8'))
    words = [w for w in (data if isinstance(data, list) else [x for s in data['segments'] for x in s['words']]) if norm(w.get('raw', w['word']))]
    for w in words:
        w.setdefault('raw', w['word'])
    voice_end = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(ep / a.voice)],
                                     capture_output=True, text=True, check=True).stdout)
    ratio = retime(rows, words, voice_end)
    moved = [(r['id'], old[r['id']], float(r['start'])) for r in rows if r['id'] in old and abs(old[r['id']] - float(r['start'])) > 0.35]
    durs = [float(r['dur']) for r in rows]
    print(f"{plan.name}: {len(rows)} rows (+{len(rows) - len(old)} split), word match {ratio:.3f}, {len(moved)} moved > 0.35 s; "
          f"avg {statistics.mean(durs):.2f} s, min {min(durs):.2f}, max {max(durs):.2f}")
    for r in rows:
        if not 2.5 <= float(r['dur']) <= 7.0:
            print(f"  {r['id']} {float(r['dur']):.2f} s: {r['narration_line'][:90]}")
    if a.write:
        backup = ep / '_trash' / 'plans_before_d2'
        backup.mkdir(parents=True, exist_ok=True)
        if not (backup / plan.name).exists():
            shutil.copy2(plan, backup / plan.name)
        buf = io.StringIO()
        wr = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n', extrasaction='ignore')
        wr.writeheader()
        wr.writerows(rows)
        plan.write_text(''.join(comments) + buf.getvalue(), encoding='utf-8', newline='')
        print(f'  written (backup in {backup})')


if __name__ == '__main__':
    assert [r['narration_line'] for r in split_rows([{'id': 'S1', 'narration_line': 'One two. Three four.', 'first_word': 'One'}], {'S1': ['Three']})] == ['One two.', 'Three four.']
    assert [r['narration_line'] for r in merge_rows([{'id': 'a', 'narration_line': 'x'}, {'id': 'b', 'narration_line': 'y'}], [['a', 'b']])] == ['x y']
    main()
