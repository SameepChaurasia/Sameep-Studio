#!/usr/bin/env python3
"""Carry hand-corrected Whisper words across a re-assembly.

voice/words.json and voice/shorts/words/S*.json carry caption corrections made by hand; a re-assembly or a rebuild from
the chunk transcripts loses them. A chunk whose take did not change is only re-paced (atempo stretches time uniformly),
so its old words map exactly onto the new timeline: t' = new_start + (t - old_start) * new_dur / old_dur.
Only re-voiced chunks take fresh words, from voice/paced/<chunk>.whisper.json.

  python words_rescale.py <EP_DIR> --before <snapshot dir> --revoiced chunk_37,chunk_74,short_08_08 [--write]

<snapshot dir> holds the pre-assembly words.json, concat_chunks.txt and paced_durs.json (chunk -> paced seconds, long
and Shorts) and shorts_words/S<n>.json with concat_S<n>.txt. Without --write it only reports.
"""
import argparse
import json
import subprocess
from pathlib import Path


def duration(path: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True, check=True).stdout)


def order(concat: Path) -> list[str]:
    return [l.split("'")[1].rsplit("/", 1)[-1][:-4] for l in concat.read_text(encoding="utf-8").splitlines() if l.startswith("file")]


def spans(chunks: list[str], durs: dict) -> dict:
    out, t = {}, 0.0
    for c in chunks:
        out[c] = (t, durs[c])
        t += durs[c]
    return out


def fresh(paced: Path, chunk: str, start: float) -> list[dict]:
    wj = json.loads((paced / f"{chunk}.whisper.json").read_text(encoding="utf-8"))
    return [{"word": w["word"], "raw": w.get("raw", w["word"]), "start": round(w["start"] + start, 3), "end": round(w["end"] + start, 3), "chunk": chunk}
            for w in wj["words"]]


def rebuild(old_words, old_spans, new_spans, revoiced, paced):
    """Each old word belongs to the old chunk span its start falls in (by time: hand-corrected words near a boundary
    can carry the neighbour's label)."""
    def home(t):
        return next((c for c, (s, d) in old_spans.items() if s <= t < s + d), list(old_spans)[-1])
    by_chunk = {}
    for w in old_words:
        if w.get("chunk") not in revoiced:   # a re-voiced chunk's words all come fresh
            by_chunk.setdefault(home(w["start"]), []).append(w)
    out = []
    for chunk, (ns, nd) in new_spans.items():
        if chunk in revoiced or chunk not in old_spans:
            out += fresh(paced, chunk, ns)
            continue
        os_, od = old_spans[chunk]
        out += [{**w, "start": round(ns + (w["start"] - os_) * nd / od, 3), "end": round(ns + (w["end"] - os_) * nd / od, 3)}
                for w in by_chunk.get(chunk, [])]
    assert all(a["start"] <= b["start"] for a, b in zip(out, out[1:])), "words out of order"
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ep_dir", type=Path)
    ap.add_argument("--before", type=Path, required=True)
    ap.add_argument("--revoiced", required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    voice, before, revoiced = a.ep_dir / "voice", a.before, set(a.revoiced.split(","))
    paced = voice / "paced"
    old_durs = json.loads((before / "paced_durs.json").read_text())
    jobs = [("long", voice / "words.json", before / "words.json", before / "concat_chunks.txt", voice / "concat_chunks.txt", voice / "narration_final.wav")]
    for old in sorted((before / "shorts_words").glob("S?.json")):
        jobs.append((old.stem, voice / "shorts" / "words" / old.name, old, before / f"concat_{old.stem}.txt",
                     voice / f"concat_{old.stem}.txt", voice / "shorts" / f"{old.stem}.wav"))
    for tag, cur, old, old_concat, new_concat, wav in jobs:
        new_order = order(new_concat)
        new_spans = spans(new_order, {c: duration(paced / f"{c}.wav") for c in new_order})
        old_spans = spans(order(old_concat), old_durs)
        changed = [c for c in new_spans if c in revoiced or c not in old_spans or abs(new_spans[c][1] - old_spans[c][1]) > 1e-3]
        if not changed:
            continue
        words = rebuild(json.loads(old.read_text(encoding="utf-8")), old_spans, new_spans, revoiced, paced)
        total = sum(d for _, d in new_spans.values())
        assert abs(total - duration(wav)) < 0.15, f"{tag}: chunks add up to {total:.2f} s, {wav.name} is {duration(wav):.2f} s"
        print(f"{tag}: {len(words)} words, changed chunks {changed}, end {words[-1]['end']:.2f} s of {total:.2f} s")
        if a.write:
            cur.write_text(json.dumps(words, ensure_ascii=False, indent=None if tag == "long" else 1), encoding="utf-8")
            if tag != "long":
                cur.with_name(f"{tag}_chunks.json").write_text(json.dumps(
                    [{"chunk": c, "start": round(s, 3), "end": round(s + d, 3), "dur": round(d, 3)} for c, (s, d) in new_spans.items()],
                    indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
