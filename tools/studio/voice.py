"""The narration. One recording per line of the scene sheet, joined into voice/voice.wav, then the time of every word.

channel.json "voice":
  { "engine": "kokoro", "name": "am_michael", "speed": 1.0, "language": "en" }     free voices on this computer, no key, no graphics card
  { "engine": "clone", "where": "kaggle" | "local", "reference": "voice/reference.wav", "language": "en" }     your own voice (VoxCPM2)
Your own recording of the whole script: studio voice <video> --file recording.wav
"""
import hashlib
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

from render import ROOT, hyperframes
from sound import FF, RATE, seconds
from spoken import differences, spoken

OWN = 'own recording'
GAP = 0.34            # silence between two lines, seconds


def lines_of(sheet: dict, config: dict, language: str) -> list[str]:
    from studio import plain
    lines = [plain(s['say']) for s in sheet['shots'] if s.get('say')]
    return [spoken(t, config.get('numbers', 'international'), config.get('say_as', {})) for t in lines] if language == 'en' else lines


def outdated(video: Path) -> bool:
    """True when there is no voice yet, or the script changed since the voice was made. Your own recording is never replaced."""
    from studio import channel_config, load
    said, sheet = video / 'voice' / 'script.txt', load(video)
    if not (video / 'voice' / 'words.json').exists() or not said.exists():
        return True
    language = {**channel_config(video).get('voice', {}), **sheet.get('voice', {})}.get('language', 'en')
    return said.read_text(encoding='utf-8') not in (OWN, '\n'.join(lines_of(sheet, channel_config(video), language)))


def clean(source: Path, out: Path, trim: bool) -> None:
    """48 kHz 16-bit mono; the silence before and after a generated line goes."""
    cut = 'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03'
    subprocess.run([*FF, '-i', str(source), *(['-af', f'{cut},areverse,{cut},areverse'] if trim else []), '-ar', str(RATE), '-ac', '1', '-c:a', 'pcm_s16le', str(out)], check=True)


def reference_of(channel: Path, voice: dict) -> tuple[Path, str]:
    clip = channel / voice.get('reference', 'voice/reference.wav')
    if not clip.is_file():
        sys.exit(f'record 10 to 20 seconds of clean speech and save it as {clip}\nwrite the exact words into {clip.with_suffix(".txt")}. Only clone a voice you own or have permission for.')
    text = clip.with_suffix('.txt')
    return clip, text.read_text(encoding='utf-8-sig').strip() if text.exists() else ''


def record(texts: list[str], files: list[Path], voice: dict, channel: Path) -> None:
    """Speaks every text into its file. Files that exist are kept: a changed line is the only one recorded again."""
    todo = [(t, f) for t, f in zip(texts, files) if not f.exists()]
    if not todo:
        return
    engine, folder = voice.get('engine', 'kokoro'), files[0].parent
    if engine == 'kokoro':
        for n, (text, file) in enumerate(todo, 1):
            source = file.with_suffix('.txt')
            source.write_text(text, encoding='utf-8')
            raw = file.with_suffix('.raw.wav')
            language = ['-l', voice['kokoro_language']] if voice.get('kokoro_language') else []
            done = hyperframes('tts', source, '-o', raw, '-v', voice.get('name', 'am_michael'), '-s', voice.get('speed', 1.0), *language, capture_output=True, text=True, encoding='utf-8', errors='replace')
            if done.returncode or not raw.exists():
                sys.exit(f'the voice could not speak line {n}: {(done.stdout + done.stderr)[-500:]}\nIs it installed? python setup.py')
            clean(raw, file, True)
            raw.unlink(), source.unlink()
            print(f'  line {n}/{len(todo)}: {seconds(file):.1f} s', flush=True)
        return
    if engine != 'clone':
        sys.exit(f'channel.json: unknown voice engine "{engine}" (kokoro or clone)')
    clip, words = reference_of(channel, voice)
    job = folder / 'job.json'
    if voice.get('where', 'kaggle') == 'local':
        python = next((p for p in (ROOT / 'engines' / 'voxcpm' / 'Scripts' / 'python.exe', ROOT / 'engines' / 'voxcpm' / 'bin' / 'python') if p.exists()), None)
        if not python:
            sys.exit('VoxCPM2 is not installed on this computer: python setup.py --voice-clone (or set "where": "kaggle")')
        raw = {file: file.with_suffix('.raw.wav') for _, file in todo}
        job.write_text(json.dumps({'reference': str(clip), 'reference_text': words, 'device': voice.get('device', 'cuda'), 'items': [{'text': t, 'out': str(raw[f])} for t, f in todo]}, ensure_ascii=False), encoding='utf-8')
        subprocess.run([str(python), str(ROOT / 'tools' / 'voice' / 'voxcpm_local.py'), str(job)], check=True)
    else:
        import kaggle_job
        shutil.copy2(clip, folder / f'ref_1{clip.suffix}')
        items = [{'id': f.stem, 'out': f'{f.stem}.wav', 'text': f'{f.stem}.txt', 'text_content': t, 'voice': 'narrator', 'seed': 2026} for t, f in todo]
        job.write_text(json.dumps({'engine': 'voxcpm2', 'voices': {'narrator': {'ref': f'ref_1{clip.suffix}', 'ref_text': words}}, 'design': [], 'whisper_language': voice.get('language', 'en'), 'items': items}, ensure_ascii=False), encoding='utf-8')
        out = folder / 'kaggle'
        kaggle_job.run('voice', job, out)
        raw = {file: next(out.rglob(f'{file.stem}.wav'), out / 'missing.wav') for _, file in todo}
    for _, file in todo:
        if not raw[file].exists():
            sys.exit(f'no recording came back for {file.stem}: run the command again')
        clean(raw[file], file, True)


def join(files: list[Path], out: Path) -> None:
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        for n, f in enumerate(files):
            if n:
                w.writeframes(b'\0' * (int(GAP * RATE) * 2))
            with wave.open(str(f)) as r:
                w.writeframes(r.readframes(r.getnframes()))


def transcribe(wav: Path, language: str) -> list[dict]:
    """[{word, start, end}] heard by Whisper on this computer."""
    folder = wav.parent / 'heard'
    folder.mkdir(exist_ok=True)
    done = hyperframes('transcribe', wav, '-d', folder, '-e', 'whisper', '-m', 'small.en' if language == 'en' else 'small', '-l', language, '--json', capture_output=True, text=True, encoding='utf-8', errors='replace')
    file = folder / 'transcript.json'
    if done.returncode or not file.exists():
        sys.exit(f'the word times could not be measured: {(done.stdout + done.stderr)[-500:]}')
    data = json.loads(file.read_text(encoding='utf-8'))
    return [{'word': w.get('text') or w.get('word'), 'start': w['start'], 'end': w['end']} for w in (data if isinstance(data, list) else data['words'])]


def make_voice(video: Path, own: Path | None = None) -> int:
    from studio import channel_config, channel_of, load, script_tokens
    sheet, config, folder = load(video), channel_config(video), video / 'voice'
    voice = {**config.get('voice', {}), **sheet.get('voice', {})}
    language, wav = voice.get('language', 'en'), folder / 'voice.wav'
    folder.mkdir(exist_ok=True)
    if own:
        clean(own, wav, False)
    else:
        lines, store = lines_of(sheet, config, language), folder / 'lines'
        store.mkdir(exist_ok=True)
        sound = json.dumps({k: v for k, v in voice.items() if k != 'where'}, sort_keys=True)
        files = [store / f'{hashlib.sha1((sound + t).encode()).hexdigest()[:12]}.wav' for t in lines]
        record(lines, files, voice, channel_of(video))
        join(files, wav)
    print('  measuring the time of every word', flush=True)
    heard = transcribe(wav, language)
    (folder / 'words.json').write_text(json.dumps(heard, ensure_ascii=False, indent=1), encoding='utf-8')
    (folder / 'script.txt').write_text(OWN if own else '\n'.join(lines), encoding='utf-8')
    wrong = differences([t for _, t in script_tokens(sheet)[0]], heard) if language == 'en' else []
    print(f'{sheet["id"]}: voice of {seconds(wav):.1f} s' + ''.join(f'\n  listen: {d}' for d in wrong))
    return 0
