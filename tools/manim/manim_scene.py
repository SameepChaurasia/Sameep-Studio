"""Run one studio Manim scene: manim_scene.py <Scene> <params.json> <out.mp4> [--portrait]   (CPU, low priority on Windows)."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    scene, params, out = sys.argv[1], Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
    size = '1080,1920' if '--portrait' in sys.argv else '1920,1080'
    with tempfile.TemporaryDirectory() as media:
        cmd = [sys.executable, '-m', 'manim', 'render', '-r', size, '--fps', '30', '--disable_caching', '--media_dir', media, '-v', 'WARNING', str(HERE / 'studio_scenes.py'), scene]
        flags = {'creationflags': subprocess.BELOW_NORMAL_PRIORITY_CLASS} if os.name == 'nt' else {}
        code = subprocess.run(cmd, env={**os.environ, 'STUDIO_SCENE_PARAMS': str(params), 'PYTHONUTF8': '1'}, **flags).returncode
        made = [p for p in Path(media).rglob(f'{scene}.mp4') if 'partial_movie_files' not in p.parts]
        if code or not made:
            print(f'{scene}: no video (exit {code})')
            return code or 1
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(made[0]), str(out))
    print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
