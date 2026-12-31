"""Builds voice/voice.wav, voice/beat.wav, voice/fx.wav, and voice/timing.js for 'Call me Thang Phu Hour!'.
All music and sound effects are 100% original and synthesized in Python.

    tools/voxcpm/bin/python projects/2026-12-31-pu-hour/build_audio.py
"""
import json, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample

HERE = Path(__file__).resolve().parent
TAKES = HERE / "drafts/takes"
SR = 48000
rng = np.random.default_rng(27)

script = [l.partition(": ")[::2] for l in filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines())]
SC = json.loads((TAKES / "scores.json").read_text(encoding="utf-8"))
PICK = {int(k): v[0][2] for k, v in SC.items()}
if (HERE / "picks.json").exists():
    PICK.update({int(k): f"{int(k):02d}-{v}.wav" for k, v in json.loads((HERE / "picks.json").read_text()).items()})

# Comedic timing pauses (seconds) before each line
GAP = {
    1: .35,   # Mae chasing Songha right from cold open!
    2: .18,   # Songha begging while running
    3: .85,   # Freeze / transition over canal bridge -> narrator intro
    4: 1.45,  # Title clears, sweep to desk where Chhenghour vents
    5: .32,   # Songha asks what he'll do in 2027
    6: .38,   # Hour: New Year, new name! 10x cooler!
    7: 1.35,  # Hour struts onto stage, grabs mic
    8: .42,   # Dramatic spotlight: Don't call me Ly Chhenghour -> Thang Phu Hour!
    9: 1.55,  # Comedic cricket beat + confused bubble -> MC: Oh! Pu Hour!
    10: .55,  # Crowd cheers -> Hour panics: Not Pu Hour!
    11: 1.30, # Kids run up bowing (sompeah) asking for ang-pao
    12: .25,  # Hour: I'm only 20!
    13: 1.15, # Grandma shuffles over with blue plastic stool
    14: .22,  # Hour: I'm 50 years younger than you!
    15: 1.15, # Teacher arrives with steaming hot tea
    16: .25,  # Hour turning red with steam: My teeth are all there!
    17: 1.10, # Hour runs to Songha at desk begging for help
    18: .28,  # Songha smugly types on laptop to put it on the big LED screen
    19: 1.60, # Mae startles Songha -> slip -> BOOM LED flashes "ពូហ៊ួរ ២០២៧" -> MC reads it!
    20: .65,  # Songha nervous laugh + calls him "Pu" too
    21: .30,  # Hour: Even YOU?!
    22: 3.15, # Live-stream phone POV goes viral ("ពូហ៊ួរ ២០២៧") -> Mae walks up, suddenly bows politely
    23: .45,  # Mae instant rage switch back to Songha!
    24: 1.75, # Songha flees; village smiles around Hour; Hour drops shades & sighs: Delete me again!
    25: .65,  # Two big villagers immediately rush in & hoist Hour! MC cheers: Yes sir, Pu Hour!
    26: .35,  # Hour kicking legs mid-air shouting Thang Phu Hour!
    27: 3.10, # Fireworks over Khmer bridge & lotus canal -> Narrator closing punchline
}
TAIL = 3.2

def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
def low(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
def high(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)

def load(f, rms=.13):
    x, r = sf.read(f)
    x = x if x.ndim == 1 else x.mean(1)
    x = high(resample(x, int(len(x) * SR / r)), 80)
    loud = np.abs(x) > .02
    x *= rms / (np.sqrt(np.mean(x[loud] ** 2)) + 1e-9)
    x = np.tanh(x * 1.5) / 1.5
    n = int(.008 * SR)
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x

def horn(x, wet=.48):
    y = np.tanh(band(x, 420, 3300) * 4.5) / 3.2
    d = int(.16 * SR)
    z = np.zeros(len(x) + 4 * d)
    z[:len(x)] += x * .92
    for i, g in enumerate((.72, .24, .11, .05)):
        z[i * d:i * d + len(x)] += y * g * wet
    return z

# Lines spoken through the festival stage/desk microphone
HORN = {7: .48, 8: .42, 10: .42, 19: .52, 25: .50}
clips, now, lines = {}, 0.0, []
for n, (who, words) in enumerate(script, 1):
    x = load(TAKES / PICK[n], .145 if who == "nar" else .132)
    m = len(x)
    if who == "mc" and n not in HORN:
        x = horn(band(x, 220, 6200), .42)
    if n in HORN:
        x = horn(x, HORN[n])
    s = now + GAP[n]
    clips[n] = (s, x)
    now = s + m / SR
    lines.append([round(s, 3), round(now, 3), who, words])

LEN = round(now + TAIL, 2)
N = int(LEN * SR)
L = [None] + lines
S = lambda n: L[n][0]
E = lambda n: L[n][1]
at = lambda n, p: S(n) + (E(n) - S(n)) * p

voice = np.zeros((N, 2))
level = {}
PAN = {"songha": -.10, "hour": .08, "mae": -.12, "teacher": .14, "grandma": .12, "kid": -.14}
for n, (s, x) in clips.items():
    i, who = int(s * SR), script[n - 1][0]
    p = PAN.get(who, 0)
    x = x[:N - i]
    voice[i:i + len(x), 0] += x * (1 - p)
    voice[i:i + len(x), 1] += x * (1 + p)
    k = min(len(x), int((E(n) - S(n)) * SR))
    level.setdefault(who, np.zeros(N))[i:i + k] += x[:k]

# Story timing marks shared identically between audio & 3D animation
M = dict(
    title=S(3) - .20,
    desk=S(4) - .65,
    shades=S(6) - .15,
    stageWalk=E(6) + .12,
    spot=S(8) - .35,
    reveal=at(8, .66),
    scratch=E(8) + .15,
    mcCue=S(9) - .20,
    cheer1=E(9) + .05,
    kids=S(11) - .85,
    grandma=S(13) - .75,
    teacher=S(15) - .75,
    runDesk=S(17) - .70,
    typing=S(18) + .10,
    slip=E(18) + .68,
    ledBoom=E(18) + 1.05,
    betray=S(21) - .10,
    liveOn=E(21) + .35,
    liveOff=S(22) - .45,
    maePolite=S(22) - .25,
    maeRage=S(23) - .18,
    chase2=E(23) + .05,
    sad=S(24) - .65,
    grab=S(25) - .35,
    carryOut=S(26) - .10,
    fire=E(26) + .35,
    end=S(27) - .55,
    length=LEN,
)

# ---------- instruments ----------
T = lambda s: np.arange(int(SR * s)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
music, fx = np.zeros((N, 2)), np.zeros((N, 2))

def put(tr, when, x, vol=1, pan=0):
    i = int(when * SR)
    if i < 0: x = x[-i:]; i = 0
    k = min(len(x), N - i)
    if k > 0:
        if x.ndim == 2: tr[i:i + k] += x[:k] * vol
        else: tr[i:i + k, 0] += x[:k] * vol * (1 - pan); tr[i:i + k, 1] += x[:k] * vol * (1 + pan)

cache = {}
def memo(f):
    def g(*a):
        if (f, a) not in cache: cache[(f, a)] = f(*a)
        return cache[(f, a)]
    return g

@memo
def string(n, sec=2.2, bright=.5, damp=.996):
    p = SR / hz(n); k = int(p); b = low(rng.uniform(-1, 1, k + 8), 1500 + 7000 * bright)[8:]
    b -= b.mean(); b /= np.abs(b).max() + 1e-9; m = int(sec * SR / k) + 2; out = np.zeros((m, k))
    for i in range(m): out[i] = b; b = damp * (.5 * b + .5 * np.roll(b, 1)) if i % 2 or n > 60 else damp * (.75 * b + .25 * np.roll(b, 1))
    y = out.ravel()[:int(sec * SR)]; x = np.arange(len(y)) / SR; idx = np.arange(len(y)) * (k + .5) / p
    y = np.interp(idx, np.arange(len(y)), y)
    return y * np.minimum(1, x / .002) * np.minimum(1, (sec - x) / .08)

@memo
def piano(n, sec=2.6):
    x = T(sec); f = hz(n)
    y = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * x + k) / k ** 1.45 * np.exp(-x * (1.0 + .55 * k) * (f / 330) ** .4) for k in range(1, 9))
    return (y + .25 * low(rng.standard_normal(len(x)), 900) * np.exp(-x * 60)) * np.minimum(1, x / .004) * np.minimum(1, (sec - x) / .2) * .5

@memo
def organ(n, sec):
    x = T(sec); f = hz(n) * (1 + .004 * np.sin(2 * np.pi * 6.2 * x)); p = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(p) + .55 * np.sin(2 * p) + .4 * np.sin(3 * p) + .22 * np.sin(4 * p) + .16 * np.sin(6 * p)
    return np.tanh(y * .8) * np.minimum(1, x / .006) * np.minimum(1, (sec - x) / .03).clip(0) * .5

def pad(notes, sec):
    x = T(sec); y = np.zeros((len(x), 2))
    for n in notes:
        for c, (dt, a) in enumerate(((-.05, 0), (.06, 1), (.0, .5))):
            p = 2 * np.pi * hz(n + dt) * x + 1.1 * np.sin(2 * np.pi * (.21 + .07 * c) * x + n)
            s = low(sum(np.sin(k * p) / k for k in range(1, 8)), 1500)
            y[:, 0] += s * (1 - a); y[:, 1] += s * a
    return y * (np.minimum(1, x / .5) * np.minimum(1, (sec - x) / .5))[:, None] / len(notes) * .5

@memo
def roneat(n, hard=1.0):
    x = T(.6); f = hz(n)
    y = np.sin(2 * np.pi * f * x) * np.exp(-x * 8) + .42 * np.sin(2 * np.pi * f * 3.94 * x) * np.exp(-x * 26) + .16 * np.sin(2 * np.pi * f * 9.1 * x) * np.exp(-x * 60)
    return (y + low(rng.standard_normal(len(x)), 5000) * np.exp(-x * 260) * .35 * hard) * np.minimum(1, x / .001)

@memo
def chhing(o):
    x = T(.9 if o else .09)
    return sum(np.sin(2 * np.pi * f * x + i) * np.exp(-x * (5 + i) if o else -x * 55) for i, f in enumerate((3130, 3170, 5240, 7480, 9410))) * .2 * np.minimum(1, x / .0006)

@memo
def skor(f, d, slap):
    x = T(.6)
    return (np.sin(2 * np.pi * (f * x + f * .04 * (1 - np.exp(-x * 34)))) * np.exp(-x * d) + band(rng.standard_normal(len(x)), 900, 5200) * np.exp(-x * 70) * slap) * np.minimum(1, x / .0008)

thom, tock, ting = lambda: skor(72, 8, .3), lambda: skor(168, 15, .8), lambda: skor(310, 24, 1.1)

@memo
def kick():
    x = T(.35)
    return np.sin(2 * np.pi * (48 * x + 5.5 * (1 - np.exp(-x * 30)))) * np.exp(-x * 11) + .2 * high(rng.standard_normal(len(x)), 2500) * np.exp(-x * 300)

@memo
def snare(soft):
    x = T(.3)
    return (.5 * np.sin(2 * np.pi * 190 * x) * np.exp(-x * 26) + band(rng.standard_normal(len(x)), 1400, 9000) * np.exp(-x * (13 if soft else 20)) * .8) * np.minimum(1, x / .001)

@memo
def hat(o):
    x = T(.22 if o else .06)
    return high(rng.standard_normal(len(x)), 7000) * np.exp(-x * (16 if o else 70)) * .5

@memo
def bass(n, sec=.5):
    x = T(sec); p = 2 * np.pi * hz(n) * x
    return low(np.sin(p) + .5 * np.sin(2 * p) + .25 * np.sin(3 * p) + .1 * np.sin(4 * p), 900) * np.exp(-x * 2.6) * np.minimum(1, x / .006) * np.minimum(1, (sec - x) / .04)

def tro(notes, step, glide=.06, bright=2400):
    tot = sum(d for _, d in notes) * step; x = T(tot + .25); f = np.zeros(len(x)); env = np.zeros(len(x)); t = 0; last = None; vib = np.zeros(len(x))
    for n, d in notes:
        i, j = int(t * SR), min(len(x), int((t + d * step) * SR))
        if n is not None:
            f[i:j] = hz(n); q = np.arange(j - i) / SR
            if last: k = min(int(glide * SR), j - i); f[i:i + k] = hz(last) + (hz(n) - hz(last)) * (.5 - .5 * np.cos(np.pi * np.arange(k) / k))
            env[i:j] = (.55 + .45 * np.minimum(1, q / .16) if last else np.minimum(1, q / .09)) * np.minimum(1, (d * step - q) / .035 + .45); vib[i:j] = np.minimum(1, (q / .45) ** 2); last = n
        else: f[i:j] = hz(last or 69); last = None
        t += d * step
    f[f == 0] = hz(last or 69); env = low(env, 18); f *= 1 + .0085 * np.sin(2 * np.pi * 5.4 * x) * vib; p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * p + .3 * k) / k ** 1.12 for k in range(1, 13))
    y = low(y, bright) + .45 * band(y, 850, 1600)
    return (y + band(rng.standard_normal(len(x)), 2500, 6000) * .04) * env * .36

@memo
def gong():
    x = T(2.6)
    y = sum(np.sin(2 * np.pi * f * x + .6 * np.sin(2 * np.pi * 2.1 * x)) * np.exp(-x * d) * g
            for f, d, g in ((145, 1.4, .55), (218, 1.8, .35), (344, 2.5, .28), (528, 3.3, .20), (890, 4.4, .14)))
    return np.tanh((y + band(rng.standard_normal(len(x)), 600, 4200) * np.exp(-x * 16) * .4) * 1.1) * np.minimum(1, x / .003)

# ---------- Original festive Khmer melody (D pentatonic — bright, catchy, different from Episode 1!) ----------
G = 69  # A major / pentatonic joyful festival key
TUNE = [
    [(0, 2), (2, 2), (4, 3), (7, 1), (9, 2), (7, 2), (4, 4)],
    [(7, 2), (4, 2), (2, 2), (4, 2), (0, 6), (None, 2)],
    [(9, 2), (12, 2), (14, 3), (12, 1), (9, 2), (7, 2), (4, 4)],
    [(7, 2), (9, 2), (7, 2), (4, 2), (2, 2), (0, 4), (None, 2)],
]
CH = [[(0, "M"), (7, "M")], [(4, "m"), (0, "M")], [(9, "m"), (5, "M")], [(7, "M"), (0, "M")]]
def tones(r, q): r = r - 12 if r > 5 else r; return [r, r + (4 if q == "M" else 3), r + 7]
def cut(x, sec):
    x = x[:int(sec * SR)].copy(); f = min(len(x), int(.02 * SR))
    if f > 0: x[len(x) - f:] = (x[len(x) - f:].T * np.linspace(1, 0, f)).T
    return x

def dance(a, b, bpm=126, vol=1.0, start=0, up=0, big=False):
    e = 30 / bpm; k = 0; t = a
    while t < b - .05:
        ph = (start + k) % 4; on = lambda j: t + j * e; pos = 0; lead = (k // 4) % 2
        for n, d in TUNE[ph]:
            if n is not None:
                for q in range(0, d, 2 if d > 2 else d):
                    w = min(d - q, 2) * e
                    if on(pos + q) < b:
                        if big or lead == 0: put(music, on(pos + q), organ(G + up + n, round(w * .82, 3)), .10 * vol, -.2)
                        put(music, on(pos + q), roneat(G + up + n + 12), .13 * vol, .3)
                        if w > e * 1.5: put(music, on(pos + q) + e, roneat(G + up + n), .07 * vol, .3)
            pos += d
        if (big or lead == 1) and b - t > e * 4:
            put(music, t, cut(tro([(None if n is None else G + up + n, d) for n, d in TUNE[ph]], e), b - t), .16 * vol, .15)
        for j in range(16):
            if on(j) >= b: break
            r, q = CH[ph][j // 8]; c = tones(r, q); u = on(j)
            if j % 8 in (0, 3, 6): put(music, u, bass(G + up - 24 + c[0] + (0 if j % 8 < 6 else 7), .34), .34 * vol)
            if j % 2: [put(music, u, cut(string(G + up - 12 + n, 1.0, .8), e * .55), .10 * vol, -.35) for n in c]
            if j % 8 in (0, 5): put(music, u, kick(), .52 * vol)
            if j % 4 == 2: put(music, u, snare(False), .20 * vol, .05)
            put(music, u, hat(j % 4 == 3), .10 * vol, .25)
            if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .11 * vol, -.1)
            h = "T.tk.tT.T.tkTktk"[j]
            if h == "T": put(music, u, thom(), .24 * vol, .1)
            if h in "tk": put(music, u, tock() if h == "t" else ting(), .16 * vol, -.25 if h == "t" else .3)
        t += 16 * e; k += 1

def sneak(a, b, vol=1.0):
    e = 60 / 122 / 2; p = [0, None, 7, None, 4, None, 7, 9, 0, None, 7, None, 2, 4, 2, None]; j = 0
    while a + j * e < b:
        u, n = a + j * e, p[j % 16]
        if n is not None: put(music, u, cut(string(G - 12 + n, 1.0, .5), .32), .24 * vol, -.15); put(music, u, roneat(G + n), .09 * vol, .25)
        if j % 8 == 0: put(music, u, bass(G - 24, .4), .28 * vol)
        if j % 8 == 4: put(music, u, bass(G - 17, .4), .24 * vol); put(music, u, snare(False), .07 * vol)
        if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .07 * vol)
        j += 1

def ballad(a, b, bpm=76, vol=1.0):
    e = 30 / bpm; k = 0; t = a
    while t < b - .1:
        ph = k % 4
        put(music, t, cut(tro([(None if n is None else G - 12 + n, d) for n, d in TUNE[ph]], e, .14, 1850), b - t), .28 * vol, .08)
        for h in range(2):
            r, q = CH[ph][h]; c = tones(r, q); u = t + h * 8 * e
            if u >= b: break
            put(music, u, cut(pad([G - 12 + n for n in c] + [G + c[0]], 8 * e + .5), b - u + .4), .18 * vol)
            put(music, u, cut(bass(G - 24 + c[0], round(6 * e, 3)), b - u + .3), .28 * vol)
            for j, n in enumerate((c[0] - 12, c[2] - 12, c[0], c[1], c[2], c[1], c[0], c[2] - 12)):
                if u + j * e < b: put(music, u + j * e, cut(string(G + n, 2.2, .45), b - u - j * e + .5), .20 * vol, -.25)
        t += 16 * e; k += 1

def roll(a, b, v0, v1):
    t = a
    while t < b:
        u = (t - a) / max(.01, b - a)
        put(music, t, tock(), (v0 + (v1 - v0) * u) * rng.uniform(.8, 1), rng.uniform(-.2, .2))
        t += .085 - .03 * u

# ---------- Musical Score ----------
dance(0, M["title"] - .05, 146, .88, start=0, big=True)            # High-speed chase opening!
sneak(M["title"], M["shades"] - .05, .85)                          # Narrator intro + Hour vents at desk
roll(M["shades"], M["stageWalk"] + .9, .15, .36)                   # Cool buildup as Hour walks onstage!
put(music, M["spot"], gong(), .68)                                 # Hero martial-arts gong!
# Dramatic pentatonic fanfare behind "Thang Phu Hour!"
for idx, (dt, note) in enumerate(((0, 0), (.18, 4), (.36, 7), (.55, 12))):
    put(music, M["reveal"] + dt, string(G + note, 1.8, .75), .26, -.2 + idx * .15)
put(music, M["reveal"] + .45, gong(), .55)
# Dead silence after scratch -> MC calls him Pu Hour -> festival explodes!
dance(M["cheer1"], M["kids"] - .1, 130, .92, start=0, big=True)
sneak(M["kids"], M["runDesk"] - .1, .92)                           # Escalation: kids, grandma, teacher
dance(M["runDesk"], M["slip"] - .05, 134, .75, start=2)            # Frantic desk typing!
put(music, M["ledBoom"], gong(), .72)                              # BOOM: "ពូហ៊ួរ ២០២៧" flashes on stage!
dance(M["ledBoom"] + .2, M["maePolite"] - .1, 132, .88, start=2, big=True)  # Live-stream viral buzz!
sneak(M["maePolite"], M["maeRage"] - .05, .65)                     # Sudden super-polite Mae
dance(M["maeRage"], M["sad"] - .1, 152, .85, start=0, big=True)    # Mae chases Songha again!
ballad(M["sad"], M["grab"] - .12, 74, 1.0)                         # Sad tro fiddle as Hour gives up
dance(M["grab"], M["end"], 144, .95, start=2, up=2, big=True)      # Carried away chanting Pu Hour!
dance(M["end"], LEN - .15, 124, .90, start=0, up=2, big=True)      # Joyful New Year 2027 finale!
fade = np.ones(N); q = int(1.5 * SR); fade[-q:] = np.linspace(1, 0, q); music *= fade[:, None]

# ---------- Sound effects & stereo crowd vocals ----------
noise = lambda s: rng.standard_normal(int(s * SR))
def whoosh(s, lo=300, hi=2600): x = T(s); return band(noise(s)[:len(x)], lo, hi) * np.sin(np.pi * x / s) ** 2
def pop(f=520): x = T(.12); return np.sin(2 * np.pi * (f * x + 380 * x * x * 6)) * np.exp(-x * 34)
def boom(): x = T(2.2); return np.sin(2 * np.pi * (44 * x + 6 * (1 - np.exp(-x * 14)))) * np.exp(-x * 3) * 1.1 + low(noise(2.2)[:len(x)], 700) * np.exp(-x * 3.4) * .8
def crackle():
    x = T(1.6); y = np.zeros(len(x))
    for i in rng.integers(0, len(x) - 300, 90): y[i:i + 200] = rng.uniform(-1, 1, 200) * np.exp(-np.arange(200) / 40)
    return high(y, 1800) * np.exp(-x * 1.6)
def ping(n): x = T(.8); f = hz(n); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7) * np.minimum(1, x / .002)
def clang(): x = T(1.1); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, d in ((410, 6), (1130, 8), (1710, 11), (2860, 15))) * .4
def scratch(): x = T(.45); return band(noise(.45)[:len(x)], 500, 4500) * np.abs(np.sin(2 * np.pi * (3 * x + 9 * x * x))) * np.minimum(1, (.45 - x) / .05)
def clunk(): x = T(.35); return np.sin(2 * np.pi * 92 * x) * np.exp(-x * 18) + .5 * band(noise(.35)[:len(x)], 600, 3000) * np.exp(-x * 60)
def fanSnap(): x = T(.18); return band(noise(.18)[:len(x)], 900, 6000) * np.exp(-x * 28) * 1.2 + np.sin(2 * np.pi * 320 * x) * np.exp(-x * 40) * .5
def steps(a, b, rate, vol):
    t = a
    while t < b:
        x = T(.09); put(fx, t, band(noise(.09)[:len(x)], 180, 1500) * np.exp(-x * 45), vol * rng.uniform(.5, 1), rng.uniform(-.5, .5))
        t += rng.uniform(.4, 1.6) / rate
def crickets(a, b, vol):
    x = T(b - a); y = np.zeros(len(x))
    for f, r, p in ((4300, 2.3, 0), (4750, 1.7, 1), (3900, 2.9, 2)):
        y += np.sin(2 * np.pi * f * x) * (np.sin(2 * np.pi * 31 * x) > 0) * np.clip(np.sin(2 * np.pi * r * x / 2 + p) * 3 - 1.2, 0, 1)
    put(fx, a, low(y, 6500) * np.minimum(1, x / .25) * np.minimum(1, (b - a - x) / .2), vol)

C = {}
for f in sorted(TAKES.glob("crowd-*.wav")):
    C.setdefault(int(f.stem.split("-")[1]), []).append(load(f, .10))

def crowd(when, who, vol, spread=.35, n=8, pitch=(.86, 1.18)):
    avail = [w for w in who if w in C]
    if not avail: return
    for i in range(n):
        w = avail[i % len(avail)]
        x = C[w][(i // len(avail)) % len(C[w])]
        r = rng.uniform(*pitch)
        x = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
        put(fx, when + rng.uniform(0, spread), x, vol * rng.uniform(.6, 1), rng.uniform(-.7, .7))

# SFX cue sheet
steps(0, M["title"], 24, .55); put(fx, .9, clang(), .38); crowd(.2, [6, 8, 13], .18, 1.2, 10)
put(fx, M["title"], whoosh(.6), .42); put(fx, M["title"] + .15, pop(580), .28)
put(fx, M["shades"], ping(84), .24); put(fx, M["shades"] + .2, fanSnap(), .65)
steps(M["stageWalk"], S(7) - .1, 18, .40); put(fx, M["spot"], whoosh(.5, 400, 3200), .35); put(fx, M["reveal"] + .1, fanSnap(), .70)
put(fx, M["scratch"], scratch(), .52); crickets(M["scratch"] + .25, M["mcCue"] + .1, .035)
crowd(M["cheer1"], [1, 2, 7, 10, 12], .22, 1.0, 14); put(fx, M["cheer1"] + .1, pop(640), .30)
steps(M["kids"], S(11), 22, .45); put(fx, S(11) - .1, pop(700), .25); crowd(E(11), [7, 13], .16, .5, 6)
put(fx, M["grandma"] + .35, clunk(), .42); crowd(E(13), [9, 8], .16, .5, 6)
put(fx, M["teacher"] + .2, ping(79), .16); crowd(E(15), [11, 12], .15, .5, 6)
steps(M["runDesk"], S(17), 24, .45)
for i in range(10): put(fx, M["typing"] + i * .12, pop(900 + (i % 3) * 140), .09, -.15)
put(fx, M["slip"], clang(), .42); put(fx, M["slip"] + .1, scratch(), .42)
put(fx, M["ledBoom"], boom(), .42); crowd(M["ledBoom"] + .2, [7, 10, 12, 1], .24, 1.2, 16)
put(fx, M["betray"], thom(), .85)
# Viral live-stream notification pings!
for i in range(12): put(fx, M["liveOn"] + .15 + i * .18, ping(76 + [0, 4, 7, 12, 16][i % 5]), .10, rng.uniform(-.5, .5))
crowd(M["liveOn"] + .2, [7, 10, 12, 8], .18, 1.4, 12)
put(fx, M["maePolite"], whoosh(.35), .25); put(fx, M["maeRage"], thom(), .95); put(fx, M["maeRage"] + .08, clang(), .38)
steps(M["chase2"], M["sad"], 26, .55); crowd(M["chase2"] + .1, [6, 8, 13], .18, .9, 10)
put(fx, M["grab"], whoosh(.42), .52); put(fx, M["grab"] + .25, clunk(), .50); steps(M["grab"] + .35, M["fire"], 24, .55)
crowd(M["grab"] + .3, [7, 10, 12, 1, 8, 9], .24, 1.8, 18)
# Fireworks bursts over the Khmer bridge & canal!
for d, v, p in ((0, .55, 0), (.55, .36, -.4), (1.1, .42, .4), (1.75, .34, -.2), (2.4, .44, .2), (3.1, .36, 0), (4.2, .38, -.3), (5.3, .40, .3)):
    put(fx, M["fire"] + d, boom(), v, p)
    put(fx, M["fire"] + d + .12, crackle(), .32, p)
crowd(M["fire"] + .1, [1, 2, 7, 10, 13], .22, 2.0, 20)
put(fx, M["end"], whoosh(.65), .35); put(fx, M["end"] + .45, ping(79), .14); put(fx, M["end"] + .58, ping(86), .14)

# Room reverb + automatic ducking under speech
def room(x, sec, wet):
    n = int(sec * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 5.5 / sec)[:, None]
    ir = low(high(ir, 250), 5200); ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)

music = room(music, 1.8, .22)
fx = room(fx, 1.0, .15)
talk = np.abs(voice).max(1)
env = low(np.convolve(talk, np.ones(2400) / 2400, "same"), 5)
duck = 1 - .75 * np.clip(env / .035, 0, 1)
music *= duck[:, None]
fx *= (1 - .58 * np.clip(env / .035, 0, 1))[:, None]

out = lambda x: np.tanh(x * 1.1) / 1.1
mus = out(music * .94 + fx * .88)
fxo = out(fx * .88)
voice = np.tanh(voice * 1.42) / 1.30
assert np.isfinite(mus).all() and np.isfinite(voice).all() and np.sqrt((mus ** 2).mean()) > .01 and np.sqrt((voice ** 2).mean()) > .01, "broken or silent sound"

sf.write(HERE / "voice/voice.wav", voice, SR)
sf.write(HERE / "voice/beat.wav", mus, SR)
sf.write(HERE / "voice/fx.wav", fxo, SR)

mouth = {w: [round(float(v), 2) for v in np.clip(np.sqrt(np.add.reduceat(x ** 2, np.arange(0, N, SR // 30)) / (SR // 30)) / .16, 0, 1)] for w, x in level.items()}
(HERE / "voice/timing.js").write_text("window.TIMING=" + json.dumps(dict(lines=lines, marks={k: round(v, 3) for k, v in M.items()}, mouth=mouth), ensure_ascii=False) + ";\n", encoding="utf-8")

h = HERE / "index.html"
if h.exists():
    txt = h.read_text(encoding="utf-8")
    txt = re.sub(r'data-duration="[\d.]+"', f'data-duration="{LEN}"', txt)
    h.write_text(txt, encoding="utf-8")

print("length", LEN)
for i, l in enumerate(lines, 1): print(i, *l)
print(json.dumps({k: round(v, 2) for k, v in M.items()}))
