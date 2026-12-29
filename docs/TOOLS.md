# Every tool

Write `.\studio` on Windows and `./studio` elsewhere. Most tools show their options with `--help`.

## Videos

| Command | What it does |
|---|---|
| `studio new-channel "Name"` | makes a channel folder |
| `studio new <channel> "Title" [--long]` | makes the folder of a video |
| `studio list` | every video and how far it is |
| `studio check / voice / make <video>` | checks, speaks, makes the finished video |
| `studio scenes [word]` | finds a scene among all 500 |
| `studio gallery [names]`, `studio gallery packs [names]` | renders the example pictures again |
| `studio doctor` | what is installed |

## Material

| Command | What it does |
|---|---|
| `studio assets` | finds and downloads free footage, pictures, sounds and 3D models, and notes the licence |
| `studio kaggle` | AI voice, pictures, clips and music on Kaggle's free graphics cards ([how](../kaggle/README.md)) |
| `studio music-analyze` | tempo, energy and mood of your music files |
| `studio music-bed` | lays music under a voice and lowers it while somebody speaks |
| `tools/voice/voxcpm_local.py` | clones your voice on this computer |
| `tools/voice/indic_tts.py` | Hindi and Sanskrit narration (needs `parler-tts`) |
| `tools/manim/manim_scene.py` | formulas and graphs with Manim |
| `studio cutout photo.jpg cut.png` | removes the background of a picture or a whole folder. Install it with `python setup.py --cutout`. `--model bria-rmbg` has finer edges and is for non-commercial use only. Works best with one clear subject |
| `tools/assets/pixel_post.py` | cuts out pictures and turns them into pixel art (run it with the Python in `engines/rembg`) |
| `tools/assets/contact_sheet.py` | one overview picture of a folder of pictures |
| `templates/motion-kit/blender/iso_scenes.py` | twelve 3D scenes for [Blender](https://www.blender.org): `cement`, `smelter`, `fibre`, `telecom`, `finance`, `rolling`, `cars`, `jute`, `money`, `paint`, `port`, `vault` |

A Blender scene is rendered as pictures, which FFmpeg turns into a clip:

```
blender -b --factory-startup -P templates/motion-kit/blender/iso_scenes.py -- port out 8 1920x1080
ffmpeg -framerate 30 -i out/port/f_%04d.jpg -pix_fmt yuv420p port.mp4
```

## Documentaries

`doc-voice`, `doc-plan`, `doc-check`, `doc-parts`, `doc-render`, `doc-mix`, `doc-export`: see [DOCUMENTARY.md](DOCUMENTARY.md).

## Quality

| Command | What it finds |
|---|---|
| `studio motion-audit <video.mp4>` | moments where nothing moves |
| `studio qa-sync` | sound and picture that drift, black or frozen frames |
| `studio caption-diff` | captions that differ from the script |
| `studio voice-check` | lines that are spoken too fast or too slow |
| `studio vocab-lint` | long sentences and terms without an explanation |
| `studio timing-audit` | shots that are too short to read |
| `studio clip-ledger` | footage that is used too often |
| `studio director` | shots whose picture does not fit the line |
| `studio sync-cues` | the time of each cue of a script in the voice |

## Publishing

| Command | What it does |
|---|---|
| `studio thumbnail` | makes a thumbnail |
| `studio publish-kit` | title, description, tags and credits in one file |

## Not tested yet

These parts are here and documented, but nobody has run them in this public version. Please [report](https://github.com/SameepChaurasia/Sameep-Studio/issues) what you find:

- jobs on Kaggle, and voice cloning (`voxcpm_local.py`, `indic_tts.py`)
- Manim, music search, `sync-cues`, and the optional repositories of `setup.py --extras`
- macOS and Linux
