"""Plan -> picture. A film of any length is rendered in pieces of about two minutes and joined.

A finished piece is kept under a name made from its content, so a stopped render goes on where it stopped and
a changed line renders only its own piece again.
"""
import functools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'templates' / 'motion-kit'))
import build_project  # noqa: E402
import ffsafe  # noqa: E402

FF = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
FPS = 30
PIECE = 120.0          # seconds of film per render: keeps memory flat on small laptops
TOO_HOT = 82           # degrees Celsius on an NVIDIA card


def hyperframes(*args, **options) -> subprocess.CompletedProcess:
    return subprocess.run(['node', str(ROOT / 'node_modules' / 'hyperframes' / 'bin' / 'hyperframes.mjs'), *map(str, args)], env={'HYPERFRAMES_PYTHON': sys.executable, **os.environ},
                          **{'cwd': tempfile.gettempdir(), **options})      # not in the studio: hyperframes would read our .env


@functools.lru_cache
def has_nvenc() -> bool:
    """True when this ffmpeg can really encode on an NVIDIA card (the encoder is often listed without a card)."""
    return subprocess.run([*FF, '-f', 'lavfi', '-i', 'color=black:s=256x256:d=0.1', '-c:v', 'h264_nvenc', '-f', 'null', '-'], capture_output=True).returncode == 0


def pieces(spec: dict, longest: float = PIECE) -> list[tuple[float, dict]]:
    """[(start, spec of that stretch)], cut only between shots. A single longer shot is a piece of its own."""
    cuts, start = [0.0], 0.0
    for s in spec['shots']:
        if s['end'] - start > longest and s['start'] > start:
            cuts.append(s['start'])
            start = s['start']
    moved = lambda x, a: {**x, 'start': round(x['start'] - a, 3), 'end': round(x['end'] - a, 3)}
    return [(a, {**spec, 'duration': round(b - a, 3), 'shots': [moved(s, a) for s in spec['shots'] if a <= s['start'] < b],
                 'captions': spec.get('captions') and [moved(w, a) for w in spec['captions'] if a <= w['start'] < b]})
            for a, b in zip(cuts, [*cuts[1:], spec['duration']])]


def cool_down() -> None:
    for _ in range(20):
        try:
            out = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
        except FileNotFoundError:
            return
        if not out[:3].strip().isdigit() or int(out.splitlines()[0]) < TOO_HOT:
            return
        print(f'  graphics card at {out.splitlines()[0]} °C: waiting 30 s', flush=True)
        time.sleep(30)


def render(spec: dict, work: Path, out: Path, quality: str = 'delivery', extra: tuple = ()) -> None:
    """Writes the silent film. Every piece is trimmed to its exact number of frames, so a two-hour film stays in sync."""
    store = work / 'pieces'
    store.mkdir(parents=True, exist_ok=True)
    parts, files = pieces(spec), []
    for n, (start, part) in enumerate(parts, 1):
        name = f'{zlib.crc32(json.dumps([part, quality, build_stamp()], sort_keys=True).encode()):08x}.mp4'
        files.append((store / name, round((start + part['duration']) * FPS) - round(start * FPS)))
        if (store / name).exists():
            print(f'  piece {n}/{len(parts)}: already rendered', flush=True)
            continue
        cool_down()
        page, unfinished = work / 'page_render', store / f'unfinished_{name}'
        shutil.rmtree(page, ignore_errors=True)
        build_project.build({**part, 'audio': None}, page)
        command = ['render', '.', '-o', unfinished, '--fps', FPS, '--quality', quality, '--workers', '1', '--low-memory-mode', *(['--gpu'] if has_nvenc() else []), *extra]
        began = time.time()
        for attempt in (1, 2):
            with open(work / 'render.log', 'a', encoding='utf-8') as log:
                code = hyperframes(*command, cwd=page, stdout=log, stderr=subprocess.STDOUT).returncode
            if not code and unfinished.exists():
                break
            print(f'  piece {n}/{len(parts)}: the renderer stopped (code {code})' + (', trying once more' if attempt == 1 else ''), flush=True)
        else:
            sys.exit(f'render failed, see {work / "render.log"}')
        os.replace(unfinished, store / name)
        shutil.rmtree(page, ignore_errors=True)
        print(f'  piece {n}/{len(parts)}: {part["duration"]:.0f} s of film in {time.time() - began:.0f} s', flush=True)
    for old in store.glob('*.mp4'):
        if old not in [f for f, _ in files]:
            old.unlink()
    if len(files) == 1:
        shutil.copy2(files[0][0], out)
        return
    graph = ';'.join(f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]' for i, (_, n) in enumerate(files))
    graph += ';' + ''.join(f'[v{i}]' for i in range(len(files))) + f'concat=n={len(files)}:v=1:a=0[v]'
    encoder = ['-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '19'] if has_nvenc() else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18']
    ffsafe.run([*FF, *sum((['-i', str(f)] for f, _ in files), []), '-filter_complex', graph, '-map', '[v]', *encoder, '-pix_fmt', 'yuv420p', '-r', str(FPS), str(out)])


@functools.lru_cache
def build_stamp() -> int:
    """Changes when a scene file changes, so an edited template is never served from an old piece."""
    return zlib.crc32(b''.join(f.read_bytes() for f in sorted((ROOT / 'templates').rglob('*')) if f.suffix in ('.js', '.css', '.py')))


if __name__ == '__main__':          # self-check of the cutting: nothing lost, nothing twice, every cut between two shots
    shots = [{'id': str(k), 'start': k * 7.0, 'end': k * 7.0 + 7, 'template': 'x', 'params': {}} for k in range(1000)]
    got = pieces({'duration': 7000.0, 'shots': shots, 'captions': [{'w': 'a', 'start': 500.0, 'end': 500.4}]})
    assert sum(len(p['shots']) for _, p in got) == 1000 and abs(sum(p['duration'] for _, p in got) - 7000) < 1e-6
    assert all(p['shots'][0]['start'] == 0 and p['duration'] <= PIECE for _, p in got) and sum(len(p['captions']) for _, p in got) == 1
    print(f'render ok: a film of {7000 / 60:.0f} minutes becomes {len(got)} pieces')
