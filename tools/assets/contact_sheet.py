#!/usr/bin/env python3
"""Build a labelled contact sheet from all PNG plates in a directory."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: plates_contact.py <plates_dir> <out_jpg>")
        return 1
    plates_dir = Path(sys.argv[1])
    out_jpg = Path(sys.argv[2])
    files = sorted(plates_dir.glob("*.png"))
    if not files:
        print("No PNG plates found.")
        return 0

    w_canvas, pad = 1920, 12
    ink, paper = (11, 14, 20), (239, 230, 210)
    try:
        font = ImageFont.truetype("arial.ttf", 14)
        title_font = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        font = ImageFont.load_default()
        title_font = font

    landscape = []
    portrait = []
    for f in files:
        with Image.open(f) as im:
            (portrait if im.height > im.width else landscape).append(f)

    sections = []
    if landscape:
        sections.append((f"Landscape Plates (16:9) — {len(landscape)}", landscape, (304, 171)))
    if portrait:
        sections.append((f"Portrait Plates (9:16) — {len(portrait)}", portrait, (150, 266)))

    rows = []
    for title, group, size in sections:
        rows.append(("title", title))
        per_row = max(1, (w_canvas - pad) // (size[0] + pad))
        tiles = []
        for f in group:
            im = Image.open(f).convert("RGBA")
            canvas = Image.new("RGB", size, paper)
            im.thumbnail(size)
            canvas.paste(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2), im)
            tiles.append((canvas, f.stem[:30]))
        for i in range(0, len(tiles), per_row):
            rows.append(("tiles", (tiles[i:i + per_row], size)))

    total_h = sum(34 if k == "title" else d[1][1] + 24 + pad for k, d in rows) + pad
    sheet = Image.new("RGB", (w_canvas, max(100, total_h)), ink)
    draw = ImageDraw.Draw(sheet)
    y = pad
    for kind, data in rows:
        if kind == "title":
            draw.text((pad, y + 4), data, fill=(212, 175, 55), font=title_font)
            y += 34
        else:
            items, size = data
            for idx, (tile, label) in enumerate(items):
                x = pad + idx * (size[0] + pad)
                sheet.paste(tile, (x, y))
                draw.text((x, y + size[1] + 3), label, fill=(220, 214, 200), font=font)
            y += size[1] + 24 + pad

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=85)
    print(f"Contact sheet written: {out_jpg} ({len(files)} plates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
