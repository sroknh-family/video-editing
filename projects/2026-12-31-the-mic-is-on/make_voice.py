"""Makes the voices for this story, several takes per line, into drafts/takes/.

    tools/voxcpm/bin/python projects/2026-12-31-the-mic-is-on/make_voice.py cast          # design the extra made-up voices
    tools/voxcpm/bin/python projects/2026-12-31-the-mic-is-on/make_voice.py read [line numbers] [--seeds 1,2,3]

Then check_voice.py listens to the takes and picks the clearest.
"""
import json, sys
from pathlib import Path
import soundfile as sf, torch
from voxcpm import VoxCPM
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path.insert(0, str(ROOT / "tools"))
from khmer_voice import trim
SAVED = json.loads((ROOT / "voices/voices.json").read_text(encoding="utf-8"))
# speaker: (sound file, style)
# how some lines are said, if it is not the speaker's normal way
SAY = {1: "shouting a countdown, very excited", 2: "shouting, urgent", 3: "confused, slow", 4: "mysterious, serious, slowly telling a story", 5: "teasing and laughing", 6: "in a hurry", 7: "whispering a secret, mysterious", 9: "giving loud clear orders", 10: "shouting in panic, fast", 13: "loud, annoyed, bossy",
       14: "shocked, high voice", 16: "shouting happily, inviting everyone", 17: "shouting in panic, squeezed", 19: "shouting a countdown, very excited", 20: "shouting, very loud and urgent", 21: "sad official announcement", 22: "shocked and angry", 23: "very proud, bragging", 25: "confused, quiet", 26: "tired and annoyed, slow", 27: "scared, very quiet, slow", 28: "shouting in panic, begging",
       29: "shouting a countdown, extremely excited", 30: "relieved, relaxed, sighing", 31: "screaming very angrily", 32: "serious and mysterious, then playful"}
CAST = {
    "nar": (ROOT / "voices/scary.wav", SAVED["scary"]["style"]),
    "songha": (ROOT / "voices/funny-b.wav", SAVED["funny-b"]["style"]), "hour": (ROOT / "voices/funny-a.wav", SAVED["funny-a"]["style"]),
    "teacher": (ROOT / "voices/woman-a.wav", "lively, stressed and funny"),
    "mc": (HERE / "voice/cast/mc.wav", "loud, excited festival announcer"), "mae": (HERE / "voice/cast/mae.wav", "sassy, warm and funny"),
    "grandma": (HERE / "voice/cast/grandma.wav", "old, playful and confused"), "kid": (HERE / "voice/cast/kid.wav", "very excited, shouting with joy"),
}
DESIGN = {
    "mc": ("An energetic Cambodian man announcing at a village festival through a loudspeaker, big, excited and cheerful", "សូមស្វាគមន៍បងប្អូនទាំងអស់គ្នា! យប់នេះយើងសប្បាយទាំងអស់គ្នា!"),
    "mae": ("A Cambodian mother in her fifties with a warm, low, strong female voice, teasing her son", "កូនអើយ ញ៉ាំបាយហើយនៅ? ម៉ែហៅឯងតាំងពីព្រឹកមកម៉្លេះ!"),
    "grandma": ("A very old Cambodian grandmother, thin shaky high female voice, playful and slow", "ចៅអើយ យាយចាស់ហើយ តែយាយនៅចេះលេងណា!"),
    "kid": ("A young cheerful Cambodian girl with a high bright voice, full of energy", "សប្បាយណាស់! មកលេងជាមួយគ្នា!"),
}
model = VoxCPM.from_pretrained(str(ROOT / "tools/models/voxcpm2"), load_denoiser=False, local_files_only=True, optimize=False); rate = model.tts_model.sample_rate
if sys.argv[1] == "cast":
    for name, (who, text) in DESIGN.items():
        for seed in (1, 2, 3): torch.manual_seed(seed); sf.write(HERE / f"drafts/takes/cast-{name}-{seed}.wav", trim(model.generate(text=f"({who}){text}", cfg_value=2.0, inference_timesteps=10), rate), rate)
else:
    args = sys.argv[2:]; seeds = [1, 2, 3, 4]
    if "--seeds" in args: i = args.index("--seeds"); seeds = [int(x) for x in args[i + 1].split(",")]; args = args[:i]
    crowd = "crowd" in args; args = [a for a in args if a != "crowd"]; want = set(map(int, args)); source = HERE / ("drafts/crowd.txt" if crowd else "script.txt")
    for n, line in enumerate(filter(None, source.read_text(encoding="utf-8").splitlines()), 1):
        if want and n not in want: continue
        who, _, words = line.partition(": "); ref, style = CAST[who]; style = style if crowd else SAY.get(n, style)
        for seed in seeds:
            torch.manual_seed(seed * 100 + n)
            try: wav = trim(model.generate(text=f"({style}){words}", reference_wav_path=str(ref), cfg_value=2.0, inference_timesteps=12), rate)
            except SystemExit: continue
            sf.write(HERE / f"drafts/takes/{'crowd-' if crowd else ''}{n:02d}-{seed}.wav", wav, rate)
        print(n, who, flush=True)
