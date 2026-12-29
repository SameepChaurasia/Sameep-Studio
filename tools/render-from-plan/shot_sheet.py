"""Review sheet: one frame per plan shot, taken just after its anchor word (where the key moment should have landed),
labelled with the shot id, template and the words. Usage: python shot_sheet.py <episode> <name> [out.jpg]"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 3 or '--help' in sys.argv:
    sys.exit(__doc__)
ep, name = Path(sys.argv[1]), sys.argv[2]
cues = json.loads((ep / 'renders' / 'build' / f'{name}_cues.json').read_text(encoding='utf-8'))
video = next(p for p in (ep / 'renders' / d / f'{name}.mp4' for d in ('tests', 'parts', 'shorts')) if p.exists())
dims = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(video)],
                      capture_output=True, text=True).stdout.split(',')
portrait = int(dims[1]) > int(dims[0])
W, H = (216, 384) if portrait else (384, 216)
cols, CAP = (8 if portrait else 5), 44
shots = cues['shots']
sheet = Image.new('RGB', (cols * W, -(-len(shots) // cols) * (H + CAP)), '#14110f')
draw, font = ImageDraw.Draw(sheet), ImageFont.load_default(13)
for i, c in enumerate(shots):
    t = min(c['endSec'] - 0.1, max(c['startSec'] + 0.3, (c['anchorSec'] or c['startSec']) + 0.35))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', str(video), '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    x, y = (i % cols) * W, (i // cols) * (H + CAP)
    if len(raw) == W * H * 3:
        sheet.paste(Image.frombytes('RGB', (W, H), raw), (x, y))
    draw.text((x + 4, y + H + 2), f"{c['id']} {t:.1f}s {c.get('template', '')}"[:W // 7], fill='#f2d27a', font=font)
    draw.text((x + 4, y + H + 20), c.get('narration', '')[:W // 7], fill='#efe6d2', font=font)
out = Path(sys.argv[3]) if len(sys.argv) > 3 else ep / 'renders' / 'audit' / name / 'shots.jpg'
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out, quality=85)
print(out)
