#!/usr/bin/env python3
"""Loudness envelope of a voice WAV for stickman mouths: one value 0..1 per video frame (RMS, peak-normalised, light gate).

Usage: python envelope.py voice.wav [--fps 30] [--start 0] [--end <s>] > env.json
Put the list in a stickman_scene's params.voice.env (fps must match). Needs ffmpeg on PATH (any input format works).
"""
import argparse
import array
import json
import math
import subprocess

RATE = 16000


def envelope(path: str, fps: int, start: float, end: float | None) -> list[float]:
    command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', str(start), '-i', path]
    if end is not None:
        command += ['-t', str(end - start)]
    command += ['-ac', '1', '-ar', str(RATE), '-f', 's16le', '-']
    samples = array.array('h', subprocess.run(command, capture_output=True, check=True).stdout)
    hop = RATE // fps
    rms = [math.sqrt(sum(s * s for s in samples[i:i + hop]) / max(1, len(samples[i:i + hop]))) for i in range(0, len(samples), hop)]
    peak = sorted(rms)[int(len(rms) * 0.98)] if rms else 1.0   # 98th percentile: one plosive must not flatten the rest
    gate = 0.08
    return [round(max(0.0, min(1.0, value / peak) - gate) / (1 - gate), 3) for value in rms]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('wav')
    parser.add_argument('--fps', type=int, default=30)
    parser.add_argument('--start', type=float, default=0.0)
    parser.add_argument('--end', type=float)
    args = parser.parse_args()
    values = envelope(args.wav, args.fps, args.start, args.end)
    assert values and all(0.0 <= v <= 1.0 for v in values), 'empty or out-of-range envelope'
    print(json.dumps(values))
