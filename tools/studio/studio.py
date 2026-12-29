#!/usr/bin/env python3
"""Sameep's Studio: a script in, a finished video out. The picture follows the narration word by word, at any length.

  studio new-channel "My Space Facts"          makes channels/my-space-facts with its settings (channel.json)
  studio new my-space-facts "Why is Mars red?" makes the folder of a new Short (--long: a widescreen video)
  studio list                                  every video of every channel and how far it is
  studio check  S001                           rules, word anchors and one picture a second (renders/match_sheet.jpg)
  studio voice  S001 [--file my.wav]           speaks the script (or takes your own recording) and times every word
  studio make   S001                           voice -> check -> render -> sound -> channels/<channel>/final
  studio scenes [word]                         every scene you can use, or those about a word (pictures: GALLERY.md, SCENES.md)
  studio gallery [scene ...]                   renders the examples of GALLERY.md again
  studio doctor                                what is installed and what is missing

  studio assets|cutout|kaggle|thumbnail|publish-kit|music-bed|music-analyze|motion-audit ...     helper tools, each with its own --help
  studio doc-voice|doc-plan|doc-check|doc-render|doc-parts|doc-mix|doc-export ...     long documentaries from a script (docs/DOCUMENTARY.md)

<video> is an id (S001), channel/id when two channels use the same id, or the path of its folder.
How to write a scene sheet: docs/SCENE_SHEET.md. Looks and prompts: GALLERY.md and docs/PROMPTS.md.
"""
import argparse
import csv
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(STUDIO / 'templates' / 'motion-kit')]
from render import pieces, render  # noqa: E402
from sound import FF, RATE, bed, mix, seconds, sfx_file  # noqa: E402
from spoken import NUMBER, align, differences, draft_times, key, pause_plan  # noqa: E402

CHANNELS = STUDIO / 'channels'
SIZE = {'portrait': (1080, 1920), 'landscape': (1920, 1080)}
MAX_GAP = {'portrait': 3.3, 'landscape': 4.5}          # longest stretch without something new on screen
MIN_SHOT = {'portrait': 2.0, 'landscape': 2.5}
BARE = 12.5                                             # brightness spread below which the picture area counts as empty
MOVING_KEYS = {'years', 'slide', 'path', 'print', 'eat'}       # keyframe lists: the picture moves the whole time between their first and last key
TOOLS = {'assets': 'assets/asset_fetch.py', 'cutout': 'assets/cutout.py', 'kaggle': 'studio/kaggle_job.py', 'thumbnail': 'publish/make_thumbnail.py', 'publish-kit': 'publish/publish_kit.py',
         'music-bed': 'audio/music_bed.py', 'music-analyze': 'audio/music_analyze.py', 'motion-audit': 'motion-audit/motion_audit.py',
         # documentaries, planned shot by shot (docs/DOCUMENTARY.md)
         'doc-voice': 'plan-from-script/voice_from_script.py', 'doc-plan': 'plan-from-script/plan_from_script.py', 'doc-check': 'render-from-plan/scene_check.py', 'doc-render': 'render-from-plan/render_from_plan.py',
         'doc-parts': 'render-from-plan/parts_from_plan.py', 'doc-mix': 'render-from-plan/mix_final.py', 'doc-export': 'render-from-plan/export_publish.py', 'director': 'render-from-plan/director.py',
         'timing-audit': 'timing-audit/timing_audit.py', 'clip-ledger': 'clip-ledger/clip_ledger.py', 'vocab-lint': 'vocab-lint/vocab_lint.py', 'voice-check': 'voice-check/voice_check.py',
         'caption-diff': 'caption-diff/caption_diff.py', 'qa-sync': 'qa-sync/qa_sync.py', 'sync-cues': 'sync-cues/sync_cues.py'}


# ---------------------------------------------------------------- channels and videos
def slug(text: str) -> str:
    return re.sub(r'[^\w]+', '-', re.sub(r"['’]", '', text.lower()).replace('_', '-')).strip('-')[:60] or 'untitled'


def video_dir(name: str) -> Path:
    p = Path(name)
    if (p / 'scenes.json').is_file():
        return p.resolve()
    channel, _, video = name.replace('\\', '/').rpartition('/')
    found = [f.parent for f in CHANNELS.glob('*/videos/*/scenes.json') if (not channel or f.parents[2].name == channel) and (f.parent.name == video or f.parent.name.startswith(f'{video}-'))]
    if len(found) != 1:
        sys.exit(f'{name}: no video with that id (studio list shows them all)' if not found else f'{name}: more than one channel has this id, write {" or ".join(f"{f.parents[1].name}/{video}" for f in found)}')
    return found[0]


def channel_of(video: Path) -> Path:
    return video.parents[1] if video.parent.name == 'videos' else video


def channel_config(video: Path) -> dict:
    f = channel_of(video) / 'channel.json'
    return json.loads(f.read_text(encoding='utf-8-sig')) if f.exists() else {}


def load(video: Path) -> dict:
    """The scene sheet with the channel's defaults and its end card as one more shot."""
    sheet, config = json.loads((video / 'scenes.json').read_text(encoding='utf-8-sig')), channel_config(video)
    sheet.setdefault('orientation', 'portrait')
    sheet.setdefault('theme', config.get('theme', 'night'))
    card = {**config.get('end_card', {}), **(sheet['end_card'] if isinstance(sheet.get('end_card'), dict) else {})}
    if card and sheet.get('end_card') is not False:
        say = card.pop('say', '')
        logo = channel_of(video) / card['logo'] if card.get('logo') else None
        sheet['shots'].append({'id': 'end', **({'say': say} if say else {'seconds': card.pop('seconds', 3)}), 'template': 'end_card', 'params': {**card, **({'logo': str(logo)} if logo else {})}})
    here = lambda v: {k: here(q) for k, q in v.items()} if isinstance(v, dict) else [here(q) for q in v] if isinstance(v, list) else str(video / v) if isinstance(v, str) and v.startswith('media/') else v
    for s in sheet['shots']:
        s['params'] = here(s.get('params', {}))        # "media/photo.jpg" lies in the folder of the video
    return sheet


def new_channel(name: str) -> int:
    folder = CHANNELS / slug(name)
    if folder.exists():
        sys.exit(f'{folder} exists already')
    for part in ('videos', 'final'):
        (folder / part).mkdir(parents=True)
    config = json.loads((CHANNELS / '_template' / 'channel.json').read_text(encoding='utf-8'))
    config['name'] = config['end_card']['name'] = name
    (folder / 'channel.json').write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{folder}\nits look, voice and rules: channel.json\nnext: studio new {folder.name} "Title of the first video"')
    return 0


def new_video(channel: str, title: str, long: bool) -> int:
    folder = CHANNELS / channel
    if not (folder / 'channel.json').is_file():
        sys.exit(f'no channel "{channel}". Channels: {", ".join(c.parent.name for c in CHANNELS.glob("[!_]*/channel.json")) or "none yet, studio new-channel makes one"}')
    letter = 'L' if long else 'S'
    used = [int(m[1]) for f in (folder / 'videos').glob(f'{letter}*') if (m := re.match(rf'{letter}(\d+)', f.name))]
    name = f'{letter}{max(used, default=0) + 1:03d}'
    video = folder / 'videos' / f'{name}-{slug(title)}'
    (video / 'media').mkdir(parents=True)
    sheet = json.loads((CHANNELS / '_template' / 'scenes.example.json').read_text(encoding='utf-8'))
    sheet.update(id=name, date=dt.date.today().isoformat(), title=title, orientation='landscape' if long else 'portrait')
    (video / 'scenes.json').write_text(json.dumps(sheet, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{video}\nwrite the script into scenes.json (it holds a small example), put pictures and clips into media\nnext: studio check {channel}/{name}, then studio make {channel}/{name}')
    return 0


def list_videos(only: str | None) -> int:
    for config in sorted(CHANNELS.glob('[!_]*/channel.json')):
        channel, done = config.parent, {r['id']: r for r in ledger_rows(config.parent)}
        if only and channel.name != only:
            continue
        videos = sorted(channel.glob('videos/*/scenes.json'))
        print(f'\n{channel.name}: {len(videos)} videos, {len(done)} finished')
        for f in videos:
            try:
                sheet = json.loads(f.read_text(encoding='utf-8-sig'))
            except ValueError as e:
                print(f'  {f.parent.name[:44]:<46} scenes.json cannot be read: {e}')
                continue
            row = done.get(sheet['id'])
            state = f'finished {row["finished"]} · {float(row["seconds"]) / 60:.1f} min · {row["file"]}' if row else 'voice ready' if (f.parent / 'voice' / 'words.json').exists() else 'script'
            print(f'  {sheet["id"]:<6} {sheet["title"][:40]:<42} {state}')
    return 0


# ---------------------------------------------------------------- time
PAUSE = re.compile(r'\[pause ([\d.]+)\]')


def script_tokens(sheet: dict) -> tuple[list[tuple[int, str]], dict[int, float], float]:
    """(shot, written word) for the whole script, {index of a word: silence before it} from [pause 1.4] marks and silent shots
    ("seconds" instead of "say"), and the silence after the last word."""
    tokens, pauses, waiting = [], {}, 0.0
    for i, s in enumerate(sheet['shots']):
        if not s.get('say'):
            waiting += float(s['seconds'])
        for piece in re.split(r'(\[pause [\d.]+\])', s.get('say', '')):
            if m := PAUSE.fullmatch(piece):
                waiting += float(m[1])
                continue
            for tok in piece.split():
                if waiting:
                    pauses[len(tokens)], waiting = waiting, 0.0
                tokens.append((i, tok))
    return tokens, pauses, waiting


def plain(say: str) -> str:
    return re.sub(r'\s+', ' ', PAUSE.sub(' ', say)).strip()


def timed_words(video: Path, sheet: dict, draft: bool) -> tuple[list[dict], list[str], float]:
    """Every written word with its time, and the length of the voice (the sheet's pauses are already inside)."""
    tokens, pauses, tail = script_tokens(sheet)
    if not tokens:                                      # a film without words: silent shots with "seconds"
        return [], [], tail
    if draft:
        ends = {n for n, ((i, _), (k, _)) in enumerate(zip(tokens, tokens[1:])) if i != k}
        stops = {n: v for n, v in pause_plan([t for _, t in tokens], ends).items() if n + 1 not in pauses}     # a written [pause] replaces the planned one
        times, wrong = draft_times([t for _, t in tokens], stops=stops), []
    else:
        heard = json.loads((video / 'voice' / 'words.json').read_text(encoding='utf-8'))
        times, _ = align([t for _, t in tokens], heard)
        voice = {**channel_config(video).get('voice', {}), **sheet.get('voice', {})}       # a cloned voice can say a wrong word: that has to be heard
        checked = voice.get('engine') == 'clone' and voice.get('language', 'en') == 'en'
        wrong = [d for d in differences([t for _, t in tokens], heard) if not any(ok.lower() in d for ok in sheet.get('voice_ok', []))] if checked else []
    shift = 0.0
    for n, ((i, _), w) in enumerate(zip(tokens, times)):
        shift += pauses.get(n, 0.0)
        w.update(shot=i, start=round(w['start'] + shift, 3), end=round(w['end'] + shift, 3))
    return times, wrong, times[-1]['end'] + tail


ANCHOR = re.compile(r'^@(?P<phrase>.+?)(?:#(?P<nth>\d))?(?P<shift>[+-]\d+(?:\.\d+)?)?$')


def resolve(value, words: list[dict], start: float, end: float, problems: list[str], where: str, times: list[float]):
    """Replace every "@word" in a params tree by its time inside the shot; `times` collects them for the gap check."""
    if isinstance(value, dict):
        return {k: resolve(v, words, start, end, problems, where, times) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, words, start, end, problems, where, times) for v in value]
    m = ANCHOR.match(value) if isinstance(value, str) else None
    if not m:
        return value
    shift = float(m['shift'] or 0)
    if m['phrase'] in ('start', 'end'):
        t = (end - start if m['phrase'] == 'end' else 0) + shift
    else:
        want, have = [key(t) for t in m['phrase'].split()], [key(w['w']) for w in words]
        hits = [k for k in range(len(have) - len(want) + 1) if have[k:k + len(want)] == want]
        nth = int(m['nth'] or 1)
        if len(hits) < nth:
            problems.append(f'{where}: "{value}" is not said in this shot')
            return 0
        t = words[hits[nth - 1]]['start'] - start + shift
    times.append(t)
    return round(max(0.0, t), 3)


ALWAYS_MOVING = {'clip', 'iso_miniature', 'stickman_scene', 'map_fly', 'bars_3d_orbit', 'timeline_3d'}     # footage, vehicles, people or a travelling camera


def moving_spans(params: dict, template: str = '') -> list[tuple[float, float]]:
    """Stretches in which the picture moves by itself: keyframe tracks, a price line being drawn, weights and coins falling."""
    out = [(v[0][0], v[-1][0]) for k, v in params.items() if k in MOVING_KEYS and isinstance(v, list) and v and isinstance(v[0], list)]
    if isinstance(params.get('sweep'), dict):
        out += moving_spans(params['sweep'])
    if isinstance(params.get('ask'), dict):
        out.append((params['ask']['at'], params['ask']['out']))
    if template == 'replay':                            # the tape runs: the picture moves between two different points
        out += [(a[0], b[0]) for a, b in zip(params.get('tape', []), params.get('tape', [])[1:]) if a[1] != b[1]]
    if template in ALWAYS_MOVING:
        out.append((-1.0, 1e9))
    if template == 'versus_split':                      # the coin columns grow for up to 4.5 s and stop on "land"
        out += [(side['land'] - 4.5, side['land']) for side in (params['left'], params['right']) if 'land' in side]
    if template == 'candle_day':
        out.append((params['stops'][0]['at'], params['stops'][-1]['at']))
    out += [(d['at'] - 0.7, d['at'] + 2.6) for d in params.get('drops', []) + params.get('jars', [])]
    return out


def replay_of(params: dict, shots: list[dict], spec: list[dict], mine: list[dict], start: float, problems: list[str], where: str) -> None:
    """Give a replay the earlier shot it plays again, and its last line the time of every word."""
    n = [k for k, s in enumerate(shots[:len(spec)]) if plain(s.get('say', '')).startswith(str(params.get('of')))]
    if len(n) != 1:
        problems.append(f'{where}: "of" must be the first words of exactly one earlier line: "{params.get("of")}"')
        return
    source = spec[n[0]]
    params['scene'] = {'template': source['template'], 'length': round(source['end'] - source['start'], 3), 'params': {k: v for k, v in source['params'].items() if k not in ('head', 'source', 'marks', 'tags')}}
    if line := params.get('line'):
        want, have = [key(t) for t in line['text'].split()], [key(w['w']) for w in mine]
        k = next((k for k in range(len(have) - len(want), -1, -1) if have[k:k + len(want)] == want), None)
        if k is None:
            problems.append(f'{where}: the line "{line["text"]}" is not said word for word')
        else:
            line['at'] = round(mine[k]['start'] - start, 3)
            line['words'] = [{'w': w, 'at': round(q['start'] - start, 3)} for w, q in zip(line['text'].split(), mine[k:])]


def timeline(video: Path, sheet: dict, draft: bool) -> tuple[dict, list[str]]:
    """The motion-kit spec with every time filled in, and everything that breaks a rule."""
    orient, problems = sheet['orientation'], []
    words, wrong, voice_end = timed_words(video, sheet, draft)
    problems += [f'voice differs, listen ({d}). Wrong: record it again. Only misheard: add the script word to "voice_ok"' for d in wrong]
    shots, first = sheet['shots'], {}
    for w in words:
        first.setdefault(w['shot'], w['start'])
    last_word = {w['shot']: w['end'] for w in words}
    starts, cursor = [], 0.0
    for i, shot in enumerate(shots):
        starts.append(round(first[i] - 0.1 if i in first and i else cursor, 3))
        cursor = last_word[i] + 0.15 if i in last_word else starts[i] + float(shot['seconds'])
    body_end = round(voice_end + 0.35, 3)
    ends = starts[1:] + [body_end]
    spec, events, still_ok = [], list(starts), []
    for i, s in enumerate(shots):
        where, mine, times = f'shot {s.get("id", i + 1)}', [w for w in words if w['shot'] == i], []
        params = resolve(s.get('params', {}), mine, starts[i], ends[i], problems, where, times)
        events += [starts[i] + t for t in times]
        if s['template'] == 'replay':
            replay_of(params, shots, spec, mine, starts[i], problems, where)
            events += [starts[i] + w['at'] for w in params.get('line', {}).get('words', [])]
        still_ok += [(starts[i] + a, starts[i] + b) for a, b in moving_spans(params, s['template'])]
        length = ends[i] - starts[i]
        if length < MIN_SHOT[orient] - 0.05 and i:
            problems.append(f'{where}: only {length:.1f} s long (minimum {MIN_SHOT[orient]} s): join it with its neighbour')
        for sentence in re.split(r'(?<=[.!?])\s+', plain(s.get('say', ''))):
            if len(sentence.split()) > 20:
                problems.append(f'{where}: sentence of {len(sentence.split())} words (maximum 20): "{sentence[:50]}…"')
        shown = re.sub(r'[,\s]', '', json.dumps([s.get('params', {}), s.get('hook', ''), s.get('overlay', {})], ensure_ascii=False))
        for w in mine:
            n = NUMBER.match(re.sub(r'^[("]+|[.,;:!?)"]+$', '', w['w']))
            digits = n and n['n'].replace(',', '')
            if digits and digits not in shown and digits not in map(str, s.get('unshown', [])):
                problems.append(f'{where}: "{w["w"]}" is said but never shown')
        resolve(s.get('sfx', []), mine, starts[i], ends[i], problems, f'{where} sound', [])
        item = {'id': str(s.get('id', i + 1)), 'start': starts[i], 'end': ends[i], 'template': s['template'], 'params': params}
        overlay = resolve(s.get('overlay', {}), mine, starts[i], ends[i], problems, where, [])
        if s.get('hook'):
            overlay['hook'] = s['hook']
        if overlay:
            item['overlay'] = overlay
        if s.get('post'):
            item['post'] = s['post']
        spec.append(item)
    events = sorted(e for e in events if 0 <= e <= body_end) + [body_end]
    for a, b in zip(events, events[1:]):
        covered = any(x <= a + 0.6 and y >= b - 0.6 for x, y in still_ok)
        if b - a > MAX_GAP[orient] and not covered:
            line = ' '.join(w['w'] for w in words if a <= w['start'] < b)
            problems.append(f'{a:.1f}–{b:.1f} s: nothing new on screen for {b - a:.1f} s while the voice says "{line[:70]}"')
    config = channel_config(video)
    problems += language(sheet, config) + variety(video, sheet)
    if sheet.get('series') and spec:                    # small line on the first shot: SPACE BASICS · EPISODE 2
        spec[0].setdefault('overlay', {}).setdefault('tags', []).append({'text': f'{sheet["series"]["name"]} · Episode {sheet["series"]["episode"]}', 'x': 50, 'y': 6.2 if orient == 'portrait' else 5, 'at': 0, 'cls': 'ov-series'})
    if sheet.get('travel', config.get('travel', False)):      # one continuous film: every cut is a camera move (teach-kit/kit/travel.js)
        for a, b in zip(spec, spec[1:]):
            story = [x['template'] == 'story_stage' for x in (a, b)]
            b['travel'] = 'push' if story[0] == story[1] else 'into' if story[0] else 'out'
    limits = config.get('short_seconds')
    if limits and orient == 'portrait' and not limits[0] <= body_end <= limits[1]:
        problems.append(f'length: {body_end:.0f} s, a Short of this channel runs {limits[0]} to {limits[1]} s')
    for item in spec if config.get('legal') else []:    # the channel's fixed small print, on screen for the last 5 seconds
        if item['end'] > body_end - 5:
            tag = {'text': config['legal'], 'x': 50, 'y': 80 if orient == 'portrait' else 90, 'at': round(max(0.0, body_end - 5 - item['start']), 3), 'cls': 'ov-legal'}
            item.setdefault('overlay', {}).setdefault('tags', []).append(tag)
    width, height = SIZE[orient]
    captions = [{'w': w['w'], 'start': w['start'], 'end': w['end'], **({'brk': True} if n + 1 < len(words) and words[n + 1]['shot'] != w['shot'] else {})} for n, w in enumerate(words)]
    return {'width': width, 'height': height, 'duration': spec[-1]['end'], 'theme': sheet['theme'], 'audio': None, **{k: config[k] for k in ('colors', 'currency', 'locale') if config.get(k)}, 'captions': captions if sheet.get('captions', orient == 'portrait') else None, 'shots': spec}, problems


# ---------------------------------------------------------------- rules
def language(sheet: dict, config: dict) -> list[str]:
    text, out = ' '.join(plain(s.get('say', '')) for s in sheet['shots']), []
    public = ' '.join([text, sheet.get('title', ''), json.dumps(sheet['shots'], ensure_ascii=False)])
    out += [f'words: "{b}" is on this channel\'s avoid_words list' for b in config.get('avoid_words', []) if re.search(rf'\b{re.escape(b)}\b', text, re.I)]
    out += [f'never_say: "{m.group(0)}" may not appear in a video of this channel' for p in config.get('never_say', []) if (m := re.search(p, public, re.I))]
    return out


def ledger_rows(channel: Path) -> list[dict]:
    f = channel / 'finished.csv'
    return list(csv.DictReader(f.open(encoding='utf-8-sig'))) if f.exists() else []


def variety(video: Path, sheet: dict) -> list[str]:
    """No two videos may look like one template with new words: a "main_picture" that is filled in must be new."""
    out, run = [], 1
    names = [s['template'] + (f' in the same place ({s["params"].get("place")})' if s['template'] == 'story_stage' else '') for s in sheet['shots']]
    for a, b in zip(names, names[1:]):
        run = run + 1 if a == b else 1
        if run == 3:
            out.append(f'variety: {b} three times in a row')
    mine = str(sheet.get('main_picture', '')).strip().lower()
    out += [f'variety: main picture "{mine}" was already used by {r["id"]}' for r in ledger_rows(channel_of(video))[-12:] if mine and r['id'] != sheet['id'] and r['main_picture'].strip().lower() == mine]
    return out


def write_ledger(video: Path, sheet: dict, final: Path) -> None:
    f = channel_of(video) / 'finished.csv'
    rows = [r for r in ledger_rows(channel_of(video)) if r['id'] != sheet['id']]
    rows.append({'id': sheet['id'], 'finished': dt.date.today().isoformat(), 'title': sheet['title'], 'seconds': round(seconds(final), 1), 'file': str(final.relative_to(channel_of(video))).replace('\\', '/'),
                 'main_picture': sheet.get('main_picture', ''), 'scenes': ' > '.join(s['template'] for s in sheet['shots'])})
    with f.open('w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- pictures
def frame_sheet(frames: list[tuple[float, Path]], words: list[dict], out: Path, portrait: bool) -> None:
    """One tile a second: the time, the frame, and the words spoken during that second."""
    from PIL import Image, ImageDraw, ImageFont
    tw, th, cols = (270, 480, 8) if portrait else (480, 270, 5)
    try:
        font = ImageFont.truetype(str(STUDIO / 'templates' / 'motion-kit' / 'fonts' / 'Inter-Variable.ttf'), 17)
    except OSError:
        font = ImageFont.load_default()
    cols = max(cols, -(-len(frames) // (65000 // (th + 58))))          # a JPEG ends at 65,500 pixels: a long video gets more columns
    rows = -(-len(frames) // cols)
    page = Image.new('RGB', (cols * (tw + 8), rows * (th + 58)), '#222')
    pen = ImageDraw.Draw(page)
    for n, (t, f) in enumerate(frames):
        x, y = (n % cols) * (tw + 8), (n // cols) * (th + 58)
        page.paste(Image.open(f).convert('RGB').resize((tw, th)), (x, y))
        line, lines = f'{t:.1f}s', []
        for w in [w['w'] for w in words if t - 0.5 <= w['start'] < t + 0.5]:
            if pen.textlength(f'{line} {w}', font=font) > tw - 6:
                lines.append(line)
                line = w
            else:
                line = f'{line} {w}'
        for k, row in enumerate([*lines, line][:3]):
            pen.text((x + 3, y + th + 2 + k * 18), row, font=font, fill='#FFD166' if k == 0 else '#EEE')
    page.save(out, quality=84)


def bare(frame: Path, spec: dict) -> bool:
    """True when the picture area (headline and captions left out) holds nothing but background and empty panels."""
    from PIL import Image, ImageStat
    im = Image.open(frame).convert('L').resize((spec['width'] // 8, spec['height'] // 8))
    w, h = im.size
    top, bottom = (0.18, 0.66) if h > w else (0.18, 0.78)
    return ImageStat.Stat(im.crop((int(w * 0.04), int(h * top), int(w * 0.96), int(h * bottom)))).stddev[0] < BARE


def look(video: Path, spec: dict, words: list[dict]) -> list[str]:
    """Build the page, look at it once a second plus shortly after every cut, and report layout faults."""
    import build_project
    work, renders = video / 'renders' / 'build', video / 'renders'
    page, shots = work / 'page', work / 'frames'
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir(parents=True)
    samples, results = [], []
    for start, part in pieces(spec, 300):               # five minutes of film per browser, so an hour-long video needs no more memory than a short one
        shutil.rmtree(page, ignore_errors=True)
        build_project.build(part, page)
        times = ([0.0] if not start else []) + [round(0.5 + k, 2) for k in range(int(part['duration']))]
        mine = [{'t': t, 'jpg': str(shots / f'f{start + t:08.2f}.jpg')} for t in times] + [{'t': round(s['end'] - 0.12, 2)} for s in part['shots']]
        jobs, result = work / 'jobs.json', work / 'look.json'
        jobs.write_text(json.dumps({'width': spec['width'], 'height': spec['height'], 'samples': mine}), encoding='utf-8')
        subprocess.run(['node', str(HERE / 'frames.mjs'), str(page), str(jobs), str(result)], check=True)
        results += [{**q, 't': round(q['t'] + start, 2) if q['t'] >= 0 else -1} for q in json.loads(result.read_text(encoding='utf-8'))]
        samples += [{**q, 't': round(q['t'] + start, 2)} for q in mine]
    shutil.rmtree(page, ignore_errors=True)
    frame_sheet([(s['t'], Path(s['jpg'])) for s in samples if s.get('jpg')], words, renders / 'match_sheet.jpg', spec['height'] > spec['width'])
    found: dict[tuple, list[float]] = {}
    for a, b in zip(samples[1:], samples[2:]):
        if a.get('jpg') and b.get('jpg') and bare(Path(a['jpg']), spec) and bare(Path(b['jpg']), spec):
            found.setdefault(('almost empty screen', 'show something by the first or second word of the shot'), []).append(a['t'])
    for r in results:
        for q in r['issues']:
            found.setdefault((q['kind'], q['text']), []).append(r['t'])
    return [f'{kind} at {", ".join(f"{t:g}" for t in ts[:4])} s: {text}' for (kind, text), ts in found.items()]


def spec_has_words(sheet: dict) -> bool:
    return any(s.get('say') for s in sheet['shots'])


def check(video: Path, pictures: bool = True) -> tuple[dict, dict, list[str]]:
    sheet = load(video)
    draft = spec_has_words(sheet) and not (video / 'voice' / 'words.json').exists()
    spec, problems = timeline(video, sheet, draft)
    (video / 'renders').mkdir(exist_ok=True)
    unknown = sorted({s['template'] for s in sheet['shots']} - set(scene_names()))
    if unknown:
        sys.exit(f'{sheet["id"]}: no scene called {", ".join(unknown)}. studio scenes lists them all')
    if pictures and not any('is not said' in p for p in problems):
        problems += look(video, spec, timed_words(video, sheet, draft)[0])
    (video / 'renders' / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{sheet["id"]}: {len(sheet["shots"])} shots, {len(script_tokens(sheet)[0])} words, {spec["duration"]:.1f} s{" (estimated, the voice is not recorded yet)" if draft else ""}')
    for p in problems:
        print('  ✗', p)
    print('  ' + ('PASS' if not problems else f'{len(problems)} to fix') + (f' · look at {video / "renders" / "match_sheet.jpg"}' if pictures else ''))
    return sheet, spec, problems


def scene_names() -> list[str]:
    """Read from the kits themselves, so a new scene needs no list anywhere."""
    names = {'clip', 'replay', 'map_fly'}
    for f in (STUDIO / 'templates').glob('*/kit/*.js'):
        for block in re.findall(r'export const TEMPLATES = \{(.*?)\};', f.read_text(encoding='utf-8'), re.S):
            names |= {m[1] for part in re.sub(r'//[^\n]*', '', block).split(',') if (m := re.fullmatch(r'\s*([a-z]\w*)\s*(?::.*)?', part, re.S))}
    return sorted(names)


# ---------------------------------------------------------------- sound
def write_silence(out: Path, length: float) -> None:
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes(b'\0' * (int(length * RATE) * 2))


def full_voice(video: Path, sheet: dict, spec: dict, out: Path) -> Path:
    """The voice with the sheet's pauses inserted between the words, exactly as long as the picture."""
    if not spec_has_words(sheet):
        write_silence(out, spec['duration'])
        return out
    with wave.open(str(video / 'voice' / 'voice.wav')) as r:
        rate, data = r.getframerate(), r.readframes(r.getnframes())
        assert r.getsampwidth() == 2 and r.getnchannels() == 1, 'voice.wav must be 16-bit mono (studio voice writes it so)'
    heard = json.loads((video / 'voice' / 'words.json').read_text(encoding='utf-8'))
    tokens, pauses, _ = script_tokens(sheet)
    times, _ = align([t for _, t in tokens], heard)
    cuts, silence = [((times[n - 1]['end'] + times[n]['start']) / 2, gap) for n, gap in sorted(pauses.items()) if n], lambda s: b'\0' * (int(s * rate) * 2)
    pcm, last = b'', 0
    for at, gap in cuts:
        n = int(at * rate) * 2
        pcm, last = pcm + data[last:n] + silence(gap), n
    pcm += data[last:]
    pcm = pcm[:int(spec['duration'] * rate) * 2].ljust(int(spec['duration'] * rate) * 2, b'\0')
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(pcm)
    return out


# ---------------------------------------------------------------- film
def music_file(video: Path, sheet: dict, config: dict) -> Path | None:
    """"music" is a file in the channel folder, in library/music or anywhere below the studio."""
    name = sheet.get('music', config.get('music'))
    if not name:
        return None
    found = next((f for f in (channel_of(video) / name, STUDIO / 'library' / 'music' / name, STUDIO / name) if f.is_file()), None)
    if not found:
        print(f'  no music file "{name}": the film gets none (python setup.py makes calm_pad.wav)')
    return found


def make(video: Path, fast: bool, anyway: bool) -> int:
    import voice as narrator
    from gpu_lock import hold
    sheet, config = load(video), channel_config(video)
    if spec_has_words(sheet) and narrator.outdated(video):
        narrator.make_voice(video)
    sheet, spec, problems = check(video)
    if problems and (not anyway or any('scene error' in p or 'is not said' in p for p in problems)):
        print('not rendered: fix the points above first (--anyway renders in spite of points that are a matter of taste)')
        return 1
    work = video / 'renders' / 'build'
    spoken_track, words, sounds = full_voice(video, sheet, spec, work / 'voice_full.wav'), timed_words(video, sheet, False)[0], []
    for i, (s, item) in enumerate(zip(sheet['shots'], spec['shots'])):
        for name, at in resolve(s.get('sfx', []), [w for w in words if w['shot'] == i], item['start'], item['end'], [], '', []):
            if file := sfx_file(name):
                sounds.append((item['start'] + at, file))
            else:
                print(f'  no sound "{name}" in library/sfx: left out')
    silent, name = work / 'picture.mp4', f'{sheet["date"]}_{sheet["id"]}_{slug(sheet["title"])}'
    with hold(f'{channel_of(video).name} {sheet["id"]}'):
        render(spec, work, silent, 'draft' if fast else 'delivery')
    track = music_file(video, sheet, config)
    mix(spoken_track, bed(spoken_track, track, work / 'bed.wav', config.get('duck', 14)) if track else None, sounds, work / 'mix.wav')
    final = (video / 'renders' if fast else channel_of(video) / 'final' / ('shorts' if sheet['orientation'] == 'portrait' else 'long')) / f'{name}{"_preview" if fast else ""}.mp4'
    final.parent.mkdir(parents=True, exist_ok=True)
    unfinished = work / 'final.mp4'
    subprocess.run([*FF, '-i', str(silent), '-i', str(work / 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'apad=whole_dur={spec["duration"]:.3f}', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{spec["duration"]:.3f}', '-movflags', '+faststart', str(unfinished)], check=True)
    faults = verify(unfinished, spec, words, video)
    if faults and not anyway:
        print('\n'.join(f'  ✗ {f}' for f in faults) + f'\nnot moved to final: {unfinished}')
        return 1
    shutil.move(str(unfinished), str(final))
    if words:
        write_srt(words, final.with_suffix('.srt'))
    if not fast:
        write_ledger(video, sheet, final)
    print(f'  finished: {final}\n  look at {video / "renders" / "final_sheet.jpg"} and watch it once before you publish it')
    return 0


def write_srt(words: list[dict], out: Path) -> None:
    """Upload captions in the written form ($10,000, 50%): at most 7 words or 42 characters a line, never across a sentence."""
    def stamp(t: float) -> str:
        ms = round(t * 1000)                # rounded once, so 46.9996 becomes 47,000 and not 46,000
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'

    groups, cur = [], []
    for w in words:
        if cur and (len(cur) == 7 or len(' '.join(q['w'] for q in cur)) + len(w['w']) > 41 or re.search(r'[.!?]$', cur[-1]['w']) or w['start'] - cur[-1]['end'] > 0.8):
            groups.append(cur)
            cur = []
        cur.append(w)
    groups.append(cur)
    out.write_text('\n'.join(f"{n}\n{stamp(g[0]['start'])} --> {stamp(g[-1]['end'])}\n{' '.join(q['w'] for q in g)}\n" for n, g in enumerate(groups, 1)), encoding='utf-8')


def verify(final: Path, spec: dict, words: list[dict], video: Path) -> list[str]:
    """What a viewer would notice in the finished file: wrong length or size, black or frozen picture."""
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(final)], capture_output=True, text=True, check=True).stdout)['streams']
    v, out = next(s for s in info if s['codec_type'] == 'video'), []
    if (v['width'], v['height']) != (spec['width'], spec['height']):
        out.append(f'size {v["width"]}x{v["height"]}')
    if abs(seconds(final) - spec['duration']) > 0.15:
        out.append(f'length {seconds(final):.2f} s, planned {spec["duration"]:.2f} s')
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(final), '-vf', 'blackdetect=d=0.1:pic_th=0.992,freezedetect=n=0.0003:d=2', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    out += [f'black picture at {m} s' for m in re.findall(r'black_start:([\d.]+)', log)] + [f'frozen picture from {m} s' for m in re.findall(r'freeze_start: ([\d.]+)', log)]
    frames = video / 'renders' / 'build' / 'final_frames'
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True)
    subprocess.run([*FF, '-ss', '0.5', '-i', str(final), '-vf', 'fps=1', '-q:v', '4', str(frames / '%03d.jpg')], check=True)
    frame_sheet([(0.5 + k, f) for k, f in enumerate(sorted(frames.glob('*.jpg')))], words, video / 'renders' / 'final_sheet.jpg', spec['height'] > spec['width'])
    return out


def doctor() -> int:
    """What works on this computer, in plain words. Exit code 1 when something required is missing."""
    from render import has_nvenc, hyperframes
    from studio_keys import load_api_keys
    def first_line(*cmd):
        exe = shutil.which(cmd[0])
        return subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, errors='replace').stdout.strip().split('\n')[0] if exe else ''
    node, ffmpeg = first_line('node', '--version'), first_line('ffmpeg', '-version')
    chrome = hyperframes('browser', 'path', capture_output=True, text=True).stdout.strip().split('\n')[-1] if (STUDIO / 'node_modules' / 'hyperframes').exists() else ''
    need = [('Python 3.11+', sys.version_info >= (3, 11), sys.version.split()[0]), ('Node.js 22+', bool(node) and int(node[1:].split('.')[0]) >= 22, node), ('FFmpeg', bool(ffmpeg), ffmpeg[:40]),
            ('npm packages', (STUDIO / 'node_modules' / 'gsap').exists(), 'npm install'), ('Browser for rendering', bool(chrome) and Path(chrome).exists(), 'python setup.py')]
    card = first_line('nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader')
    for name, ok, note in need:
        print(f'  {"ok " if ok else "MISSING"}  {name:<24} {note}')
    print(f'  {"ok " if has_nvenc() else "-  "}  {"Fast NVIDIA encoding":<24} {card or "no NVIDIA card: the processor does it, only slower"}')
    keys = load_api_keys()
    for name in ('PIXABAY_API_KEY', 'SKETCHFAB_API_TOKEN', 'KAGGLE_USERNAME', 'KAGGLE_API_TOKEN', 'HF_TOKEN'):
        print(f'  {"ok " if keys.get(name) else "-  "}  {name:<24} {"set" if keys.get(name) else "empty (optional)"}')
    print(f'  free space: {shutil.disk_usage(STUDIO).free / 1e9:.0f} GB')
    return 0 if all(ok for _, ok, _ in need) else 1


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in TOOLS:
        return subprocess.run([sys.executable, str(STUDIO / 'tools' / TOOLS[sys.argv[1]]), *sys.argv[2:]]).returncode
    ap = argparse.ArgumentParser(prog='studio', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage=argparse.SUPPRESS)
    ap.add_argument('command', choices=['new-channel', 'new', 'list', 'check', 'voice', 'make', 'scenes', 'gallery', 'doctor'])
    ap.add_argument('names', nargs='*')
    ap.add_argument('--long', action='store_true', help='new: a widescreen video instead of a vertical Short')
    ap.add_argument('--file', type=Path, help='voice: your own recording of the whole script')
    ap.add_argument('--no-pictures', action='store_true', help='check: the rules only, no browser')
    ap.add_argument('--fast', action='store_true', help='make: a quick preview in the folder of the video')
    ap.add_argument('--anyway', action='store_true', help='make: render although the check found points')
    a = ap.parse_args()
    count = {'new-channel': (1, 1), 'new': (2, 2), 'list': (0, 1), 'voice': (1, 1 if a.file else 999), 'check': (1, 999), 'make': (1, 999), 'gallery': (0, 999), 'scenes': (0, 9)}.get(a.command, (0, 0))
    if not count[0] <= len(a.names) <= count[1]:
        ap.print_help()
        return 2
    if a.command == 'new-channel':
        return new_channel(a.names[0])
    if a.command == 'new':
        return new_video(a.names[0], a.names[1], a.long)
    if a.command == 'list':
        return list_videos(a.names[0] if a.names else None)
    if a.command == 'scenes':
        about = {n: p['about'] for n, p in json.loads((STUDIO / 'gallery' / 'packs.json').read_text(encoding='utf-8')).items()}
        for n in scene_names():
            if all(w.lower() in f'{n} {about.get(n, "")}'.lower() for w in a.names):
                print(f'{n:<22} {about.get(n, "")[:110]}'.rstrip())
        return 0
    if a.command == 'doctor':
        return doctor()
    if a.command == 'gallery':
        import gallery
        return gallery.main(a.names)
    if a.command == 'voice':
        import voice as narrator
        return max(narrator.make_voice(video_dir(n), a.file) for n in a.names)
    if a.command == 'check':
        return max(1 if check(video_dir(n), not a.no_pictures)[2] else 0 for n in a.names)
    return max(make(video_dir(n), a.fast, a.anyway) for n in a.names)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
