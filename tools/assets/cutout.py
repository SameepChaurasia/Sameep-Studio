#!/usr/bin/env python3
"""Removes the background of a picture, or of every picture in a folder. The result is a PNG with a transparent background.

    studio cutout photo.jpg photo_cut.png
    studio cutout photos cut_photos                      a whole folder
    studio cutout photo.jpg photo_cut.png --model bria-rmbg

u2net       free for every use (Apache-2.0). Install: python setup.py --cutout
bria-rmbg   finer edges, for NON-COMMERCIAL use only (CC BY-NC 4.0). Install: python setup.py --bria
            For a channel or client that earns money you need a licence from https://bria.ai
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / 'engines' / 'rembg'
PICTURES = {'.png', '.jpg', '.jpeg', '.webp'}


def jobs(source: Path, target: Path) -> list[tuple[Path, Path]]:
    if source.is_dir():
        return [(f, target / f'{f.stem}.png') for f in sorted(source.iterdir()) if f.suffix.lower() in PICTURES]
    return [(source, target)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source', type=Path)
    ap.add_argument('target', type=Path)
    ap.add_argument('--model', choices=('u2net', 'bria-rmbg'), default='u2net')
    a = ap.parse_args()
    python = ENGINE / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not python.exists():
        sys.exit('not installed yet: python setup.py --cutout')
    if Path(sys.prefix).resolve() != ENGINE.resolve():      # rembg lives in its own environment
        return subprocess.run([str(python), __file__, *sys.argv[1:]]).returncode
    if not a.source.exists():
        sys.exit(f'not found: {a.source}')
    if a.source.is_file() and a.target.suffix.lower() != '.png':
        sys.exit('the result must be a .png, other formats have no transparency')
    if a.model == 'bria-rmbg':
        print('bria-rmbg is for NON-COMMERCIAL use only (CC BY-NC 4.0, https://bria.ai)')
    os.environ['U2NET_HOME'] = str(ENGINE)
    import rembg
    from PIL import Image, ImageOps
    session = rembg.new_session(a.model)
    for source, target in jobs(a.source, a.target):
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as picture:
            rembg.remove(ImageOps.exif_transpose(picture).convert('RGB'), session=session).save(target)
        print(target, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
