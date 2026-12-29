# Sameep's Studio

**A film studio within reach.** *Sameep* (समीप) means "near" in Hindi: this studio sits on your own computer.

Write a script, or let an AI coding assistant write it. Sameep's Studio speaks it, moves every picture on the exact word it belongs to, adds captions, sound and music, checks the result and hands you a finished video. Shorts or feature length, for one channel or fifty.

| | |
|---|---|
| <img src="gallery/combo_money_short.webp" width="200" alt="A vertical Short made with Sameep's Studio"> | <img src="gallery/combo_documentary.webp" width="480" alt="The opening of a documentary made with Sameep's Studio"><br><img src="gallery/combo_explainer.webp" width="480" alt="An explainer made with Sameep's Studio"> |

**[See all 50 looks with their names and prompts →](GALLERY.md)**

## What you get

- **500 animated scenes**: [50 main looks](GALLERY.md) and [450 more in six packs](SCENES.md), each with a picture and working settings. 3D charts, flying maps, cartoon characters, miniature cities, documents, timelines, quizzes, physics and more. Also four ready combinations.
- **Pictures that follow the voice.** Write `"@coffee"` and the animation lands when the voice says "coffee".
- **Any length.** Long films are rendered in pieces of about two minutes and joined without a gap. If the computer stops, run the same command again and it goes on from there.
- **No key, no subscription, no graphics card needed to start.** Voice, word timing and rendering run on your computer.
- **Your own voice**, as a recording or a clone.
- **A checker** that finds text on text, empty screens, pictures that stand still and words that are never said, before you render.
- **Documentaries planned shot by shot**: script, shot plan, scenes, quality gate, music, subtitles and credits.
- **Order for many channels.** Every channel has its folder, its colours, its voice and its list of finished videos.

## Start in four steps

You need Python 3.11+, Node.js 22+, FFmpeg and Git. [INSTALL.md](INSTALL.md) shows how to get them on Windows, macOS and Linux.

```
git clone https://github.com/SameepChaurasia/Sameep-Studio.git
cd Sameep-Studio
python setup.py
.\studio make example-channel/S001
```

On macOS and Linux write `./studio` instead of `.\studio`. The finished example is in `channels/example-channel/final/shorts/`.

## Make your own video

**With an AI assistant** (any tool that can read files and run commands in a folder): open this folder in it, tell it to read `AGENTS.md`, and write, for example:

> Make a new channel called "My Space Facts" and a 40 second Short about why Mars is red. Start with the kinetic headline, use the isometric miniature and end on one big number.

Its instructions are in [AGENTS.md](AGENTS.md). More prompts to copy: [GALLERY.md](GALLERY.md) and [docs/PROMPTS.md](docs/PROMPTS.md).

**By hand:**

```
.\studio new-channel "My Space Facts"
.\studio new my-space-facts "Why is Mars red?"
```

Write your lines into the new `scenes.json` ([how](docs/SCENE_SHEET.md)), then:

```
.\studio make my-space-facts/S001
```

## Guides

| Guide | What is in it |
|---|---|
| [INSTALL.md](INSTALL.md) | every program, key and optional repository, step by step, and what to do when something fails |
| [GALLERY.md](GALLERY.md) | every look: moving picture, name, prompt, settings |
| [SCENES.md](SCENES.md) | 450 more scenes in six packs |
| [docs/PROMPTS.md](docs/PROMPTS.md) | prompts for whole videos, series, long films and changes |
| [docs/SCENE_SHEET.md](docs/SCENE_SHEET.md) | how a video is written down |
| [docs/CHANNELS.md](docs/CHANNELS.md) | channel folders, names, many channels, long videos |
| [docs/DOCUMENTARY.md](docs/DOCUMENTARY.md) | long documentaries from a script with notes |
| [docs/TOOLS.md](docs/TOOLS.md) | every tool and what it does |
| [docs/HARDWARE.md](docs/HARDWARE.md) | which computer you need and what makes it easier |
| [docs/GOOD_VIDEOS.md](docs/GOOD_VIDEOS.md) | what we learned about stories, pictures and movement |
| [kaggle/README.md](kaggle/README.md) | free graphics cards for AI voices, pictures, music and clips |
| [CREDITS.md](CREDITS.md) | the open-source work this studio stands on, and its licences |

## Good to know

- You are responsible for what you publish: check facts, use only pictures and music you may use, and clone only voices you own or have permission for. Several platforms ask you to mark AI voices and pictures.
- The map of India shows the boundary as published by the Government of India. Other countries follow Natural Earth.
- Keys belong in `.env`. That file, and every channel you make, is ignored by Git.

## Help to build it

Bug reports, new scenes and translations are welcome. A new scene is one function: [templates/README.md](templates/README.md). Please add an example to `gallery/examples.py` and run `studio gallery your_scene`.

## Contact

I am **Sameep Chaurasia**, the creator of Sameep's Studio. For jobs, freelance work, collaboration or questions:

- LinkedIn: [sameep-chaurasia](https://www.linkedin.com/in/sameep-chaurasia-00b8a725a/)
- Email: [chaurasiasameep26@gmail.com](mailto:chaurasiasameep26@gmail.com)

## Licence

[MIT](LICENSE): free to use, change and sell, also for commercial videos. Created by **Sameep Chaurasia** as a gift to the open-source community. If it helps you, a star and a mention are a lovely thank you.
