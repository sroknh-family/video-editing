"""Builds all the sound of «Songha Waits»: voice/voice.wav, voice/beat.wav (music and effects without the song),
assets/song/beat-with-song.wav (with «បួងសួង», not in Git) and voice/timing.js for the pictures.

    tools/voxcpm/bin/python projects/2027-01-02-songha-waits/build_audio.py
"""
import json, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly

HERE, SR = Path(__file__).resolve().parent, 48000
rng = np.random.default_rng(77)
script = [l.partition(": ")[::2] for l in filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines())]
PICK = {1: 3, 2: 3, 3: 3, 4: 2, 5: 4, 6: 1, 7: 3, 8: 4, 9: 4, 10: 3, 11: 4, 12: 2, 13: 3, 14: 3, 15: 4, 16: 4, 17: 3, 18: 4}
# Quiet seconds before each line. The whole song plays between lines 8 and 9.
GAP = {1: 2.0, 2: 2.6, 3: 1.3, 4: .7, 5: 1.6, 6: 2.4, 7: .9, 8: 1.1, 9: 2.2, 10: 1.0, 11: 2.6, 12: .9, 13: 4.4, 14: 1.3, 15: 1.0, 16: 1.1, 17: 1.4, 18: 1.8}
SONG_WAIT, TAIL = 1.0, 10.5

def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
def low(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
def high(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)

def load(f, rms):
    x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1)
    x = high(resample_poly(x, SR, r), 80); loud = np.abs(x) > .02
    x = np.tanh(x * rms / np.sqrt((x[loud] ** 2).mean()) * 1.5) / 1.5
    n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x

raw, r = sf.read(HERE / "assets/song/buong-suong-nick-it.mp3", always_2d=True)
raw = resample_poly(raw, SR, r) if r != SR else raw
raw = np.repeat(raw, 2, 1) if raw.shape[1] == 1 else raw[:, :2]
raw = raw * .165 / np.sqrt((raw ** 2).mean())

now, clips, lines = 0., [], []
for n, (who, words) in enumerate(script, 1):
    x = load(HERE / f"drafts/takes/{n:02d}-{PICK[n]}.wav", .144 if who == "nar" else .134)
    if who == "hour": x = np.tanh(band(x, 380, 3400) * 2.2) / 1.9  # on the phone
    a = now + GAP[n]; now = a + len(x) / SR; clips.append((a, x)); lines.append([round(a, 3), round(now, 3), who, words])
    if n == 8: K = now + SONG_WAIT; now = K + len(raw) / SR
LEN = round(now + TAIL, 2); N = int(LEN * SR)
S, E = (lambda n: lines[n - 1][0]), (lambda n: lines[n - 1][1])

M = dict(
    shut=2.5, out=S(1) + (E(1) - S(1)) * .50, sit=S(2) - 1.0, ask=S(3) - .7, lapse=S(5) - 1.0, lapseEnd=S(6) - 1.1,
    # The song scene, in seconds after the song starts
    song=K, open=K + 6.2, sink=K + 10.2, ghost=K + 14.6, gone=K + 21.2, sob=K + 22.8, seen=K + 27.6, run=K + 29.0, rain=K + 30.9, lost=K + 34.6, fall=K + 38.8, far=K + 43.6, songEnd=K + len(raw) / SR,
    call=S(9) - 1.5, quiet=E(10) - 1.0, close=S(11) - 1.7, leave=E(12) + .55, umb=S(13) - 1.0, walk=E(18) + .45, card=E(18) + 4.6, length=LEN)

voice, level = np.zeros((N, 2)), {}
PAN = {"songha": .05, "lina": -.08, "student": -.12, "hour": .08}
for (a, x), (who, _) in zip(clips, script):
    i, p = int(a * SR), PAN.get(who, 0); voice[i:i + len(x)] += x[:, None] * [1 - p, 1 + p]
    level.setdefault(who, np.zeros(N))[i:i + len(x)] += x

# ---------- Original Synthesized Khmer Instruments ----------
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
def string(n, sec=2.4, bright=.52, damp=.9965):
    p = SR / hz(n); k = int(p); b = low(rng.uniform(-1, 1, k + 8), 1500 + 6800 * bright)[8:]
    b -= b.mean(); b /= np.abs(b).max() + 1e-9; m = int(sec * SR / k) + 2; out = np.zeros((m, k))
    for i in range(m): out[i] = b; b = damp * (.5 * b + .5 * np.roll(b, 1)) if i % 2 or n > 60 else damp * (.75 * b + .25 * np.roll(b, 1))
    y = out.ravel()[:int(sec * SR)]; x = np.arange(len(y)) / SR; idx = np.arange(len(y)) * (k + .5) / p
    y = np.interp(idx, np.arange(len(y)), y)
    return y * np.minimum(1, x / .002) * np.minimum(1, (sec - x) / .08)

@memo
def piano(n, sec=2.8):
    x = T(sec); f = hz(n)
    y = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * x + k) / k ** 1.48 * np.exp(-x * (.95 + .52 * k) * (f / 330) ** .38) for k in range(1, 9))
    return (y + .22 * low(rng.standard_normal(len(x)), 880) * np.exp(-x * 58)) * np.minimum(1, x / .004) * np.minimum(1, (sec - x) / .22) * .52

def pad(notes, sec):
    x = T(sec); y = np.zeros((len(x), 2))
    for n in notes:
        for c, (dt, a) in enumerate(((-.05, 0), (.06, 1), (.0, .5))):
            p = 2 * np.pi * hz(n + dt) * x + 1.0 * np.sin(2 * np.pi * (.22 + .06 * c) * x + n)
            s = low(sum(np.sin(k * p) / k for k in range(1, 7)), 1400)
            y[:, 0] += s * (1 - a); y[:, 1] += s * a
    return y * (np.minimum(1, x / .45) * np.minimum(1, (sec - x) / .45))[:, None] / len(notes) * .48

@memo
def roneat(n, hard=1.0):
    x = T(.6); f = hz(n)
    y = np.sin(2 * np.pi * f * x) * np.exp(-x * 8) + .40 * np.sin(2 * np.pi * f * 3.94 * x) * np.exp(-x * 26) + .14 * np.sin(2 * np.pi * f * 9.1 * x) * np.exp(-x * 60)
    return (y + low(rng.standard_normal(len(x)), 5000) * np.exp(-x * 260) * .32 * hard) * np.minimum(1, x / .001)

@memo
def chhing(o):
    x = T(.85 if o else .09)
    return sum(np.sin(2 * np.pi * f * x + i) * np.exp(-x * (5 + i) if o else -x * 55) for i, f in enumerate((3130, 3170, 5240, 7480, 9410))) * .18 * np.minimum(1, x / .0006)

@memo
def skor(f, d, slap):
    x = T(.6)
    return (np.sin(2 * np.pi * (f * x + f * .04 * (1 - np.exp(-x * 34)))) * np.exp(-x * d) + band(rng.standard_normal(len(x)), 900, 5200) * np.exp(-x * 70) * slap) * np.minimum(1, x / .0008)

thom, tock, ting = lambda: skor(72, 8, .3), lambda: skor(168, 15, .8), lambda: skor(310, 24, 1.1)

@memo
def kick():
    x = T(.35)
    return np.sin(2 * np.pi * (48 * x + 5.5 * (1 - np.exp(-x * 30)))) * np.exp(-x * 11) + .18 * high(rng.standard_normal(len(x)), 2500) * np.exp(-x * 300)

@memo
def snare(soft):
    x = T(.3)
    return (.5 * np.sin(2 * np.pi * 190 * x) * np.exp(-x * 26) + band(rng.standard_normal(len(x)), 1400, 9000) * np.exp(-x * (13 if soft else 20)) * .75) * np.minimum(1, x / .001)

@memo
def hat(o):
    x = T(.22 if o else .06)
    return high(rng.standard_normal(len(x)), 7000) * np.exp(-x * (16 if o else 70)) * .46

@memo
def bass(n, sec=.6):
    x = T(sec); p = 2 * np.pi * hz(n) * x
    return low(np.sin(p) + .5 * np.sin(2 * p) + .25 * np.sin(3 * p) + .1 * np.sin(4 * p), 850) * np.exp(-x * 2.5) * np.minimum(1, x / .006) * np.minimum(1, (sec - x) / .04)

def tro(notes, step, glide=.08, bright=2100):
    tot = sum(d for _, d in notes) * step; x = T(tot + .25); f = np.zeros(len(x)); env = np.zeros(len(x)); t = 0; last = None; vib = np.zeros(len(x))
    for n, d in notes:
        i, j = int(t * SR), min(len(x), int((t + d * step) * SR))
        if n is not None:
            f[i:j] = hz(n); q = np.arange(j - i) / SR
            if last: k = min(int(glide * SR), j - i); f[i:i + k] = hz(last) + (hz(n) - hz(last)) * (.5 - .5 * np.cos(np.pi * np.arange(k) / k))
            env[i:j] = (.55 + .45 * np.minimum(1, q / .18) if last else np.minimum(1, q / .10)) * np.minimum(1, (d * step - q) / .04 + .45); vib[i:j] = np.minimum(1, (q / .45) ** 2); last = n
        else: f[i:j] = hz(last or 67); last = None
        t += d * step
    f[f == 0] = hz(last or 67); env = low(env, 18); f *= 1 + .009 * np.sin(2 * np.pi * 5.2 * x) * vib; p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * p + .3 * k) / k ** 1.15 for k in range(1, 12))
    y = low(y, bright) + .42 * band(y, 820, 1550)
    return (y + band(rng.standard_normal(len(x)), 2400, 5600) * .035) * env * .35

def cut(x, sec):
    x = x[:int(sec * SR)].copy(); f = min(len(x), int(.025 * SR))
    if f > 0: x[len(x) - f:] = (x[len(x) - f:].T * np.linspace(1, 0, f)).T
    return x

# Original emotional melody in G major / E minor (warm, bittersweet, intimate — 100% original!)
ROOT_N = 67  # G4
SAD_TUNE = [
    [(4, 2), (2, 2), (0, 3), (-3, 1), (-1, 4), (None, 4)],
    [(2, 2), (4, 2), (7, 3), (4, 1), (2, 6), (None, 2)],
    [(9, 2), (7, 2), (4, 2), (2, 2), (0, 3), (2, 1), (4, 4)],
    [(2, 2), (0, 2), (-3, 3), (-5, 1), (-3, 6), (None, 2)],
]
SAD_CH = [[(0, "M"), (9, "m")], [(5, "M"), (7, "M")], [(9, "m"), (4, "m")], [(5, "M"), (7, "M")]]

FUN_TUNE = [
    [(0, 2), (4, 2), (7, 2), (9, 2), (7, 2), (4, 2), (2, 4)],
    [(4, 2), (2, 2), (0, 2), (2, 2), (4, 6), (None, 2)],
    [(7, 2), (9, 2), (12, 2), (9, 2), (7, 2), (4, 2), (2, 4)],
    [(4, 2), (7, 2), (4, 2), (2, 2), (0, 6), (None, 2)],
]
FUN_CH = [[(0, "M"), (7, "M")], [(9, "m"), (5, "M")], [(0, "M"), (5, "M")], [(7, "M"), (0, "M")]]

def tones(r, q): r = r - 12 if r > 5 else r; return [r, r + (4 if q == "M" else 3), r + 7]

def ballad(a, b, bpm=76, vol=1.0, lead_tro=True, start=0):
    e = 30 / bpm; k = 0; t = a
    while t < b - .1:
        ph = (start + k) % 4
        if lead_tro:
            put(music, t, cut(tro([(None if n is None else ROOT_N + n, d) for n, d in SAD_TUNE[ph]], e, .13, 1900), b - t), .28 * vol, .08)
        for h in range(2):
            r, q = SAD_CH[ph][h]; c = tones(r, q); u = t + h * 8 * e
            if u >= b: break
            put(music, u, cut(pad([ROOT_N - 12 + n for n in c] + [ROOT_N + c[0]], 8 * e + .5), b - u + .4), .19 * vol)
            put(music, u, cut(bass(ROOT_N - 24 + c[0], round(6 * e, 3)), b - u + .3), .26 * vol)
            for j, n in enumerate((c[0] - 12, c[2] - 12, c[0], c[1], c[2], c[1], c[0], c[2] - 12)):
                if u + j * e < b:
                    put(music, u + j * e, cut(piano(ROOT_N + n, 2.2), b - u - j * e + .4), .22 * vol, -.22 if j % 2 else .22)
        t += 16 * e; k += 1

# ---------- The score: tro, roneat, chhing and skor, slow and sad ----------
def khmer_sad(a, b, bpm=66, vol=1., tro_on=True, drums=0., start=0, bright=0):
    e = 30 / bpm; k = 0; t = a
    while t < b - .1:
        ph = (start + k) % 4
        if tro_on: put(music, t, cut(tro([(None if n is None else ROOT_N + 12 * bright + n, d) for n, d in SAD_TUNE[ph]], e, .16, 1900), b - t), .30 * vol, .10)
        for h in range(2):
            r, q = SAD_CH[ph][h]; c = tones(r, q); u = t + h * 8 * e
            if u >= b: break
            put(music, u, cut(pad([ROOT_N - 12 + n for n in c], 8 * e + .5), b - u + .4), .17 * vol)
            put(music, u, cut(bass(ROOT_N - 24 + c[0], round(6 * e, 3)), b - u + .3), .22 * vol)
            for j, n in enumerate((c[0], c[2], c[0] + 12, c[2], c[1] + 12, c[2], c[0] + 12, c[2])):
                if u + j * e < b: put(music, u + j * e, roneat(ROOT_N + n, .5), (.085 if j % 2 else .12) * vol, .28 if j % 2 else -.28)
        for j in range(0, 16, 4):
            if t + j * e < b: put(music, t + j * e, chhing(j % 8 == 0), .055 * vol, -.3)
        if drums:
            for j, h in enumerate("T..t..T.T..t.tT."):
                if h != "." and t + j * e < b: put(music, t + j * e, thom() if h == "T" else tock(), (.26 if h == "T" else .12) * drums * vol, .15 if h == "T" else -.2)
        t += 16 * e; k += 1
def tremolo(notes, a, b, v0, v1):  # roneat rolling, growing louder
    t, i = a, 0
    while t < b: u = (t - a) / (b - a); put(music, t, roneat(notes[int(u * len(notes) * .999)] + (12 if i % 2 else 0), .4), v0 + (v1 - v0) * u, .3 if i % 2 else -.3); t += .085; i += 1

khmer_sad(.3, M["ask"] + .2, 64, 1.0)                                             # morning: the tro alone, then the café
khmer_sad(M["ask"] + .2, M["lapse"], 64, .55, tro_on=False, start=1)
tremolo([67, 69, 72, 74, 76, 79], M["lapse"], M["lapseEnd"], .03, .13)              # the hours fly past
t = M["lapse"]
while t < M["lapseEnd"]: put(music, t, tock(), .10 + .16 * (t - M["lapse"]) / (M["lapseEnd"] - M["lapse"])); t += .26
khmer_sad(M["lapseEnd"] + .2, M["song"] - .3, 60, .60, start=2)
khmer_sad(M["call"] + 3.2, M["leave"], 60, .50, tro_on=False, start=0)
khmer_sad(M["leave"], M["umb"] + .2, 60, .95, start=3)
khmer_sad(S(14) + 1.2, M["walk"], 62, .72, start=0)
khmer_sad(M["walk"], LEN - .6, 72, 1.25, drums=1., start=0, bright=0)               # they walk away together
q = int(2.6 * SR); f = np.ones(N); f[-q:] = np.linspace(1, 0, q) ** 1.5; music *= f[:, None]

# ---------- Sounds ----------
def noise(s): return rng.standard_normal(int(s * SR))
def whoosh(s, lo=280, hi=2800): x = T(s); return band(noise(s)[:len(x)], lo, hi) * np.sin(np.pi * x / s) ** 2
def bell(n, d=2.6): x = T(1.6); f = hz(n); return sum(np.sin(2 * np.pi * f * m * x) * np.exp(-x * d * (1 + i)) / (i + 1.2) for i, m in enumerate((1, 2.76, 5.4))) * np.minimum(1, x / .001)
def ping(n): x = T(.75); f = hz(n); return (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7) * np.minimum(1, x / .002)
def clunk(f=92): x = T(.34); return np.sin(2 * np.pi * f * x) * np.exp(-x * 18) + .5 * band(noise(.34)[:len(x)], 600, 3000) * np.exp(-x * 58)
def tick(): x = T(.06); return band(noise(.06)[:len(x)], 2200, 6200) * np.exp(-x * 90) * .7
def thunder(d=4.5):
    x = T(d); y = low(noise(d)[:len(x)], 170) * 5 * np.exp(-x * .95) * (1 + .7 * low(noise(d)[:len(x)], 3) * 40); return np.tanh(y + band(noise(d)[:len(x)], 300, 1800) * np.exp(-x * 7) * .8) * np.minimum(1, x / .01) * np.minimum(1, (d - x) / 1.)
def heart(): x = T(.5); g = lambda d: np.where(x > d, np.sin(2 * np.pi * 52 * (x - d)) * np.exp(-np.maximum(0, x - d) * 22), 0); return g(0) + .7 * g(.17)
def step(wet): x = T(.16); return band(noise(.16)[:len(x)], 180, 1300) * np.exp(-x * 40) + (.6 * band(noise(.16)[:len(x)], 1500, 6000) * np.exp(-x * 24) if wet else 0)
def run(a, b, every, vol, wet=0):
    t = a
    while t < b: put(fx, t, step(wet), vol * rng.uniform(.75, 1), rng.uniform(-.2, .2)); t += every * rng.uniform(.92, 1.08)
door_bell = lambda t, v=.30: (put(fx, t, bell(88), v, .3), put(fx, t + .13, bell(93), v * .8, .35))

put(fx, .25, bell(55, 1.3), .22)
for i in range(12): put(fx, .3 + i * .15, tick(), .16, -.1)                          # typing, then he closes it
put(fx, M["shut"], clunk(120), .42); put(fx, M["out"] - .1, whoosh(.7), .30)
run(M["out"] + .5, M["sit"] - .4, .52, .16); put(fx, M["sit"] + .2, ping(76), .14); put(fx, E(2) + .1, ping(83), .22); put(fx, E(2) + .22, ping(88), .20)
put(fx, S(4) + .5, bell(91), .10)
for i in range(26): put(fx, M["lapse"] + i * (M["lapseEnd"] - M["lapse"]) / 26, tick(), .22, -.25 if i % 2 else .25)
for d in (.4, 1.7, 2.9): door_bell(M["lapse"] + d, .12)
put(fx, M["lapse"] - .1, whoosh(1.0), .35); put(fx, M["lapseEnd"] - .5, whoosh(.9), .30)
door_bell(M["open"], .42); put(fx, M["open"] + .25, clunk(80), .30); run(M["open"] + .5, M["open"] + 2.6, .42, .10)
for i in range(4): put(fx, M["sink"] + .6 + i * 1.02, heart(), .55)
put(fx, M["ghost"], whoosh(1.8, 900, 6000), .16); put(fx, M["gone"] - .1, whoosh(1.2, 900, 7000), .30)
put(fx, M["sob"] - .25, thunder(), .62); put(fx, M["seen"], whoosh(.5), .40); put(fx, M["seen"] + .7, clunk(70), .75)  # the chair falls
run(M["seen"] + .8, M["rain"], .23, .34); door_bell(M["run"] + .9, .34); run(M["rain"], M["lost"], .25, .50, 1); run(M["lost"], M["fall"], .55, .30, 1)
put(fx, M["fall"] + .45, clunk(58), .90); put(fx, M["fall"] - .55, thunder(5.), .80); put(fx, M["far"] + .4, thunder(5.5), .42)
for j in range(3):                                                                  # Pu Hour calls
    for i in range(6): put(fx, M["call"] + .1 + j * .62 + i * .055, ping(79 if i % 2 else 84), .13)
put(fx, M["quiet"], ping(64), .16); put(fx, M["quiet"] + .5, clunk(140), .30); put(fx, M["close"] + .3, clunk(200), .22); put(fx, M["close"] + .9, clunk(170), .18)
door_bell(M["leave"] + .7, .32); run(M["leave"] + 1.1, M["umb"] - .1, .62, .24, 1); put(fx, M["umb"] + .1, whoosh(.5, 200, 1500), .42)
run(E(16) + .1, S(17) - .3, .5, .16, 1); run(M["walk"] + .2, LEN - 3.0, .64, .20, 1); put(fx, M["card"], bell(67, 1.1), .30); put(fx, M["card"] + .05, bell(79, 1.4), .16)

# Rain: far away inside the café, all around him outside
tt = np.arange(N) / SR
near = np.interp(tt, [M["song"] - 4, M["song"] + 3, M["sob"] - .3, M["sob"], M["run"] + .8, M["rain"], M["songEnd"] - .5, M["call"], M["leave"] + .4, M["leave"] + 1.1, M["umb"], E(18), M["walk"] + 5], [0, .12, .18, .30, .34, 1, 1, .20, .16, .52, .44, .26, 0])
hiss = np.stack([band(rng.standard_normal(N), 500, 7000) for _ in (0, 1)], 1); body = np.stack([low(rng.standard_normal(N), 420) for _ in (0, 1)], 1)
rainfx = (hiss * (near ** 1.25)[:, None] * .050 + body * near[:, None] * .10)

def room(x, sec, wet):
    n = int(sec * SR); ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 5.2 / sec)[:, None]
    ir = low(high(ir, 240), 5000); ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
music, fx = room(music, 2.4, .32), room(fx, 1.3, .18) + rainfx
env = low(np.convolve(np.abs(voice).max(1), np.ones(2400) / 2400, "same"), 5); d = np.clip(env / .035, 0, 1)[:, None]
music *= 1 - .66 * d; fx *= 1 - .35 * d
# Rain and music stay low for the whole of every spoken line, so quiet words are not covered
hold = np.ones(N)
for a, b, *_ in lines: hold = np.minimum(hold, np.interp(tt, [a - .4, a - .05, b + .05, b + .6], [1, .42, .42, 1]))
music *= hold[:, None]; fx *= hold[:, None]
song = np.zeros((N, 2)); i = int(M["song"] * SR); song[i:i + len(raw)] = raw[:N - i]
fx_song = fx * np.interp(tt, [M["song"] - .5, M["song"], M["songEnd"], M["songEnd"] + 1], [1, .62, .62, 1])[:, None]
out = lambda x: np.tanh(x * 1.1) / 1.1
beat, full, voice = out(music * 1.0 + fx * .9), out(music * 1.0 + fx_song * .9 + song), np.tanh(voice * 1.75) / 1.3
for x in (beat, full, voice): assert np.isfinite(x).all() and np.sqrt((x ** 2).mean()) > .005, "broken or silent sound"
sf.write(HERE / "voice/voice.wav", voice, SR); sf.write(HERE / "voice/beat.wav", beat, SR); sf.write(HERE / "assets/song/beat-with-song.wav", full, SR)

hop = SR // 30; mouth = {w: [round(float(v), 2) for v in np.clip(np.sqrt(np.add.reduceat(x ** 2, np.arange(0, N, hop)) / hop) / .16, 0, 1)] for w, x in level.items()}
(HERE / "voice/timing.js").write_text("window.TIMING=" + json.dumps(dict(lines=lines, marks={k: round(v, 3) for k, v in M.items()}, mouth=mouth), ensure_ascii=False) + ";\n", encoding="utf-8")
h = HERE / "index.html"; h.write_text(re.sub(r'data-duration="[\d.]+"', f'data-duration="{LEN}"', h.read_text(encoding="utf-8")), encoding="utf-8")
print("length", LEN); [print(n, *l[:3]) for n, l in enumerate(lines, 1)]; print({k: round(v, 1) for k, v in M.items()})
