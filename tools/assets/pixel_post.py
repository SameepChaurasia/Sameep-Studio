#!/usr/bin/env python3
"""Post-process pixel_props PNGs: rembg cut-out -> 1024x1024 -> 1/8 NN -> 16 colours -> x8 NN -> contact sheet."""
import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

STUDIO_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = STUDIO_ROOT / "engines" / "rembg" / "models"
os.environ["U2NET_HOME"] = str(MODEL_DIR)

import rembg  # noqa: E402


def quantize_rgba_16(img: Image.Image) -> Image.Image:
    """Quantise RGB to 16 colours with nearest-neighbour crisp edges while preserving binary/clean alpha."""
    rgba = img.convert("RGBA")
    arr = np.array(rgba)
    alpha = arr[:, :, 3]
    # Hard alpha threshold for clean 16-bit pixel edges
    fg_mask = alpha >= 128
    rgb_img = Image.fromarray(arr[:, :, :3], mode="RGB")
    quant_rgb = rgb_img.quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q_arr = np.array(quant_rgb)
    out = np.zeros_like(arr)
    out[:, :, :3] = q_arr
    out[:, :, 3] = np.where(fg_mask, 255, 0).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def center_crop_square_1024(rgba: Image.Image) -> Image.Image:
    """Trim to foreground bounds with small padding, fit into 1024x1024 square transparent canvas."""
    bbox = rgba.getbbox()
    if bbox is None:
        return Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    cropped = rgba.crop(bbox)
    cw, ch = cropped.size
    target = 896  # leave 64px margin around sprite inside 1024x1024
    scale = min(target / cw, target / ch)
    nw = max(8, int(round(cw * scale)))
    nh = max(8, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    canvas.paste(resized, ((1024 - nw) // 2, (1024 - nh) // 2), resized)
    return canvas


def build_contact_sheet(pixel_dir: Path, out_jpg: Path) -> None:
    files = sorted(pixel_dir.glob("*.png"))
    if not files:
        return
    w_canvas, pad, tile_sz = 1920, 12, 224
    per_row = max(1, (w_canvas - pad) // (tile_sz + pad))
    ink, checker_a, checker_b = (11, 14, 20), (42, 48, 60), (54, 62, 76)
    try:
        font = ImageFont.truetype("arial.ttf", 14)
        title_font = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        font = ImageFont.load_default()
        title_font = font

    rows = [files[i:i + per_row] for i in range(0, len(files), per_row)]
    total_h = 40 + len(rows) * (tile_sz + 24 + pad) + pad
    sheet = Image.new("RGB", (w_canvas, total_h), ink)
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 8), f"Pixel Props (1024x1024, 16-colour) — {len(files)}", fill=(212, 175, 55), font=title_font)

    bg_tile = Image.new("RGB", (tile_sz, tile_sz), checker_a)
    bdraw = ImageDraw.Draw(bg_tile)
    for cy in range(0, tile_sz, 16):
        for cx in range(0, tile_sz, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 1:
                bdraw.rectangle([cx, cy, cx + 15, cy + 15], fill=checker_b)

    y = 40
    for row in rows:
        for idx, f in enumerate(row):
            x = pad + idx * (tile_sz + pad)
            tile = bg_tile.copy()
            im = Image.open(f).convert("RGBA").resize((tile_sz, tile_sz), Image.Resampling.NEAREST)
            tile.paste(im, (0, 0), im)
            sheet.paste(tile, (x, y))
            draw.text((x, y + tile_sz + 3), f.stem[:28], fill=(220, 214, 200), font=font)
        y += tile_sz + 24 + pad

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=85)


def main() -> int:
    if len(sys.argv) < 4:
        print("Usage: pixel_post.py <raw_dir> <dest_dir> <contact_jpg>")
        return 1
    raw_dir = Path(sys.argv[1])
    dest_dir = Path(sys.argv[2])
    contact_jpg = Path(sys.argv[3])
    dest_dir.mkdir(parents=True, exist_ok=True)

    session = rembg.new_session("u2net", providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    pngs = sorted(raw_dir.rglob("*.png"))
    count = 0
    for src in pngs:
        im = Image.open(src).convert("RGB")
        cut = rembg.remove(im, session=session)
        sq = center_crop_square_1024(cut)
        small = sq.resize((128, 128), Image.Resampling.NEAREST)
        quant = quantize_rgba_16(small)
        final = quant.resize((1024, 1024), Image.Resampling.NEAREST)
        out_path = dest_dir / src.name
        final.save(out_path, format="PNG")
        count += 1
        print(f"Pixelized {src.name} -> {out_path}")

    build_contact_sheet(dest_dir, contact_jpg)
    print(f"Done: {count} pixel sprites -> {dest_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
