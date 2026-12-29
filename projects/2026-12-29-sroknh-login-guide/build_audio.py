"""Slow, clear voice track with a pause after each step, soft music and tap sounds.
tools/voxcpm/bin/python projects/2026-12-29-sroknh-login-guide/build_audio.py
"""
import json, re, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
V = Path(__file__).resolve().parent / "voice"; SR = 48000; SPEED = 0.92
PAUSE = [0.6, 1.0, 1.9, 1.9, 1.9, 2.0, 1.9, 1.9, 0.9, 1.0, 1.0]; RECAP = 7.0
raw, _ = sf.read(V / "voice.wav"); again = {0: "line1", 6: "step5", 7: "step6", 10: "line10"}   # lines made again, one file each
sec = lambda s: sum(float(x) * k for x, k in zip(s.replace(",", ".").split(":"), (3600, 60, 1)))
cues = [(sec(a), sec(b)) for a, b in re.findall(r"([\d:,]+) --> ([\d:,]+)", (V / "voice.srt").read_text())]
cues.insert(7, None)                                      # step 6 was added after voice.wav was made
now, parts, lines = 0.5, [np.zeros(SR // 2)], []
for i, cue in enumerate(cues):
    x = sf.read(V / f"{again[i]}.wav")[0] if i in again else raw[int(cue[0] * SR):int(cue[1] * SR)]
    x = x * min(.8 / np.abs(x).max(), .1 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)))
    y = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={SPEED}", "-f", "f32le", "-"], input=x.astype("f4").tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(y, "f4"); lines.append([round(now, 2), round(now + len(y) / SR, 2)])
    gap = int(PAUSE[i] * SR); parts += [y, np.zeros(gap)]; now += (len(y) + gap) / SR
total = round(now + RECAP, 1); n = int(total * SR); v = np.concatenate(parts); v = np.pad(v, (0, max(0, n - len(v))))[:n]
sf.write(V / "tmp.wav", v, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V / "tmp.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=7,volume=2.5dB,alimiter=limit=0.84:level=false", "-ar", str(SR), "-ac", "2", V / "voice-timed.wav"], check=True); (V / "tmp.wav").unlink()
bed = np.zeros(n)
def note(t, m, d, amp, decay):
    i = int(t * SR); k = np.arange(min(int(d * SR), n - i)) / SR
    if len(k): bed[i:i + len(k)] += amp * np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * k) * np.exp(-decay * k) * np.minimum(1, k * 200)
t, bar = 0.0, 0
while t < total - 2:                                      # calm music, always under the voice
    for j, m in enumerate([(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)][bar % 4]): note(t + j * .5, m, 1.6, .035, 2.2)
    t += 2; bar += 1
taps = [lines[k][1] - d for k, d in ((2, .2), (3, .2), (4, .2), (5, .2), (6, .2), (7, 1.5))]
for x in taps: note(x, 84, .25, .22, 16); note(x + .05, 91, .3, .14, 12)
for k in (2, 3, 4, 5, 6, 7): note(lines[k][0] - .25, 79, .5, .12, 6); note(lines[k][0] - .12, 84, .6, .12, 6)
for j, m in enumerate((72, 76, 79, 84, 88)): note(lines[7][1] - 1.15 + j * .08, m, 1.0, .12, 4)
bed[-SR:] *= np.linspace(1, 0, SR); sf.write(V / "beat.wav", bed.astype("f4"), SR)
(V / "timing.js").write_text("window.TIMING=" + json.dumps({"total": total, "lines": lines}) + ";\n"); print(total, lines)
