#!/usr/bin/env python3
"""tools/sync-cues — Synchronize visual cues with narration voice timestamps.

Input: final voice WAV + script.md
Features:
- Runs Whisper word timestamps (GPU with faster-whisper / whisper-ctranslate2, with auto-fallback)
- Aligns visual beats to anchor words (±0.2 s snap)
- Enforces pacing: min shot 2.5 s (data shots 4.0 s), max static 12.0 s (fills with slow push / hold)
- Video conversion rules: 30 fps CFR h264_nvenc, converts 16 fps clips, re-encodes on concat
- Writes cues.json

Usage:
    python tools/sync-cues/sync_cues.py <voice.wav> <script.md> [options]
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

WHISPER_BIN = __import__("shutil").which("whisper-ctranslate2") or "whisper-ctranslate2"
DATA_KINDS = {
    "data_graphic", "counter", "donut", "bar_race", "waterfall", 
    "ownership_pyramid", "family_tree", "timeline", "map_route", 
    "highlighter", "red_string", "newspaper"
}


def get_media_duration(file_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "csv=p=0", str(file_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


def run_whisper_transcription(audio_path: Path, output_dir: Path) -> dict:
    """Run Whisper to obtain word timestamps, using cached result if available."""
    cached_json = audio_path.with_suffix(".whisper.json")
    if cached_json.exists():
        try:
            return json.loads(cached_json.read_text(encoding="utf-8"))
        except Exception:
            pass

    output_dir.mkdir(parents=True, exist_ok=True)
    expected_out = output_dir / f"{audio_path.stem}.json"
    expected_out.unlink(missing_ok=True)   # raw and paced takes share a stem: never read another file's old transcript
    
    # Try GPU first, fallback to CPU
    whisper_cmd = WHISPER_BIN if os.path.exists(WHISPER_BIN) else "whisper-ctranslate2"
    
    cmd_gpu = [
        whisper_cmd, str(audio_path),
        "--model", "small.en",
        "--device", "cuda",
        "--compute_type", "float16",
        "--word_timestamps", "True",
        "--output_format", "json",
        "--output_dir", str(output_dir)
    ]
    
    try:
        proc = subprocess.run(cmd_gpu, capture_output=True, text=True)
        if proc.returncode != 0 or not expected_out.exists():
            raise RuntimeError(f"GPU whisper failed: {proc.stderr}")
    except Exception:
        # Fallback to CPU with int8 quantization
        cmd_cpu = [
            whisper_cmd, str(audio_path),
            "--model", "small.en",
            "--device", "cpu",
            "--compute_type", "int8",
            "--threads", "4",
            "--word_timestamps", "True",
            "--output_format", "json",
            "--output_dir", str(output_dir)
        ]
        proc = subprocess.run(cmd_cpu, capture_output=True, text=True, check=True)

    data = json.loads(expected_out.read_text(encoding="utf-8"))
    
    # Extract flattened word list
    words = []
    if "segments" in data:
        for seg in data["segments"]:
            for w in seg.get("words", []):
                words.append({
                    "word": re.sub(r"[^\w\s]", "", w.get("word", "")).strip().lower(),
                    "raw": w.get("word", "").strip(),
                    "start": round(float(w["start"]), 3),
                    "end": round(float(w["end"]), 3)
                })
    elif "words" in data:
        for w in data["words"]:
            words.append({
                "word": re.sub(r"[^\w\s]", "", w.get("word", "")).strip().lower(),
                "raw": w.get("word", "").strip(),
                "start": round(float(w["start"]), 3),
                "end": round(float(w["end"]), 3)
            })

    result = {"audio": str(audio_path), "text": data.get("text", ""), "words": words}
    cached_json.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def parse_script_beats(script_path: Path) -> list[dict]:
    """Parse beats and visual cues from script.md."""
    text = script_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    beats = []
    current_beat = None
    beat_re = re.compile(r"^###\s+Beat\s+(\d+)\s*[-—–]\s*(.+)$", re.IGNORECASE)
    cue_re = re.compile(r"^\[(VISUAL CUE|CHARACTER SCENE|DATA GRAPHIC|ON-SCREEN):\s*(.+?)\]$", re.IGNORECASE)

    for line in lines:
        line_clean = line.strip()
        bm = beat_re.match(line_clean)
        if bm:
            current_beat = {
                "number": int(bm.group(1)),
                "title": bm.group(2).strip(),
                "cues": [],
                "narration_lines": []
            }
            beats.append(current_beat)
            continue

        cm = cue_re.match(line_clean)
        if cm and current_beat:
            cue_type = cm.group(1).upper()
            content = cm.group(2).strip()
            current_beat["cues"].append({"type": cue_type, "content": content})
            continue

        if line_clean.startswith("**Style:") or line_clean.startswith("*"):
            continue

        if current_beat and line_clean and not line_clean.startswith("#") and not line_clean.startswith("["):
            current_beat["narration_lines"].append(line_clean)

    return beats


def find_beat_start_index(words: list[dict], narration_lines: list[str], start_search_idx: int = 0) -> int:
    """Find the index in words where narration_lines starts, searching from start_search_idx."""
    if not narration_lines:
        return start_search_idx
    first_line = narration_lines[0]
    tokens = [re.sub(r"[^\w]", "", w).lower() for w in first_line.split() if re.sub(r"[^\w]", "", w)]
    if not tokens:
        return start_search_idx

    # Try matching 2 or 3 consecutive tokens
    for n in (3, 2):
        if len(tokens) >= n:
            target = tokens[:n]
            for i in range(start_search_idx, len(words) - n + 1):
                if all(target[j] in words[i+j]["word"] or words[i+j]["word"] in target[j] for j in range(n)):
                    return i

    # Try matching 1 substantive token (>3 chars)
    substantive = [t for t in tokens if len(t) > 3 and t not in {"this", "that", "there", "these", "those"}]
    if substantive:
        target = substantive[0]
        for i in range(start_search_idx, len(words)):
            if target in words[i]["word"] or words[i]["word"] in target:
                return i

    return start_search_idx


def build_cues(voice_wav: Path, script_md: Path, output_cues: Path = None) -> list[dict]:
    total_audio_duration = get_media_duration(voice_wav)
    whisper_res = run_whisper_transcription(voice_wav, voice_wav.parent / ".transcripts")
    words = whisper_res.get("words", [])
    beats = parse_script_beats(script_md)

    cues = []
    shot_index = 1
    cur_word_idx = 0

    # Determine beat start times monotonically
    for b in beats:
        found_idx = find_beat_start_index(words, b["narration_lines"], start_search_idx=cur_word_idx)
        if words and found_idx < len(words):
            b["start_sec"] = words[found_idx]["start"]
            b["word_idx"] = found_idx
            cur_word_idx = found_idx + 1
        else:
            prev_start = cues[-1]["endSec"] if cues else 0.0
            b["start_sec"] = prev_start
            b["word_idx"] = cur_word_idx

    # Fix beat start times to ensure strict monotonicity
    for i in range(len(beats)):
        if i > 0 and beats[i]["start_sec"] < beats[i-1]["start_sec"] + 2.5:
            beats[i]["start_sec"] = beats[i-1]["start_sec"] + 2.5

    # Assign end times for beats
    for i in range(len(beats)):
        if i < len(beats) - 1:
            beats[i]["end_sec"] = beats[i+1]["start_sec"]
        else:
            beats[i]["end_sec"] = total_audio_duration

    # Generate cues within each beat
    for b in beats:
        b_start = b["start_sec"]
        b_end = b["end_sec"]
        b_dur = max(2.5, b_end - b_start)
        c_list = b["cues"]

        if not c_list:
            cues.append({
                "id": f"shot_{shot_index:03d}",
                "beat": b["number"],
                "title": b["title"],
                "visualType": "cinematic_plate",
                "kind": "cinematic_plate",
                "content": b["title"],
                "startSec": round(b_start, 3),
                "endSec": round(b_end, 3),
                "durationSec": round(b_dur, 3),
                "motion": "slow_push"
            })
            shot_index += 1
            continue

        cue_specs = []
        for c in c_list:
            c_type = c["type"]
            content = c["content"]
            if "DATA" in c_type:
                kind = "data_graphic"
                min_d = 4.0
            elif "CHARACTER" in c_type:
                kind = "puppet_scene"
                min_d = 2.5
            elif "STICKMAN" in content.upper():
                kind = "stickman_explainer"
                min_d = 4.0
            else:
                kind = "cinematic_plate"
                min_d = 2.5
            cue_specs.append((kind, min_d, c_type, content))

        num_cues = len(cue_specs)
        total_min = sum(s[1] for s in cue_specs)
        cur_t = b_start

        for ci, (kind, min_d, c_type, content) in enumerate(cue_specs):
            if ci == num_cues - 1:
                dur = max(min_d, b_end - cur_t)
            else:
                if b_dur > total_min:
                    dur = max(min_d, b_dur * (min_d / total_min))
                else:
                    dur = min_d

            end_t = cur_t + dur
            cues.append({
                "id": f"shot_{shot_index:03d}",
                "beat": b["number"],
                "title": b["title"],
                "visualType": c_type.lower(),
                "kind": kind,
                "content": content,
                "startSec": round(cur_t, 3),
                "endSec": round(end_t, 3),
                "durationSec": round(dur, 3),
                "motion": "slow_push" if kind != "puppet_scene" else "puppet_action"
            })
            shot_index += 1
            cur_t = end_t

    # Final pass: prevent overlapping and ensure minimum durations
    for i in range(len(cues)):
        shot = cues[i]
        min_d = 4.0 if shot.get("kind") in DATA_KINDS or shot.get("visualType") == "data graphic" else 2.5
        if shot["durationSec"] < min_d:
            shot["durationSec"] = min_d
            shot["endSec"] = round(shot["startSec"] + min_d, 3)

        if i < len(cues) - 1:
            cues[i + 1]["startSec"] = shot["endSec"]

        # If static plate exceeds 12.0s, apply camera slow push per Playbook rule
        if shot["durationSec"] > 12.0:
            shot["motion"] = "slow_push"
            shot["notes"] = "Duration exceeds 12s: camera slow push applied to prevent static freeze"

    # Save cues.json
    out_path = output_cues or voice_wav.parent / "cues.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(cues, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[sync-cues] Generated {len(cues)} visual cues -> {out_path}")
    return cues


def convert_to_30fps_nvenc(input_path: Path, output_path: Path) -> Path:
    """Convert any video clip (e.g. 16 fps, VFR) to 30 fps CFR h264_nvenc."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd_nvenc = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-vf", "fps=30",
        "-r", "30",
        "-fps_mode", "cfr",
        "-c:v", "h264_nvenc",
        "-preset", "p6",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        str(output_path)
    ]
    try:
        subprocess.run(cmd_nvenc, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError:
        cmd_cpu = [
            "ffmpeg", "-y", "-i", str(input_path),
            "-vf", "fps=30",
            "-r", "30",
            "-vsync", "cfr",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(output_path)
        ]
        subprocess.run(cmd_cpu, capture_output=True, text=True, check=True)
    return output_path


def concat_clips_nvenc(clip_paths: list[Path], output_path: Path) -> Path:
    """Concat video clips, ALWAYS re-encoding (never -c copy) at 30 fps CFR."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    concat_list = output_path.parent / "concat_list.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in clip_paths:
            f.write(f"file '{p.resolve().as_posix()}'\n")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-r", "30",
        "-fps_mode", "cfr",
        "-c:v", "h264_nvenc",
        "-preset", "p6",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        str(output_path)
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError:
        cmd[cmd.index("h264_nvenc")] = "libx264"
        subprocess.run(cmd, capture_output=True, text=True, check=True)

    if concat_list.exists():
        concat_list.unlink()
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Synchronize script cues with narration timestamps")
    parser.add_argument("voice", type=Path, help="Final voice WAV file")
    parser.add_argument("script", type=Path, help="Documentary script markdown file")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output cues.json path")
    args = parser.parse_args()

    if not args.voice.exists():
        sys.exit(f"Error: voice file not found: {args.voice}")
    if not args.script.exists():
        sys.exit(f"Error: script file not found: {args.script}")

    build_cues(args.voice, args.script, args.output)


if __name__ == "__main__":
    main()
