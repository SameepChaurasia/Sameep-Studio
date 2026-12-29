"""Listens to every track in a music folder and writes library.json + library.md.

    studio music-analyze library/music
    studio music-analyze library/music --find "calm devotional flute with tanpura drone" --top 3

Per track: duration, loudness, tempo, beat grid, bar starts, sections, key, energy curve, how busy the
mid-range is (speech competes there), mood/genre tags and a vocals check (LAION CLAP htsat-unfused, Apache-2.0), and a
0-100 "under narration" score. --find ranks tracks against a description. Results are cached per file.
"""
import argparse
import ctypes
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

AUDIO_SUFFIXES = {".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus"}
FEATURE_RATE = 22050
CLAP_RATE = 48000
# laion/larger_clap_music loads but scores every label equally; the general CLAP model discriminates properly.
CLAP_MODEL = "laion/clap-htsat-unfused"
MOOD_LABELS = [
    "tense investigative documentary underscore", "dark suspenseful drone", "ticking clock tension pulse",
    "epic orchestral trailer music", "triumphant brass and drums", "corporate uplifting background music",
    "melancholic piano", "sad solo strings", "calm ambient pad", "minimal electronic pulse", "lo-fi hip hop beat",
    "heroic battle drums", "devotional Indian flute", "sitar and tabla", "tanpura drone with temple bells",
    "peaceful meditation music", "mysterious ancient atmosphere", "joyful festive Indian music",
]
VOCAL_LABELS = ["instrumental music with no vocals", "music with a person singing"]
MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
PITCH_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def be_gentle_on_the_cpu() -> None:
    """Two threads and below-normal priority: the computer stays usable and cool."""
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    if sys.platform == "win32":
        below_normal = 0x00004000
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), below_normal)


def decode(path: Path, rate: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def loudness(path: Path) -> dict:
    report = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
    measured = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', report).group(0))
    return {"lufs": round(float(measured["input_i"]), 1), "true_peak": round(float(measured["input_tp"]), 1)}


def estimate_key(chroma: np.ndarray) -> str:
    profile = chroma.mean(axis=1)
    scores = [(np.corrcoef(np.roll(template, tonic), profile)[0, 1], f"{PITCH_NAMES[tonic]} {mode}")
              for tonic in range(12) for template, mode in ((MAJOR_PROFILE, "major"), (MINOR_PROFILE, "minor"))]
    return max(scores)[1]


def rhythm_and_form(samples: np.ndarray) -> dict:
    import librosa

    duration = len(samples) / FEATURE_RATE
    tempo, beat_frames = librosa.beat.beat_track(y=samples, sr=FEATURE_RATE)
    beat_times = librosa.frames_to_time(beat_frames, sr=FEATURE_RATE)
    onset_strength = librosa.onset.onset_strength(y=samples, sr=FEATURE_RATE)
    # Bars: of the four possible downbeat phases, the one whose beats carry the most onset energy.
    phase = int(np.argmax([onset_strength[beat_frames[offset::4]].sum() for offset in range(4)])) if len(beat_frames) >= 8 else 0
    bar_times = beat_times[phase::4]

    chroma = librosa.feature.chroma_cqt(y=samples, sr=FEATURE_RATE)
    timbre = librosa.feature.mfcc(y=samples, sr=FEATURE_RATE, n_mfcc=13)
    features = np.vstack([librosa.util.normalize(chroma, axis=1), librosa.util.normalize(timbre, axis=1)])
    section_count = int(np.clip(duration // 30, 2, 8))
    boundary_frames = librosa.segment.agglomerative(features, section_count)
    boundaries = librosa.frames_to_time(boundary_frames, sr=FEATURE_RATE)
    snapped = sorted({float(bar_times[np.argmin(np.abs(bar_times - t))]) if len(bar_times) else float(t) for t in boundaries})

    rms = librosa.feature.rms(y=samples)[0]
    per_second = np.array([chunk.mean() for chunk in np.array_split(rms, max(int(duration), 1))])
    energy = per_second / (per_second.max() or 1)

    spectrum = np.abs(librosa.stft(samples, n_fft=2048)) ** 2
    frequencies = librosa.fft_frequencies(sr=FEATURE_RATE, n_fft=2048)
    speech_band_share = float(spectrum[(frequencies >= 300) & (frequencies <= 3400)].sum() / (spectrum.sum() or 1))
    onsets_per_second = len(librosa.onset.onset_detect(onset_envelope=onset_strength, sr=FEATURE_RATE)) / max(duration, 1)

    loud = np.flatnonzero(energy >= 0.5)
    return {
        "duration": round(duration, 2),
        "bpm": round(float(np.atleast_1d(tempo)[0]), 1),
        "key": estimate_key(chroma),
        "beats": [round(float(t), 3) for t in beat_times],
        "bars": [round(float(t), 3) for t in bar_times],
        "sections": [round(t, 2) for t in snapped],
        "energy_per_second": [round(float(e), 2) for e in energy],
        "intro_ends": float(loud[0]) if len(loud) else 0.0,
        "peak_at": float(np.argmax(energy)),
        "speech_band_share": round(speech_band_share, 3),
        "onsets_per_second": round(onsets_per_second, 2),
    }


class Listener:
    """LAION CLAP: compares audio with text descriptions."""

    def __init__(self):
        import torch
        from transformers import ClapModel, ClapProcessor

        torch.set_num_threads(2)
        self.torch = torch
        self.model = ClapModel.from_pretrained(CLAP_MODEL).eval()
        self.processor = ClapProcessor.from_pretrained(CLAP_MODEL)

    def embed_audio(self, samples: np.ndarray) -> np.ndarray:
        window = CLAP_RATE * 10
        starts = np.linspace(0, max(len(samples) - window, 0), num=min(8, max(len(samples) // window, 1))).astype(int)
        clips = [samples[start:start + window] for start in starts]
        inputs = self.processor(audios=clips, sampling_rate=CLAP_RATE, return_tensors="pt")
        with self.torch.no_grad():
            vectors = self.model.get_audio_features(**inputs).numpy()
        mean = vectors.mean(axis=0)
        return mean / np.linalg.norm(mean)

    def embed_text(self, texts: list[str]) -> np.ndarray:
        inputs = self.processor(text=texts, return_tensors="pt", padding=True)
        with self.torch.no_grad():
            vectors = self.model.get_text_features(**inputs).numpy()
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def describe(self, audio_vector: np.ndarray) -> dict:
        mood_scores = self.embed_text(MOOD_LABELS) @ audio_vector
        vocal_scores = self.embed_text(VOCAL_LABELS) @ audio_vector
        vocal_odds = np.exp(vocal_scores * 20) / np.exp(vocal_scores * 20).sum()
        ranked = np.argsort(mood_scores)[::-1][:4]
        return {"moods": [MOOD_LABELS[i] for i in ranked], "vocals_probability": round(float(vocal_odds[1]), 2)}


def narration_fit(track: dict) -> int:
    """100 = sits well under a voice: no vocals, sparse, little energy in the speech band, steady."""
    score = 100.0
    score -= 60 * track.get("vocals_probability", 0)
    score -= max(0, track["speech_band_share"] - 0.35) * 120
    score -= max(0, track["onsets_per_second"] - 2.5) * 8
    score -= float(np.std(track["energy_per_second"])) * 40
    return int(np.clip(score, 0, 100))


def analyse_folder(folder: Path, with_moods: bool) -> dict:
    library_path = folder / "library.json"
    library = json.loads(library_path.read_text(encoding="utf-8")) if library_path.exists() else {}
    tracks = sorted(p for p in folder.rglob("*") if p.suffix.lower() in AUDIO_SUFFIXES and "original" not in p.parts)
    listener = None
    for path in tracks:
        key = str(path.relative_to(folder)).replace("\\", "/")
        fingerprint = f"{path.stat().st_size}:{int(path.stat().st_mtime)}"
        cached = library.get(key, {})
        if cached.get("fingerprint") == fingerprint and (cached.get("mood_model") == CLAP_MODEL or not with_moods):
            continue
        print(f"listening {key}", flush=True)
        track = {"fingerprint": fingerprint, **loudness(path), **rhythm_and_form(decode(path, FEATURE_RATE))}
        if with_moods and listener is None:
            try:
                listener = Listener()
            except OSError as error:  # first run downloads the model; a network drop must not lose the rest
                print(f"mood model unavailable ({error.__class__.__name__}); saving rhythm/key/sections only, rerun later for moods", flush=True)
                with_moods = False
        if with_moods:
            vector = listener.embed_audio(decode(path, CLAP_RATE))
            track.update(listener.describe(vector), mood_model=CLAP_MODEL, embedding=[round(float(v), 5) for v in vector])
        track["narration_fit"] = narration_fit(track)
        library[key] = track
    for gone in set(library) - {str(p.relative_to(folder)).replace("\\", "/") for p in tracks}:
        del library[gone]
    library_path.write_text(json.dumps(library, indent=1), encoding="utf-8")
    write_summary(folder, library)
    return library


def write_summary(folder: Path, library: dict) -> None:
    rows = ["| Track | Length | BPM | Key | LUFS | Under narration | Vocals | Moods |", "|---|---|---|---|---|---|---|---|"]
    for name, track in sorted(library.items(), key=lambda item: -item[1]["narration_fit"]):
        minutes, seconds = divmod(int(track["duration"]), 60)
        vocals = f"{int(track.get('vocals_probability', 0) * 100)}%" if "vocals_probability" in track else "?"
        rows.append(f"| {name} | {minutes}:{seconds:02d} | {track['bpm']:.0f} | {track['key']} | {track['lufs']} | "
                    f"{track['narration_fit']} | {vocals} | {', '.join(track.get('moods', [])[:3])} |")
    (folder / "library.md").write_text("# Music library\n\nSorted by how well each track sits under narration.\n\n" + "\n".join(rows) + "\n", encoding="utf-8")


def find(library: dict, description: str, top: int) -> None:
    listener = Listener()
    query = listener.embed_text([description])[0]
    ranked = sorted(((float(np.dot(query, track["embedding"])), name, track) for name, track in library.items() if "embedding" in track), reverse=True)
    for similarity, name, track in ranked[:top]:
        print(f"{similarity:.3f}  {name}  ({track['duration']:.0f} s, {track['bpm']:.0f} BPM, {track['key']}, "
              f"fits narration {track['narration_fit']}/100, vocals {int(track.get('vocals_probability', 0) * 100)}%)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--find", help="describe the music you want; prints the best matches")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--no-moods", action="store_true", help="skip the CLAP mood/vocals model (faster, no download)")
    args = parser.parse_args()
    be_gentle_on_the_cpu()
    library = analyse_folder(args.folder.resolve(), with_moods=not args.no_moods)
    print(f"library: {args.folder / 'library.md'} ({len(library)} tracks)")
    if args.find:
        find(library, args.find, args.top)


if __name__ == "__main__":
    main()
