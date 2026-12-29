#!/usr/bin/env python3
"""caption-diff (R2): every caption line against the locked script, word by word.

  python tools/caption-diff/caption_diff.py <EP_DIR> [--items part01,S1,...] [--srt]

For each built item (renders/build/<item>_cues.json + _spec.json, written by render_from_plan.py) the captions are rebuilt
exactly as they are burned in (long parts: phrase captions with the script's sentence breaks; Shorts: the page's word
groups) and compared with the LOCKED script: the NARRATION lines of script/script.md (long parts; each part is matched
inside the whole script) or of its '## S<n>' section in script/shorts.md. --srt checks publish/captions.srt against the
whole script.md. (The plan's narration lines and narration.txt carry Whisper / TTS spellings, so they are not the reference.) Case, punctuation and number formats are ignored ('₹7,136' = '7136', 'seven' = '7',
'%' = 'percent'), so what is left is a real difference: a wrong, missing, extra or reordered word.
Writes renders/audit/caption_diff.md; exit 1 when any difference is found.
Fix a difference in the word file (voice/words.json, voice/shorts/words/S<n>.json) or, for a Whisper spelling that recurs,
in data/caption_fixes.json; then rebuild / re-export and run this again.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

RFP = Path(__file__).resolve().parents[1] / 'render-from-plan'
sys.path.insert(0, str(RFP))
import render_from_plan as rfp  # noqa: E402

NUM_WORDS = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen '
                                               'sixteen seventeen eighteen nineteen twenty'.split())}
NUM_WORDS.update({w: str(10 * i) for i, w in enumerate('thirty forty fifty sixty seventy eighty ninety'.split(), 3)})


def norm(text):
    """Text -> comparable tokens: lower case, no punctuation, numbers as bare digits."""
    text = text.replace('%', ' percent ').replace('₹', ' ').replace('$', ' ').replace('Rs.', ' ').replace('—', ' ').replace('–', ' ').replace('&', ' and ')
    text = re.sub(r'(?<=\d),(?=\d)', '', text)
    out = []
    for w in re.split(r'[\s/-]+', text.lower()):
        w = re.sub(r"[^\w.]|_", '', w.replace('’', "'")).strip('.')
        if w in ('rs', '', 'rupee', 'rupees', 'dollar', 'dollars'):   # the brand money format moves the unit into ₹ / $
            continue
        if re.fullmatch(r'(?:[a-z]\.)+[a-z]?', w):   # initials: 'A.S.' / 't.n'
            w = w.replace('.', '')
        out.append(NUM_WORDS.get(w, w))
    # the script spells acronyms for the voice ('S-E-C', 'I-L-and-F-S'): a run of single letters is one word again
    joined = []
    for w in out:
        if len(w) == 1 and w.isalpha() and joined and joined[-1][1]:
            joined[-1] = (joined[-1][0] + w, True)
        else:
            joined.append((w, len(w) == 1 and w.isalpha()))
    return [w for w, _ in joined]


def diff(caption_tokens, script_text, part=False):
    """caption_tokens: [(text, start)] in caption order -> [(time, caption words, script words, context)] per difference."""
    cap = [(n, t, raw) for raw, t in caption_tokens for n in norm(raw)]
    ref = norm(script_text)
    sm = difflib.SequenceMatcher(None, [c[0] for c in cap], ref, autojunk=False)
    ops = sm.get_opcodes()
    if part:   # a part covers a stretch of the whole script: the script before and after it is not a difference
        while ops and ops[0][0] == 'insert':
            ops = ops[1:]
        while ops and ops[-1][0] == 'insert':
            ops = ops[:-1]
    out = []
    for op, a, b, c, d in ops:
        if op == 'equal':
            continue
        t = cap[min(a, len(cap) - 1)][1] if cap else 0.0
        context = ' '.join(dict.fromkeys(x[2] for x in cap[max(0, a - 3):b + 3]))
        out.append((t, ' '.join(x[0] for x in cap[a:b]) or '(nothing)', ' '.join(ref[c:d]) or '(nothing)', context))
    return out


def locked_script(ep, short=None):
    """The NARRATION lines of script/script.md, or of '## S<n>' in script/shorts.md, without *emphasis* or [marks]."""
    text = (ep / 'script' / ('shorts.md' if short else 'script.md')).read_text(encoding='utf-8')
    if short:
        text = re.split(rf"^## {short}(?![0-9]).*$", text, flags=re.M)[1]
        text = re.split(r'^## S\d', text, flags=re.M)[0]
    lines = re.findall(r'^\s*-\s*\*\*NARRATION:\*\*\s*(.+)$', text, flags=re.M)
    return ' '.join(re.sub(r'\[[^\]]*\]|\*', '', x) for x in lines)


def item_captions(build, name):
    """[(caption text, start s)] for one built item, exactly as burned."""
    cues = json.loads((build / f'{name}_cues.json').read_text(encoding='utf-8'))
    if name.startswith('S'):
        spec = json.loads((build / f'{name}_spec.json').read_text(encoding='utf-8'))
        words = spec.get('captions') or []
        return [(w['w'], w['start']) for w in words], cues
    years = rfp.script_years(c['narration'] for c in cues['shots'])
    caps = rfp.caption_phrases(cues['words'], breaks=cues.get('breaks', ()), years=years)
    return [(text, s) for s, e, text in caps], cues


def srt_captions(path):
    out = []
    for block in path.read_text(encoding='utf-8').strip().split('\n\n'):
        lines = block.splitlines()
        if len(lines) >= 3:
            h, m, s = lines[1].split(' --> ')[0].replace(',', '.').split(':')
            out.append((' '.join(lines[2:]), int(h) * 3600 + int(m) * 60 + float(s)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--items', default='', help='comma list (default: part01.. and S1..S8 found in renders/build)')
    ap.add_argument('--srt', action='store_true', help='also check publish/captions.srt against script/narration.txt')
    args = ap.parse_args()
    ep = Path(args.episode).resolve()
    fixes = ep / 'data' / 'caption_fixes.json'
    if fixes.exists():
        rfp.CAPTION_FIXES.update(json.loads(fixes.read_text(encoding='utf-8')))
    build = ep / 'renders' / 'build'
    names = [x for x in args.items.split(',') if x] or sorted(
        (p.name[:-10] for p in build.glob('*_cues.json') if re.fullmatch(r'part\d\d|S\d', p.name[:-10])), key=lambda n: (n[0] == 'S', n))
    lines, total = [f'# caption-diff — {ep.name}', ''], 0
    for name in names:
        caps, cues = item_captions(build, name)
        found = diff(caps, locked_script(ep, name if name.startswith('S') else None), part=not name.startswith('S'))
        total += len(found)
        lines.append(f'## {name}: {len(found)} difference(s)')
        lines += [f'- {t:7.2f} s  caption "{c}"  ·  script "{s}"  ·  in "{x}"' for t, c, s, x in found] + ['']
    if args.srt:
        srt = ep / 'publish' / 'captions.srt'
        found = diff(srt_captions(srt), locked_script(ep))
        total += len(found)
        lines.append(f'## publish/captions.srt: {len(found)} difference(s)')
        lines += [f'- {t:7.2f} s  caption "{c}"  ·  script "{s}"  ·  in "{x}"' for t, c, s, x in found] + ['']
    out = ep / 'renders' / 'audit' / 'caption_diff.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(lines), encoding='utf-8')
    print(f'caption-diff {ep.name}: {total} difference(s) in {len(names)} item(s){" + srt" if args.srt else ""} -> {out}')
    return 1 if total else 0


if __name__ == '__main__':
    assert norm('₹7,136 crore, 99% gone') == ['7136', 'crore', '99', 'percent', 'gone']
    assert norm('Seven-year ban') == ['7', 'year', 'ban'] and norm("Maya’s") == ['mayas']
    assert norm('I-L-and-F-S at the S-E-C') == norm('IL&FS at the SEC') == ['il', 'and', 'fs', 'at', 'the', 'sec'] and norm('A.S. Murty') == ['as', 'murty']
    assert [d[1:3] for d in diff([('vanished in Acme days.', 0.0)], 'vanished in days. Acme')] == [('(nothing)', 'days'), ('days', '(nothing)')]   # one word out of order = one insert + one delete
    assert not diff([('at ₹544', 1.0)], 'at ₹544') and not diff([('QA', 0)], 'qa')
    sys.exit(main())
