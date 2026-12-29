"""Builds the upload kit for one video from its publish/kit.json.

    studio publish-kit channels/my-channel/videos/S001-title/publish/kit.json

Checks every platform limit, renders the thumbnails and Shorts/Reels covers
(make_thumbnail.py), and writes copy-paste files next to kit.json:
    YOUTUBE_LONG.txt   SHORT_1.txt ...   X_THREAD.txt   LINKEDIN.txt   CHECKLIST.txt   thumbnails/

kit.json:
{
  "theme": "night" | "slate" | "saffron",
  "disclosure": "...",                        # optional; replaces the default sentence about AI voice and pictures
  "language": "English",
  "long": {                                   # leave out when there are only Shorts
    "video": "../renders/final.mp4",
    "titles": ["best", "second", "third"],
    "description": "first 2 lines = hook + keyword ...",
    "chapters": [["00:00", "The split"], ["02:10", "..."]],
    "sources": ["NASA, Apollo 11 mission report (1969) https://..."],
    "credits": ["Music: 'Title' by Artist, YouTube Audio Library"],
    "tags": ["space", "..."],
    "hashtags": ["#Space", "#History", "#Apollo11"],
    "pinned_comment": "Would you have gone?",
    "thumbnails": [ <make_thumbnail spec>, ... ]          # 2-3 variants for Test & compare; the first leads
                                              # (or {"file": "thumbnails/yt_thumb_1.jpg"}: a finished 1280x720 image)
  },
  "shorts": [
    {
      "video": "../renders/shorts/short1.mp4",
      "title": "...", "description": "...", "hashtags": ["#Shorts", "#Space"],
      "instagram_caption": "hook line in the first 125 characters ...", "instagram_hashtags": ["#..."],
      "x_post": "...",
      "cover": <make_thumbnail spec with "format": "short">   # or {"file": "..."}: a finished 1080x1920 image
    }
  ],
  "x_thread": ["1/ ...", "2/ ..."],
  "linkedin_post": "..."
}
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

DISCLOSURE = "Narrated with an AI voice; no real person's voice is imitated. The pictures are computer-made."
FINISHED_SIZES = {"long": (1280, 720), "short": (1080, 1920)}
MAX_THUMBNAIL_BYTES = 2_000_000
LIMITS = dict(yt_title=100, yt_title_visible=70, yt_description=5000, yt_tags_total=500, yt_hashtags=15,
              shorts_title_visible=40, ig_caption=2200, ig_caption_visible=125, ig_hashtags=5, x_post=280, linkedin=3000)
TIMESTAMP = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{2})$")


class KitProblems:
    def __init__(self):
        self.errors, self.warnings = [], []

    def require(self, condition, message):
        if not condition:
            self.errors.append(message)

    def advise(self, condition, message):
        if not condition:
            self.warnings.append(message)


def seconds(timestamp: str) -> int:
    match = TIMESTAMP.match(timestamp.strip())
    if not match:
        raise ValueError(timestamp)
    hours, minutes, secs = match.groups()
    return int(hours or 0) * 3600 + int(minutes) * 60 + int(secs)


def video_duration(path: Path) -> float | None:
    if not path.exists():
        return None
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                           capture_output=True, text=True)
    return float(probe.stdout.strip()) if probe.returncode == 0 and probe.stdout.strip() else None


def hashtags_valid(tags) -> bool:
    return all(re.fullmatch(r"#[\w]+", tag) for tag in tags)


# ---------- checks ----------

def check_long(long_video: dict, base: Path, problems: KitProblems, description_text: str) -> None:
    for index, title in enumerate(long_video["titles"], 1):
        problems.require(len(title) <= LIMITS["yt_title"], f"long title {index} is {len(title)} chars (max 100)")
        problems.advise(len(title) <= LIMITS["yt_title_visible"], f"long title {index} is {len(title)} chars; only ~70 show in search")
        problems.advise(not title.isupper(), f"long title {index} is ALL CAPS")
    problems.require(len(description_text) <= LIMITS["yt_description"], f"long description is {len(description_text)} chars (max 5000)")
    problems.require("<" not in description_text and ">" not in description_text, "YouTube rejects < and > in descriptions")

    chapters = long_video.get("chapters", [])
    problems.require(len(chapters) >= 3, "YouTube needs at least 3 chapters")
    if chapters:
        starts = [seconds(start) for start, _ in chapters]
        problems.require(starts[0] == 0, "first chapter must start at 00:00")
        problems.require(all(b - a >= 10 for a, b in zip(starts, starts[1:])), "chapters must be at least 10 s apart and in order")
        duration = video_duration(base / long_video.get("video", ""))
        if duration:
            problems.require(starts[-1] < duration - 10, "last chapter starts after the video ends")

    tags_total = sum(len(tag) for tag in long_video.get("tags", [])) + 2 * max(len(long_video.get("tags", [])) - 1, 0)
    problems.require(tags_total <= LIMITS["yt_tags_total"], f"tags total {tags_total} chars (max 500)")
    hashtags = long_video.get("hashtags", [])
    problems.require(len(hashtags) <= LIMITS["yt_hashtags"], "more than 15 hashtags makes YouTube ignore all of them")
    problems.require(hashtags_valid(hashtags), "hashtags must be #OneWord (letters, digits, underscore)")
    problems.advise(len(hashtags) == 3, "use exactly 3 hashtags: they show above the title")
    problems.advise(len(long_video.get("thumbnails", [])) >= 2, "make 2-3 thumbnail variants for Test & compare")


def check_short(index: int, short: dict, base: Path, problems: KitProblems) -> None:
    label = f"short {index}"
    problems.require(len(short["title"]) <= LIMITS["yt_title"], f"{label} title over 100 chars")
    problems.advise(len(short["title"]) <= LIMITS["shorts_title_visible"] + 20, f"{label} title is long; the Shorts shelf shows ~40 chars")
    problems.require(hashtags_valid(short.get("hashtags", [])), f"{label}: hashtags must be #OneWord")
    caption = short.get("instagram_caption", "")
    instagram_tags = short.get("instagram_hashtags", [])
    problems.require(len(instagram_tags) <= LIMITS["ig_hashtags"], f"{label}: Instagram allows 5 hashtags")
    problems.require(hashtags_valid(instagram_tags), f"{label}: Instagram hashtags must be #OneWord")
    problems.require(len(caption) + sum(len(t) + 1 for t in instagram_tags) <= LIMITS["ig_caption"], f"{label}: Instagram caption over 2200 chars")
    problems.advise(caption and len(caption.split("\n")[0]) <= LIMITS["ig_caption_visible"], f"{label}: put the hook in the first 125 chars of the caption")
    if short.get("x_post"):
        problems.require(len(short["x_post"]) <= LIMITS["x_post"], f"{label}: X post over 280 chars")
    duration = video_duration(base / short.get("video", ""))
    if duration:
        problems.require(duration < 180, f"{label} is {duration:.0f} s; Shorts must be under 3:00")


# ---------- output files ----------

def long_description(kit: dict) -> str:
    long_video = kit["long"]
    sections = [long_video["description"].strip()]
    if long_video.get("chapters"):
        sections.append("CHAPTERS\n" + "\n".join(f"{start} {name}" for start, name in long_video["chapters"]))
    if long_video.get("sources"):
        sections.append("SOURCES\n" + "\n".join(f"- {source}" for source in long_video["sources"]))
    if long_video.get("credits"):
        sections.append("CREDITS\n" + "\n".join(f"- {credit}" for credit in long_video["credits"]))
    sections.append(disclosure(kit))
    sections.append(" ".join(long_video.get("hashtags", [])))
    return "\n\n".join(section for section in sections if section)


def disclosure(kit: dict) -> str:
    return kit.get("disclosure") or DISCLOSURE


def write_long(kit: dict, folder: Path, description: str) -> None:
    long_video = kit["long"]
    titles = "\n".join(f"{'*' if i == 0 else ' '} {title}   ({len(title)} chars)" for i, title in enumerate(long_video["titles"]))
    (folder / "YOUTUBE_LONG.txt").write_text(
        f"TITLE (pick the * one; others for Test & compare)\n{titles}\n\n"
        f"DESCRIPTION (paste as is)\n{'-' * 60}\n{description}\n{'-' * 60}\n\n"
        f"TAGS (paste into the Tags box)\n{', '.join(long_video.get('tags', []))}\n\n"
        f"PINNED COMMENT\n{long_video.get('pinned_comment', '')}\n\n"
        f"{thumbnail_instructions(kit)}\n",
        encoding="utf-8")


def thumbnail_instructions(kit: dict) -> str:
    paths = [entry["out"] for entry in thumbnail_entries(kit) if entry["format"] == "long"]
    if not paths:
        return "THUMBNAILS: none in kit.json"
    rest = f"; add {' and '.join(paths[1:])} under Test & compare" if len(paths) > 1 else ""
    return f"THUMBNAILS: upload {paths[0]} (the lead){rest}"


def write_short(kit: dict, index: int, short: dict, folder: Path) -> None:
    cover = next((entry["out"] for entry in thumbnail_entries(kit) if entry.get("short") == index), "no cover in kit.json")
    youtube_description = "\n\n".join(filter(None, [short.get("description", "").strip(), disclosure(kit),
                                                    " ".join(short.get("hashtags", []))]))
    instagram_text = "\n\n".join(filter(None, [short.get("instagram_caption", "").strip(), " ".join(short.get("instagram_hashtags", []))]))
    blocks = [
        f"SHORT {index}: {short.get('video', '')}",
        f"YOUTUBE SHORTS\nTitle: {short['title']}\n\nDescription:\n{youtube_description}\n\n"
        f"Related video: link the full episode.  Cover: {cover} (pick a frame close to it in the app)",
        f"INSTAGRAM REEL\nCaption:\n{instagram_text}\n\n"
        f"Cover: {cover} (Edit cover > Add from camera roll). Turn on 'Also share to Facebook' only if you want it.\n"
        f"Tick 'AI label' (Advanced settings) because the narration is an AI voice.",
    ]
    if short.get("x_post"):
        blocks.append(f"X (native video)\n{short['x_post']}")
    (folder / f"SHORT_{index}.txt").write_text(("\n\n" + "=" * 60 + "\n\n").join(blocks) + "\n", encoding="utf-8")


def write_checklist(kit: dict, folder: Path) -> None:
    lines = [
        "Watch the whole video once before uploading; every claim must be explainable.",
        "Altered or synthetic content: Yes (AI voice / AI visuals).",
        "Audience: choose 'made for kids' only when it is.",
        f"Category: Education (or what fits). Video language: {kit.get('language', 'English')}.",
        "Captions: upload the .srt that lies beside the video in final/.",
        "End screen: Subscribe + best video. Give every Short its long video as Related video.",
        "Wait for Studio Checks (copyright, ad suitability) to finish green before publishing.",
        "Verify your phone number in YouTube Studio (Settings → Channel → Feature eligibility) to unlock custom thumbnails and Test & Compare.",
    ]
    lines += kit.get("checklist", [])     # steps of this one video last
    (folder / "CHECKLIST.txt").write_text("\n".join(f"[ ] {line}" for line in lines) + "\n", encoding="utf-8")


def thumbnail_entries(kit: dict) -> list[dict]:
    """Every thumbnail and cover with its output path: a finished image ("file") or a make_thumbnail spec."""
    entries = []
    for letter, spec in zip("ABC", kit.get("long", {}).get("thumbnails", [])):
        entries.append({**spec, "format": "long", "out": spec.get("file", f"thumbnails/long_{letter}.jpg")})
    for index, short in enumerate(kit.get("shorts", []), 1):
        if short.get("cover"):
            entries.append({**short["cover"], "format": "short", "short": index,
                            "out": short["cover"].get("file", f"thumbnails/short{index}_cover.jpg")})
    return entries


def check_finished_thumbnails(kit: dict, folder: Path, problems: KitProblems) -> None:
    for entry in thumbnail_entries(kit):
        if "file" not in entry:
            continue
        path = folder / entry["file"]
        if not path.exists():
            problems.require(False, f"thumbnail {entry['file']} does not exist")
            continue
        with Image.open(path) as image:
            size, image_format = image.size, image.format
        wanted = FINISHED_SIZES[entry["format"]]
        problems.require(size == wanted, f"{entry['file']} is {size[0]}x{size[1]}, needs {wanted[0]}x{wanted[1]}")
        problems.require(image_format in ("JPEG", "PNG"), f"{entry['file']} must be JPG or PNG")
        problems.require(path.stat().st_size <= MAX_THUMBNAIL_BYTES, f"{entry['file']} is over 2 MB")


def render_thumbnails(kit: dict, folder: Path) -> None:
    """Write thumbnails.json (every thumbnail of the kit) and render the ones that are specs, not finished files."""
    entries = thumbnail_entries(kit)
    if not entries:
        return
    job_path = folder / "thumbnails.json"
    job_path.write_text(json.dumps({"theme": kit.get("theme", "night"), "thumbnails": entries}, indent=2, ensure_ascii=False), encoding="utf-8")
    if any("file" not in entry for entry in entries):
        subprocess.run([sys.executable, str(Path(__file__).with_name("make_thumbnail.py")), str(job_path)], check=True)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    kit_path = Path(sys.argv[1]).resolve()
    folder = kit_path.parent
    kit = json.loads(kit_path.read_text(encoding="utf-8-sig"))
    problems = KitProblems()

    description = long_description(kit) if kit.get("long") else ""
    if kit.get("long"):
        check_long(kit["long"], folder, problems, description)
    for index, short in enumerate(kit.get("shorts", []), 1):
        check_short(index, short, folder, problems)
    for number, post in enumerate(kit.get("x_thread", []), 1):
        problems.require(len(post) <= LIMITS["x_post"], f"X thread post {number} over 280 chars")
    problems.require(len(kit.get("linkedin_post", "")) <= LIMITS["linkedin"], "LinkedIn post over 3000 chars")
    check_finished_thumbnails(kit, folder, problems)

    for warning in problems.warnings:
        print(f"warn   {warning}")
    if problems.errors:
        for error in problems.errors:
            print(f"ERROR  {error}")
        raise SystemExit(f"{len(problems.errors)} problem(s); fix kit.json and run again")

    if kit.get("long"):
        write_long(kit, folder, description)
    for index, short in enumerate(kit.get("shorts", []), 1):
        write_short(kit, index, short, folder)
    if kit.get("x_thread"):
        (folder / "X_THREAD.txt").write_text("\n\n".join(kit["x_thread"]) + "\n", encoding="utf-8")
    if kit.get("linkedin_post"):
        (folder / "LINKEDIN.txt").write_text(kit["linkedin_post"].strip() + "\n", encoding="utf-8")
    write_checklist(kit, folder)
    render_thumbnails(kit, folder)
    print(f"kit ready in {folder}")


if __name__ == "__main__":
    main()
