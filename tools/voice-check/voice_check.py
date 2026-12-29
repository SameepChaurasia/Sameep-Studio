#!/usr/bin/env python3
"""voice-check: docs/DOCUMENTARY.md §1 — measured WPM per chunk and pitch unchanged by the tempo step.

  python tools/voice-check/voice_check.py <episode dir> [--tol 0.05] [--chunk-tol 0.20] [--pitch-tol 0.05]

Per chunk of voice/chunks_long.json + chunks_shorts.json: spoken words (the chunk text, numbers already spelled out) over
the speech span of voice/paced/<id>.whisper.json (first word start -> last word end). Target = 170 wpm (an earlier film speech-only)
x voice/tempo.txt; fail when the episode median is outside +-tol or one chunk outside +-chunk-tol. Pitch: median F0 (autocorrelation, voiced frames) of voice/raw/<id>.wav vs
voice/paced/<id>.wav; fail when they differ by more than pitch-tol (atempo must not shift pitch).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

BASE_WPM = 170.0


def load_wav(path, sr=16000):
    """Mono float at 16 kHz via ffmpeg (the takes are 16/24-bit and float WAVs)."""
    raw = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(path), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    return x / max(np.abs(x).max(initial=0), 1e-6), sr


def median_f0(path, lo=70, hi=350):
    x, sr = load_wav(path)
    frame = int(0.04 * sr)
    f0 = []
    for i in range(0, len(x) - frame, frame * 2):
        f = x[i:i + frame] - x[i:i + frame].mean()
        if np.sqrt((f ** 2).mean()) < 0.03:
            continue
        ac = np.correlate(f, f, 'full')[frame - 1:]
        a, b = sr // hi, sr // lo
        k = a + int(np.argmax(ac[a:b]))
        if ac[k] > 0.4 * ac[0]:
            f0.append(sr / k)
    return float(np.median(f0)) if f0 else 0.0


def spoken_words(text):
    return len(re.sub(r'\[[^\]]*\]', ' ', text).split())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    # The episode median must sit within +-5 % of target (the tempo step). Single chunks vary +-12 % by the model's own
    # reading rate (an earlier film: p10 177 / p90 223 at median 198), so a chunk fails only past +-20 % (rushed or dragging take).
    ap.add_argument('--tol', type=float, default=0.05)
    ap.add_argument('--chunk-tol', type=float, default=0.20)
    ap.add_argument('--pitch-tol', type=float, default=0.05)   # my F0 estimate varies ~3 %; a semitone is 5.9 %
    a = ap.parse_args()
    v = Path(a.episode) / 'voice'
    tempo_file = v / 'tempo.txt'
    tempo = float(tempo_file.read_text().split()[0]) if tempo_file.exists() else 1.155
    target = BASE_WPM * tempo
    chunks = [c for f in ('chunks_long.json', 'chunks_shorts.json') if (v / f).exists()
              for c in json.loads((v / f).read_text(encoding='utf-8'))]
    errors, rates = [], []
    for c in chunks:
        wj = v / 'paced' / f"{c['id']}.whisper.json"
        if not wj.exists():
            if not c['id'].endswith('_t2'):   # _t2 = the losing second take of a key line, never paced
                errors.append(f"{c['id']}: no paced whisper json")
            continue
        words = json.loads(wj.read_text(encoding='utf-8'))['words']
        # speech-only: the span minus the sentence pauses (gaps > 0.25 s), like the an earlier film 170-wpm measurement
        span = sum(min(b['start'], a['end'] + 0.25) - a['start'] for a, b in zip(words, words[1:])) + (words[-1]['end'] - words[-1]['start']) if words else 0
        if span < 2:
            continue
        wpm = spoken_words(c['text']) / span * 60
        rates.append(wpm)
        if abs(wpm / target - 1) > a.chunk_tol:
            errors.append(f"{c['id']}: {wpm:.0f} wpm outside {target:.0f} +-{a.chunk_tol:.0%}")
    for c in chunks[::10]:   # pitch on every 10th chunk: the tempo step is the same filter for all
        raw, paced = v / 'raw' / f"{c['id']}.wav", v / 'paced' / f"{c['id']}.wav"
        if raw.exists() and paced.exists():
            f_raw, f_paced = median_f0(raw), median_f0(paced)
            if f_raw and abs(f_paced / f_raw - 1) > a.pitch_tol:
                errors.append(f"{c['id']}: pitch {f_raw:.0f} -> {f_paced:.0f} Hz")
    if rates:
        med = float(np.median(rates))
        print(f'{len(rates)} chunks: median {med:.0f} wpm (p10 {np.percentile(rates, 10):.0f}, p90 {np.percentile(rates, 90):.0f}); target {target:.0f}')
        if abs(med / target - 1) > a.tol:
            errors.insert(0, f'episode median {med:.0f} wpm outside {target:.0f} +-{a.tol:.0%}')
    print('\n'.join('FAIL ' + e for e in errors) or 'PASS voice-check')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
