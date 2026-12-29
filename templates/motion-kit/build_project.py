#!/usr/bin/env python3
"""Build one HyperFrames project from a motion-kit spec.

spec.json: { "width": 1920, "height": 1080, "duration": 12.0, "audio": "<wav or null>",
             "shots": [ { "id", "start", "end", "template", "params", "overlay"? } ] }
Template 'clip' plays params.src (any local MP4) from params.in seconds as a muted <video>; every other template is
drawn by kit/engine.js on the WebGL canvas. Writes <out>/index.html, shots.js and copies the kit, data, fonts and media.

Usage: python build_project.py spec.json <out_dir>
"""
import html
import json
import re
import shutil
import sys
import zlib
from pathlib import Path

KIT = Path(__file__).parent
# 2D kits that live beside the motion kit; engine.js imports them as kit/<name>/<name>.js
SIBLING_KITS = {'stickman': KIT.parent / 'stickman-2d' / 'kit', 'miniature': KIT.parent / 'iso-miniature-2d' / 'kit',
                'explainers': KIT.parent / 'explainers-2d' / 'kit', 'teach': KIT.parent / 'teach-kit' / 'kit'}
TEACH_LIB = KIT.parent / 'teach-kit' / 'lib'
# libraries with their own licences: `npm install` puts them into node_modules, they are never part of this repository
NODE = KIT.parents[1] / 'node_modules'
NODE_LIBS = {'three/build/three.module.min.js': 'lib', 'gsap/dist/gsap.min.js': 'lib', '@dimforge/rapier3d-compat/dist/rapier.mjs': 'lib/teach', 'lottie-web/build/player/lottie_svg.min.js': 'lib/teach',
             **{f'gsap/dist/{n}.min.js': 'lib/teach' for n in ('SplitText', 'DrawSVGPlugin', 'MorphSVGPlugin', 'MotionPathPlugin')}}

IMAGE_SUFFIXES = {'.png', '.jpg', '.jpeg', '.webp', '.svg', '.json'}   # .json: a Lottie file


def safe_name(name):
    """Copies get URL-safe names: a space or odd character in a file name 404s in the page."""
    return re.sub(r'[^A-Za-z0-9._-]', '_', name)


def copy_images(value, media: Path):
    """Copy every existing image file named in shot params into assets/media and point the param at the copy."""
    if isinstance(value, dict):
        return {k: copy_images(v, media) for k, v in value.items()}
    if isinstance(value, list):
        return [copy_images(v, media) for v in value]
    if isinstance(value, str) and Path(value).suffix.lower() in IMAGE_SUFFIXES and Path(value).is_file():
        src = Path(value).resolve()
        dest = media / f"{zlib.crc32(str(src.parent).encode()):08x}_{safe_name(src.name)}"   # same file name in two folders must not collide
        if not dest.exists():
            shutil.copy2(src, dest)
        return f'assets/media/{dest.name}'
    return value


def build(spec: dict, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    for sub in ('kit', 'lib', 'data'):
        shutil.copytree(KIT / sub, out / sub, dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.py', '*.json'))
    for name, folder in SIBLING_KITS.items():
        shutil.copytree(folder, out / 'kit' / name, dirs_exist_ok=True)
    shutil.copytree(KIT / 'fonts', out / 'assets' / 'fonts', dirs_exist_ok=True)
    shutil.copytree(TEACH_LIB, out / 'lib' / 'teach', dirs_exist_ok=True)
    for source, folder in NODE_LIBS.items():
        if not (NODE / source).is_file():
            sys.exit(f'{source} is missing: run "npm install" in {KIT.parents[1]}')
        shutil.copy2(NODE / source, out / folder)
    (out / 'assets' / 'clips').mkdir(parents=True, exist_ok=True)
    (out / 'assets' / 'media').mkdir(parents=True, exist_ok=True)
    w, h, dur = spec['width'], spec['height'], float(spec['duration'])
    shots = [{**s, 'params': copy_images(s.get('params', {}), out / 'assets' / 'media')} if s['template'] != 'clip' else s
             for s in sorted(spec['shots'], key=lambda s: s['start'])]
    assert abs(shots[0]['start']) < 1e-6 and abs(shots[-1]['end'] - dur) < 0.05, 'shots must cover the whole duration'
    for a, b in zip(shots, shots[1:]):
        assert abs(a['end'] - b['start']) < 1e-3, f"gap/overlap between {a['id']} and {b['id']}"
    videos = []
    for i, s in enumerate(shots):
        if s['template'] != 'clip':
            continue
        src = Path(s['params']['src'])
        dest = out / 'assets' / 'clips' / safe_name(src.name)
        if not dest.exists():
            shutil.copy2(src, dest)
        timing = (f'src="assets/clips/{html.escape(dest.name)}" data-start="{s["start"]:.3f}" data-duration="{s["end"] - s["start"]:.3f}" '
                  f'data-media-start="{float(s["params"].get("in", 0)):.3f}"')
        if s['params'].get('panel'):   # 9:16 panel: landscape footage framed at y 42 % over a blurred copy of itself
            videos.append(f'<video class="clip cl panel-bg" {timing} data-track-index="1" muted playsinline></video>')
        videos.append(f'<video id="v{i:04d}" class="clip cl{" panel" if s["params"].get("panel") else ""}" {timing} data-track-index="2" muted playsinline></video>')
    audio = ''
    if spec.get('audio'):
        shutil.copy2(spec['audio'], out / 'assets' / 'audio.wav')
        audio = f'<audio id="mix" src="assets/audio.wav" data-start="0" data-duration="{dur:.3f}" data-track-index="9" data-volume="1"></audio>'
    (out / 'shots.js').write_text('export default ' + json.dumps(shots, ensure_ascii=False) + ';\n'
                                  + 'export const captions = ' + json.dumps(spec.get('captions'), ensure_ascii=False) + ';\n', encoding='utf-8')
    css = (KIT / 'kit' / 'kit.css').read_text(encoding='utf-8').replace("url('fonts/", "url('assets/fonts/")
    css += (KIT.parent / 'teach-kit' / 'kit' / 'teach.css').read_text(encoding='utf-8')
    theme = html.escape(spec.get('theme', 'slate'))
    look = {k: spec[k] for k in ('colors', 'currency', 'locale') if spec.get(k)}
    if key := (spec.get('colors') or {}).get('keyHi'):
        css += f'#ui .hook b, #ui .kicker, #ui .ov-sub, #captions .caption span.on:last-of-type {{ color: {key}; }}\n'
    orient = 'portrait' if h > w else 'landscape'
    s = float(spec.get('scale', 1))   # review renders (e.g. 0.6667 = 720p): the 1080p page scaled inside a smaller composition
    open_frame = close_frame = ''
    if s != 1:
        open_frame = (f'<div id="frame" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-width="{round(w * s)}" '
                      f'data-height="{round(h * s)}" style="position:relative;overflow:hidden;width:{round(w * s)}px;height:{round(h * s)}px">')
        close_frame = '</div>'
    page = f"""<!doctype html>
<html><head><meta charset="utf-8">
<style>{css}
#root {{ width: {w}px; height: {h}px; }}</style>
<script type="importmap">{{"imports": {{"three": "./lib/three.module.min.js"}}}}</script>
<script src="lib/gsap.min.js"></script>
<script>window.__studio = {json.dumps(look)};</script>
</head><body>
{open_frame}<div id="root" {'style="transform:scale(%g);transform-origin:0 0"' % s if s != 1 else f'data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-width="{w}" data-height="{h}"'}>
<canvas id="gl" width="{w}" height="{h}"></canvas>
{chr(10).join(videos)}
<div id="art"></div>
<div id="vignette"></div>
<div id="ui" data-orient="{orient}" data-theme="{theme}"></div>
<div id="captions" data-orient="{orient}" data-theme="{theme}"></div>
{audio}
</div>
{close_frame}
<script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});
window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady["kit"] = new Promise((resolve) => {{ window.__mkReady = resolve; }});</script>
<script type="module">
import {{ start }} from './kit/engine.js';
import shots, {{ captions }} from './shots.js';
// buildReady always resolves: on an error (logged) and at the latest 10 s after the fonts wait gives up
Promise.race([document.fonts.ready, new Promise((ok) => setTimeout(ok, 10000))])
  .then(() => start({{ shots, width: {w}, height: {h}, captions }}))
  .catch((e) => console.error('kit start failed:', e))
  .finally(() => window.__mkReady());
</script>
</body></html>
"""
    (out / 'index.html').write_text(page, encoding='utf-8')
    return out


if __name__ == '__main__':
    spec_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    print(build(json.loads(spec_path.read_text(encoding='utf-8')), out_dir))
