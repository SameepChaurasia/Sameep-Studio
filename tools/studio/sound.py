"""The sound of a film: voice + ducked music + effects, at YouTube's loudness. Also makes a few free starter sounds."""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FF = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
SFX, MUSIC = ROOT / 'library' / 'sfx', ROOT / 'library' / 'music'
AUDIO = {'.mp3', '.wav', '.ogg', '.flac', '.m4a'}
SFX_DB = -20
RATE = 48000


def seconds(path: Path) -> float:
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True, check=True).stdout)


def sfx_file(name: str) -> Path | None:
    """library/sfx/<name>.wav, or the first recording under 3 s in the folder library/sfx/<name>/."""
    files = sorted(f for f in [*SFX.glob(f'{name}.*'), *(SFX / name).glob('*')] if f.suffix.lower() in AUDIO)
    return next((f for f in files if seconds(f) <= 3), files[0] if files else None)


def bed(voice: Path, track: Path, out: Path, duck: float) -> Path:
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'audio' / 'music_bed.py'), '--voice', str(voice), '--music', str(track), '--out', str(out), '--stem', '--duck', str(duck)], check=True)
    return out


def mix(voice: Path, music: Path | None, effects: list[tuple[float, Path]], out: Path) -> None:
    """Voice, music (already ducked) and [(second, file)] effects -> -14 LUFS with a true peak of -1.5 dB."""
    inputs = ['-i', str(voice), *(['-i', str(music)] if music else [])]
    if effects:
        length, cache = int(seconds(voice) * RATE) + RATE, {}
        track = np.zeros((length, 2), np.float32)
        for at, file in effects:
            if file not in cache:
                raw = subprocess.run([*FF, '-i', str(file), '-af', 'afade=t=out:st=1.6:d=0.4', '-t', '2', '-f', 'f32le', '-ac', '2', '-ar', str(RATE), '-'], capture_output=True, check=True).stdout
                cache[file] = np.frombuffer(raw, np.float32).reshape(-1, 2) * 10 ** (SFX_DB / 20)
            a = max(0, round(at * RATE))
            chunk = cache[file][:max(0, length - a)]
            track[a:a + len(chunk)] += chunk
        write_wav(out.with_suffix('.sfx.wav'), track)
        inputs += ['-i', str(out.with_suffix('.sfx.wav'))]
    count, before = inputs.count('-i'), out.with_suffix('.before.wav')
    subprocess.run([*FF, *inputs, '-filter_complex', f'amix=inputs={count}:normalize=0:duration=first', '-ar', str(RATE), '-ac', '2', str(before)], check=True)
    target = 'loudnorm=I=-14:TP=-1.5:LRA=11'
    report = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(before), '-af', f'{target}:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(report[report.rindex('{'):report.rindex('}') + 1])
    if float(m['input_i']) < -70:                            # a silent film stays silent
        before.replace(out)
        return
    subprocess.run([*FF, '-i', str(before), '-af', f'{target}:measured_I={m["input_i"]}:measured_TP={m["input_tp"]}:measured_LRA={m["input_lra"]}:measured_thresh={m["input_thresh"]}:offset={m["target_offset"]}:linear=true',
                    '-ar', str(RATE), '-c:a', 'pcm_s16le', str(out)], check=True)
    before.unlink()


def write_wav(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    samples = samples if samples.ndim == 2 else samples[:, None]
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(samples.shape[1]), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype('<i2').tobytes())


def starter_sounds() -> list[str]:
    """Simple generated sounds and one calm pad, free of any licence, so the first video already has sound. Existing files are kept."""
    rng, made = np.random.default_rng(1), []
    time_of = lambda s: np.arange(int(s * RATE)) / RATE
    def save(file: Path, samples):
        if not file.exists():
            write_wav(file, samples / np.abs(samples).max() * 0.8)
            made.append(file.stem)
    t = time_of(0.6)
    smooth = np.convolve(rng.normal(size=t.size), np.ones(24) / 24, 'same')
    save(SFX / 'whoosh.wav', smooth * np.sin(np.pi * t / 0.6) ** 2)
    t = time_of(0.18)
    save(SFX / 'pop.wav', np.sin(2 * np.pi * (300 * t + 1400 * t ** 2)) * np.exp(-t * 26))
    t = time_of(0.05)
    save(SFX / 'tick.wav', np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 130))
    t = time_of(1.6)
    save(SFX / 'chime.wav', sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) / k for k, (f, d) in enumerate([(880, 3), (1320, 4), (1760, 5), (2640, 7)], 1)))
    t = time_of(1.4)
    save(SFX / 'impact.wav', np.sin(2 * np.pi * (46 * t - 9 * np.exp(-t * 9))) * np.exp(-t * 4))
    chords, step = [(110, 164.81, 220, 277.18), (92.5, 138.59, 220, 277.18), (73.42, 146.83, 220, 293.66), (82.41, 164.81, 207.65, 246.94)], 8.0
    pad = np.zeros((int(step * 4 * RATE), 2), np.float32)
    for k, chord in enumerate(chords):
        t = time_of(step + 2)
        swell = np.minimum(t / 2, 1) * np.minimum((step + 2 - t) / 2, 1)
        where = (np.arange(t.size) + int(k * step * RATE)) % len(pad)
        for n, f in enumerate(chord):
            for side, detune in enumerate((0.9985, 1.0015)):
                pad[where, side] += (np.sin(2 * np.pi * f * detune * t) + 0.25 * np.sin(4 * np.pi * f * detune * t)) * swell / (n + 2)
    save(MUSIC / 'calm_pad.wav', pad)
    return made


if __name__ == '__main__':
    print('made:', ', '.join(starter_sounds()) or 'nothing, all starter sounds exist')
