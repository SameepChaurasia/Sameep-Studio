"""Lays a music track under a narration: fitted to length, ducked under the voice, mixed to -14 LUFS.

    studio music-bed --voice voice/clean/part01_clean.wav --music ../music/bd_tension_1.wav --out audio/part01_mix.wav
    studio music-bed --voice ... --music ... --out ... --start 32.5 --duck 14 --bed -22 --lead-in 1.5 --tail 4
    studio music-bed --voice ... --music ... --out audio/part01_music.wav --stem      # ducked music only
    studio music-bed --voice ... --music ... --out ... --silence 41.2:43.4 --silence 280:283   # music cut to silence

Loops the track on bar boundaries (from library.json written by music-analyze) with 1.5 s crossfades when it is
shorter than the narration, starts on a bar, fades in and out, and ducks by --duck dB wherever the voice speaks
(80 ms attack, 600 ms release) so words stay clear without the music pumping. Each --silence START:END window (seconds
on the narration's own timeline, before any lead-in) drops the music to nothing: out over 0.25 s, back over 0.6 s.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np

RATE = 48000
CROSSFADE_SECONDS = 1.5
SILENCE_FADE_OUT_SECONDS = 0.25
SILENCE_FADE_IN_SECONDS = 0.6


def decode(path: Path, channels: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(channels), "-ar", str(RATE), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, channels).copy()


def encode(samples: np.ndarray, path: Path, loudness_filter: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", str(samples.shape[1]), "-i", "-",
                    "-af", loudness_filter, "-ar", str(RATE), "-c:a", "pcm_s24le", str(path)],
                   input=samples.astype(np.float32).tobytes(), check=True)


def integrated_lufs(samples: np.ndarray) -> float:
    report = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(RATE), "-ac", str(samples.shape[1]), "-i", "-",
                             "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                            input=samples.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', report).group(0))["input_i"])


def bar_grid(music_path: Path) -> list[float]:
    library_path = next((folder / "library.json" for folder in music_path.parents if (folder / "library.json").exists()), None)
    if not library_path:
        return []
    library = json.loads(library_path.read_text(encoding="utf-8"))
    relative = str(music_path.relative_to(library_path.parent)).replace("\\", "/")
    return library.get(relative, {}).get("bars", [])


def nearest(points: list[float], target: float) -> float:
    return min(points, key=lambda point: abs(point - target)) if points else target


def fit_length(music: np.ndarray, bars: list[float], start: float, needed_seconds: float) -> np.ndarray:
    """Plays from `start`; if the track runs out, jumps back to an earlier bar with an equal-power crossfade."""
    fade = int(CROSSFADE_SECONDS * RATE)
    needed = int(needed_seconds * RATE)
    loop_start = nearest(bars, max(start, len(music) / RATE * 0.25))
    loop_end = nearest([b for b in bars if b > loop_start + 8] or [len(music) / RATE], len(music) / RATE - 2)
    body = music[int(start * RATE):int(loop_end * RATE)]
    repeat = music[int(loop_start * RATE):int(loop_end * RATE)]
    if len(repeat) <= fade * 2:
        raise SystemExit("track too short to loop; pick a longer one")
    ramp = np.sin(np.linspace(0, np.pi / 2, fade))[:, None]
    while len(body) < needed:
        body = np.concatenate([body[:-fade], body[-fade:] * ramp[::-1] + repeat[:fade] * ramp, repeat[fade:]])
    return body[:needed]


def voice_activity_gain(voice: np.ndarray, duck_db: float, hop: int = 480) -> np.ndarray:
    """Per-sample music gain: 1.0 in pauses, -duck_db while the voice speaks, smoothed attack and release."""
    frames = voice[: len(voice) // hop * hop, 0].reshape(-1, hop)
    level_db = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)
    speaking = level_db > max(level_db.max() - 35, -50)
    target = np.where(speaking, 10 ** (-duck_db / 20), 1.0)
    attack, release = np.exp(-hop / (0.08 * RATE)), np.exp(-hop / (0.6 * RATE))
    smoothed, current = np.empty_like(target), 1.0
    for index, goal in enumerate(target):
        coefficient = attack if goal < current else release
        current = goal + (current - goal) * coefficient
        smoothed[index] = current
    gain = np.repeat(smoothed, hop)
    return np.pad(gain, (0, max(len(voice) - len(gain), 0)), mode="edge")[: len(voice)]


def silence_window(text: str) -> tuple[float, float]:
    start, end = (float(value) for value in text.split(":"))
    if end <= start:
        raise argparse.ArgumentTypeError(f"--silence {text}: END must be after START")
    return start, end


def silence_gain(length: int, windows: list[tuple[float, float]], offset_seconds: float) -> np.ndarray:
    """Per-sample music gain: 0 inside each window (shifted by the lead-in), linear fades on both sides, 1 elsewhere."""
    seconds = np.arange(length) / RATE - offset_seconds
    gain = np.ones(length)
    for start, end in windows:
        fading_out = np.clip((start - seconds) / SILENCE_FADE_OUT_SECONDS, 0, 1)
        fading_in = np.clip((seconds - end) / SILENCE_FADE_IN_SECONDS, 0, 1)
        gain = np.minimum(gain, np.maximum(fading_out, fading_in))
    return gain


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--voice", type=Path, required=True)
    parser.add_argument("--music", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--start", default="auto", help="seconds into the track, or 'auto' (first bar after any silence)")
    parser.add_argument("--duck", type=float, default=12.0, help="dB the music drops while the voice speaks")
    parser.add_argument("--bed", type=float, default=-24.0, help="music loudness (LUFS) before ducking")
    parser.add_argument("--lead-in", type=float, default=0.0, help="seconds of music before the first word")
    parser.add_argument("--tail", type=float, default=3.0, help="seconds of music after the last word")
    parser.add_argument("--stem", action="store_true", help="write only the ducked music (no voice)")
    parser.add_argument("--silence", type=silence_window, action="append", default=[], metavar="START:END",
                        help="cut the music to silence between these narration seconds (repeatable)")
    args = parser.parse_args()

    voice = decode(args.voice, 1)
    music = decode(args.music.resolve(), 2)
    bars = bar_grid(args.music.resolve())
    start = nearest(bars, 0.0) if args.start == "auto" else float(args.start)
    lead, tail = int(args.lead_in * RATE), int(args.tail * RATE)
    total_seconds = (lead + len(voice) + tail) / RATE

    bed = fit_length(music, bars, start, total_seconds)
    bed *= 10 ** ((args.bed - integrated_lufs(bed)) / 20)
    voice_track = np.concatenate([np.zeros((lead, 1)), voice, np.zeros((tail, 1))])[: len(bed)]
    bed *= voice_activity_gain(voice_track, args.duck)[:, None]
    bed *= silence_gain(len(bed), args.silence, args.lead_in)[:, None]
    fade_in, fade_out = int(min(2.0, args.lead_in or 0.5) * RATE), int(min(3.0, args.tail or 1.0) * RATE)
    bed[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    bed[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]

    mix = bed if args.stem else bed + np.repeat(voice_track, 2, axis=1)
    if not args.stem:
        mix *= 10 ** ((-14.0 - integrated_lufs(mix)) / 20)  # YouTube's playback loudness, linear gain
    encode(mix, args.out, "alimiter=limit=0.84:attack=2:release=60:level=false")  # true peak about -1.5 dBFS
    silences = f", silent at {', '.join(f'{a:g}-{b:g} s' for a, b in args.silence)}" if args.silence else ""
    print(f"wrote {args.out} ({len(mix) / RATE:.1f} s, music from {start:.1f} s, ducked {args.duck:.0f} dB{silences})")


if __name__ == "__main__":
    main()
