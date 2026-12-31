"""Makes voice/timing.js, voice/beat.wav (our own music and effects). voice.wav is only read.

    tools/voxcpm/bin/python projects/2026-12-29-hospital-roast/build_audio.py
"""
import json
import pathlib
import re
import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).parent / "voice"
t = [int(a) * 3600 + int(b) * 60 + int(c) + int(d) / 1000 for a, b, c, d in
     re.findall(r"(\d+):(\d+):(\d+),(\d+)", (HERE / "voice.srt").read_text(encoding="utf-8"))]
lines = list(zip(t[::2], t[1::2]))
SNEEZE, LENGTH = 30.5, round(lines[13][1] + 2.2, 1)
cut = [None] + [a - .1 for a, _ in lines]
at = lambda i, p: lines[i - 1][0] + (lines[i - 1][1] - lines[i - 1][0]) * p

whole = lambda i, text: [i, max(0, lines[i - 1][0] - .03), lines[i - 1][1] + .15, text]
captions = [
    [1, 0, 1.47, "ឈប់! កុំចូលមកជិត!"], [1, 1.5, 3.5, "ឯងមករកពេទ្យ<br>ឬពេទ្យកំពុងតាមចាប់ឯង?"],
    whole(2, "ខ្ញុំគ្រាន់តែផ្ដាសាយទេបង!"),
    [3, 5.05, 5.95, "ផ្ដាសាយអី?"], [3, 6.0, 7.9, "មុខឯងលឿងជាង<br>ស្វាយទុំទៀត!"],
    whole(4, "មេរោគឃើញឯង<br>វារត់ទៅលាងដៃ!"), whole(5, "គ្រូពេទ្យថា<br>ខ្ញុំជិតជាហើយ!"),
    [6, 11.75, 12.75, "គ្រូពេទ្យណា?"], [6, 12.82, 14.95, "គាត់សុំឈប់សម្រាក<br>តាំងពីម្សិលមិញ!"],
    [7, 15.05, 15.95, "ឯងក្អកមួយម៉ាត់"], [7, 15.98, 17.75, "ឆ្កែពេញភូមិ<br>លែងហ៊ានព្រុស!"],
    whole(8, "ខ្ញុំលេបថ្នាំរាល់ថ្ងៃណា!"),
    [9, 19.13, 21.2, "ថ្នាំវាមិនមែន<br>ព្យាបាលឯងទេ"], [9, 21.3, 22.93, "វាកំពុងរកផ្លូវចេញ!"],
    whole(10, "ម្ដាយខ្ញុំថា<br>ខ្ញុំសង្ហាណាស់!"), whole(11, "ម្ដាយឯងនិយាយ<br>តាមទូរស័ព្ទមែនទេ?"),
    whole(12, "ចុះបងឯង<br>មកពេទ្យធ្វើអី?"),
    [13, 28.36, SNEEZE - .05, "ខ្ញុំមក..."], [13, SNEEZE, 31.55, "ហាច់ឈីវ!"], whole(14, "ឈប់! កុំចូលមកជិត!")]
(HERE / "timing.js").write_text(
    "window.TIMING=" + json.dumps({"lines": lines, "sneeze": SNEEZE, "length": LENGTH}) + ";\nwindow.CAPTIONS="
    + json.dumps(captions, ensure_ascii=False) + ";\n", encoding="utf-8")

SR = 48000
N = int(SR * LENGTH)
music, fx = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(5)
T = lambda s: np.arange(int(SR * s)) / SR


def put(track, when, sound, volume):
    i = max(0, int(when * SR)); n = min(len(sound), N - i)
    if n > 0: track[i:i + n] += sound[:n] * volume


def pluck(note, s=.32):
    x = T(s); f = 440 * 2 ** ((note - 69) / 12)
    return sum(np.sin(2 * np.pi * f * k * x) / k ** 1.7 for k in (1, 2, 3, 4)) * np.exp(-x * 12) * np.minimum(1, x / .004)


def sweep(a, b, s):
    x = T(s); return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (x / s)) / SR) * np.sin(np.pi * x / s)


def hiss(s, decay=8): x = T(s); return rng.standard_normal(len(x)) * np.exp(-x * decay) * np.minimum(1, x / .01)
def thud(): x = T(.35); return np.sin(2 * np.pi * (55 * x + 6 * (1 - np.exp(-x * 25)))) * np.exp(-x * 10)
def ding(f): x = T(.6); return np.sin(2 * np.pi * f * x) * np.exp(-x * 7)
def boing(): x = T(.4); return np.sin(2 * np.pi * (240 * x + 14 * np.sin(2 * np.pi * 9 * x) / 9)) * np.exp(-x * 7)
def bark():
    x = T(.13); f = 420 - 1400 * x
    p = 2 * np.pi * np.cumsum(f) / SR
    return (np.sign(np.sin(p)) * .5 + .3 * rng.standard_normal(len(x))) * np.sin(np.pi * x / .13)


tune = [64, None, 67, 64, 69, None, 67, 64, 62, None, 64, 67, 64, 62, 60, None]
bass = [45, 45, 41, 43]
step, k = .17, 0
while k * step < LENGTH - .3:
    now = k * step
    if not (SNEEZE - 1.3 < now < SNEEZE + 1.0):
        if tune[k % 16] is not None: put(music, now, pluck(tune[k % 16] + 5), .17)
        if k % 4 == 0: put(music, now, pluck(bass[k // 16 % 4], .5), .3)
        if k % 4 == 2: put(music, now, hiss(.05, 60), .05)
    k += 1

for i in range(2, 15): put(fx, cut[i], sweep(400, 900, .12), .1)
put(fx, .1, thud(), .6)
for j in range(6): put(fx, at(1, .66) + j * .2, thud(), .5)
put(fx, at(3, .5), boing(), .3)
for j in range(8): put(fx, at(4, .62) + j * .09, sweep(700 + 90 * (j % 4), 1500, .06), .12)
put(fx, at(6, .32), sweep(300, 1000, .3), .15)
put(fx, at(7, .2) + .1, hiss(.22, 16), .35); put(fx, at(7, .2) + .1, thud(), .5)
for j in range(4): put(fx, at(7, .46) + j * .12, bark(), .3)
for j in range(7): put(fx, at(9, .57) + j * .17, sweep(500, 900, .07), .14)
for j, f in enumerate((1568, 1976, 2349)): put(fx, at(10, .5) + j * .08, ding(f), .14)
put(fx, at(12, .5), boing(), .25)
put(fx, SNEEZE - .75, sweep(300, 1100, .7), .16)
put(fx, SNEEZE, thud(), .9); put(fx, SNEEZE, hiss(.6, 7), .3)
put(fx, cut[14] + .05, thud(), .6)
for j in range(8): put(fx, lines[13][1] + .3 + j * .14, sweep(600, 1000, .06), .12)

voice, rate = sf.read(HERE / "voice.wav")
level = np.interp(np.arange(N) / SR, np.arange(len(voice)) / rate, np.abs(voice), right=0)
w = int(SR * .12); duck = 1 - .5 * np.clip(np.convolve(level, np.ones(w) / w, "same") / .05, 0, 1)
mix = np.tanh((music * duck + fx * (.4 + .6 * duck)) * .9) * .8
mix[-int(SR * .25):] *= np.linspace(1, 0, int(SR * .25))
sf.write(HERE / "beat.wav", mix, SR, subtype="PCM_16")

page = HERE.parent / "index.html"; html = page.read_text(encoding="utf-8")
html = re.sub(r'(id="(?:main|root|beat)"[^>]*?data-duration=")[^"]*', rf"\g<1>{LENGTH}", html)
html = re.sub(r'(id="voice"[^>]*?data-duration=")[^"]*', rf"\g<1>{len(voice) / rate:.2f}", html)
page.write_text(html, encoding="utf-8")
print("length", LENGTH, "peak", round(float(np.abs(mix).max()), 2))
