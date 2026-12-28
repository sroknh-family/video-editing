"""Khmer voice-over with a saved narrator (VoxCPM2).

Design a narrator (makes candidates in voices/candidates/ to choose from):
    tools/voxcpm/bin/python tools/khmer_voice.py design scary 1 2 3

Read a script, one sentence per line (makes OUTPUT.wav and OUTPUT.srt):
    tools/voxcpm/bin/python tools/khmer_voice.py read scary script.txt OUTPUT.wav

Narrators are described in voices/voices.json. The chosen sound is voices/NAME.wav.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from voxcpm import VoxCPM

ROOT = Path(__file__).resolve().parent.parent
VOICES = ROOT / "voices"


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def trim(wav, rate, level=0.01, keep=0.05):
    loud = np.flatnonzero(np.abs(wav) > level)
    if not len(loud):
        raise SystemExit("The model returned silence. Try again.")
    pad = int(keep * rate)
    return wav[max(0, loud[0] - pad):loud[-1] + pad]


def main(args):
    if len(args) < 2 or args[0] not in ("design", "read"):
        raise SystemExit(__doc__)
    command, name, *rest = args
    voice = json.loads((VOICES / "voices.json").read_text(encoding="utf-8"))[name]
    if command == "read":
        script, target = Path(rest[0]), Path(rest[1])
        lines = [x.strip() for x in script.read_text(encoding="utf-8").splitlines() if x.strip()]
        narrator = VOICES / f"{name}.wav"
        if not narrator.exists():
            raise SystemExit(f"No saved narrator at {narrator}. Run design first.")

    model = VoxCPM.from_pretrained(
        str(ROOT / "tools/models/voxcpm2"), load_denoiser=False, local_files_only=True, optimize=False)
    rate = model.tts_model.sample_rate

    if command == "design":
        (VOICES / "candidates").mkdir(exist_ok=True)
        for seed in map(int, rest or ["1"]):
            torch.manual_seed(seed)
            wav = model.generate(text=f"({voice['description']}){voice['sample']}", cfg_value=2.0, inference_timesteps=10)
            sf.write(VOICES / "candidates" / f"{name}-{seed}.wav", trim(wav, rate), rate)
        return

    parts, blocks, now = [], [], 0.0
    for i, line in enumerate(lines, 1):
        torch.manual_seed(i)
        wav = trim(model.generate(
            text=f"({voice['style']}){line}", reference_wav_path=str(narrator),
            cfg_value=2.0, inference_timesteps=10), rate)
        length = len(wav) / rate
        blocks.append(f"{i}\n{stamp(now)} --> {stamp(now + length)}\n{line}\n")
        parts += [wav, np.zeros(int(voice["pause"] * rate), dtype=wav.dtype)]
        now += length + voice["pause"]
    target.parent.mkdir(parents=True, exist_ok=True)
    sf.write(target, np.concatenate(parts), rate)
    target.with_suffix(".srt").write_text("\n".join(blocks), encoding="utf-8")
    print(f"{target}: {now:.1f} seconds, {len(lines)} lines")


if __name__ == "__main__":
    main(sys.argv[1:])
