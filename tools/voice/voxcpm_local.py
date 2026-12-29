"""Clone a voice with VoxCPM2 (OpenBMB, Apache-2.0) on this computer. Runs inside engines/voxcpm (setup.py --voice-clone makes it).

    python voxcpm_local.py jobs.json      jobs: { "reference": wav, "reference_text": str, "device": "cuda"|"cpu", "items": [{ "text", "out" }] }

An NVIDIA card with 8 GB or more is comfortable. On a CPU it works but one minute of speech can take an hour.
"""
import json
import random
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from voxcpm import VoxCPM

SENTENCE_END = re.compile(r'(?<=[.!?।॥])\s+')
MAX_CHARS_PER_PASS = 350
PAUSE_SECONDS = 0.18


def passes(text: str) -> list[str]:
    out, current = [], ''
    for sentence in SENTENCE_END.split(re.sub(r'\s+', ' ', text).strip()):
        if current and len(current) + len(sentence) + 1 > MAX_CHARS_PER_PASS:
            out.append(current)
            current = sentence
        else:
            current = f'{current} {sentence}'.strip()
    return [*out, current] if current else out


def main() -> None:
    job = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    model = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False, device=job['device'])
    rate, voice = model.tts_model.sample_rate, {'reference_wav_path': job['reference']}
    if job.get('reference_text'):
        voice.update(prompt_wav_path=job['reference'], prompt_text=job['reference_text'])
    for n, item in enumerate(job['items'], 1):
        began, pieces = time.time(), []
        for k, passage in enumerate(passes(item['text'])):
            seed = job.get('seed', 2026) + k
            random.seed(seed), np.random.seed(seed), torch.manual_seed(seed)
            pieces += [np.asarray(model.generate(text=passage, cfg_value=2.0, inference_timesteps=10, **voice), dtype=np.float32), np.zeros(int(rate * PAUSE_SECONDS), dtype=np.float32)]
        sf.write(item['out'], np.concatenate(pieces[:-1]), rate, subtype='PCM_16')
        print(f'  line {n}/{len(job["items"])} in {time.time() - began:.0f} s', flush=True)


if __name__ == '__main__':
    main()
