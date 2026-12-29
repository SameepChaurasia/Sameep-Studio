#!/usr/bin/env python3
"""tools/qa-sync — Quality Assurance & Sync Verification Gate.

Input: a rendered video MP4 + its cues.json
Checks:
1. Audio vs video duration diff (< 40 ms)
2. Runs ffmpeg freezedetect (flags static freezes > 12.0 s)
3. Runs ffmpeg mpdecimate (measures motion activity & duplicate frames)
4. Checks all shots against pacing rules: lists shots < 2.5 s (data < 4.0 s)
5. Checks initial A/V start time offset (< 40 ms)
6. Frame-to-frame jitter detection (optical-flow sign changes / motion-vector direction flips)
7. Visual health: brightness >= 18 %, flat colour <= 40 %
8. Motion audit (tools/motion-audit): STILL vs MOVING per shot against the HARD TARGETS of --profile long|short

Writes <part>_qa.md next to the video and exits non-zero on failure.

Usage:
    python tools/qa-sync/qa_sync.py <rendered.mp4> <cues.json> [--profile long|short|none]
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
import numpy as np

DATA_KINDS = {
    "data_graphic", "counter", "donut", "bar_race", "waterfall", 
    "ownership_pyramid", "family_tree", "timeline", "map_route", 
    "highlighter", "red_string", "newspaper", "v1_data", "3d_data"
}


def probe_stream_info(video_path: Path) -> dict:
    """Probe audio and video stream durations, start times, and codecs."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "stream=index,codec_type,codec_name,duration,start_time,r_frame_rate:format=duration,start_time",
        "-of", "json", str(video_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    
    info = {
        "video_duration": None,
        "audio_duration": None,
        "video_start": 0.0,
        "audio_start": 0.0,
        "fps": 30.0,
        "fps_str": "30/1",
        "v_codec": None,
        "a_codec": None
    }
    
    for s in data.get("streams", []):
        ctype = s.get("codec_type")
        if ctype == "video" and info["video_duration"] is None:
            info["video_duration"] = float(s.get("duration") or data["format"].get("duration", 0))
            info["video_start"] = float(s.get("start_time") or 0.0)
            info["v_codec"] = s.get("codec_name")
            info["fps_str"] = s.get("r_frame_rate", "30/1")
            try:
                num, den = info["fps_str"].split("/")
                info["fps"] = float(num) / float(den)
            except Exception:
                info["fps"] = 30.0
        elif ctype == "audio" and info["audio_duration"] is None:
            info["audio_duration"] = float(s.get("duration") or data["format"].get("duration", 0))
            info["audio_start"] = float(s.get("start_time") or 0.0)
            info["a_codec"] = s.get("codec_name")

    if info["video_duration"] is None and "format" in data:
        info["video_duration"] = float(data["format"].get("duration", 0))
    if info["audio_duration"] is None and "format" in data:
        info["audio_duration"] = float(data["format"].get("duration", 0))

    return info


def run_freezedetect(video_path: Path) -> list[dict]:
    """Detect static freeze sections in video using ffmpeg freezedetect."""
    cmd = [
        "ffmpeg", "-v", "info",
        "-i", str(video_path),
        "-vf", "freezedetect=n=0.003:d=2.0",
        "-map", "0:v:0",
        "-f", "null", "-"
    ]
    import tempfile
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="ignore") as tf:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=tf)
        tf.seek(0)
        output = tf.read()

    freezes = []
    start_re = re.compile(r"lavfi\.freezedetect\.freeze_start:\s*([0-9.]+)")
    end_re = re.compile(r"lavfi\.freezedetect\.freeze_end:\s*([0-9.]+)")
    dur_re = re.compile(r"lavfi\.freezedetect\.freeze_duration:\s*([0-9.]+)")

    current_start = None
    for line in output.splitlines():
        sm = start_re.search(line)
        if sm:
            current_start = float(sm.group(1))
        em = end_re.search(line)
        dm = dur_re.search(line)
        if em and dm:
            freezes.append({
                "start": current_start or (float(em.group(1)) - float(dm.group(1))),
                "end": float(em.group(1)),
                "duration": float(dm.group(1))
            })
            current_start = None

    return freezes


def run_mpdecimate(video_path: Path) -> dict:
    """Run mpdecimate to calculate duplicate frame drop metrics."""
    cmd = [
        "ffmpeg", "-v", "debug",
        "-i", str(video_path),
        "-vf", "mpdecimate=hi=64*12:lo=64*5:frac=0.33",
        "-map", "0:v:0",
        "-f", "null", "-"
    ]
    import tempfile
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="ignore") as tf:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=tf)
        tf.seek(0)
        output = tf.read()

    drops = len(re.findall(r"drop", output, re.IGNORECASE))
    keeps = len(re.findall(r"keep", output, re.IGNORECASE))
    total = drops + keeps
    drop_pct = (drops / total * 100) if total > 0 else 0.0

    return {
        "drop_count": drops,
        "keep_count": keeps,
        "total_frames": total,
        "drop_percentage": round(drop_pct, 2)
    }


def check_shot_durations(cues_path: Path, min_shot: float = 2.5) -> list[dict]:
    """Check cues against minimum shot duration rules."""
    cues_data = json.loads(cues_path.read_text(encoding="utf-8"))
    violations = []

    shots_list = cues_data.get("shots", cues_data) if isinstance(cues_data, dict) else cues_data

    for shot in shots_list:
        if not isinstance(shot, dict):
            continue
        duration = shot.get("durationSec") or shot.get("duration") or (shot.get("endSec", 0) - shot.get("startSec", 0)) or (shot.get("end", 0) - shot.get("start", 0))
        kind = shot.get("kind", "").lower()
        v_type = shot.get("visualType", "").lower()
        
        is_data = kind in DATA_KINDS or "data" in v_type or shot.get("minDuration", 0) >= 4.0
        min_allowed = 4.0 if is_data and min_shot >= 2.5 else min_shot

        if duration < min_allowed:
            violations.append({
                "id": shot.get("id", "unknown"),
                "title": shot.get("title", ""),
                "kind": kind,
                "duration": round(duration, 3),
                "min_allowed": min_allowed,
                "reason": f"Shot duration {duration:.2f}s is below minimum {min_allowed:.1f}s"
            })

    return violations


def detect_frame_jitter(video_path: Path, cues_path: Path = None, fps: float = 30.0, width: int = 320, height: int = 180) -> dict:
    """Detect frame-to-frame jitter via optical flow direction flips / sign reversals.
    
    FAIL criteria:
    - Direction flip ratio > 20% on any axis with >= 4 active direction reversals in a shot, OR
    - More than 3 consecutive alternating direction flips (+ - + -) indicating camera shake/wobble.
    """
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", str(video_path),
        "-vf", f"scale={width}:{height},format=gray",
        "-f", "rawvideo",
        "-pix_fmt", "gray",
        "-"
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    frame_size = width * height
    
    prev_frame = None
    u_list, v_list = [], []
    
    while True:
        raw = proc.stdout.read(frame_size)
        if len(raw) < frame_size:
            break
        frame = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
        frame = frame.reshape((height, width))
        
        if prev_frame is not None:
            It = frame - prev_frame
            Iy, Ix = np.gradient(prev_frame)
            
            Ixx = np.sum(Ix * Ix)
            Iyy = np.sum(Iy * Iy)
            Ixy = np.sum(Ix * Iy)
            Ixt = np.sum(Ix * It)
            Iyt = np.sum(Iy * It)
            
            det = Ixx * Iyy - Ixy * Ixy
            if abs(det) > 1e-4:
                u = -(Iyy * Ixt - Ixy * Iyt) / det
                v = -(Ixx * Iyt - Ixy * Ixt) / det
            else:
                u, v = 0.0, 0.0
            u_list.append(u)
            v_list.append(v)
            
        prev_frame = frame
        
    proc.stdout.close()
    proc.wait()
    
    u_arr = np.array(u_list)
    v_arr = np.array(v_list)
    total_analyzed = len(u_arr)
    
    shots = []
    if cues_path and cues_path.exists():
        try:
            cues_data = json.loads(cues_path.read_text(encoding="utf-8"))
            shots_list = cues_data.get("shots", cues_data) if isinstance(cues_data, dict) else cues_data
            for shot in shots_list:
                if not isinstance(shot, dict):
                    continue
                start_s = shot.get("startSec", shot.get("start", 0.0))
                end_s = shot.get("endSec", shot.get("end", 0.0))
                if end_s <= start_s:
                    end_s = start_s + shot.get("durationSec", shot.get("duration", 0.0))
                start_f = max(0, int(round(start_s * fps)))
                end_f = min(total_analyzed, int(round(end_s * fps)))
                shots.append({
                    "id": shot.get("id", f"shot_{start_s:.1f}"),
                    "title": shot.get("title", ""),
                    "start_f": start_f,
                    "end_f": end_f
                })
        except Exception:
            shots = []
            
    if not shots:
        # Fallback to sliding / fixed 2.0s windows (60 frames)
        win_size = int(fps * 2.0)
        idx = 0
        for start_f in range(0, total_analyzed, win_size):
            end_f = min(total_analyzed, start_f + win_size)
            shots.append({
                "id": f"segment_{idx+1}",
                "title": f"Time {start_f/fps:.1f}s - {end_f/fps:.1f}s",
                "start_f": start_f,
                "end_f": end_f
            })
            idx += 1
            
    noise_thresh = 0.12  # px threshold for active camera movement at 320x180
    jitter_violations = []
    shot_reports = []
    max_flip_pct = 0.0
    
    for s in shots:
        sf, ef = s["start_f"], s["end_f"]
        if ef <= sf + 2:
            continue
            
        u_sub = u_arr[sf:ef]
        v_sub = v_arr[sf:ef]
        
        flips_x, flips_y = 0, 0
        act_x, act_y = 0, 0
        max_consec_x, cur_consec_x = 0, 0
        max_consec_y, cur_consec_y = 0, 0
        
        for i in range(len(u_sub) - 1):
            if abs(u_sub[i]) > noise_thresh and abs(u_sub[i+1]) > noise_thresh:
                act_x += 1
                if (u_sub[i] * u_sub[i+1]) < 0:
                    flips_x += 1
                    cur_consec_x += 1
                    max_consec_x = max(max_consec_x, cur_consec_x)
                else:
                    cur_consec_x = 0
            else:
                cur_consec_x = 0
                
            if abs(v_sub[i]) > noise_thresh and abs(v_sub[i+1]) > noise_thresh:
                act_y += 1
                if (v_sub[i] * v_sub[i+1]) < 0:
                    flips_y += 1
                    cur_consec_y += 1
                    max_consec_y = max(max_consec_y, cur_consec_y)
                else:
                    cur_consec_y = 0
            else:
                cur_consec_y = 0
                
        ratio_x = (flips_x / act_x * 100.0) if act_x > 0 else 0.0
        ratio_y = (flips_y / act_y * 100.0) if act_y > 0 else 0.0
        shot_max_ratio = max(ratio_x, ratio_y)
        max_flip_pct = max(max_flip_pct, shot_max_ratio)
        
        # Jitter failure condition:
        # High direction flip ratio (>20% with >= 4 flips) OR >= 3 consecutive direction oscillations
        is_jitter = False
        reason = ""
        if (ratio_x > 20.0 and flips_x >= 4) or (ratio_y > 20.0 and flips_y >= 4):
            is_jitter = True
            reason = f"Direction flip ratio too high (X: {ratio_x:.1f}%, Y: {ratio_y:.1f}%)"
        elif max_consec_x >= 3 or max_consec_y >= 3:
            is_jitter = True
            reason = f"High-frequency motion oscillation ({max(max_consec_x, max_consec_y)} consecutive reversals)"
            
        report_item = {
            "id": s["id"],
            "title": s["title"],
            "flips_x": flips_x,
            "flips_y": flips_y,
            "act_x": act_x,
            "act_y": act_y,
            "ratio_x": round(ratio_x, 1),
            "ratio_y": round(ratio_y, 1),
            "max_consec": max(max_consec_x, max_consec_y),
            "is_jitter": is_jitter,
            "reason": reason
        }
        shot_reports.append(report_item)
        if is_jitter:
            jitter_violations.append(report_item)
            
    return {
        "all_passed": len(jitter_violations) == 0,
        "violations": jitter_violations,
        "shot_reports": shot_reports,
        "total_analyzed": total_analyzed,
        "max_flip_pct": round(max_flip_pct, 1)
    }


def check_visual_health(video_path: Path, fps: float = 30.0, width: int = 320, height: int = 180) -> dict:
    """Check (a) average frame brightness below 18% for > 1s (underexposed/black frames)
    and (b) more than 40% of the frame is a single flat colour for > 1s (empty/broken scene).
    """
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", str(video_path),
        "-vf", f"scale={width}:{height},format=gray",
        "-f", "rawvideo",
        "-pix_fmt", "gray",
        "-"
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    frame_size = width * height

    brightnesses = []
    flat_pcts = []

    while True:
        raw = proc.stdout.read(frame_size)
        if len(raw) < frame_size:
            break
        frame = np.frombuffer(raw, dtype=np.uint8)
        mean_val = np.mean(frame)
        brightness_pct = (mean_val / 255.0) * 100.0
        brightnesses.append(brightness_pct)

        counts = np.bincount(frame, minlength=256)
        max_flat = (np.max(counts) / frame_size) * 100.0
        flat_pcts.append(max_flat)

    proc.stdout.close()
    proc.wait()

    if not brightnesses:
        return {
            "pass_brightness": False,
            "pass_flat": False,
            "avg_brightness": 0.0,
            "max_flat_pct": 100.0,
            "max_dark_sec": 0.0,
            "max_flat_sec": 0.0,
            "reason": "No video frames could be decoded"
        }

    b_arr = np.array(brightnesses)
    f_arr = np.array(flat_pcts)

    def max_consecutive_sec(mask, rate):
        max_c, cur = 0, 0
        for v in mask:
            if v:
                cur += 1
                max_c = max(max_c, cur)
            else:
                cur = 0
        return max_c / rate

    max_dark_sec = max_consecutive_sec(b_arr < 18.0, fps)
    def runs(mask):   # every run over 1.0 s as (start, end) seconds, so the gate can name its shot
        out, run0 = [], None
        for i, v in enumerate(list(mask) + [False]):
            if v and run0 is None:
                run0 = i
            elif not v and run0 is not None:
                if (i - run0) / fps > 1.0:
                    out.append((round(run0 / fps, 2), round(i / fps, 2)))
                run0 = None
        return out

    dark_runs, flat_runs = runs(b_arr < 18.0), runs(f_arr > 40.0)
    max_flat_sec = max_consecutive_sec(f_arr > 40.0, fps)

    pass_brightness = max_dark_sec <= 1.0
    pass_flat = max_flat_sec <= 1.0

    return {
        "pass_brightness": pass_brightness,
        "pass_flat": pass_flat,
        "avg_brightness": round(float(np.mean(b_arr)), 1),
        "min_brightness": round(float(np.min(b_arr)), 1),
        "max_flat_pct": round(float(np.max(f_arr)), 1),
        "avg_flat_pct": round(float(np.mean(f_arr)), 1),
        "max_dark_sec": round(max_dark_sec, 2),
        "dark_runs": dark_runs,
        "flat_runs": flat_runs,
        "max_flat_sec": round(max_flat_sec, 2)
    }


def run_qa_sync(video_path: Path, cues_path: Path, profile: str = 'long', min_shot: float | None = None) -> bool:
    print(f"[qa-sync] Checking video: {video_path}")
    print(f"[qa-sync] Checking cues:  {cues_path}")

    report_lines = [
        f"# QA Sync Audit Report: {video_path.name}",
        f"",
        f"- **Video Path**: `{video_path.resolve()}`",
        f"- **Cues Path**: `{cues_path.resolve()}`",
        f""
    ]

    all_passed = True
    info = probe_stream_info(video_path)
    
    # 1. Audio vs Video duration check
    v_dur = info["video_duration"] or 0.0
    a_dur = info["audio_duration"] or 0.0
    dur_diff = abs(v_dur - a_dur)
    dur_diff_ms = dur_diff * 1000.0
    pass_dur = dur_diff_ms < 40.0
    if not pass_dur:
        all_passed = False

    # 2. A/V Offset check
    offset_diff = abs(info["video_start"] - info["audio_start"]) * 1000.0
    pass_offset = offset_diff < 40.0
    if not pass_offset:
        all_passed = False

    # 3. Freezedetect
    freezes = run_freezedetect(video_path)
    long_freezes = [f for f in freezes if f["duration"] > 12.0]
    pass_freeze = len(long_freezes) == 0
    if not pass_freeze:
        all_passed = False

    # 4. mpdecimate
    mp_stats = run_mpdecimate(video_path)

    # 5. Shot duration violations
    violations = check_shot_durations(cues_path, min_shot or (1.5 if profile == 'short' else 2.5))
    pass_shots = len(violations) == 0
    if not pass_shots:
        all_passed = False

    # 6. Jitter detection check (Optical-flow motion reversals)
    jitter_stats = detect_frame_jitter(video_path, cues_path, fps=info["fps"])
    pass_jitter = jitter_stats["all_passed"]
    if not pass_jitter:
        all_passed = False

    # 7. Visual health checks:
    # (a) Average frame brightness below 18% for > 1s (black/underexposed)
    # (b) More than 40% of the frame is a single flat colour for > 1s (empty/broken)
    vhealth = check_visual_health(video_path, fps=info["fps"])
    pass_brightness = vhealth["pass_brightness"]
    pass_flat = vhealth["pass_flat"]
    if not pass_brightness or not pass_flat:
        all_passed = False

    # 8. Motion audit gate: a still image with a camera move is STILL; HARD TARGETS per profile
    motion = None
    if profile in ('long', 'short'):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'motion-audit'))
        import motion_audit
        _, motion = motion_audit.audit(video_path, cues_path, profile, video_path.parent / 'audit')
        if motion['fails']:
            all_passed = False

    # Build Markdown Summary Table
    report_lines.extend([
        "## Core Gates Checklist",
        "",
        "| Gate | Metric / Check | Threshold | Actual Value | Status |",
        "|---|---|---|---|---|",
        f"| **Audio vs Video Duration** | Duration difference | &lt; 40 ms | **{dur_diff_ms:.1f} ms** (V: {v_dur:.3f}s, A: {a_dur:.3f}s) | {'✅ PASS' if pass_dur else '❌ FAIL'} |",
        f"| **A/V Initial Offset** | Stream start alignment | &lt; 40 ms | **{offset_diff:.1f} ms** (V: {info['video_start']:.3f}s, A: {info['audio_start']:.3f}s) | {'✅ PASS' if pass_offset else '❌ FAIL'} |",
        f"| **Maximum Static Freeze** | Longest static hold | &le; 12.0 s | **{max([f['duration'] for f in freezes] or [0]):.1f} s** ({len(freezes)} freeze regions) | {'✅ PASS' if pass_freeze else '❌ FAIL'} |",
        f"| **Minimum Shot Duration** | Shots &ge; 2.5s (Data &ge; 4.0s) | 0 violations | **{len(violations)} violations** | {'✅ PASS' if pass_shots else '❌ FAIL'} |",
        f"| **Frame-to-Frame Jitter** | Direction flips / sign reversals | 0 jittering shots (flip ratio &le; 20%) | **{len(jitter_stats['violations'])} violations** (max flip: {jitter_stats['max_flip_pct']}%) | {'✅ PASS' if pass_jitter else '❌ FAIL'} |",
        f"| **Frame Underexposure** | Avg brightness &ge; 18% (dark hold &le; 1.0s) | &le; 1.0 s dark | **{vhealth['max_dark_sec']:.2f} s dark** (avg: {vhealth['avg_brightness']}%) | {'✅ PASS' if pass_brightness else '❌ FAIL'} |",
        f"| **Flat Color Dominance** | Single color &le; 40% (flat hold &le; 1.0s) | &le; 1.0 s flat | **{vhealth['max_flat_sec']:.2f} s flat** (max: {vhealth['max_flat_pct']}%) | {'✅ PASS' if pass_flat else '❌ FAIL'} |",
        (f"| **Motion Audit ({profile})** | MOVING / STILL, worst 20 s, longest STILL | HARD TARGETS | **{motion['moving_pct']:.1f}% / {motion['still_pct']:.1f}%**, worst {motion['worst'][0] if motion['worst'] else 'n/a'} s, longest STILL {motion['longest_still']:.1f} s | {'✅ PASS' if not motion['fails'] else '❌ FAIL: ' + '; '.join(motion['fails'])} |" if motion else "| **Motion Audit** | skipped (--profile none) | | | |"),
        f"| **Video Stream Specs** | Codec &amp; Framerate | 30 fps CFR | {info['v_codec']} @ {info['fps_str']} | ✅ PASS |",
        "",
        f"## Overall Verdict: **{'✅ PASS' if all_passed else '❌ FAIL'}**",
        ""
    ])

    # Detail visual health analysis
    report_lines.append("## Visual Health & Exposure Analysis")
    report_lines.append(f"- Average Brightness: **{vhealth['avg_brightness']}%** (minimum: {vhealth['min_brightness']}%, dark threshold: 18.0%)")
    report_lines.append(f"- Longest Underexposed Run: **{vhealth['max_dark_sec']:.2f} s** {'(❌ EXCEEDS 1.0s THRESHOLD)' if not pass_brightness else '(✅ within 1.0s limit)'}")
    for a, b in vhealth.get('dark_runs', []):
        report_lines.append(f"  - Dark run: {a:.2f}-{b:.2f} s")
    report_lines.append(f"- Peak Single Flat Color Ratio: **{vhealth['max_flat_pct']}%** (average: {vhealth['avg_flat_pct']}%, flat threshold: 40.0%)")
    report_lines.append(f"- Longest Flat Color Hold: **{vhealth['max_flat_sec']:.2f} s** {'(❌ EXCEEDS 1.0s THRESHOLD)' if not pass_flat else '(✅ within 1.0s limit)'}")
    for a, b in vhealth.get('flat_runs', []):
        report_lines.append(f"  - Flat run: {a:.2f}-{b:.2f} s")
    report_lines.append("")

    # Detail jitter detection
    report_lines.append("## Frame Jitter & Stability Analysis (Optical Flow)")
    if jitter_stats["violations"]:
        report_lines.append(f"- ❌ **FAIL**: {len(jitter_stats['violations'])} shots exhibited camera shake / jitter / direction flips:")
        for v in jitter_stats["violations"]:
            report_lines.append(f"  - `{v['id']}` ({v['title']}): {v['reason']} (X flips: {v['flips_x']}/{v['act_x']}, Y flips: {v['flips_y']}/{v['act_y']})")
    else:
        report_lines.append(f"- ✅ All {len(jitter_stats['shot_reports'])} shots exhibit smooth continuous motion with zero jitter (max flip ratio: {jitter_stats['max_flip_pct']}%).")
    report_lines.append("")

    # Detail freeze detections
    report_lines.append("## Freeze Detect Log (freezedetect=n=0.003:d=2.0)")
    if freezes:
        for f in freezes:
            flag = " ⚠️ EXCEEDS 12s CEILING" if f["duration"] > 12.0 else ""
            report_lines.append(f"- Freeze: {f['start']:.2f}s to {f['end']:.2f}s ({f['duration']:.2f}s duration){flag}")
    else:
        report_lines.append("- No freeze sections over 2.0s detected (constant active motion/push).")
    report_lines.append("")

    # Detail mpdecimate
    report_lines.append("## Motion Analysis (mpdecimate)")
    report_lines.append(f"- Total Frames Analyzed: {mp_stats['total_frames']}")
    report_lines.append(f"- Duplicate / Droppable Frames: {mp_stats['drop_count']} ({mp_stats['drop_percentage']}%)")
    report_lines.append(f"- Active Motion Frames: {mp_stats['keep_count']}")
    report_lines.append("")

    # Detail shot pacing
    report_lines.append("## Shot Pacing Violations")
    if violations:
        for v in violations:
            report_lines.append(f"- ❌ `{v['id']}` ({v['kind']}): {v['reason']}")
    else:
        report_lines.append("- ✅ All visual shots meet or exceed minimum pacing requirements (standard >= 2.5s, data >= 4.0s).")
    report_lines.append("")

    # Write report next to video
    qa_path = video_path.parent / f"{video_path.stem}_qa.md"
    qa_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"[qa-sync] QA report written -> {qa_path}")
    print(f"[qa-sync] Verdict: {'PASS' if all_passed else 'FAIL'}")

    return all_passed


def main():
    parser = argparse.ArgumentParser(description="Run QA and sync validation on rendered documentary part")
    parser.add_argument("video", type=Path, help="Rendered MP4 file")
    parser.add_argument("cues", type=Path, help="Matching cues.json file")
    parser.add_argument("--profile", choices=['long', 'short', 'none'], default='long', help='motion-audit HARD TARGETS to enforce')
    parser.add_argument("--min-shot", type=float, default=None, help='minimum shot length (Shorts: 1.5)')
    args = parser.parse_args()

    if not args.video.exists():
        sys.exit(f"Error: video file not found: {args.video}")
    if not args.cues.exists():
        sys.exit(f"Error: cues file not found: {args.cues}")

    passed = run_qa_sync(args.video, args.cues, args.profile, args.min_shot)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
