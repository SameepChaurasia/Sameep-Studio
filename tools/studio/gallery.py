"""Renders the example of every scene (gallery/examples.py) as a small moving picture and writes GALLERY.md from them.

    studio gallery                  everything (10 to 20 minutes)
    studio gallery seesaw map_fly   only these, for example after you changed them
    studio gallery packs [names]    a picture of every pack scene (gallery/packs.json), SCENES.md and docs/scenes
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import build_project
from PIL import Image
from sound import FF

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'gallery'))
import examples  # noqa: E402

PACKS = json.loads((ROOT / 'gallery' / 'packs.json').read_text(encoding='utf-8'))

GALLERY, WORK, FPS = ROOT / 'gallery', ROOT / 'gallery' / '.work', 12


def draw_media() -> None:
    """The gallery's own pictures, drawn here so that nothing in the repository needs a photo licence."""
    from PIL import Image, ImageDraw, ImageFilter
    media = GALLERY / 'media'
    media.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    sprites = {
        'seed': ('....BB....|...BYYB...|..BYYYYB..|..BYOOYB..|..BYOOYB..|..BYYYYB..|...BYYB...|....BB....', {'B': '#5b3a1e', 'Y': '#c98f4e', 'O': '#e8b877'}),
        'tree': ('...GGGG...|..GgGGGG..|.GGGGgGGG.|.GgGGGGGG.|..GGGGgG..|....TT....|....TT....|...TTTT...', {'G': '#2e8b57', 'g': '#58b47e', 'T': '#7a4a24'}),
        'apple': ('.....T....|....TG....|..RRTRRR..|.RrRRRRRR.|.RrRRRRRR.|.RRRRRRRR.|..RRRRRR..|...RR.RR..', {'R': '#c0392b', 'r': '#f0a199', 'T': '#5b3a1e', 'G': '#2e8b57'})}
    for name, (rows, colours) in sprites.items():
        if not (media / f'{name}.png').exists():
            im = Image.new('RGBA', (10, 8))
            for y, row in enumerate(rows.split('|')):
                for x, c in enumerate(row):
                    if c != '.':
                        im.putpixel((x, y), tuple(bytes.fromhex(colours[c][1:])) + (255,))
            im.resize((480, 384), Image.NEAREST).save(media / f'{name}.png')
    valley = media / 'valley.jpg'
    if not valley.exists():
        import math
        w, h = 1920, 1080
        im = Image.new('RGB', (w, h))
        pen = ImageDraw.Draw(im)
        for y in range(h):
            k = y / h
            pen.line([(0, y), (w, y)], fill=(int(58 + 190 * k), int(74 + 110 * k), int(120 + 20 * k)))
        pen.ellipse([1300, 250, 1450, 400], fill='#ffe2a8')
        im = im.filter(ImageFilter.GaussianBlur(3))
        pen = ImageDraw.Draw(im)
        for n, (base, height, colour) in enumerate([(560, 210, '#6f6f96'), (680, 170, '#4c5b7d'), (790, 120, '#33505a'), (900, 70, '#21403a')]):
            ridge = [(x, base - height * (0.5 * math.sin(x / (170 - 22 * n) + n * 2) + 0.3 * math.sin(x / 61 + n) + 0.2 * math.sin(x / 23 + n * 5))) for x in range(0, w + 8, 8)]
            pen.polygon([(0, h), *ridge, (w, h)], fill=colour)
        pen.rectangle([1120, 640, 1250, 730], fill='#8a5a33')
        pen.polygon([(1100, 645), (1185, 575), (1270, 645)], fill='#4a2b1a')
        pen.rectangle([1165, 675, 1200, 730], fill='#ffd37a')
        im.save(valley, quality=88)
    ball = media / 'ball.json'
    if not ball.exists():
        ease = {'i': {'x': [0.6], 'y': [1]}, 'o': {'x': [0.4], 'y': [0]}}
        up = lambda a, b: {'a': 1, 'k': [{'t': 0, 's': a, **ease}, {'t': 15, 's': b, **ease}, {'t': 30, 's': a}]}
        shape = lambda size, colour: [{'ty': 'gr', 'it': [{'ty': 'el', 'p': {'a': 0, 'k': [0, 0]}, 's': {'a': 0, 'k': size}}, {'ty': 'fl', 'c': {'a': 0, 'k': colour}, 'o': {'a': 0, 'k': 100}}, {'ty': 'tr', 'p': {'a': 0, 'k': [0, 0]}, 'a': {'a': 0, 'k': [0, 0]}, 's': {'a': 0, 'k': [100, 100]}, 'r': {'a': 0, 'k': 0}, 'o': {'a': 0, 'k': 100}}]}]
        layer = lambda n, pos, scale, shapes: {'ddd': 0, 'ind': n, 'ty': 4, 'nm': str(n), 'sr': 1, 'ks': {'o': {'a': 0, 'k': 100}, 'r': {'a': 0, 'k': 0}, 'p': pos, 'a': {'a': 0, 'k': [0, 0, 0]}, 's': scale}, 'shapes': shapes, 'ip': 0, 'op': 30, 'st': 0, 'bm': 0}
        ball.write_text(json.dumps({'v': '5.7.0', 'fr': 30, 'ip': 0, 'op': 30, 'w': 400, 'h': 400, 'nm': 'ball', 'ddd': 0, 'assets': [], 'layers': [
            layer(1, up([200, 300, 0], [200, 120, 0]), up([108, 92, 100], [100, 100, 100]), shape([90, 90], [0.98, 0.75, 0.14, 1])),
            layer(2, {'a': 0, 'k': [200, 352, 0]}, up([100, 100, 100], [55, 100, 100]), shape([110, 16], [0.2, 0.26, 0.4, 1]))]}), encoding='utf-8')
    if not (WORK / 'valley.mp4').exists():
        subprocess.run([*FF, '-loop', '1', '-i', str(valley), '-t', '6', '-vf', "zoompan=z='1.05+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30", '-pix_fmt', 'yuv420p', '-g', '15', str(WORK / 'valley.mp4')], check=True)


def local(value):
    """Paths in the examples start at the root of the studio."""
    if isinstance(value, dict):
        return {k: local(v) for k, v in value.items()}
    if isinstance(value, list):
        return [local(v) for v in value]
    return str(ROOT / value) if isinstance(value, str) and value.startswith('gallery/') else value


def replay_example() -> tuple[float, dict]:
    tag = examples.by_name['price_tag']
    return 9, {'scene': {'template': 'price_tag', 'length': tag[5], 'params': {k: v for k, v in tag[6].items() if k != 'head'}}, 'name': 'The half trick', 'meaning': 'half of a smaller number is smaller', 'meaning_at': 1.2,
               'from': 0.05, 'tape': [[0.8, 0.05], [3, 0.4], [4.6, 0.4], [6, 0.95]], 'marks': [{'x': 0.42, 'y': 0.66, 'r': 0.08, 'label': 'half of $100', 'at': 3.2, 'out': 4.6, 'side': 'left', 'color': 'key'}],
               'line': {'text': 'Percent of what?', 'at': 6.8, 'words': [{'w': 'Percent', 'at': 6.8}, {'w': 'of', 'at': 7.2}, {'w': 'what?', 'at': 7.4}]}}


def film(name: str, orientation: str, shots: list[tuple[str, float, dict]], width: int) -> list[str]:
    from studio import SIZE
    w, h = SIZE[orientation]
    spec, t = {'width': w, 'height': h, 'theme': 'night', 'audio': None, 'captions': None, 'shots': []}, 0.0
    for n, (scene, length, params) in enumerate(shots):
        spec['shots'].append({'id': str(n), 'start': round(t, 3), 'end': round(t + length, 3), 'template': scene, 'params': local(params), **({'travel': 'push'} if n else {})})
        t += length
    spec['duration'] = round(t, 3)
    work = WORK / name
    shutil.rmtree(work, ignore_errors=True)
    (work / 'frames').mkdir(parents=True)
    build_project.build(spec, work / 'page')
    samples = [{'t': round(k / FPS, 4), 'jpg': str(work / 'frames' / f'{k:05d}.jpg')} for k in range(int(t * FPS))]
    (work / 'jobs.json').write_text(json.dumps({'width': w, 'height': h, 'samples': samples}), encoding='utf-8')
    subprocess.run(['node', str(ROOT / 'tools' / 'studio' / 'frames.mjs'), str(work / 'page'), str(work / 'jobs.json'), str(work / 'look.json')], check=True)
    subprocess.run([*FF, '-framerate', str(FPS), '-i', str(work / 'frames' / '%05d.jpg'), '-vf', f'scale={width}:-2:flags=lanczos', '-c:v', 'libwebp_anim', '-quality', '62', '-compression_level', '5', '-loop', '0', str(GALLERY / f'{name}.webp')], check=True)
    faults = sorted({f'{q["kind"]}: {q["text"]}' for r in json.loads((work / 'look.json').read_text(encoding='utf-8')) for q in r['issues']})
    shutil.rmtree(work)
    print(f'{name}: {t:.0f} s' + ''.join(f'\n    {f}' for f in faults), flush=True)
    return faults


def parameters(scene: str, seconds: float, params: dict | None) -> str:
    return json.dumps({'say': '…your line…', 'template': scene, 'params': params}, ensure_ascii=False, indent=2).replace('gallery/media/', 'media/').replace('gallery/.work/', 'media/')


PACK_TITLES = {'everyday': 'Everyday life', 'lessons': 'Lessons with a cast', 'friends': 'Ten friends and a cricket ground', 'city': 'A city at night', 'bank': 'The dam and the drawer', 'road': 'Taxis on a road'}


def write_packs() -> None:
    """docs/scenes: one page per pack, and SCENES.md that leads to them."""
    folder = ROOT / 'docs' / 'scenes'
    folder.mkdir(exist_ok=True)
    index = ['# Scene packs', '', f'{len(PACKS)} more scenes, each with a picture, what it shows and working settings. They are ordinary scenes: write the name as `"template"` in a scene sheet. '
             'The 50 looks in [GALLERY.md](GALLERY.md) are the best start; come here when you want one exact picture.', '',
             'The names, numbers and dates in the examples are placeholders, not facts: put in your own. Times are seconds from the start of the shot; in a real video write `"@word"` instead.', '', '| Pack | Scenes | Drawn for |', '|---|---|---|']
    for pack, title in PACK_TITLES.items():
        mine = {n: p for n, p in PACKS.items() if p['pack'] == pack}
        shape = 'vertical' if all(p['vertical'] for p in mine.values()) else 'both' if any(p['vertical'] for p in mine.values()) else 'landscape'
        index.append(f'| [{title}](docs/scenes/{pack}.md) | {len(mine)} | {shape} |')
        out = [f'# {title}', '', f'[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_{pack}.js`', '']
        for name, p in mine.items():
            out += [f'### {name}', '', f'<img src="../../gallery/packs/{name}.webp" width="{200 if p["vertical"] else 420}" alt="{name.replace("_", " ")}" loading="lazy">', '', p['about'][:1].upper() + p['about'][1:], '',
                    '<details><summary>Working settings</summary>', '', '```json', json.dumps({'say': '…your line…', 'template': name, 'params': p['params']}, ensure_ascii=False).replace('gallery/media/', 'media/'), '```', '',
                    *([f'All settings: `{p["keys"]}`', ''] if p['keys'] else []), '</details>', '']
        (folder / f'{pack}.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')
    index += ['', '## How to ask for one', '', '> Make a 40 second Short about saving money. Use `jar_index` for the hook, `fare_meter` for the costs and `figure_card` for the last number. Put every change on the word it belongs to.', '',
              'Find a scene by word: `studio scenes umbrella`', '']
    (ROOT / 'SCENES.md').write_text('\n'.join(index), encoding='utf-8', newline='\n')


def write_page() -> None:
    out = ['# Gallery: every look, its name and its prompt', '',
           'Find a picture you like, then copy the prompt under it into your AI coding assistant (opened in this folder) and change the topic. '
           'The name in `code` is what you write as `"template"` in a scene sheet. In a real video the times come from your voice: write `"@word"` instead of a number and the animation lands on that word ([docs/SCENE_SHEET.md](docs/SCENE_SHEET.md)).', '',
           'Every scene also works as a vertical Short. All names, numbers and people in these examples are made up or common knowledge.', '', '**Jump to:** [Combinations](#combinations) · ' + ' · '.join(f'[{g}](#{g.lower().replace(" ", "-")})' for g in dict.fromkeys(e[0] for e in examples.EXAMPLES)), '',
           '## Combinations', '', 'A good video mixes looks. These four recipes are a safe start. 450 more scenes: [SCENES.md](SCENES.md).', '']
    for name, title, teaches, prompt, orientation, shots in examples.COMBOS:
        out += [f'### {title}', '', f'<img src="gallery/{name}.webp" width="{260 if orientation == examples.P else 560}" alt="{title}">', '', teaches, '', f'Scenes: {" → ".join(f"`{s[0]}`" for s in shots)}', '', '**Prompt**', '', f'> {prompt}', '']
    group = ''
    for g, scene, title, use, prompt, seconds, params in examples.EXAMPLES:
        if g != group:
            group = g
            out += [f'## {g}', '']
        if params is None:
            params = {'of': 'the first words of an earlier line', **{k: v for k, v in replay_example()[1].items() if k != 'scene'}}
            params['line'] = {'text': params['line']['text']}
        out += [f'### {title}', '', f'<img src="gallery/{scene}.webp" width="560" alt="{title}">', '', f'Scene `{scene}` · Good for: {use[0].lower() + use[1:]}', '', '**Prompt**', '', f'> {prompt}', '', '<details><summary>Scene sheet</summary>', '', '```json', parameters(scene, seconds, params), '```', '', '</details>', '']
    (ROOT / 'GALLERY.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')


def pack_stills(names: list[str]) -> list[str]:
    """One picture of every pack scene, looked at in four moments. Twenty scenes share a page, so 450 of them take minutes, not hours."""
    from studio import SIZE
    (GALLERY / 'packs').mkdir(exist_ok=True)
    faults, unknown = [], [n for n in names if n not in PACKS]
    if unknown:
        sys.exit(f'no pack scene called {", ".join(unknown)}')
    for vertical in (True, False):
        todo = [n for n in names or PACKS if PACKS[n]['vertical'] == vertical]
        for k in range(0, len(todo), 20):
            group, (w, h), t = todo[k:k + 20], SIZE['portrait' if vertical else 'landscape'], 0.0
            work = WORK / f'pack_{group[0]}'
            shutil.rmtree(work, ignore_errors=True)
            work.mkdir(parents=True)
            spec, samples, owner = {'width': w, 'height': h, 'theme': 'night', 'audio': None, 'captions': None, 'shots': []}, [], []
            for name in group:
                p = PACKS[name]
                spec['shots'].append({'id': name, 'start': round(t, 3), 'end': round(t + p['seconds'], 3), 'template': name, 'params': local(p['params'])})
                for part in (0.12, 0.45, p.get('still', 0.72), 0.94):
                    samples.append({'t': round(t + p['seconds'] * part, 3), 'jpg': str(work / f'{name}_{len(owner) % 4}.jpg')})
                    owner.append(name)
                t += p['seconds']
            spec['duration'] = round(t, 3)
            build_project.build(spec, work / 'page')
            (work / 'jobs.json').write_text(json.dumps({'width': w, 'height': h, 'samples': samples}), encoding='utf-8')
            subprocess.run(['node', str(ROOT / 'tools' / 'studio' / 'frames.mjs'), str(work / 'page'), str(work / 'jobs.json'), str(work / 'look.json')], check=True)
            for name in group:
                with Image.open(work / f'{name}_2.jpg') as im:
                    im.resize((270, 480) if vertical else (480, 270), Image.LANCZOS).save(GALLERY / 'packs' / f'{name}.webp', quality=68, method=6)
            for n, r in enumerate(json.loads((work / 'look.json').read_text(encoding='utf-8'))):
                faults += [f'{owner[n] if n < len(owner) else group[0]}: {q["kind"]}: {q["text"]}' for q in r['issues']]
            shutil.rmtree(work)
            print(f'{group[0]} … {group[-1]}: {len(group)} pictures', flush=True)
    faults = sorted(set(faults))
    print('\n'.join(faults))
    return faults


def main(names: list[str]) -> int:
    from studio import scene_names
    if names[:1] == ['packs']:
        draw_media()
        faults = pack_stills(names[1:])
        write_packs()
        return 1 if faults else 0
    missing = set(scene_names()) - set(examples.by_name) - set(PACKS)
    if missing:
        print(f'no example yet for: {", ".join(sorted(missing))}')
    draw_media()
    todo, faults = [n for n in names] or [*examples.by_name, *(c[0] for c in examples.COMBOS)], []
    combos = {c[0]: c for c in examples.COMBOS}
    for name in todo:
        if name in combos:
            _, _, _, _, orientation, shots = combos[name]
            faults += film(name, orientation, [(s, length or examples.by_name[s][5], params or examples.by_name[s][6]) for s, length, params in shots], 360 if orientation == examples.P else 640)
        elif name in examples.by_name:
            seconds, params = examples.by_name[name][5:7]
            if params is None:
                seconds, params = replay_example()
            faults += film(name, 'landscape', [(name, seconds, params)], 560)
        else:
            sys.exit(f'no example called {name}')
    write_page()
    return 1 if faults else 0
