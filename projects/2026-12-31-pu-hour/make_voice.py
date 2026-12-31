"""Generates multiple takes per line for 'Call me Thang Phu Hour!' into drafts/takes/.

    tools/voxcpm/bin/python projects/2026-12-31-pu-hour/make_voice.py read [line numbers] [--seeds 1,2,3,4]
    tools/voxcpm/bin/python projects/2026-12-31-pu-hour/make_voice.py read crowd [--seeds 1,2]

Then check_voice.py scores every take with Krama v3.
"""
import json, sys
from pathlib import Path
import soundfile as sf, torch
from voxcpm import VoxCPM

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from khmer_voice import trim

SAVED = json.loads((ROOT / "voices/voices.json").read_text(encoding="utf-8"))

SAY = {
    1: "screaming angrily while chasing someone, loud and fast",
    2: "panicking while running, begging and breathless",
    3: "mysterious, serious, slowly telling a funny village tale",
    4: "annoyed and dramatic, complaining proudly",
    5: "curious, slightly out of breath, playful",
    6: "super proud, cool, bragging dramatically",
    7: "loud confident hero announcement on stage",
    8: "dramatic, cool, proud, clear slow reveal at the end",
    9: "cheerful excited festival announcer welcoming someone warmly",
    10: "shocked, panicked, correcting everyone loudly",
    11: "bright happy polite kid greeting an uncle cheerfully",
    12: "panicked, indignant, high energy protest",
    13: "warm caring old grandmother voice, slow and sweet",
    14: "exasperated, shocked, shouting in disbelief",
    15: "polite, warm, caring female teacher voice, gentle smile",
    16: "angry, flustered, shouting clearly in frustration",
    17: "desperate, begging a friend in panic",
    18: "smug, confident, bragging playfully",
    19: "booming super excited festival announcer shouting",
    20: "awkward nervous laugh, then cheeky teasing",
    21: "betrayed, shocked, high voice disbelief",
    22: "suddenly super polite, warm and respectful to an elder",
    23: "instant switch back to furious screaming mother",
    24: "completely defeated, deadpan, tired sigh",
    25: "cheerful obedient booming announcement",
    26: "desperate shouting while being carried away, frantic",
    27: "serious dramatic storyteller, then warm playful festive ending",
}

CAST = {
    "nar": (ROOT / "voices/scary.wav", SAVED["scary"]["style"]),
    "songha": (ROOT / "voices/funny-b.wav", SAVED["funny-b"]["style"]),
    "hour": (ROOT / "voices/funny-a.wav", SAVED["funny-a"]["style"]),
    "teacher": (ROOT / "voices/woman-a.wav", "warm, polite and funny"),
    "mc": (HERE / "voice/cast/mc.wav", "loud, excited festival announcer"),
    "mae": (HERE / "voice/cast/mae.wav", "sassy, warm and funny"),
    "grandma": (HERE / "voice/cast/grandma.wav", "old, playful and gentle"),
    "kid": (HERE / "voice/cast/kid.wav", "very excited, bright polite kid"),
}

model = VoxCPM.from_pretrained(
    str(ROOT / "tools/models/voxcpm2"),
    load_denoiser=False,
    local_files_only=True,
    optimize=False,
)
rate = model.tts_model.sample_rate

args = sys.argv[2:]
seeds = [1, 2, 3, 4]
if "--seeds" in args:
    i = args.index("--seeds")
    seeds = [int(x) for x in args[i + 1].split(",")]
    args = args[:i]

crowd = "crowd" in args
args = [a for a in args if a != "crowd"]
want = set(map(int, args))
source = HERE / ("drafts/crowd.txt" if crowd else "script.txt")

for n, line in enumerate(filter(None, source.read_text(encoding="utf-8").splitlines()), 1):
    if want and n not in want:
        continue
    who, _, words = line.partition(": ")
    ref, style = CAST[who]
    style = style if crowd else SAY.get(n, style)
    # Give VoxCPM2 clear syllable separation on rare character names while captions stay exact
    spoken = words.replace("ថា... ថាងផូហ៊ួរ", "ថា! ថាង ផូ ហ៊ួរ").replace("ថាងផូហ៊ួរ", "ថាង ផូ ហ៊ួរ").replace("ពូហ៊ួរ", "ពូ ហ៊ួរ")
    for seed in seeds:
        torch.manual_seed(seed * 100 + n)
        try:
            wav = trim(
                model.generate(
                    text=f"({style}){spoken}",
                    reference_wav_path=str(ref),
                    cfg_value=2.0,
                    inference_timesteps=12,
                ),
                rate,
            )
        except SystemExit:
            continue
        sf.write(HERE / f"drafts/takes/{'crowd-' if crowd else ''}{n:02d}-{seed}.wav", wav, rate)
    print(n, who, flush=True)
