"""Written script -> what the narrator says, and written tokens -> the time each one is spoken.

The scene sheet keeps the written form ($10,000, 50%, GPS). The voice job gets the spoken form ("ten thousand dollars"),
captions keep the written form, and every caption word and animation cue takes its time from the final voice.
"""
import re
from difflib import SequenceMatcher

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
ORDINALS = ('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth '
            'twenty-first twenty-second twenty-third twenty-fourth twenty-fifth twenty-sixth twenty-seventh twenty-eighth twenty-ninth thirtieth thirty-first').split()
LEXICON = {'vs': 'versus', 'USA': 'U S A', 'GPS': 'G P S', 'CEO': 'C E O', 'GDP': 'G D P'}      # a channel adds its own under "say_as" in channel.json
SCALES = {'international': ((10**12, 'trillion'), (10**9, 'billion'), (10**6, 'million'), (1000, 'thousand'), (100, 'hundred')),
          'indian': ((10**7, 'crore'), (10**5, 'lakh'), (1000, 'thousand'), (100, 'hundred'))}
NUMBER = re.compile(r'^(?P<sign>[+−-]?)(?P<cur>[₹$€£]?)(?P<n>\d[\d,]*(?:\.\d+)?)(?P<unit>%|x|K)?$')


def words_of(n: int, system: str = 'international') -> str:
    """Whole number in words: 1250000 -> 'one million two hundred fifty thousand', or 'twelve lakh fifty thousand' (indian)."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (f' {ONES[n % 10]}' if n % 10 else '')
    for size, name in SCALES[system]:
        if n >= size:
            return f'{words_of(n // size, system)} {name}' + (f' {words_of(n % size, system)}' if n % size else '')
    raise ValueError(n)


def say_number(token: str, scale: str = '', system: str = 'international') -> str:
    m = NUMBER.match(token)
    whole, _, frac = m['n'].replace(',', '').partition('.')
    out = words_of(int(whole), system) + (' point ' + ' '.join(ONES[int(d)] for d in frac) if frac else '')
    out += {'K': ' thousand'}.get(m['unit'] or '', '') + (f' {scale}' if scale else '')
    sign = {'+': 'plus ', '−': 'minus ', '-': 'minus '}.get(m['sign'], '')
    tail = {'₹': ' rupees', '$': ' dollars', '€': ' euros', '£': ' pounds'}.get(m['cur'], '') + {'%': ' percent', 'x': ' times'}.get(m['unit'] or '', '')
    return sign + out + tail


def spoken(text: str, system: str = 'international', say_as: dict | None = None) -> str:
    """The text sent to the voice model."""
    text = re.sub(r'\b(\d{1,2}):(\d\d)\b', lambda m: f'{words_of(int(m[1]))} {"o" + chr(39) + "clock" if m[2] == "00" else ("o " if m[2][0] == "0" else "") + words_of(int(m[2]))}', text)   # 9:15
    text = re.sub(r'(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)', lambda m: f'{say_number(m[1])} to {say_number(m[2])}', text)
    text = re.sub(r'(?<![₹$,.\d])\b(19|20)(\d\d)\b(?![,.]?\d|%)', lambda m: f'{words_of(int(m[1]))} {("hundred" if m[2] == "00" else words_of(int(m[2])))}' if m[0] != '2000' else 'two thousand', text)
    out, parts, i = [], text.split(), 0
    while i < len(parts):
        lead, core, tail = re.match(r'^([("\']*)(.*?)([.,;:!?)"\']*)$', parts[i]).groups()
        if NUMBER.match(core):
            scale, lead_word = '', parts[i - 1].lower() if i else ''
            while i + 1 < len(parts) and (m := re.match(r'^(lakh|crore|thousand|million|billion|trillion)([.,;:!?]*)$', parts[i + 1])) and not tail:
                scale, tail, i = f'{scale} {m[1]}'.strip(), m[2], i + 1   # also "₹1.05 lakh crore"
            core = say_number(core, scale, system)
            if core.endswith((' rupees', ' dollars', ' euros', ' pounds')) and not tail and lead_word == 'a':
                core = core[:-1]                          # "a $1,000 phone" -> a one thousand dollar phone
        out.append(lead + {**LEXICON, **(say_as or {})}.get(core, core) + tail)
        i += 1
    return re.sub(r'(^|[.!?] )([a-z])', lambda m: m[1] + m[2].upper(), ' '.join(out))


def key(token: str) -> str:
    return re.sub(r"[\s\"'“”‘’()\[\],;:!?₹$€£—–\-…।॥*]", '', token.lower()).strip('.')          # works for every script, not only Latin


def weight(token: str) -> float:
    """Rough speaking length of a written token in syllables, for draft timing and for tokens Whisper merged."""
    s = spoken(re.sub(r'[.,;:!?]+$', '', token)).lower()
    if not re.search('[a-z]', s):
        return max(1.0, len(s) / 2)
    return max(1.0, sum(max(1, len(re.findall(r'[aeiouy]+', w)) - (w.endswith('e') and len(w) > 3)) for w in re.findall(r'[a-z]+', s)) or 1.0)


# Silences of an energetic storyteller, in seconds. English listeners rate a comma of 0.3 and a full stop of 0.6 as (nearly) the most
# natural (Frontiers in Psychology 2022, 13:778018); under 0.2 a pause is not noticed. 0.5 still is one when somebody watches at 2x.
STOP = {'comma': 0.20, 'colon': 0.30, 'quick': 0.38, 'full stop': 0.50, 'breath': 0.56, 'turn': 0.60, 'question': 0.60, 'new picture': 0.62, 'reveal': 0.70}
LONGEST_STOP = 0.90
TURNS = {'but', 'so', 'now', 'then', 'because', 'why'}


def pause_plan(tokens: list[str], shot_ends: set[int] = frozenset()) -> dict[int, tuple[float, str]]:
    """{index of a word: (silence after it, why)}. Pauses follow the story, so they are not all alike:
    quick in a run of very short sentences, longer before a turn, after a question and before a short line that lands."""
    bare = [t.rstrip('"\')') for t in tokens]
    ends = [k for k, t in enumerate(bare) if t.endswith(('.', '!', '?'))]
    plan, begin = {k: (STOP['colon' if t[-1] in ':;—' else 'comma'], 'comma') for k, t in enumerate(bare) if t and t[-1] in ',;:—'}, 0
    for k, following in zip(ends, [*ends[1:], None]):
        size, begin = k - begin + 1, k + 1
        after = following - k if following is not None else 0
        opener = re.sub(r'[^a-z]', '', tokens[k + 1].lower()) if k + 1 < len(tokens) else ''
        why = ('question' if bare[k].endswith('?') else 'reveal' if size >= 5 and 0 < after <= 2 else 'quick' if size <= 4 and 0 < after <= 5 else
               'turn' if opener in TURNS else 'breath' if size >= 12 else 'full stop')
        if k in shot_ends and STOP[why] < STOP['new picture']:
            why = 'new picture'
        plan[k] = (STOP[why], why)
    return plan


def draft_times(tokens: list[str], start: float = 0.12, wpm: float = 260, stops: dict | None = None) -> list[dict]:
    """Timing before the voice exists: syllables at the narrator's pace plus the planned pauses."""
    per, t, out, stops = 60 / wpm / 1.45, start, [], pause_plan(tokens) if stops is None else stops
    for k, tok in enumerate(tokens):
        d = weight(tok) * per
        out.append({'w': tok, 'start': round(t, 3), 'end': round(t + d, 3)})
        t += d + stops.get(k, (0.02, ''))[0]
    return out


def tidy(heard: list[dict]) -> list[dict]:
    """Whisper words without stand-alone signs: a separate "₹" gives its start time to the number after it."""
    out, waiting = [], None
    for w in heard:
        if not key(w.get('raw') or w['word']):
            waiting = w['start'] if waiting is None else waiting
            continue
        out.append({**w, 'start': w['start'] if waiting is None else waiting})
        waiting = None
    return out


def differences(tokens: list[str], heard: list[dict]) -> list[str]:
    """Places where the voice said something else than the script: 'script: fifty two rupees / voice: twenty five rupees'."""
    def flat(text):
        text = re.sub(r'\b([1-9]|[12]\d|3[01])(?:st|nd|rd|th)\b', lambda m: ORDINALS[int(m[1]) - 1], text)       # Whisper writes "9th"
        text = re.sub(r'(?<=\d)-(?=[a-z])', ' ', text)                                                           # "a 233-year-old bank"
        return [w for w in re.sub(r"[^a-z ]", '', spoken(text).lower().replace('-', '')).split() if w != 'and']
    transcript = ' '.join((w.get('raw') or w['word']).strip() for w in heard)
    transcript = re.sub(r'(?<=\d) (?=,\d{2,3}\b|\.\d|%)', '', transcript)          # Whisper cuts "9,500" into "9" and ",500", "1.11" into "1" and ".11", "3%" into "3" and "%"
    transcript = re.sub(r'\bRs\.? ?\.?(?=\d)', '₹', transcript)                    # "Rs. 82", also cut into "Rs" and ".82"
    a, b, out = flat(' '.join(tokens)), flat(transcript), []
    for op, i1, i2, j1, j2 in SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        said, got = ''.join(a[i1:i2]), ''.join(b[j1:j2])
        if {said, got} <= {'a', 'an', 'the', ''}:            # "a loan" or "the loan": nobody hears a mistake
            continue
        if op != 'equal' and SequenceMatcher(a=said, b=got).ratio() < 0.8 and said.rstrip('s') != got.rstrip('s'):
            out.append(f'script: {" ".join(a[max(0, i1 - 1):i2 + 1])} / voice: {" ".join(b[max(0, j1 - 1):j2 + 1])}')
    return out


def align(tokens: list[str], heard: list[dict]) -> tuple[list[dict], list[str]]:
    """Written tokens with the times of the words Whisper heard. Unmatched runs share their gap by syllables.
    Also returns the written tokens that found no partner (numbers written as words are not errors)."""
    heard = tidy(heard)
    a, b = [key(t) for t in tokens], [key(w.get('raw') or w['word']) for w in heard]
    spans: list[list[float] | None] = [None] * len(tokens)
    for op, i1, i2, j1, j2 in SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1):
                spans[i1 + k] = [heard[j1 + k]['start'], heard[j1 + k]['end']]
        elif op == 'replace':
            t0, t1 = heard[j1]['start'], heard[j2 - 1]['end']
            total, t = sum(weight(x) for x in tokens[i1:i2]), t0
            for k in range(i1, i2):
                d = (t1 - t0) * weight(tokens[k]) / total
                spans[k], t = [t, t + d], t + d
        elif op == 'insert' and i1 and spans[i1 - 1]:   # "750" + "rupees": the number lasts until its unit has been said
            spans[i1 - 1] = [spans[i1 - 1][0], heard[j2 - 1]['end']]
    missed = [tokens[i] for i, s in enumerate(spans) if s is None]
    for i, s in enumerate(spans):
        if s is None:
            before = next((spans[k][1] for k in range(i - 1, -1, -1) if spans[k]), 0.0)
            after = next((spans[k][0] for k in range(i + 1, len(spans)) if spans[k]), before + 0.3)
            spans[i] = [before, max(before + 0.05, after)]
    return [{'w': t, 'start': round(s[0], 3), 'end': round(s[1], 3)} for t, s in zip(tokens, spans)], missed


if __name__ == '__main__':          # self-check: python tools/studio/spoken.py
    assert spoken('It cost $1,250,000 in 1999.') == 'It cost one million two hundred fifty thousand dollars in nineteen ninety nine.'
    assert spoken('₹1,250,000 at 9:15', 'indian') == 'Twelve lakh fifty thousand rupees at nine fifteen'
    assert key('"Hello,"') == 'hello' and key('नमस्ते।') == 'नमस्ते'
    heard = [{'word': w, 'start': k * 0.5, 'end': k * 0.5 + 0.4} for k, w in enumerate(['The', 'price', 'is', '50', 'dollars', 'today'])]
    got, missed = align('The price is $50 today'.split(), heard)
    assert not missed and got[3]['start'] == 1.5 and got[4]['start'] == 2.5
    assert not differences('The price is $50 today'.split(), heard) and differences('The price is $60 today'.split(), heard)
    print('spoken ok')
