"""Designs extra made-up cast voices and generates multiple takes per line into drafts/takes/.

    tools/voxcpm/bin/python projects/2026-12-31-songha-palace-nye/make_voice.py cast
    tools/voxcpm/bin/python projects/2026-12-31-songha-palace-nye/make_voice.py read [line numbers] [--seeds 1,2,3]
    tools/voxcpm/bin/python projects/2026-12-31-songha-palace-nye/make_voice.py read crowd [--seeds 1,2]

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
    1: "dry, deadpan, slightly sad ironic toast",
    2: "mysterious, warm dramatic storyteller asking a fun question",
    3: "dramatic, serious, playful storyteller rewinding the tale",
    4: "excited, fast, super focused developer talking to himself",
    5: "sweet, affectionate, hopeful young woman inviting her boyfriend",
    6: "distracted, rushed, casually reassuring while typing fast",
    7: "breathless, apologetic, rushing and distracted",
    8: "hurt, sad, trembling disappointment turning emotional",
    9: "upset, firm, walking away heartbroken and annoyed",
    10: "warm, slightly melancholic storyteller narrating clearly",
    11: "friendly, loud, cheeky middle-aged Cambodian street vendor",
    12: "trying to sound cool, proud, slightly stiff deadpan",
    13: "playful, teasing, laughing warmly like a funny street uncle",
    14: "deadpan, stunned, dry exhausted disbelief",
    15: "bright, super cheerful excited young man asking a favor",
    16: "flat, lifeless, deadpan sigh at the end",
    17: "loud, enthusiastic, bragging cheerfully like a chaotic best friend",
    18: "annoyed, tired, exasperated complaining to his friend",
    19: "cheerful, proud, warm encouraging laugh",
    20: "soft, quiet, genuinely sad and reflective, slow and heartfelt",
    21: "warm, joyful, sincerely grateful Cambodian female teacher",
    22: "bright, enthusiastic, genuinely thankful high-school student",
    23: "soft, touched, relieved warm quiet smile",
    24: "booming, super excited New Year countdown announcer shouting with joy",
    25: "soft, slightly shy pouting, then gentle caring warmth",
    26: "cute, playful warning, affectionate smile",
    27: "overjoyed, eager, goofy proud promise",
    28: "sudden comical exasperated shout at boyfriend",
    29: "dramatic crying happy tears, loud comic reaction",
    30: "warm, heartfelt, festive celebratory storyteller closing",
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
    "songha": (ROOT / "voices/funny-b.wav", SAVED["funny-b"]["style"]),
    "hour": (ROOT / "voices/funny-a.wav", SAVED["funny-a"]["style"]),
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
