#!/usr/bin/env python3
"""Final audio + final video for a plan rendered part by part (an earlier film make_mix + make_final, generalised).

  python tools/render-from-plan/mix_final.py <episode> mix      -> renders/build/mix/master_mix.wav
  python tools/render-from-plan/mix_final.py <episode> final    -> renders/final.mp4 (parts joined under the master mix)
  python tools/render-from-plan/mix_final.py <episode> short S1 -> renders/shorts/S1_mix.mp4 (one Short + bed + SFX)

Master mix: the narration (voice/narration_final.wav) + one beatless music bed per part (data/parts.json "music":
music-bed --stem, ducked 12 dB under the voice) + the real SFX named in the plan's `sfx` column, each at about −24 dB,
placed at its shot's cut when that falls in a pause, else at the first pause in the shot (never over words), then a
two-pass loudnorm to −14 LUFS / TP −1.5. Final: the part videos (renders/parts/partNN.mp4) concatenated (re-encoded
NVENC, 30 fps CFR) with the master mix, cut at the audio length.
"""
import csv
import io
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'studio'))
import ffsafe  # noqa: E402


STUDIO = Path(__file__).resolve().parents[2]
FF = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']
SFX_DB = -24


def run(*a):
    ffsafe.run(FF + list(a))


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout)


def plan_rows(path):
    rows = list(csv.DictReader(io.StringIO(''.join(l for l in Path(path).read_text(encoding='utf-8').splitlines(True) if not l.startswith('#')))))
    for r in rows:
        r['start'], r['end'] = float(r['start']), float(r['end'])
    return rows


def pauses(words, a, b):
    """Gaps of >= 0.25 s between words inside [a, b]."""
    ws = [w for w in words if a - 1 <= w['start'] <= b + 1]
    return [(x['end'], y['start']) for x, y in zip(ws, ws[1:]) if y['start'] - x['end'] >= 0.25 and a <= x['end'] < b]


def sfx_events(rows, words, offset=0.0):
    ev = []
    for r in rows:
        f = (r.get('sfx') or '').strip()
        p = STUDIO / f
        if not f or f.upper() in ('N/A', 'NONE') or not p.exists():
            continue
        gaps = pauses(words, r['start'] - 0.3, r['end'])
        t = next((g0 for g0, g1 in gaps if g1 - g0 >= 0.25), None)
        if t is not None:
            ev.append((round(t + 0.03 - offset, 3), p))
    return ev


def mix(voice, beds, sfx, out, lead=0.0):
    """voice + music stems (already ducked, on the voice timeline) + SFX -> loudnorm -14 LUFS / TP -1.5."""
    import wave
    import numpy as np
    inputs, labels = ['-i', str(voice)], ['[0:a]']
    for i, bed_p in enumerate(beds, 1):
        inputs += ['-i', str(bed_p)]
        labels.append(f'[{i}:a]')
    if sfx:
        n_samp = int(round(dur(voice) * 48000)) + 48000
        sfx_buf = np.zeros((n_samp, 2), dtype=np.float32)
        gain = 10 ** (SFX_DB / 20.0)
        cache = {}
        for t, p in sfx:
            if p not in cache:
                raw = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(p),
                                      '-af', 'aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=1.6:d=0.4',
                                      '-t', '2.0', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'],
                                     capture_output=True, check=True).stdout
                cache[p] = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2) * gain
            arr = cache[p]
            idx = max(0, int(round((t + lead) * 48000)))
            end = min(n_samp, idx + len(arr))
            if end > idx:
                sfx_buf[idx:end] += arr[:end - idx]
        sfx_wav = out.with_suffix('.sfx.wav')
        pcm = np.clip(sfx_buf * 32767.0, -32768, 32767).astype(np.int16)
        with wave.open(str(sfx_wav), 'wb') as wf:
            wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(48000); wf.writeframes(pcm.tobytes())
        inputs += ['-i', str(sfx_wav)]
        labels.append(f'[{len(beds) + 1}:a]')
    tmp = out.with_suffix('.pre.wav')
    graph = ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first[m]'
    run(*inputs, '-filter_complex', graph, '-map', '[m]', '-ar', '48000', '-ac', '2', str(tmp))
    if sfx:
        sfx_wav.unlink(missing_ok=True)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(tmp), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    run('-i', str(tmp), '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:"
        f"measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true", '-ar', '48000', '-c:a', 'pcm_s24le', str(out))
    tmp.unlink()


def bed(voice, track, out, a=None, b=None, duck=12):
    """Ducked music stem for voice[a:b] (music-bed --stem). later parts.json sets duck 18 ."""
    src = voice
    if a is not None:
        src = out.with_name(out.stem + '_voice.wav')
        run('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', str(voice), '-ar', '48000', '-ac', '2', str(src))
    subprocess.run([sys.executable, str(STUDIO / 'tools' / 'audio' / 'music_bed.py'), '--voice', str(src), '--music', str(track), '--out', str(out), '--stem', '--duck', str(duck)], check=True)
    return out


def main():
    if len(sys.argv) < 3 or '--help' in sys.argv:
        sys.exit(__doc__)
    ep, what = Path(sys.argv[1]).resolve(), sys.argv[2]
    parts = json.loads((ep / 'data' / 'parts.json').read_text(encoding='utf-8'))
    music = STUDIO / parts['music']['folder']
    duck = parts['music'].get('duck', 12)
    work = ep / 'renders' / 'build' / 'mix'
    work.mkdir(parents=True, exist_ok=True)
    if what == 'mix':
        rows = plan_rows(ep / 'script' / 'shot_plan.csv')
        words = json.loads((ep / 'voice' / 'words.json').read_text(encoding='utf-8'))
        voice = ep / 'voice' / 'narration_final.wav'
        stems = []
        for n in sorted(k for k in parts if re.fullmatch(r'\d\d', k)):
            lo, hi = parts[n]
            beats = [r['beat'] for r in rows]   # plan order (later beats such as 18a are not numbers)
            rs = rows[beats.index(str(lo)):len(beats) - beats[::-1].index(str(hi))]
            a, b = rs[0]['start'], rs[-1]['end']
            stem = bed(voice, music / parts['music'][n], work / f'bed{n}.wav', a, b, duck)
            padded = work / f'bed{n}_tl.wav'   # the stem on the whole timeline
            run('-i', str(stem), '-af', f'adelay={int(a * 1000)}:all=1,apad=whole_dur={dur(voice):.3f}', '-ar', '48000', '-ac', '2', str(padded))
            stems.append(padded)
        mix(voice, stems, sfx_events(rows, words), work / 'master_mix.wav')
        print(work / 'master_mix.wav', f'{dur(work / "master_mix.wav"):.2f} s')
    elif what == 'final':
        files = sorted((ep / 'renders' / 'parts').glob('part[0-9][0-9].mp4'))
        segs = [json.loads((ep / 'renders' / 'build' / f'{p.stem}_cues.json').read_text(encoding='utf-8'))['segments'][0] for p in files]
        frames = [round(b * 30) - round(a * 30) for a, b in segs]   # frame-exact: each part keeps exactly its share of the timeline
        master = work / 'master_mix.wav'
        out = ep / 'renders' / 'final.mp4'
        inputs = sum((['-i', str(p)] for p in files), []) + ['-i', str(master)]
        graph = ';'.join(f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS,fps=30[v{i}]' for i, n in enumerate(frames))
        graph += ';' + ''.join(f'[v{i}]' for i in range(len(files))) + f'concat=n={len(files)}:v=1:a=0[v]'
        run(*inputs, '-filter_complex', graph, '-map', '[v]', '-map', f'{len(files)}:a', '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20',
            '-threads', '2', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', str(out))
        print(out, f'{dur(out):.2f} s (mix {dur(master):.2f} s)')
    elif what == 'short':
        s = sys.argv[3]
        rows = plan_rows(ep / 'script' / f'shorts_plan_{s}.csv')
        wj = json.loads((ep / 'voice' / 'shorts' / 'words' / f'{s}.json').read_text(encoding='utf-8'))
        words = [w for seg in wj['segments'] for w in seg.get('words', [])] if isinstance(wj, dict) else wj
        voice = ep / 'voice' / 'shorts' / f'{s}.wav'
        stem = bed(voice, music / parts['music']['shorts'].get(s, parts['music']['01']), work / f'{s}_bed.wav', duck=duck)
        mix(voice, [stem], sfx_events(rows, words), work / f'{s}_mix.wav')
        video = ep / 'renders' / 'shorts' / f'{s}.mp4'
        out = video.with_name(f'{s}_mix.mp4')
        run('-i', str(video), '-i', str(work / f'{s}_mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
            '-af', f'apad=whole_dur={dur(video):.3f}', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
            '-shortest', '-movflags', '+faststart', str(out))
        print(out)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
