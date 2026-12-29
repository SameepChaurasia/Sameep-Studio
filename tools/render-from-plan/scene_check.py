#!/usr/bin/env python3
"""scene_check (D2): validate a hand-written scenes file before a build — every plan row has a scene, no scene is left
over, and every `sync` word is spoken inside its shot (Whisper's spelling: '6 rupees 30' is "6rupees30", 'Adhar').

  python tools/render-from-plan/scene_check.py <episode dir> [--plan script/shot_plan.csv] [--words voice/words.json]

Exit 1 when anything is missing. It only validates; the scenes are written by hand (SCENE_PARAMS.md).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import render_from_plan as R  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--plan', default='script/shot_plan.csv')
    ap.add_argument('--words', default='voice/words.json')
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    rows = R.read_plan(ep / a.plan)
    words = R.Words(R.read_words(ep / a.words))
    scenes = json.loads((ep / 'script' / 'scenes' / (Path(a.plan).stem + '.json')).read_text(encoding='utf-8'))
    ids = {r['id'] for r in rows}
    bad = [f'no scene: {i}' for i in sorted(ids - set(scenes))] + [f'scene without a row: {i}' for i in sorted(set(scenes) - ids)]
    for r in rows:
        for key, cue in (scenes.get(r['id'], {}).get('sync') or {}).items():
            word = cue if isinstance(cue, str) else cue[0]
            if words.cue(word, r['start'] - 0.01, r['end']) is None:
                bad.append(f"{r['id']} {key}: {word!r} not spoken in: {' '.join(w['w'] for w in words.between(r['start'], r['end']))}")
    print('\n'.join(bad) or f'{len(rows)} scenes OK')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
