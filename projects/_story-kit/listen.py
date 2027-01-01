"""Listens to every voice take and counts how far the words are from the script (0 = the same). Started by tools/story.py.

    tools/khmer-asr/bin/python projects/_story-kit/listen.py JOBS.json     writes TAKE.json beside each TAKE.wav
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import soundfile as sf
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "tools"))
from khmer_transcribe import load_krama
clean = lambda s: re.sub(r"[^\u1780-\u17d3]", "", s)
def far(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))
krama, model, tokens = load_krama()
for j in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")):
    f = Path(j["out"]); note = f.with_suffix(".json")
    if not f.exists() or note.exists(): continue
    with tempfile.TemporaryDirectory() as td:
        tname = str(Path(td) / "part.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-ar", "16000", "-ac", "1", tname], check=True); heard = krama.transcribe(model, tokens, tname).strip()
    note.write_text(json.dumps({"far": round(far(clean(j["text"]), clean(heard)), 3), "sec": round(sf.info(f).duration, 2), "heard": heard}, ensure_ascii=False), encoding="utf-8")
