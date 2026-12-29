"""Searches and downloads free assets into the shared studio library, with licence records.

Sources: Pixabay videos and images/vectors, Sketchfab downloadable 3D models, Wikimedia Commons files.
Every download lands in library/assets/<kind>/<category>/, gets a <file>.source.json sidecar and a row in
library/assets/INDEX.md; pass --log to also add the row to an episode's ASSETS.md.

  studio assets check
  studio assets pixabay-video  --query "open pit mine trucks" --category mining --count 4
  studio assets pixabay-image  --query "mining landscape" --image-type vector --category mining
  studio assets sketchfab      --query "mining dump truck" --category vehicles --count 2
  studio assets commons        --query "Vidhana Soudha" --category places --count 3
  studio assets openverse-sfx  --query "whoosh" --category whoosh --count 5      (real recorded SFX, no key)
  studio assets openverse-image --query "temple bell" --category temple --count 3
  studio assets polyhaven-hdri  --query "dusty evening" --category sky --count 1     (CC0, no key)
  studio assets polyhaven-texture --query "red soil" --category ground --count 2
  (add  --log channels/my-channel/videos/S001-title/ASSETS.md  to list the files that one video uses)
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studio'))
from studio_keys import load_api_keys, studio_root  # noqa: E402

LIBRARY_ROOT = studio_root() / "library" / "assets"
LIBRARY_INDEX = LIBRARY_ROOT / "INDEX.md"
REQUEST_TIMEOUT_SECONDS = 60
RATE_LIMIT_RETRIES = 3

SKETCHFAB_ALLOWED_LICENCE_LABELS = {"cc attribution", "cc attribution-sharealike", "cc0 public domain"}
SKETCHFAB_ALLOWED_LICENCE_SLUGS = {"by", "by-sa", "cc0"}
# GODL-India: Government Open Data Licence (PIB and other Government of India photos) — commercial use with attribution
COMMONS_ALLOWED_LICENCE_PREFIXES = ("cc0", "public domain", "pd", "cc by", "cc-by", "godl-india")
COMMONS_BLOCKED_LICENCE_PARTS = ("nc", "nd", "non-commercial", "noderivs", "fair use")
OPENVERSE_ALLOWED_LICENCES = "cc0,pdm,by,by-sa"  # monetised-YouTube safe; BY/BY-SA need the credit line in publish.md


@dataclass
class AssetRecord:
    file: str
    kind: str
    category: str
    source: str
    page_url: str
    licence: str
    author: str
    query: str
    downloaded_on: str


def user_agent() -> str:
    return load_api_keys().get("WIKIMEDIA_USER_AGENT") or "SameepsStudio/1.0"


def fetch_json(url: str, headers: dict[str, str] | None = None) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": user_agent(), **(headers or {})})
    for attempt in range(RATE_LIMIT_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as http_error:
            if http_error.code == 429 and attempt < RATE_LIMIT_RETRIES:
                time.sleep(20 * (attempt + 1))
                continue
            raise
    raise RuntimeError("unreachable")


def download_file(url: str, destination: Path, headers: dict[str, str] | None = None) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": user_agent(), **(headers or {})})
    partial_path = destination.with_suffix(destination.suffix + ".part")
    for attempt in range(RATE_LIMIT_RETRIES + 1):  # Pixabay's image CDN answers 429 in bursts, like its API
        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response, partial_path.open("wb") as output:
                shutil.copyfileobj(response, output, length=1 << 20)
            break
        except urllib.error.HTTPError as http_error:
            if http_error.code != 429 or attempt == RATE_LIMIT_RETRIES:
                raise
            time.sleep(20 * (attempt + 1))
    partial_path.replace(destination)
    return destination


def safe_slug(text: str, max_length: int = 48) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:max_length] or "asset"


def strip_html(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()


def category_folder(kind: str, category: str) -> Path:
    return LIBRARY_ROOT / kind / safe_slug(category)


def record_asset(record: AssetRecord, episode_log: Path | None) -> None:
    Path(record.file + ".source.json").write_text(json.dumps(asdict(record), indent=2), encoding="utf-8")
    row = (f"| {Path(record.file).relative_to(studio_root()).as_posix()} | {record.kind}/{record.category} | {record.source} | "
           f"{record.page_url} | {record.licence} | {record.author} | {record.query} | {record.downloaded_on} |")
    header = ("| file | kind/category | source | page | licence | author | query | downloaded |\n"
              "|---|---|---|---|---|---|---|---|")
    for log_path in filter(None, [LIBRARY_INDEX, episode_log]):
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_is_new = not log_path.exists()
        if log_is_new or "| file |" not in log_path.read_text(encoding="utf-8"):
            with log_path.open("a", encoding="utf-8") as log:
                log.write(("# Asset log\n\n" if log_is_new else "\n") + header + "\n")
        with log_path.open("a", encoding="utf-8") as log:
            log.write(row + "\n")
    print(f"saved  {record.file}  [{record.licence} · {record.author}]")


def already_downloaded(page_url: str) -> bool:
    return LIBRARY_INDEX.exists() and f"| {page_url} |" in LIBRARY_INDEX.read_text(encoding="utf-8")


def fetch_pixabay_videos(query: str, category: str, count: int, min_width: int, episode_log: Path | None) -> None:
    api_key = load_api_keys().get("PIXABAY_API_KEY", "")
    params = urllib.parse.urlencode({"key": api_key, "q": query[:100], "per_page": max(3, min(200, count * 4)), "safesearch": "true"})
    hits = fetch_json(f"https://pixabay.com/api/videos/?{params}").get("hits", [])
    saved = 0
    for hit in hits:
        if saved >= count or already_downloaded(hit["pageURL"]):
            continue
        renditions = [r for r in hit.get("videos", {}).values() if r.get("url")]
        wide_enough = [r for r in renditions if r.get("width", 0) >= min_width]
        if not wide_enough:
            continue
        best = min(wide_enough, key=lambda rendition: rendition["width"])
        target = category_folder("stock_video", category) / f"pixabay_{hit['id']}_{safe_slug(query, 24)}.mp4"
        download_file(best["url"], target)
        record_asset(AssetRecord(str(target), "stock_video", category, "Pixabay", hit["pageURL"], "Pixabay Content License",
                                 hit.get("user", ""), query, date.today().isoformat()), episode_log)
        saved += 1
    print(f"pixabay-video '{query}': {saved} saved of {len(hits)} results")


def fetch_pixabay_images(query: str, category: str, count: int, image_type: str, orientation: str, episode_log: Path | None) -> None:
    api_key = load_api_keys().get("PIXABAY_API_KEY", "")
    params = urllib.parse.urlencode({"key": api_key, "q": query[:100], "image_type": image_type, "orientation": orientation,
                                     "per_page": max(3, min(200, count * 4)), "safesearch": "true"})
    hits = fetch_json(f"https://pixabay.com/api/?{params}").get("hits", [])
    saved = 0
    for hit in hits:
        if saved >= count or already_downloaded(hit["pageURL"]):
            continue
        image_url = hit.get("largeImageURL") or hit.get("webformatURL")
        extension = Path(urllib.parse.urlparse(image_url).path).suffix or ".jpg"
        target = category_folder(f"images_{image_type}", category) / f"pixabay_{hit['id']}_{safe_slug(query, 24)}{extension}"
        download_file(image_url, target)
        record_asset(AssetRecord(str(target), f"images_{image_type}", category, "Pixabay", hit["pageURL"], "Pixabay Content License",
                                 hit.get("user", ""), query, date.today().isoformat()), episode_log)
        saved += 1
    print(f"pixabay-image '{query}' ({image_type}): {saved} saved of {len(hits)} results")


def sketchfab_licence_allowed(licence: dict) -> bool:
    label = str(licence.get("label", "")).lower()
    slug = str(licence.get("slug", "")).lower()
    return label in SKETCHFAB_ALLOWED_LICENCE_LABELS or slug in SKETCHFAB_ALLOWED_LICENCE_SLUGS


def fetch_sketchfab_models(query: str, category: str, count: int, episode_log: Path | None) -> None:
    token = load_api_keys().get("SKETCHFAB_API_TOKEN", "")
    # relevance order (sorting by likes returned popular fan art, e.g. "gavel" -> a video-game character)
    params = urllib.parse.urlencode({"type": "models", "q": query, "downloadable": "true", "count": 24})
    results = fetch_json(f"https://api.sketchfab.com/v3/search?{params}").get("results", [])
    words = [w for w in re.findall(r"[a-z]+", query.lower()) if len(w) > 3] or query.lower().split()
    saved = 0
    for model in results:
        licence = model.get("license") or {}
        text = " ".join([model.get("name", ""), *[tag.get("name", "") for tag in model.get("tags", [])]]).lower()
        if (saved >= count or not sketchfab_licence_allowed(licence) or already_downloaded(model.get("viewerUrl", ""))
                or not any(word in text for word in words)):
            continue
        archives = fetch_json(f"https://api.sketchfab.com/v3/models/{model['uid']}/download", {"Authorization": f"Token {token}"})
        chosen_format = next((name for name in ("glb", "gltf", "source") if archives.get(name, {}).get("url")), None)
        if chosen_format is None:
            print(f"skip  {model.get('name')}: no downloadable archive ({', '.join(archives)})")
            continue
        model_folder = category_folder("models", category) / f"{safe_slug(model.get('name', 'model'))}_{model['uid'][:8]}"
        archive_path = model_folder / ("model.glb" if chosen_format == "glb" else "archive.zip")
        download_file(archives[chosen_format]["url"], archive_path)
        if archive_path.suffix == ".zip":
            with zipfile.ZipFile(archive_path) as archive:
                archive.extractall(model_folder)
        author = (model.get("user") or {}).get("displayName") or (model.get("user") or {}).get("username", "")
        record_asset(AssetRecord(str(archive_path), "models", category, "Sketchfab", model.get("viewerUrl", ""),
                                 licence.get("label") or licence.get("slug", ""), author, query, date.today().isoformat()), episode_log)
        saved += 1
    print(f"sketchfab '{query}': {saved} saved of {len(results)} results (only CC0 / CC-BY / CC-BY-SA kept)")


def commons_licence_allowed(licence_name: str) -> bool:
    normalised = licence_name.lower().strip()
    if any(re.search(rf"(^|[\s-]){re.escape(part)}($|[\s-])", normalised) for part in COMMONS_BLOCKED_LICENCE_PARTS):
        return False
    return normalised.startswith(COMMONS_ALLOWED_LICENCE_PREFIXES)


def fetch_commons_files(query: str, category: str, count: int, max_width: int, episode_log: Path | None) -> None:
    params = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
                                     "gsrnamespace": 6, "gsrlimit": max(5, count * 4), "prop": "imageinfo",
                                     "iiprop": "url|size|mime|extmetadata", "iiurlwidth": max_width})
    pages = sorted(fetch_json(f"https://commons.wikimedia.org/w/api.php?{params}").get("query", {}).get("pages", {}).values(),
                   key=lambda page: page.get("index", 0))
    saved = 0
    for page in pages:
        info = (page.get("imageinfo") or [{}])[0]
        metadata = info.get("extmetadata", {})
        licence_name = strip_html(metadata.get("LicenseShortName", {}).get("value", ""))
        page_url = info.get("descriptionurl", "")
        if saved >= count or not commons_licence_allowed(licence_name) or already_downloaded(page_url):
            continue
        image_url = info.get("thumburl") if info.get("width", 0) > max_width else info.get("url")
        extension = Path(urllib.parse.urlparse(image_url).path).suffix or ".jpg"
        target = category_folder("commons", category) / f"{safe_slug(page.get('title', 'file').removeprefix('File:'))}{extension}"
        download_file(image_url, target)
        author = strip_html(metadata.get("Artist", {}).get("value", "")) or "unknown"
        record_asset(AssetRecord(str(target), "commons", category, "Wikimedia Commons", page_url, licence_name, author, query,
                                 date.today().isoformat()), episode_log)
        saved += 1
    print(f"commons '{query}': {saved} saved of {len(pages)} results (CC0 / PD / CC-BY / CC-BY-SA / GODL-India only)")


def fetch_openverse(media: str, query: str, category: str, count: int, max_seconds: float, episode_log: Path | None) -> None:
    """media: 'audio' (sound effects -> library/assets/sfx) or 'images'. No key needed; licences limited to commercial-safe."""
    # no category=sound_effect filter: Openverse returns 0 with it; --max-seconds keeps audio to SFX length
    # anonymous requests are capped at page_size 20 (Openverse answers 401 above it, Nov 2026)
    params = {"q": query, "license": OPENVERSE_ALLOWED_LICENCES, "page_size": max(5, min(20, count * 5)), "mature": "false"}
    results = fetch_json(f"https://api.openverse.org/v1/{media}/?{urllib.parse.urlencode(params)}").get("results", [])
    kind = "sfx" if media == "audio" else "images_openverse"
    saved = 0
    for item in results:
        page_url = item.get("foreign_landing_url") or item.get("url", "")
        too_long = media == "audio" and (item.get("duration") or 0) > max_seconds * 1000
        if saved >= count or too_long or not item.get("url") or already_downloaded(page_url):
            continue
        extension = "." + (item.get("filetype") or Path(urllib.parse.urlparse(item["url"]).path).suffix.lstrip(".") or "bin")
        target = category_folder(kind, category) / f"openverse_{item['id'][:8]}_{safe_slug(item.get('title') or query, 32)}{extension}"
        try:
            download_file(item["url"], target)
        except Exception as error:  # one dead mirror must not stop the batch
            print(f"skip  {item.get('title')}: {type(error).__name__}")
            continue
        licence = f"CC {item.get('license', '').upper()} {item.get('license_version') or ''}".strip()
        record_asset(AssetRecord(str(target), kind, category, f"Openverse/{item.get('provider', '')}", page_url, licence,
                                 item.get("creator") or "unknown", query, date.today().isoformat()), episode_log)
        saved += 1
    print(f"openverse-{media} '{query}': {saved} saved of {len(results)} results (CC0 / PDM / CC-BY / CC-BY-SA only)")


def fetch_polyhaven(asset_type: str, query: str, category: str, count: int, episode_log: Path | None) -> None:
    """asset_type: 'hdris' (2k .hdr -> library/assets/hdri) or 'textures' (2k maps -> library/assets/textures). CC0, no key."""
    catalogue = fetch_json(f"https://api.polyhaven.com/assets?t={asset_type}")
    words = query.lower().split()

    def match_score(asset_id: str) -> int:  # the API has no text search: rank by query words found in id, name, tags, categories
        info = catalogue[asset_id]
        text = " ".join([asset_id, info.get("name", ""), *info.get("tags", []), *info.get("categories", [])]).lower()
        return sum(word in text for word in words)

    ranked = sorted((asset_id for asset_id in catalogue if match_score(asset_id)),
                    key=lambda asset_id: (-match_score(asset_id), -catalogue[asset_id].get("download_count", 0)))
    kind = "hdri" if asset_type == "hdris" else "textures"
    saved = 0
    for asset_id in ranked:
        page_url = f"https://polyhaven.com/a/{asset_id}"
        if saved >= count or already_downloaded(page_url):
            continue
        files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        if asset_type == "hdris":
            downloads = {f"{asset_id}_2k.hdr": files["hdri"]["2k"]["hdr"]["url"]}
        else:
            downloads = {f"{asset_id}/{asset_id}_{map_name.lower()}_2k.jpg": files[map_name]["2k"]["jpg"]["url"]
                         for map_name in ("Diffuse", "nor_gl", "Rough", "Displacement") if map_name in files}
        targets = [download_file(url, category_folder(kind, category) / name) for name, url in downloads.items()]
        record_asset(AssetRecord(str(targets[0]), kind, category, "Poly Haven", page_url, "CC0",
                                 ", ".join(catalogue[asset_id].get("authors", {})), query, date.today().isoformat()), episode_log)
        saved += 1
    print(f"polyhaven-{asset_type} '{query}': {saved} saved of {len(ranked)} matches")


def check_sources() -> None:
    keys = load_api_keys()
    probes = {
        "Pixabay": lambda: fetch_json("https://pixabay.com/api/?" + urllib.parse.urlencode({"key": keys.get("PIXABAY_API_KEY", ""), "q": "mine", "per_page": 3})),
        "Sketchfab search": lambda: fetch_json("https://api.sketchfab.com/v3/search?type=models&q=truck&downloadable=true&count=1"),
        "Sketchfab token": lambda: fetch_json("https://api.sketchfab.com/v3/me", {"Authorization": f"Token {keys.get('SKETCHFAB_API_TOKEN', '')}"}),
        "Wikimedia Commons": lambda: fetch_json("https://commons.wikimedia.org/w/api.php?action=query&meta=siteinfo&format=json"),
        "Openverse": lambda: fetch_json("https://api.openverse.org/v1/audio/?q=whoosh&page_size=1"),
        "Poly Haven": lambda: fetch_json("https://api.polyhaven.com/types"),
    }
    for source_name, probe in probes.items():
        try:
            probe()
            print(f"OK    {source_name}")
        except Exception as error:  # report every source, keep going
            print(f"FAIL  {source_name}: {type(error).__name__} {getattr(error, 'code', '')}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("check")
    for name in ("pixabay-video", "pixabay-image", "sketchfab", "commons", "openverse-sfx", "openverse-image",
                 "polyhaven-hdri", "polyhaven-texture"):
        command = subcommands.add_parser(name)
        command.add_argument("--query", required=True)
        command.add_argument("--category", required=True, help="library subfolder, e.g. mining, people, courts")
        command.add_argument("--count", type=int, default=3)
        command.add_argument("--log", type=Path, help="episode ASSETS.md to append to")
        if name == "pixabay-video":
            command.add_argument("--min-width", type=int, default=1920)
        if name == "pixabay-image":
            command.add_argument("--image-type", choices=("photo", "illustration", "vector"), default="illustration")
            command.add_argument("--orientation", choices=("all", "horizontal", "vertical"), default="horizontal")
        if name == "commons":
            command.add_argument("--max-width", type=int, default=2400)
        if name == "openverse-sfx":
            command.add_argument("--max-seconds", type=float, default=12, help="skip longer recordings")
    args = parser.parse_args()
    if args.command == "check":
        check_sources()
    elif args.command == "pixabay-video":
        fetch_pixabay_videos(args.query, args.category, args.count, args.min_width, args.log)
    elif args.command == "pixabay-image":
        fetch_pixabay_images(args.query, args.category, args.count, args.image_type, args.orientation, args.log)
    elif args.command == "sketchfab":
        fetch_sketchfab_models(args.query, args.category, args.count, args.log)
    elif args.command == "openverse-sfx":
        fetch_openverse("audio", args.query, args.category, args.count, args.max_seconds, args.log)
    elif args.command == "openverse-image":
        fetch_openverse("images", args.query, args.category, args.count, 0, args.log)
    elif args.command.startswith("polyhaven"):
        fetch_polyhaven("hdris" if args.command == "polyhaven-hdri" else "textures", args.query, args.category, args.count, args.log)
    else:
        fetch_commons_files(args.query, args.category, args.count, args.max_width, args.log)


if __name__ == "__main__":
    main()
