#!/usr/bin/env python3
"""Watermark / logo / "AI" text check, once per library clip (D1: the "Meta AI" mark on an earlier film's falling-notes clip).

  python watermark_scan.py [plan.csv ...]     (default: every plan)

Three frames per clip (10 / 50 / 90 %) go through Windows' built-in OCR (ocr.ps1); any stock-site mark, URL, copyright
sign or the word AI flags the clip. The verdict is cached in library/assets/INDEX.md (the clip's tags cell gets
"· ocr: clean" or "· ocr: WATERMARK <text>"), so each clip is read once; flagged clips leave the pick list
(render_from_plan treats them as a bad asset -> family fallback, director.py fails the row).
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
STUDIO = HERE.parents[1]
INDEX = STUDIO / 'library' / 'assets' / 'INDEX.md'
MARK = re.compile(r'\b(meta\s?a[il1]|made with a[il1]|a[il1][\s-]generated|generated|shutterstock|getty|istock|pond5|storyblocks|adobe\s?stock|depositphotos|dreamstime|'
                  r'alamy|123rf|envato|videoblocks|vecteezy|freepik|watermark|sora|runway|pika|kling|veo|midjourney|preview)\b|www\.|\.com\b|©|\(c\)', re.I)
AI_WORD = re.compile(r'(?<![A-Za-z])A[Il1](?![A-Za-z])')   # a lone "AI" (OCR reads it as Al / A1)


def status():
    """{clip path (as in INDEX): 'clean' | 'WATERMARK …'} for every clip already read."""
    out = {}
    for line in INDEX.read_text(encoding='utf-8').splitlines() if INDEX.exists() else []:
        m = re.match(r'\| (library/\S+\.(?:mp4|mov|webm)) \|.*· ocr: ([^|·]+?)(?: · chroma ok)? \|', line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def flagged(path):
    """The cached watermark text of a clip (any path form), or ''."""
    rel = str(Path(path).resolve()).replace('\\', '/')
    for k, v in status().items():
        if rel.endswith(k) and v.startswith('WATERMARK'):
            return v
    return ''


def green_share(clip, dur):
    """Share of chroma-key green pixels over 3 frames (a raw green-screen clip: D1 an episode, S009 robot, S087 coins)."""
    import numpy as np
    shares = []
    for f in (0.1, 0.5, 0.9):
        raw = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', f'{dur * f:.2f}', '-i', str(clip), '-frames:v', '1', '-vf', 'scale=160:90',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == 160 * 90 * 3:
            a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(int)
            shares.append(float(((a[:, 1] > 120) & (a[:, 1] > a[:, 0] + 60) & (a[:, 1] > a[:, 2] + 60)).mean()))
    return max(shares, default=0.0)


def chroma_pass(clips, lines):
    """Clips already read clean by OCR get the green-screen test once ('· chroma ok' marks it done)."""
    flagged_now = []
    for i, line in enumerate(lines):
        m = re.match(r'\| (library/\S+) \|', line)
        if not m or m.group(1) not in clips or '· ocr: clean' not in line or '· chroma ok' in line or not (STUDIO / m.group(1)).exists():
            continue
        clip = STUDIO / m.group(1)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(clip)], capture_output=True, text=True).stdout or 0)
        g = green_share(clip, dur)
        lines[i] = line.replace('· ocr: clean', f"· ocr: WATERMARK 'green screen {g:.0%}'" if g > 0.25 else '· ocr: clean · chroma ok')
        if g > 0.25:
            flagged_now.append(m.group(1))
            print(f'WATERMARK green screen {g:.0%}  {m.group(1)}', flush=True)
    return flagged_now


def read(clip):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(clip)], capture_output=True, text=True).stdout or 0)
    with tempfile.TemporaryDirectory() as tmp:
        pngs = []
        for k, f in enumerate((0.1, 0.5, 0.9)):
            png = Path(tmp) / f'f{k}.png'
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{dur * f:.2f}', '-i', str(clip), '-frames:v', '1', '-vf', 'scale=1920:-2', str(png)], capture_output=True)
            if png.exists():
                pngs.append(str(png))
        if not pngs:
            return ''
        out = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(HERE / 'ocr.ps1')] + pngs, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    return ' '.join(l.split('\t', 1)[1] for l in out.splitlines() if '\t' in l)


def verdict(text):
    hit = MARK.search(text) or AI_WORD.search(text)
    return f'WATERMARK {hit.group(0).strip()!r}' if hit else 'clean'


def main():
    plans = [Path(p) for p in sys.argv[1:]] or sorted((STUDIO / 'channels').glob('*/documentaries/*/script/*plan*.csv'))
    clips = sorted({m for p in plans for m in re.findall(r'(library/[^\s|,"]+?\.(?:mp4|mov|webm))', p.read_text(encoding='utf-8'))})
    known = status()
    lines = INDEX.read_text(encoding='utf-8').split('\n')
    flagged_now = []
    for clip in clips:
        if clip in known or not (STUDIO / clip).exists():
            continue
        v = verdict(read(STUDIO / clip))
        for i, line in enumerate(lines):
            if line.startswith(f'| {clip} |'):
                cells = line.split(' | ')
                cells[-2] = cells[-2] + f' · ocr: {v}'   # the tags cell (second to last before the date)
                lines[i] = ' | '.join(cells)
                break
        if v != 'clean':
            flagged_now.append((clip, v))
        print(f'{v:<28} {clip}', flush=True)
    flagged_now += chroma_pass(set(clips), lines)
    INDEX.write_text('\n'.join(lines), encoding='utf-8')
    print(f'{len(clips)} clips in plans, {len(flagged_now)} newly flagged')
    return 0


if __name__ == '__main__':
    assert verdict('O Meta Al') != 'clean' and verdict('000@0 1000') == 'clean' and verdict('Rs 2000 GOVERNOR') == 'clean'
    sys.exit(main())
