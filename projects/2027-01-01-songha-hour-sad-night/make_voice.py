"""Designs extra made-up cast voices and generates multiple takes per line into drafts/takes/.

    tools/voxcpm/bin/python projects/2027-01-01-songha-hour-sad-night/make_voice.py cast
    tools/voxcpm/bin/python projects/2027-01-01-songha-hour-sad-night/make_voice.py read [line numbers] [--seeds 1,2,3]
    tools/voxcpm/bin/python projects/2027-01-01-songha-hour-sad-night/make_voice.py read crowd [--seeds 1,2]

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
    1: "very quiet, broken, talking to himself, slow and full of regret",
    2: "tired, slurred, calling out sadly",
    3: "low, calm, worried and serious, gentle",
    4: "hurt, voice shaking, close to crying, slow",
    5: "soft, sincere, serious, warm, slow",
    6: "crying quietly, asking himself in pain, slow",
    7: "gentle, serious, kind, slow and calm",
    8: "quiet, confused, sad",
    9: "very quiet, serious, holding back tears, slow",
    10: "soft, surprised, sad",
    11: "very sad, voice trembling, slow and honest",
    12: "warm, serious, caring, holding back tears, slow",
    13: "quiet, touched, sincere, crying softly",
    14: "soft, sad small smile, gentle, slow",
}

DESIGN = {
    "lina": (
        "A young Cambodian woman in her early twenties with a clear, sweet, gentle female voice, warm and expressive",
        "បងអើយ ថ្ងៃនេះអាកាសធាតុត្រជាក់ស្រួលណាស់ តោះយើងទៅដើរលេងមាត់ទន្លេជាមួយគ្នា!",
    ),
    "uncle": (
        "A jolly middle-aged Cambodian man running a riverside street stall, warm medium-deep male voice, cheeky and friendly",
        "សួស្តីប្អូនប្រុស! មកអង្គុយលេងសិនមក មានទឹកត្រជាក់ៗ និងសាច់អាំងឆ្ងាញ់ណាស់!",
    ),
    "dara": (
        "A cheerful young Cambodian university male student with a bright, light, friendly energetic voice",
        "សួស្តីបង! យប់នេះមនុស្សច្រើនណាស់ តោះថតរូបលេងមួយសន្លឹកទុកអនុស្សាវរីយ៍!",
    ),
    "student": (
        "A bright, polite Cambodian high-school teenage boy with a youthful, clear, enthusiastic voice",
        "បាទបង! កម្មវិធីថ្មីនេះស្រួលប្រើណាស់ ជួយឱ្យខ្ញុំរៀនបានលឿនជាងមុន!",
    ),
}

CAST = {
    "nar": (ROOT / "voices/scary.wav", SAVED["scary"]["style"]),
    "songha": (ROOT / "voices/funny-b.wav", "sad"),
    "hour": (ROOT / "voices/funny-a.wav", "serious"),
    "teacher": (ROOT / "voices/woman-a.wav", "warm, grateful, gentle female teacher"),
    "mc": (HERE / "voice/cast/mc.wav", "loud, super excited New Year countdown announcer"),
    "lina": (HERE / "voice/cast/lina.wav", "sweet, expressive young Cambodian woman"),
    "uncle": (HERE / "voice/cast/uncle.wav", "jolly, cheeky riverside street vendor"),
    "dara": (HERE / "voice/cast/dara.wav", "bright, cheerful young university student"),
    "student": (HERE / "voice/cast/student.wav", "enthusiastic, polite high-school student"),
}

model = VoxCPM.from_pretrained(
    str(ROOT / "tools/models/voxcpm2"),
    load_denoiser=False,
    local_files_only=True,
    optimize=False,
)
rate = model.tts_model.sample_rate

if sys.argv[1] == "cast":
    for name, (who, text) in DESIGN.items():
        for seed in (1, 2, 3):
            torch.manual_seed(seed * 31 + len(name))
            wav = trim(
                model.generate(
                    text=f"({who}){text}",
                    cfg_value=2.0,
                    inference_timesteps=10,
                ),
                rate,
            )
            sf.write(HERE / f"drafts/takes/cast-{name}-{seed}.wav", wav, rate)
        print("cast", name, flush=True)
else:
    args = sys.argv[2:]
    seeds = [1, 2, 3]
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
        for seed in seeds:
            torch.manual_seed(seed * 100 + n)
            try:
                wav = trim(
                    model.generate(
                        text=f"({style}){words}",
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
