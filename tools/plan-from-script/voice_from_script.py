"""The voice of a documentary: speaks the narration of script/script.md and times every word.

    studio doc-voice channels/<channel>/documentaries/<film>

The voice settings come from the channel (channel.json). Writes voice/narration_final.wav and voice/words.json; a changed line is the only one recorded again.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'studio'))
from spoken import spoken  # noqa: E402
from voice import join, record, seconds, transcribe  # noqa: E402

FIELD = re.compile(r'(VISUAL|ON-SCREEN|DATA|SFX|MUSIC|NOTE|SOURCE|DEFINE)S?\s*:')


def narration(script: str) -> list[str]:
    """The spoken lines: everything under a "[1] [TONE: calm]" line that is no heading and no field."""
    lines, inside = [], False
    for line in script.splitlines():
        line = line.strip()
        if re.match(r'\[\d+(\.\d+)?\]\s*\[TONE:', line):
            inside = True
        elif not line or line.startswith('#') or FIELD.match(line):
            inside = inside and not line.startswith('#')
        elif inside:
            lines.append(re.sub(r'[*_`]', '', line))
    return lines


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 2
    film = Path(sys.argv[1]).resolve()
    channel = film.parents[1]
    config = json.loads((channel / 'channel.json').read_text(encoding='utf-8-sig'))
    voice = config.get('voice', {})
    lines, store = narration((film / 'script' / 'script.md').read_text(encoding='utf-8')), film / 'voice' / 'lines'
    if not lines:
        sys.exit('no narration found in script/script.md: write it under lines such as "[1] [TONE: calm]"')
    if voice.get('language', 'en') == 'en':
        lines = [spoken(t, config.get('numbers', 'international'), config.get('say_as', {})) for t in lines]
    store.mkdir(parents=True, exist_ok=True)
    sound = json.dumps(voice, sort_keys=True)
    files = [store / f'{hashlib.sha1((sound + t).encode()).hexdigest()[:12]}.wav' for t in lines]
    record(lines, files, voice, channel)
    wav = film / 'voice' / 'narration_final.wav'
    join(files, wav)
    words = transcribe(wav, voice.get('language', 'en'))
    (film / 'voice' / 'words.json').write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{film.name}: {len(lines)} lines, {len(words)} words, {seconds(wav):.1f} s')
    return 0


if __name__ == '__main__':
    assert narration('# A\n[1] [TONE: calm]\nHello *you*.\nVISUAL: map\n\n## B\nnot spoken') == ['Hello you.']
    sys.exit(main())
