"""Speaks the lines of a story with the saved made-up voices. Started by tools/story.py.

    tools/voxcpm/bin/python projects/_story-kit/voice.py JOBS.json     jobs = [{ref, style, text, out, seed}]
A job without "ref" designs a new made-up voice from its style.
"""
import json, sys
from pathlib import Path
import soundfile as sf, torch
from voxcpm import VoxCPM
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "tools"))
from khmer_voice import trim
jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
model = VoxCPM.from_pretrained(str(ROOT / "tools/models/voxcpm2"), load_denoiser=False, local_files_only=True, optimize=False)
for i, j in enumerate(jobs, 1):
    torch.manual_seed(j["seed"]); extra = {"reference_wav_path": str(ROOT / j["ref"])} if j.get("ref") else {}
    try: wav = trim(model.generate(text=f"({j['style']}){j['text']}", cfg_value=2.0, inference_timesteps=12, **extra), model.tts_model.sample_rate)
    except SystemExit: print("silent take, skipped:", j["text"]); continue
    Path(j["out"]).parent.mkdir(parents=True, exist_ok=True); sf.write(j["out"], wav, model.tts_model.sample_rate); print(f"voice {i}/{len(jobs)}", flush=True)
