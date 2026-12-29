#!/usr/bin/env python3
"""Installs everything Sameep's Studio needs, step by step. Safe to run again: finished steps are skipped.

    python setup.py                 the studio: voice, rendering, sound (no key, no graphics card needed)
    python setup.py --voice-clone   also VoxCPM2, to clone your own voice on this computer (NVIDIA card with 8 GB or more advised)
    python setup.py --manim         also Manim, for mathematics animations
    python setup.py --music-search  also a listener that finds a fitting track in your music folder ("studio music-analyze")
    python setup.py --cutout        also the background remover ("studio cutout"), free for every use
    python setup.py --bria          also the finer background remover BRIA RMBG 2.0: NON-COMMERCIAL use only (CC BY-NC 4.0), 1 GB
    python setup.py --extras        also clones the optional open-source tools of INSTALL.md into tools/external

Needed before: Python 3.11+, Node.js 22+, FFmpeg and Git. INSTALL.md shows how to get them on Windows, macOS and Linux.
"""
import argparse
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WIN = os.name == 'nt'
EXTRAS = {          # optional; each keeps its own licence, none is part of this repository
    'anatomy': 'https://github.com/wheresryan22/anatomy',
    'blender-mcp': 'https://github.com/ahujasid/blender-mcp',
    'claude-animated-shorts': 'https://github.com/mromidev/claude-animated-shorts',
    'claude-eyes': 'https://github.com/moritzkremb/claude-eyes',
    'earshot': 'https://github.com/Leonxlnx/earshot',
    'lemo-opuscar': 'https://github.com/lemomo-ai/lemo-opuscar',
    'line-art-animation': 'https://github.com/JDhruv14/line-art-animation',
    'motion-director': 'https://github.com/sharbelxyz/motion-director',
    'openfilm': 'https://github.com/openfilm/openfilm',
    'youtube-agent-skill': 'https://github.com/Jakeschincariol/youtube-agent-skill',
}


def python_of(folder: Path) -> Path:
    return folder / ('Scripts/python.exe' if WIN else 'bin/python')


def run(*command, **options) -> None:
    exe = shutil.which(str(command[0])) or str(command[0])
    if subprocess.run([exe, *map(str, command[1:])], **options).returncode:
        sys.exit(f'\nthis step failed: {" ".join(map(str, command))}\nThe lines above say why. INSTALL.md has a section "When something goes wrong".')


def step(text: str) -> None:
    print(f'\n== {text}', flush=True)


def environment(folder: Path, *packages: str) -> Path:
    if not python_of(folder).exists():
        venv.create(folder, with_pip=True)
    run(python_of(folder), '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', *packages)
    return python_of(folder)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ('voice-clone', 'manim', 'music-search', 'cutout', 'bria', 'extras'):
        ap.add_argument(f'--{name}', action='store_true')
    a = ap.parse_args()
    step('Checking the four programs')
    links = {'node': 'https://nodejs.org', 'npm': 'https://nodejs.org', 'ffmpeg': 'https://ffmpeg.org/download.html', 'git': 'https://git-scm.com'}
    missing = [f'{name}: {link}' for name, link in links.items() if not shutil.which(name)]
    if sys.version_info < (3, 11):
        missing.append('Python 3.11 or newer: https://www.python.org/downloads')
    if missing:
        sys.exit('Install these first, then open a new terminal and run setup again:\n  ' + '\n  '.join(missing))
    print('all there')

    step('Python packages (into .venv, nothing on your system changes)')
    python = environment(ROOT / '.venv', '-r', str(ROOT / 'requirements.txt'))
    step('Scene libraries and the renderer (npm)')
    run('npm', 'ci', '--no-fund', '--no-audit', cwd=ROOT)
    step('The browser that draws the frames')
    hyperframes = ROOT / 'node_modules' / 'hyperframes' / 'bin' / 'hyperframes.mjs'
    run('node', hyperframes, 'browser', 'ensure')
    step('Starter sounds and music')
    run(python, ROOT / 'tools' / 'studio' / 'sound.py')
    if not (ROOT / '.env').exists():
        shutil.copy2(ROOT / '.env.example', ROOT / '.env')
        print('made .env: put your keys there when you want them (all optional)')
    step('The voice and the word timing (downloads the models once)')
    os.environ['HYPERFRAMES_PYTHON'] = str(python)
    trial = ROOT / 'library' / 'trial.wav'
    run('node', hyperframes, 'tts', 'Your studio is ready.', '-o', trial, '-v', 'am_michael')
    run('node', hyperframes, 'transcribe', trial, '-d', ROOT / 'library', '-e', 'whisper', '-m', 'small.en', '--json', stdout=subprocess.DEVNULL)
    for f in (trial, ROOT / 'library' / 'transcript.json'):
        f.unlink(missing_ok=True)

    if a.voice_clone:
        step('VoxCPM2 voice cloning (about 10 GB)')
        environment(ROOT / 'engines' / 'voxcpm', 'voxcpm', 'soundfile')
    if a.manim:
        step('Manim')
        environment(ROOT / 'engines' / 'manim', 'manim')
    if a.music_search:
        step('Music search')
        environment(ROOT / '.venv', 'librosa', 'torch', 'transformers')
    if a.cutout or a.bria:
        step('Background remover')
        if sys.version_info < (3, 12):
            sys.exit('the background remover needs Python 3.12 or newer')
        cutter = environment(ROOT / 'engines' / 'rembg', 'rembg[cpu]')
        if a.bria:
            print('BRIA RMBG 2.0 is for NON-COMMERCIAL use only (CC BY-NC 4.0). For videos that earn money you need a licence: https://bria.ai')
        for model in ['u2net'] + ['bria-rmbg'] * a.bria:
            run(cutter, '-c', f'import rembg; rembg.new_session("{model}")', env={**os.environ, 'U2NET_HOME': str(ROOT / 'engines' / 'rembg')})
    if a.extras:
        step('Optional open-source tools')
        for name, url in EXTRAS.items():
            target = ROOT / 'tools' / 'external' / name
            if not target.exists():
                run('git', 'clone', '--depth', '1', url, target)
    step('Result')
    subprocess.run([str(python), str(ROOT / 'tools' / 'studio' / 'studio.py'), 'doctor'])
    studio = '.\\studio' if WIN else './studio'
    print(f'\nReady. Try the example:  {studio} make example-channel/S001')


if __name__ == '__main__':
    main()
