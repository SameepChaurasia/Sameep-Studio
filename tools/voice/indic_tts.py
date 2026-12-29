"""Hindi/Sanskrit narration with AI4Bharat Indic Parler-TTS (Apache-2.0), run locally.

    indic_tts.py --text line.txt --out line.wav --speaker Rohit --style "slow, deep voice"

Keep the speaker, style and seed of a character and it sounds the same in every video. Long text is split at sentence ends,
rendered with a fixed seed per sentence and joined with short pauses.
"""
import argparse
import re
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

MODEL_ID = "ai4bharat/indic-parler-tts"
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+")
MAX_CHARS_PER_PASS = 220
PAUSE_SECONDS = 0.22


def speech_passes(text: str) -> list[str]:
    passes, current = [], ""
    for sentence in SENTENCE_END.split(re.sub(r"\s+", " ", text).strip()):
        if current and len(current) + len(sentence) + 1 > MAX_CHARS_PER_PASS:
            passes.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        passes.append(current)
    return passes


def load_model(device: str):
    dtype = torch.float16 if device.startswith("cuda") else torch.float32
    model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL_ID, torch_dtype=dtype).to(device)
    prompt_tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    description_tokenizer = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    return model, prompt_tokenizer, description_tokenizer


def render(text: str, description: str, seed: int, device: str) -> tuple[np.ndarray, int]:
    model, prompt_tokenizer, description_tokenizer = load_model(device)
    description_inputs = description_tokenizer(description, return_tensors="pt").to(device)
    sample_rate = model.config.sampling_rate
    pause = np.zeros(int(sample_rate * PAUSE_SECONDS), dtype=np.float32)
    pieces = []
    for index, passage in enumerate(speech_passes(text)):
        torch.manual_seed(seed + index)
        prompt_inputs = prompt_tokenizer(passage, return_tensors="pt").to(device)
        with torch.inference_mode():
            generation = model.generate(
                input_ids=description_inputs.input_ids,
                attention_mask=description_inputs.attention_mask,
                prompt_input_ids=prompt_inputs.input_ids,
                prompt_attention_mask=prompt_inputs.attention_mask,
            )
        pieces += [generation.to(torch.float32).cpu().numpy().squeeze(), pause]
        print(f"  pass {index + 1}: {passage[:48]}", flush=True)
    return np.concatenate(pieces[:-1]), sample_rate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--text", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--speaker", default="Rohit", help="Indic Parler speaker, e.g. Rohit, Divya, Aryan")
    parser.add_argument("--style", default="clear, steady narration at a moderate pace")
    parser.add_argument("--seed", type=int, default=1984)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    speaker, style, seed = args.speaker, args.style, args.seed
    description = f"{speaker} speaks with a {style}. The recording is very clear audio, close-sounding, with no background noise."
    text = args.text.read_text(encoding="utf-8-sig").strip()
    try:
        audio, sample_rate = render(text, description, seed, args.device)
    except torch.cuda.OutOfMemoryError:
        print("GPU memory full; rendering on CPU instead (slower).", flush=True)
        torch.cuda.empty_cache()
        audio, sample_rate = render(text, description, seed, "cpu")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(args.out, audio, sample_rate, subtype="PCM_24")
    print(f"wrote {args.out} ({len(audio) / sample_rate:.1f}s, {speaker})")


if __name__ == "__main__":
    main()
