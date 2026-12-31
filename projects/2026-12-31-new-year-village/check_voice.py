"""Listens to every take in drafts/takes/ with Krama and scores it against the script (0 = same words).

    tools/khmer-asr/bin/python projects/2026-12-31-new-year-village/check_voice.py [cast]
"""
import json, re, sys
from pathlib import Path
import soundfile as sf, numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent / "tools"))
from khmer_transcribe import load_krama
import subprocess, tempfile
krama, model, tokens = load_krama()
clean = lambda s: re.sub(r"[^\u1780-\u17d3]", "", s)
def far(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))
def hear(f):
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-ar", "16000", "-ac", "1", t.name], check=True); return krama.transcribe(model, tokens, t.name).strip()
def pitch(f):
    x, r = sf.read(f); out = []
    for i in range(0, len(x) - 2048, 2048):
        w = x[i:i + 2048] * np.hanning(2048)
        if np.abs(w).max() < .05: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(w, 8192)) ** 2); lo, hi = int(r / 450), int(r / 70); k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > .4 * c[0]: out.append(r / k)
    return round(float(np.median(out))) if out else 0
if "cast" in sys.argv:
    for f in sorted((HERE / "drafts/takes").glob("cast-*.wav")): print(f.stem, f"{sf.info(f).duration:.1f}s", pitch(f), "Hz", hear(f))
    sys.exit()
lines = [l.partition(": ") for l in filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines())]; best = {}
for n, (who, _, words) in enumerate(lines, 1):
    row = []
    for f in sorted((HERE / "drafts/takes").glob(f"{n:02d}-*.wav")): h = hear(f); row.append((round(far(clean(words), clean(h)), 2), round(sf.info(f).duration, 2), f.name, pitch(f), h))
    row.sort(); best[n] = row
    print(n, who, words); [print("    ", *r) for r in row[:3]]
(HERE / "drafts/takes/scores.json").write_text(json.dumps(best, ensure_ascii=False, indent=0), encoding="utf-8")
