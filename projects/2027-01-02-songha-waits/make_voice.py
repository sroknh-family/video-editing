"""Records several takes of each line into drafts/takes/, with the same cast voices as Part 1.

    tools/voxcpm/bin/python projects/2027-01-02-songha-waits/make_voice.py [line numbers] [--seeds 1,2,3,4]

Then check_voice.py scores every take with Krama v3.
"""
import sys
from pathlib import Path
import soundfile as sf, torch
from voxcpm import VoxCPM

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from khmer_voice import trim

CAST = {
    "nar": ROOT / "voices/scary.wav", "songha": ROOT / "voices/funny-b.wav", "hour": ROOT / "voices/funny-a.wav",
    "lina": HERE / "voice/cast/lina.wav", "student": HERE / "voice/cast/student.wav",
}
SAY = {
    1: "calm, warm, quiet storyteller, slow",
    2: "gentle, nervous, sincere, soft voice message, slow",
    3: "friendly, polite young waiter",
    4: "quiet, small sad smile, slow",
    5: "slow, quiet, heavy storyteller, long pauses",
    6: "kind, worried, soft",
    7: "very quiet, sad, slow, full of regret",
    8: "voice shaking, close to crying, slow and honest",
    9: "panicked, urgent, talking fast on the phone",
    10: "calm, serious, quiet, certain, slow",
    11: "polite, sorry, gentle",
    12: "sad, grateful, giving up hope, very quiet, slow",
    13: "soft, calm, warm, holding back tears",
    14: "surprised, breathless, voice shaking",
    15: "quiet, honest, gentle, holding back tears, slow",
    16: "soft, serious, a little hurt, slow",
    17: "crying quietly, very sincere, slow",
    18: "gentle, a little shy, small warm smile, slow",
}

args, seeds = sys.argv[1:], [1, 2, 3, 4]
if "--seeds" in args:
    i = args.index("--seeds"); seeds = [int(x) for x in args[i + 1].split(",")]; args = args[:i]
want = set(map(int, args))
model = VoxCPM.from_pretrained(str(ROOT / "tools/models/voxcpm2"), load_denoiser=False, local_files_only=True, optimize=False)
rate = model.tts_model.sample_rate
for n, line in enumerate(filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines()), 1):
    if want and n not in want:
        continue
    who, _, words = line.partition(": ")
    for seed in seeds:
        torch.manual_seed(seed * 100 + n)
        try:
            wav = trim(model.generate(text=f"({SAY[n]}){words}", reference_wav_path=str(CAST[who]), cfg_value=2.0, inference_timesteps=12), rate)
        except SystemExit:
            print("empty take", n, seed, flush=True); continue
        sf.write(HERE / f"drafts/takes/{n:02d}-{seed}.wav", wav, rate)
    print(n, who, flush=True)
