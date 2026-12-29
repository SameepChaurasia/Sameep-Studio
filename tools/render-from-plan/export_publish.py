#!/usr/bin/env python3
"""publish/captions.srt + chapters.txt + credits.txt for a rendered episode (no AI needed: the render queue runs it).

  python tools/render-from-plan/export_publish.py <episode dir>

captions.srt: the final voice's Whisper words in phrase captions (PLAYBOOK 5b, same breaks as the burned captions).
chapters.txt: script.md '## ' chapters at the time their first beat is spoken; YouTube rules checked (00:00 first, >= 3
chapters, each >= 10 s). credits.txt: photos (visuals/ASSETS.md), footage and SFX the plans use (library INDEX.md), music
beds (data/parts.json), and every source URL in claims.csv.
"""
import csv
import importlib.util
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
ACRONYMS = {'SEBI', 'US', 'UK', 'ED', 'CBI', 'SC', 'IPO', 'NYSE', 'ISP', 'HQ', 'DRI', 'IT', 'SBI', 'KFA', 'UB', 'RBI', 'CEO', 'CFO', 'PWC', 'OFCD', 'OFCDS', 'NRI', 'MCOCA', 'SIT', 'II', 'III', 'IV'}
STUDIO = HERE.parents[1]
spec = importlib.util.spec_from_file_location('rfp', HERE / 'render_from_plan.py')
rfp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rfp)


def srt_ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def plans(ep):
    out = []
    for p in [ep / 'script' / 'shot_plan.csv'] + sorted((ep / 'script').glob('shorts_plan_S*.csv')):
        out += rfp.read_plan(p)
    return out


def main():
    if len(sys.argv) < 2 or '--help' in sys.argv:
        sys.exit(__doc__)
    ep = Path(sys.argv[1]).resolve()
    pub = ep / 'publish'
    pub.mkdir(exist_ok=True)
    fixes = ep / 'data' / 'caption_fixes.json'
    if fixes.exists():
        rfp.CAPTION_FIXES.update(json.loads(fixes.read_text(encoding='utf-8')))
    words = [(w['w'], w['start'], w['end']) for w in rfp.read_words(ep / 'voice' / 'words.json')]
    # R2: the same sentence breaks and years as the burned captions (without them Whisper's overlapping chunk tails gave
    # 'value vanished in Acme days.' in the .srt while the video was right)
    rows = rfp.read_plan(ep / 'script' / 'shot_plan.csv')
    breaks = rfp.sentence_breaks([{'narration': r['narration_line'], 'endSec': r['end']} for r in rows])
    caps = rfp.caption_phrases(words, breaks=breaks, years=rfp.script_years(r['narration_line'] for r in rows))
    (pub / 'captions.srt').write_text(''.join(f'{i}\n{srt_ts(s)} --> {srt_ts(e)}\n' + '\n'.join(rfp.two_lines(text)) + '\n\n'
                                              for i, (s, e, text) in enumerate(caps, 1)), encoding='utf-8')

    # chapters: the first plan row of each script chapter
    first = {}
    for r in rows:
        first.setdefault(r['beat'], r['start'])
    chapters, title = [], None
    for line in (ep / 'script' / 'script.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('## '):
            title = re.sub(r'\s*\(.*?\)\s*$', '', line[3:]).strip()
            title = re.sub(r'^(ACT|CHAPTER|PART)\s+\w+\s*[—:-]\s*', '', title, flags=re.I)
            if title.isupper():   # sentence-style title case that keeps acronyms (SEBI, US, ED) and apostrophes
                title = ' '.join(w if w.strip('&:,$.') in ACRONYMS or re.match(r'^[\d$₹]', w) else w[:1] + w[1:].lower() for w in title.split())
        m = re.match(r'\s*\[(\d+[a-z]?)\]\s*\[TONE', line)
        if m and title and m.group(1) in first:
            chapters.append((first[m.group(1)], title))
            title = None
    chapters.sort()
    chapters[0] = (0.0, 'Cold Open' if re.match(r'hook', chapters[0][1], re.I) else chapters[0][1])
    keep = [chapters[0]]
    for t, name in chapters[1:]:   # YouTube: every chapter >= 10 s
        if t - keep[-1][0] >= 10:
            keep.append((t, name))
    ok = len(keep) >= 3
    (pub / 'chapters.txt').write_text(''.join(f'{int(t // 60):02d}:{int(t % 60):02d} {name}\n' for t, name in keep), encoding='utf-8')

    # credits
    used = ' '.join(r['asset_paths_and_data'] + ' ' + r.get('sfx', '') for r in plans(ep))
    lines = ['PHOTOS']
    assets = (ep / 'visuals' / 'ASSETS.md').read_text(encoding='utf-8') if (ep / 'visuals' / 'ASSETS.md').exists() else ''
    for name, slug, lic, author, url in re.findall(r'^\| ([^|`]+?) \| `(\w+)` \| FOUND[^|]*\| ([^|]+?) \| ([^|]+?) \| (\S+) ', assets, re.M):
        if f'{slug}.png' in used:
            lines.append(f'{name.strip()}: {author.strip()} · {lic.strip()} · {url.strip()}')
    lines.append('\nFOOTAGE AND SOUND EFFECTS')
    for line in (lib.read_text(encoding='utf-8') if (lib := STUDIO / 'library' / 'assets' / 'INDEX.md').exists() else '').splitlines():
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) >= 7 and cells[0].startswith('library/') and cells[0] in used:
            lines.append(f'{Path(cells[0]).name}: {cells[5]} · {cells[4]} · {cells[2]} · {cells[3]}')
    lines.append('\nMUSIC\nWrite here where your music comes from and its licence.')
    claims = ep / 'script' / 'claims.csv'
    urls = sorted({u.strip() for r in csv.DictReader(io.StringIO(claims.read_text(encoding='utf-8') if claims.exists() else '')) for u in (r.get('source_url') or '').split(';')
                   if u.strip().startswith('http')}) if claims.exists() else []
    lines.append('\nSOURCES\n' + '\n'.join(urls))
    (pub / 'credits.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'captions.srt {len(caps)} · chapters.txt {len(keep)} ({"OK" if ok else "FAIL: under 3 chapters"}) · credits.txt {len(lines)} lines, {len(urls)} sources')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
