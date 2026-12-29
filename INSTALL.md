# Install Sameep's Studio

Time: 10 to 20 minutes, most of it downloading. Space: about 3 GB, plus your videos. Cost: nothing.

1. [Four programs](#1-four-programs)
2. [The studio](#2-the-studio)
3. [Test it](#3-test-it)
4. [Keys (all optional)](#4-keys-all-optional)
5. [Extras (all optional)](#5-extras-all-optional)
6. [When something goes wrong](#6-when-something-goes-wrong)

## 1. Four programs

| Program | Version | What for |
|---|---|---|
| Python | 3.11 or newer | runs the studio |
| Node.js | 22 or newer | draws the scenes |
| FFmpeg | 6 or newer | sound and video files |
| Git | any | downloads the studio |

**Windows** (PowerShell):

```powershell
winget install Python.Python.3.13
```
```powershell
winget install OpenJS.NodeJS
```
```powershell
winget install Gyan.FFmpeg
```
```powershell
winget install Git.Git
```

**macOS** (with [Homebrew](https://brew.sh)):

```sh
brew install python node ffmpeg git
```

**Linux** (Ubuntu, Debian):

```sh
sudo apt install python3 python3-venv ffmpeg git
```

Then Node.js 22 or newer from [nodejs.org](https://nodejs.org/en/download); the version in the system's own list is often too old.

**Close the terminal and open a new one** after installing, or the programs are not found.

## 2. The studio

Choose a folder that is **not** inside OneDrive, Dropbox or iCloud. These programs lock files while the studio writes them, and they would upload your keys.

```
git clone https://github.com/SameepChaurasia/Sameep-Studio.git
cd Sameep-Studio
python setup.py
```

(macOS and Linux: `python3 setup.py`.)

`setup.py` installs, without touching the rest of your system:

- the Python packages, into the folder `.venv`
- [HyperFrames](https://github.com/heygen-com/hyperframes) (renders web pages to video), three.js, GSAP, Rapier and Lottie, into `node_modules`
- a browser that draws the frames
- the Kokoro voices and the Whisper model for word times
- starter sounds and a music pad, made on your computer
- an empty `.env` for your keys

Run it again at any time; it repairs what is missing.

## 3. Test it

```
.\studio doctor
.\studio make example-channel/S001
```

(macOS and Linux: `./studio`.) `doctor` lists what is installed. `make` writes a 22 second Short to `channels/example-channel/final/shorts/`.

## 4. Keys (all optional)

**The studio works with no key at all.** Each key adds one thing. Open the file `.env` in the main folder, write the key after the `=`, save.

| Line in `.env` | What it adds | Where to get it | Cost |
|---|---|---|---|
| `PIXABAY_API_KEY` | stock pictures and clips by command | [pixabay.com/api/docs](https://pixabay.com/api/docs/), sign in: the key is shown on the page | free |
| `SKETCHFAB_API_TOKEN` | 3D models | [sketchfab.com/settings/password](https://sketchfab.com/settings/password), "API token" | free |
| `WIKIMEDIA_USER_AGENT` | politeness, not a key: Wikimedia asks programs for a name and a contact | write e.g. `MyVideos/1.0 (https://example.com)` | free |
| `KAGGLE_USERNAME`, `KAGGLE_API_TOKEN` | free graphics cards for AI voices, pictures, music and clips | [kaggle.com/settings](https://www.kaggle.com/settings): verify your phone, then "API" → create a token | free, weekly limit |
| `HF_TOKEN` | models that ask you to accept a licence first | [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens), type "Read" | free |

These work **without** a key: Wikimedia Commons, Openverse, Poly Haven, all voices of Kokoro, Whisper.

**Keep keys safe**

- `.env` is one file, not a folder, and Git ignores it. `.env.example` is the public list of names, without values. Never write a real key into it.
- Never paste a key into a chat, a screenshot, an issue or a script.
- Did a key get out? Delete it on the website where you made it and make a new one. Deleting the file or the commit is not enough.

## 5. Extras (all optional)

| Command | What it adds | Needs |
|---|---|---|
| `python setup.py --voice-clone` | VoxCPM2: your own cloned voice on this computer | about 10 GB of space and an NVIDIA card with 8 GB. Smaller card? Use [Kaggle](kaggle/README.md) |
| `python setup.py --music-search` | finds the track in your music folder that fits a description | about 3 GB |
| `python setup.py --manim` | Manim, for mathematics (`tools/manim`) | about 1 GB; on Linux and macOS see [docs.manim.community](https://docs.manim.community/en/stable/installation.html) |
| `python setup.py --cutout` | the background remover `studio cutout` with the U²-Net model, free for every use | Python 3.12, about 0.6 GB |
| `python setup.py --bria` | the same, plus BRIA RMBG 2.0 with finer edges. **Non-commercial use only** ([CC BY-NC 4.0](https://huggingface.co/briaai/RMBG-2.0)); for videos that earn money you need [a licence from BRIA](https://bria.ai) | 1 GB more |
| `python setup.py --extras` | clones the ten repositories below into `tools/external` | Git |

These repositories are separate projects with their own licences. The studio does not need them; they are helpers we like.

| Repository | What it is good for |
|---|---|
| [anatomy](https://github.com/wheresryan22/anatomy) | detailed isometric figures of machines and systems |
| [line-art-animation](https://github.com/JDhruv14/line-art-animation) | people and animals drawn in thin ink lines |
| [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | cartoon Shorts in a 3D world |
| [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) | short films in named art styles |
| [motion-director](https://github.com/sharbelxyz/motion-director) | an assistant skill by Sharbel for branded films, overlays and 266 motion graphics (about 240 MB; its own installer is for macOS and Linux, on Windows use it from the folder) |
| [openfilm](https://github.com/openfilm/openfilm) | another way to make films from web pages |
| [earshot](https://github.com/Leonxlnx/earshot) | sound effects made with code |
| [claude-eyes](https://github.com/moritzkremb/claude-eyes) | lets an assistant watch a video and learn its rhythm |
| [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) | titles, descriptions and planning for YouTube |
| [blender-mcp](https://github.com/ahujasid/blender-mcp) | lets an assistant work in Blender |

You can install several extras at once: `python setup.py --cutout --extras`.

Another skill named Motion Director, by Pawan Joshi (@b.w.pawan, Brand With Pawan), helped us think about movement, light, camera and sound. We found no public download or licence for it, so please ask its author.

Also worth knowing, under stricter licences (AGPL-3.0): [OpenMontage](https://github.com/calesthio/OpenMontage).

**An AI assistant** is optional too. Any assistant that can read files and run commands in a folder will do; tell it to read `AGENTS.md` first. Without one you write `scenes.json` yourself.

## 6. When something goes wrong

Run `.\studio doctor` first. It names the missing part.

| What you see | What to do |
|---|---|
| `python`, `node` or `ffmpeg` is not recognized | open a **new** terminal. Still not? Install it again and allow "Add to PATH" |
| `kokoro-onnx package is not installed` | start the studio with `.\studio`, not with your system's Python, or run `python setup.py` again |
| `npm` stops with an access error | move the studio out of OneDrive or Dropbox, then run setup again |
| the first voice or render is very slow | models are being downloaded. It happens once |
| "@word" is not said in this shot | the word after `@` must be written exactly as in `say`: `"@fifty-six"`, `"@$156"` |
| "nothing new on screen for 5 s" | let something happen on a word in that stretch, or shorten the line. `--anyway` renders all the same |
| rendering stops halfway | run the same `make` command again; finished pieces are kept |
| the computer gets hot or slow | see [docs/HARDWARE.md](docs/HARDWARE.md) |
| Kaggle: 401 or 403 | the token is wrong, or the phone number is not verified yet |
| `./studio: Permission denied` (macOS, Linux) | `chmod +x studio` |
