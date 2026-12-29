#!/usr/bin/env python3
"""tools/motion-audit — is the picture really moving, or is it a still image with a camera move?

For every shot it measures optical flow (Farneback, 320 px wide, 10 samples a second), fits one global
similarity motion (translation + zoom + rotation) to the flow and removes it. Whatever is left is
independent motion: things moving inside the frame. A zoom, pan, push-in, Ken Burns, shake, wobble-free
parallax-free move or a fade over a flat photo leaves almost nothing, so it classifies as STILL.
Text regions are masked out so typing captions over a still never count as motion.

Shots come from --shots (shot_plan_v2.csv with start,end[,type,id] or a cues.json list with startSec/endSec),
otherwise from scene detection. Writes <out>/motion_report.csv and <out>/motion_summary.md and exits 1 when
any HARD TARGET of the chosen --profile (long | short) is missed.

Usage:
    python motion_audit.py renders/final_v2.mp4 --shots script/shot_plan_v2.csv --profile long --out renders/audit
    python motion_audit.py clip.mp4 --profile clip          # one clip: exit 0 = MOVING, 1 = STILL
    python motion_audit.py --selftest
"""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

W, H, SAMPLE_FPS = 320, 180, 10
RESIDUAL_PX = 0.30        # independent flow per 1/10 s at 320 px wide that counts as a moving pixel
DIFF_LEVEL = 14           # grey levels of change left after global-motion + gain compensation
MOVING_PIXEL_FRAC = 0.03  # a sample is moving when >= 3 % of the (non-text) frame moves on its own
CLIP_MOVING_PIXEL_FRAC = 0.094  # --profile clip: calibrated 25 Dec 2026 on 10 i2v clips vs 10 smooth zooms (calibration/CALIBRATION.md)
MOVING_SAMPLE_FRAC = 0.5  # a shot is MOVING when at least half of its samples are moving
MIN_ACTIVE_CELLS = 2      # ... and the motion is not confined to one cell of a 4x4 grid

PROFILES = {
    'long': dict(moving_min=85.0, still_max=12.0, still_max_sec=300.0, window=20.0, window_moving_min=17.0,
                 still_shot_max=5.0, hook_sec=120.0, max_shot=8.0),
    'short': dict(moving_min=90.0, still_max=8.0, still_max_sec=None, window=None, window_moving_min=None,
                  still_shot_max=5.0, hook_sec=2.0, max_shot=3.0),
}


def read_samples(video: Path):
    """Yields grey 320x180 frames at 10 fps, decoded on the GPU when possible (keeps the CPU cool)."""
    base = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-threads', '4']
    tail = ['-i', str(video), '-vf', f'fps={SAMPLE_FPS},scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-']
    for cmd in (base + ['-hwaccel', 'cuda'] + tail, base + tail):
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        count = 0
        while True:
            buf = proc.stdout.read(W * H)
            if len(buf) < W * H:
                break
            count += 1
            yield np.frombuffer(buf, np.uint8).reshape(H, W)
        proc.wait()
        if count:
            return


def text_mask(gray: np.ndarray) -> np.ndarray:
    """True where text-like blobs sit (high-contrast strokes in short wide runs), dilated."""
    grad = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    _, bw = cv2.threshold(grad, 60, 255, cv2.THRESH_BINARY)
    bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 2)))
    n, _, stats, _ = cv2.connectedComponentsWithStats(bw, connectivity=8)
    mask = np.zeros_like(gray, np.uint8)
    for x, y, w, h, area in stats[1:n]:
        if 4 <= h <= 34 and w >= 2.0 * h and area >= 0.25 * w * h:
            mask[y:y + h, x:x + w] = 1
    return cv2.dilate(mask, np.ones((5, 5), np.uint8)).astype(bool)


GRID_X, GRID_Y = np.meshgrid(np.arange(W, dtype=np.float32) - W / 2, np.arange(H, dtype=np.float32) - H / 2)


def sample_motion(prev: np.ndarray, cur: np.ndarray) -> dict:
    flow = cv2.calcOpticalFlowFarneback(prev, cur, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    u, v = flow[..., 0], flow[..., 1]
    keep = ~(text_mask(prev) | text_mask(cur))
    if keep.mean() < 0.2:
        keep[:] = True
    # global similarity model: u = tx + s*x - r*y ; v = ty + r*x + s*y  (pan, zoom, rotation, shake)
    xs, ys = GRID_X[keep][::7], GRID_Y[keep][::7]
    us, vs = u[keep][::7], v[keep][::7]
    ones, zeros = np.ones_like(xs), np.zeros_like(xs)
    a = np.vstack([np.column_stack([ones, zeros, xs, -ys]), np.column_stack([zeros, ones, ys, xs])])
    b = np.concatenate([us, vs])
    tx, ty, s, r = np.linalg.lstsq(a, b, rcond=None)[0]
    ru = u - (tx + s * GRID_X - r * GRID_Y)
    rv = v - (ty + r * GRID_X + s * GRID_Y)
    residual = np.hypot(ru, rv)
    # appearance change left after warping prev by the global model and matching brightness (fades, drawing)
    m = np.float32([[1 + s, -r, tx - s * W / 2 + r * H / 2], [r, 1 + s, ty - r * W / 2 - s * H / 2]])
    warped = cv2.warpAffine(prev, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    gain = (cur[keep].mean() + 1) / (warped[keep].mean() + 1)
    diff = np.abs(cur.astype(np.float32) - warped * gain)
    edge = cv2.dilate(cv2.Canny(prev, 60, 160), np.ones((3, 3), np.uint8)).astype(bool)  # resampling noise on edges
    moving = keep & ((residual > RESIDUAL_PX) | ((diff > DIFF_LEVEL) & ~edge))
    frac = float(moving.sum() / max(1, keep.sum()))
    cells = sum(moving[gy * H // 4:(gy + 1) * H // 4, gx * W // 4:(gx + 1) * W // 4].mean() > 0.02
                for gy in range(4) for gx in range(4))
    return dict(frac=frac, cells=int(cells), residual=float(np.median(residual[keep])),
                global_px=float(np.hypot(tx, ty) + abs(s) * W / 2), luma=float(cur.mean() / 255))


def analyse(video: Path):
    """Returns (per-sample metric list, scene-cut times)."""
    samples, cuts, prev, prev_hist = [], [], None, None
    for i, frame in enumerate(read_samples(video)):
        hist = cv2.calcHist([frame], [0], None, [32], [0, 256]).ravel()
        hist /= hist.sum() + 1e-9
        if prev is not None:
            metric = sample_motion(prev, frame)
            metric['t'] = i / SAMPLE_FPS
            samples.append(metric)
            if 0.5 * np.abs(hist - prev_hist).sum() > 0.35 and np.abs(frame.astype(int) - prev).mean() > 18:
                cuts.append(i / SAMPLE_FPS)
        prev, prev_hist = frame, hist
    return samples, cuts


def load_shots(path: Path | None, cuts, duration):
    if path is None:
        edges = [0.0] + [c for c in cuts if 0.3 < c < duration - 0.3] + [duration]
        return [dict(id=f'shot_{k + 1:03d}', start=a, end=b, plan='') for k, (a, b) in enumerate(zip(edges, edges[1:])) if b - a > 0.05]
    if path.suffix.lower() == '.json':
        rows = json.loads(path.read_text(encoding='utf-8'))
        rows = rows['shots'] if isinstance(rows, dict) else rows   # motion-kit spec or cues.json list
        return [dict(id=r.get('id', f'shot_{k + 1:03d}'), start=float(r.get('startSec', r.get('start'))),
                     end=float(r.get('endSec', r.get('end'))), plan=r.get('type', r.get('template', '')))
                for k, r in enumerate(rows)]
    with path.open(encoding='utf-8-sig') as fh:
        return [dict(id=r.get('id') or f'shot_{k + 1:03d}', start=float(r['start']), end=float(r['end']), plan=r.get('type', ''))
                for k, r in enumerate(csv.DictReader(fh))]


def classify(shots, samples, pixel_frac=MOVING_PIXEL_FRAC):
    for shot in shots:
        inside = [s for s in samples if shot['start'] <= s['t'] - 0.05 < shot['end'] and s['t'] - 0.1 >= shot['start']]
        if not inside:  # very short shot: use the nearest sample
            inside = sorted(samples, key=lambda s: abs(s['t'] - (shot['start'] + shot['end']) / 2))[:1]
        moving = [s['frac'] >= pixel_frac and s['cells'] >= MIN_ACTIVE_CELLS for s in inside]
        shot.update(moving_samples=float(np.mean(moving)) if inside else 0.0,
                    frac=float(np.median([s['frac'] for s in inside])) if inside else 0.0,
                    cells=float(np.median([s['cells'] for s in inside])) if inside else 0.0,
                    global_px=float(np.median([s['global_px'] for s in inside])) if inside else 0.0,
                    luma=float(np.mean([s['luma'] for s in inside])) if inside else 0.0)
        shot['class'] = 'MOVING' if shot['moving_samples'] >= MOVING_SAMPLE_FRAC else 'STILL'
        shot['dur'] = shot['end'] - shot['start']
    return shots


def summarise(shots, duration, profile):
    rules = PROFILES[profile]
    still = sum(s['dur'] for s in shots if s['class'] == 'STILL')
    moving = duration - still
    second_moving = np.ones(int(np.ceil(duration)), bool)
    for s in shots:
        if s['class'] == 'STILL':
            second_moving[int(s['start']):int(np.ceil(s['end']))] = False
    worst = None
    if rules['window'] and duration >= rules['window']:
        w = int(rules['window'])
        sums = np.convolve(second_moving.astype(int), np.ones(w, int), 'valid')
        k = int(sums.argmin())
        worst = (float(sums[k]), k)
    longest = max([s['dur'] for s in shots if s['class'] == 'STILL'] or [0.0])
    back_to_back = [(a['id'], b['id']) for a, b in zip(shots, shots[1:]) if a['class'] == b['class'] == 'STILL']
    hook_still = [s['id'] for s in shots if s['class'] == 'STILL' and s['start'] < rules['hook_sec']]
    long_shots = [s['id'] for s in shots if s['dur'] > rules['max_shot'] + 0.05]
    per_minute = [float(second_moving[m * 60:(m + 1) * 60].mean() * 100) for m in range(int(np.ceil(duration / 60)))]
    fails = []
    if moving / duration * 100 < rules['moving_min']:
        fails.append(f"MOVING {moving / duration * 100:.1f}% < {rules['moving_min']}%")
    if still / duration * 100 > rules['still_max']:
        fails.append(f"STILL {still / duration * 100:.1f}% > {rules['still_max']}%")
    if rules['still_max_sec'] and still > rules['still_max_sec']:
        fails.append(f"STILL {still:.0f}s > {rules['still_max_sec']:.0f}s")
    if worst and worst[0] < rules['window_moving_min']:
        fails.append(f"worst {rules['window']:.0f}s window has {worst[0]:.0f}s MOVING at {worst[1]}s")
    if longest > rules['still_shot_max'] + 0.05:
        fails.append(f"longest STILL shot {longest:.1f}s > {rules['still_shot_max']}s")
    if back_to_back:
        fails.append(f"{len(back_to_back)} STILL-STILL pairs (first {back_to_back[0]})")
    if hook_still:
        fails.append(f"STILL inside the first {rules['hook_sec']:.0f}s: {hook_still[:5]}")
    if long_shots:
        fails.append(f"{len(long_shots)} shots longer than {rules['max_shot']}s (first {long_shots[:5]})")
    return dict(duration=duration, moving=moving, still=still, moving_pct=moving / duration * 100,
                still_pct=still / duration * 100, worst=worst, longest_still=longest, back_to_back=len(back_to_back),
                per_minute=per_minute, shots=len(shots), fails=fails,
                avg_luma=float(np.average([s['luma'] for s in shots], weights=[s['dur'] for s in shots])) * 100)


def write_report(video, shots, summary, out: Path, profile):
    out.mkdir(parents=True, exist_ok=True)
    stem = video.stem
    with (out / f'{stem}_motion_report.csv').open('w', newline='', encoding='utf-8') as fh:
        writer = csv.writer(fh)
        writer.writerow(['id', 'start', 'end', 'dur', 'class', 'plan_type', 'moving_samples', 'moving_frac', 'active_cells', 'global_px', 'luma'])
        for s in shots:
            writer.writerow([s['id'], f"{s['start']:.2f}", f"{s['end']:.2f}", f"{s['dur']:.2f}", s['class'], s['plan'],
                             f"{s['moving_samples']:.2f}", f"{s['frac']:.3f}", f"{s['cells']:.1f}", f"{s['global_px']:.2f}", f"{s['luma']:.2f}"])
    worst = f"{summary['worst'][0]:.0f}s MOVING (window starting {summary['worst'][1]}s)" if summary['worst'] else 'n/a'
    lines = [f'# Motion audit — {video.name} ({profile})', '',
             f"- Duration {summary['duration']:.1f}s, {summary['shots']} shots, average luma {summary['avg_luma']:.0f}%",
             f"- MOVING {summary['moving']:.0f}s ({summary['moving_pct']:.1f}%) | STILL {summary['still']:.0f}s ({summary['still_pct']:.1f}%)",
             f"- Worst 20 s window: {worst}", f"- Longest STILL shot: {summary['longest_still']:.1f}s | STILL-STILL pairs: {summary['back_to_back']}",
             '- Per minute MOVING %: ' + ' '.join(f'{p:.0f}' for p in summary['per_minute']), '',
             f"## Verdict: {'PASS' if not summary['fails'] else 'FAIL'}"] + [f'- {f}' for f in summary['fails']]
    (out / f'{stem}_motion_summary.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return '\n'.join(lines)


def duration_of(video: Path) -> float:
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def audit(video: Path, shots_path: Path | None, profile: str, out: Path):
    samples, cuts = analyse(video)
    duration = duration_of(video)
    if profile == 'clip':
        shots = classify([dict(id=video.stem, start=0.0, end=duration, plan='')], samples, CLIP_MOVING_PIXEL_FRAC)
        return shots, None
    shots = classify(load_shots(shots_path, cuts, duration), samples)
    summary = summarise(shots, duration, profile)
    print(write_report(video, shots, summary, out, profile))
    return shots, summary


def selftest():
    """Ken Burns over a photo-like texture must be STILL; objects moving over it must be MOVING."""
    import tempfile
    rng = np.random.default_rng(3)
    base = cv2.GaussianBlur((rng.random((720, 1280)) * 255).astype(np.uint8), (0, 0), 6)
    base = cv2.normalize(base, None, 0, 255, cv2.NORM_MINMAX)
    with tempfile.TemporaryDirectory() as tmp:
        def write(name, frame_fn):
            path = Path(tmp) / name
            vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'mp4v'), 30, (640, 360))
            for f in range(120):
                vw.write(cv2.cvtColor(frame_fn(f), cv2.COLOR_GRAY2BGR))
            vw.release()
            return path

        def kenburns(f):
            z = 1 + 0.15 * f / 120
            m = cv2.getRotationMatrix2D((640 + f, 360), 0, z)
            return cv2.resize(cv2.warpAffine(base, m, (1280, 720)), (640, 360))

        def objects(f):
            frame = cv2.resize(base, (640, 360)).copy()
            for k in range(6):
                x, y = int(60 + k * 90 + 40 * np.sin(f / 9 + k)), int(80 + (f * (2 + k)) % 220)
                cv2.rectangle(frame, (x, y), (x + 50, y + 40), 230 if k % 2 else 20, -1)
            return frame

        still_shot = audit(write('kb.mp4', kenburns), None, 'clip', Path(tmp))[0][0]
        moving_shot = audit(write('obj.mp4', objects), None, 'clip', Path(tmp))[0][0]
        assert still_shot['class'] == 'STILL', still_shot
        assert moving_shot['class'] == 'MOVING', moving_shot
    print('selftest ok: Ken Burns -> STILL, moving objects -> MOVING')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('video', type=Path, nargs='?')
    parser.add_argument('--shots', type=Path)
    parser.add_argument('--profile', choices=['long', 'short', 'clip'], default='long')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--selftest', action='store_true')
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    if not args.video or not args.video.exists():
        sys.exit(f'video not found: {args.video}')
    shots, summary = audit(args.video, args.shots, args.profile, args.out or args.video.parent / 'audit')
    if args.profile == 'clip':
        s = shots[0]
        print(f"{args.video.name}: {s['class']} (moving samples {s['moving_samples']:.2f}, frac {s['frac']:.3f}, cells {s['cells']:.0f})")
        sys.exit(0 if s['class'] == 'MOVING' else 1)
    sys.exit(1 if summary['fails'] else 0)


if __name__ == '__main__':
    main()
