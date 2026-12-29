#!/usr/bin/env python3
"""data/parts.json for an episode: the long plan split into parts of ~2.5-4.5 min at chapter breaks (script.md '## '
headings), each with a beatless music bed chosen by the part's dominant tone (soft sustained beds only,
ducked 18 dB; never bd_dark_pulse / bd_reveal_hit / bd_string_tension).

  python tools/render-from-plan/parts_from_plan.py <episode dir> [--force]
"""
import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

FOLDER = 'library/music'
BED = {   # tone -> bed (your beds in library/music); the last part always resolves
    'tense': 'mood_tense_drone_1.wav', 'urgent': 'mood_tense_drone_1.wav', 'grave': 'ambient_slate_1.wav',
    'calm-explainer': 'ambient_warm_1.wav', 'warm': 'mood_warm_1970s_piano_1.wav', 'wry': 'ambient_warm_2.wav',
    'awe': 'mood_confident_growth_1.wav', 'triumphant': 'mood_confident_growth_1.wav'}
LAST = 'mood_reflective_ending_1.wav'
SHORTS = 'ambient_slate_2.wav'


def existing(name):
    """The bed for a tone when you have it, else the first one in library/music."""
    folder = Path(__file__).resolve().parents[2] / FOLDER
    return name if (folder / name).is_file() else next((f.name for f in sorted(folder.glob('*.wav'))), name)



def chapters(script):
    """beat id -> chapter number, beat id -> tone."""
    chap, tone, n = {}, {}, 0
    for line in script.splitlines():
        if line.startswith('## '):
            n += 1
        m = re.match(r'\s*\[(\d+[a-z]?)\]\s*\[TONE:\s*([\w-]+)\]', line)
        if m:
            chap[m.group(1)], tone[m.group(1)] = n, m.group(2).lower()
    return chap, tone


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    ep = Path(a.episode)
    out = ep / 'data' / 'parts.json'
    if out.exists() and not a.force:
        print(f'{out} exists (use --force)')
        return 0
    text = ''.join(l for l in (ep / 'script' / 'shot_plan.csv').read_text(encoding='utf-8').splitlines(True) if not l.startswith('#'))
    rows = list(csv.DictReader(io.StringIO(text)))
    chap, tone = chapters((ep / 'script' / 'script.md').read_text(encoding='utf-8'))
    beats = list(dict.fromkeys(r['beat'] for r in rows))
    span = {b: (min(float(r['start']) for r in rows if r['beat'] == b), max(float(r['end']) for r in rows if r['beat'] == b)) for b in beats}
    parts, cur = [], []
    for i, b in enumerate(beats):
        cur.append(b)
        length = span[cur[-1]][1] - span[cur[0]][0]
        nxt = beats[i + 1] if i + 1 < len(beats) else None
        chapter_break = nxt is not None and chap.get(nxt, 0) != chap.get(b, 0)
        if nxt is None or (length >= 150 and chapter_break) or length >= 270:
            parts.append(cur)
            cur = []
    if len(parts) > 1 and span[parts[-1][-1]][1] - span[parts[-1][0]][0] < 90:   # a short tail joins the part before
        parts[-2] += parts.pop()
    data = {'_doc': 'C1 parts_from_plan.py: long-video parts as [first beat, last beat] in plan order; render_from_plan.py --part NN. '
                    'Music: beatless beds ducked 18 dB .'}
    music = {'folder': FOLDER, 'duck': 18, 'shorts': {f'S{n}': existing(SHORTS) for n in range(1, 9)}}
    for k, p in enumerate(parts, 1):
        key = f'{k:02d}'
        data[key] = [p[0], p[-1]]
        mood = Counter(tone.get(b, 'calm-explainer') for b in p).most_common(1)[0][0]
        music[key] = existing(LAST) if k == len(parts) else existing(BED.get(mood, 'ambient_warm_1.wav'))
    data['music'] = music
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding='utf-8')
    print(out.name, ' '.join(f"{k}:{data[k][0]}-{data[k][1]} ({span[data[k][1]][1] - span[data[k][0]][0]:.0f}s)" for k in data if re.fullmatch(r'\d\d', k)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
