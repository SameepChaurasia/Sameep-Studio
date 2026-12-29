"""Sends one job to Kaggle's free graphics cards and brings the files back.

    studio kaggle voice|images|music|video|video-fast <job.json> <folder for the results>

Files that the job names (pictures to animate, a voice sample) must lie beside job.json. The upload is a PRIVATE Kaggle
dataset and a PRIVATE notebook in your own account. Needs KAGGLE_USERNAME and KAGGLE_API_TOKEN in .env and a
phone-verified Kaggle account. Job formats: kaggle/README.md.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

from studio_keys import require_key, studio_root

KINDS = {                    # kind: (notebook, name the notebook looks for, zip it leaves)
    'voice': ('voxcpm2_render.ipynb', 'job.json', 'voxcpm2_out.zip'),
    'images': ('visuals_render.ipynb', 'visuals_job.json', 'visuals_out.zip'),
    'music': ('music_render.ipynb', 'music_job.json', 'music_out.zip'),
    'video': ('video_render.ipynb', 'video_job.json', 'video_out.zip'),
    'clips': ('clips_render.ipynb', 'clips_job.json', 'clips_out.zip'),
    'keyframes': ('keyframes_render.ipynb', 'keyframes_job.json', 'keyframes_out.zip'),
    'flux': ('flux_render.ipynb', 'flux_job.json', 'flux_out.zip'),
    'voice-long': ('voxcpm2_month.ipynb', 'job.json', 'voxcpm2_out.zip'),
    'video-fast': ('video_t2v_fast.ipynb', 'video_job.json', 'video_out.zip'),
}
GPU = 'NvidiaTeslaT4'        # two T4 cards; the older P100 is too old for the music model
HOURS = 11.5                 # Kaggle stops a session at 12 hours


def kaggle(*args: str, must: bool = True) -> str:
    run = subprocess.run([sys.executable, '-m', 'kaggle', *map(str, args)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    text = (run.stdout + run.stderr).strip()
    if run.returncode and must:
        sys.exit(f'Kaggle: {text[-600:]}')
    return text if not run.returncode else ''


def pack(kind: str, job: Path, user: str, work: Path) -> tuple[Path, Path, str, str]:
    notebook, job_name, _ = KINDS[kind]
    data, code = work / 'data', work / 'code'
    data.mkdir(parents=True), code.mkdir()
    named = job.read_text(encoding='utf-8-sig')
    json.loads(named)                                         # a broken job file fails here and not after the upload
    shutil.copy2(job, data / job_name)
    for f in job.parent.iterdir():                            # only files the job mentions leave this computer
        if f.is_file() and f != job and json.dumps(f.name)[1:-1] in named:
            shutil.copy2(f, data / f.name)
    shutil.copy2(studio_root() / 'kaggle' / notebook, code / notebook)
    dataset, kernel = f'{user}/studio-{kind}-job', f'{user}/studio-{kind}'
    (data / 'dataset-metadata.json').write_text(json.dumps({'title': f'studio-{kind}-job', 'id': dataset, 'licenses': [{'name': 'other'}]}), encoding='utf-8')
    (code / 'kernel-metadata.json').write_text(json.dumps({
        'id': kernel, 'title': f'studio-{kind}', 'code_file': notebook, 'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
        'enable_gpu': True, 'machine_shape': GPU, 'enable_internet': True, 'dataset_sources': [dataset], 'competition_sources': [], 'kernel_sources': []}), encoding='utf-8')
    return data, code, dataset, kernel


def run(kind: str, job: Path, out: Path) -> None:
    user = require_key('KAGGLE_USERNAME')
    require_key('KAGGLE_API_TOKEN')
    with tempfile.TemporaryDirectory() as tmp:
        data, code, dataset, kernel = pack(kind, job.resolve(), user, Path(tmp))
        print('uploading the job (private dataset)', flush=True)
        if kaggle('datasets', 'status', dataset, must=False):
            kaggle('datasets', 'version', '-p', data, '-m', 'new job', '--delete-old-versions', '-q')
        else:
            kaggle('datasets', 'create', '-p', data, '-q')
        for _ in range(60):
            time.sleep(10)
            state = kaggle('datasets', 'status', dataset, must=False)
            if 'ready' in state:
                break
            if 'error' in state:
                sys.exit(f'Kaggle could not read the upload: {state}')
        else:
            sys.exit('Kaggle did not finish reading the upload within 10 minutes: try again later')
        answer = kaggle('kernels', 'push', '-p', code, '--accelerator', GPU)
        if 'successfully pushed' not in answer:
            sys.exit(f'The notebook did not start (is your phone number verified on Kaggle, and is GPU time left this week?): {answer}')
        print(f'running on Kaggle: https://www.kaggle.com/code/{kernel}', flush=True)
        end = time.time() + HOURS * 3600
        while time.time() < end:
            time.sleep(60)
            state = kaggle('kernels', 'status', kernel, must=False).lower()        # empty after a network error: just ask again
            if any(w in state for w in ('complete', 'error', 'cancel')):
                break
        results = Path(tmp) / 'results'
        results.mkdir()
        kaggle('kernels', 'output', kernel, '-p', results, '--force')
        archive = next(results.rglob(KINDS[kind][2]), None)
        if not archive:
            log = next(results.rglob('*.log'), None)
            sys.exit(f'Kaggle finished without results ({state}).\n{log.read_text(encoding="utf-8", errors="replace")[-2500:] if log else ""}')
        out.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as z:
            z.extractall(out)
    print(f'results in {out}')


def main(args: list[str]) -> int:
    if len(args) != 3 or args[0] not in KINDS:
        print(__doc__)
        return 2
    run(args[0], Path(args[1]), Path(args[2]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
