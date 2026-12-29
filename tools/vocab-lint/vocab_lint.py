#!/usr/bin/env python3
"""vocab-lint: docs/DOCUMENTARY.md §2 on a script — banned vague words, sentences over 20 words, a finance term used
before it is defined, more than 3 beats in a row with one tone.

  python tools/vocab-lint/vocab_lint.py <script.md|shorts.md> [--max-words 20]

Narration = the `- **NARRATION:**` lines (an earlier film style) or the plain paragraphs under a `[N] [TONE: x]` line (an earlier film style).
A term counts as defined when its first sentence (or the next one) carries a definition cue (" — ", "means", "is a",
"which is", "think of", "like a", a bracket), or a `- **DEFINE:** term — definition` line (an on-screen definition card, no
re-voice) at or before the beat that first uses it. Exit 1 on any finding.
"""
import argparse
import re
import sys
from pathlib import Path

BANNED = ['huge', 'massive', 'very', 'really', 'a lot', 'things', 'stuff', 'basically', 'actually', 'incredible', 'amazing',
          'game-changer', 'game changer', 'journey', 'iconic', 'legendary', "in today's world", 'little did they know']
TERMS = ['promoter', 'pledge', 'market cap', 'market capitalisation', 'CASA', 'IPO', 'ADR', 'NPA', 'debenture', 'OFCD',
         'short seller', 'FPO', 'forensic audit', 'related party', 'shell compan', 'escrow', 'insolvency', 'wilful defaulter',
         'stamp paper', 'look-out circular', 'extradition', 'contempt']
DEFINED = re.compile(r' — | - |\bmeans?\b|\bis an? \b|\bwhich is\b|\bthat is\b|\bthink of\b|\blike an? \b|\bin other words\b|\bcalled\b|\(', re.I)
FIELD = re.compile(r'^\s*(?:-\s*)?\**(VISUAL|ON-SCREEN|DATA|SFX|MUSIC|NOTE|SOURCE|DEFINE)S?\**\s*:', re.I)


def narration(text):
    """[(beat, tone, sentence)] in script order."""
    out, beat, tone = [], None, None
    for line in text.splitlines():
        m = re.match(r'\s*\[(\d+(?:\.\d+)?)\]\s*\[TONE:\s*([\w-]+)\]', line)
        if m:
            beat, tone = m.group(1), m.group(2).lower()
            continue
        if line.startswith(('#', '---', '|', '>')) or FIELD.match(line) or not line.strip() or beat is None:
            continue
        line = re.sub(r'^\s*-\s*\*\*NARRATION:\*\*', '', line)
        line = re.sub(r'\[pause[^\]]*\]|\[energy[^\]]*\]|\*', '', line).strip()
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z₹"\'0-9])', line):
            if s:
                out.append((beat, tone, s))
    return out


def cards(text):
    """[(beat, definition)] of the `DEFINE:` lines: on-screen definition cards."""
    out, beat = [], None
    for line in text.splitlines():
        m = re.match(r'\s*\[(\d+(?:\.\d+)?)\]\s*\[TONE:', line)
        if m:
            beat = m.group(1)
        d = re.match(r'^\s*(?:-\s*)?\**DEFINE\**\s*:\**\s*(.+)', line, re.I)
        if d and beat is not None:
            out.append((beat, d.group(1)))
    return out


def lint(text, max_words):
    sents = narration(text)
    defs = cards(text)
    errors = []
    for beat, _, s in sents:
        low = ' ' + s.lower() + ' '
        for w in BANNED:
            if re.search(r'(?<![\w-])' + re.escape(w) + r'(?![\w-])', low):
                errors.append(f'beat {beat}: banned word "{w}": {s[:80]}')
        n = len(s.split())
        if n > max_words:
            errors.append(f'beat {beat}: {n} words > {max_words}: {s[:80]}')
    for term in TERMS:
        hit = next((i for i, (_, _, s) in enumerate(sents) if re.search(r'\b' + re.escape(term), s, re.I if term.islower() else 0)), None)
        on_card = hit is not None and any(re.search(r'\b' + re.escape(term), d, re.I) and DEFINED.search(d) and float(b) <= float(sents[hit][0]) for b, d in defs)
        if hit is not None and not on_card and not any(DEFINED.search(s) for _, _, s in sents[hit:hit + 2]):
            errors.append(f'beat {sents[hit][0]}: "{term}" used before it is defined: {sents[hit][2][:80]}')
    tones, run = [], 0
    for beat, tone, _ in sents:
        if not tones or tones[-1][0] != beat:
            tones.append((beat, tone))
    for (b0, t0), (b1, t1) in zip(tones, tones[1:]):
        run = run + 1 if t1 == t0 else 0
        if run == 3:
            errors.append(f'beat {b1}: 4 beats in a row with tone "{t1}"')
    return sents, errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('script')
    ap.add_argument('--max-words', type=int, default=20)
    a = ap.parse_args()
    sents, errors = lint(Path(a.script).read_text(encoding='utf-8'), a.max_words)
    print(f'{Path(a.script).name}: {len(sents)} sentences')
    print('\n'.join('FAIL ' + e for e in errors) or 'PASS vocab-lint')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
