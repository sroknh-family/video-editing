"""Places every voice line, then makes our own Khmer festival music and the sound effects around them.
Writes voice/voice.wav, voice/beat.wav and voice/timing.js. All music here is original, made from code.

    tools/voxcpm/bin/python projects/2026-12-31-new-year-village/build_audio.py
"""
import json, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample
HERE = Path(__file__).resolve().parent; TAKES = HERE / "drafts/takes"; SR = 48000; rng = np.random.default_rng(12)
script = [l.partition(": ")[::2] for l in filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines())]
PICK = {1: 2, 2: 2, 3: 3, 4: 1, 5: 1, 6: 4, 7: 3, 8: 3, 9: 4, 10: 3, 11: 2, 12: 2, 13: 1, 14: 3, 15: 1, 16: 4, 17: 4, 18: 2, 19: 1, 20: 4, 21: 4, 22: 3, 23: 1, 24: 1, 25: 3, 26: 2, 27: 2, 28: 3, 29: 4, 30: 2, 31: 3, 32: 2, 33: 4}
PICK.update(json.loads((HERE / "picks.json").read_text(), object_hook=lambda d: {int(k): v for k, v in d.items()}) if (HERE / "picks.json").exists() else {})
# silence before each line, in seconds. This is the rhythm of the whole film.
GAP = {1: .25, 2: -.35, 3: 5.4, 4: .45, 5: .3, 6: .2, 7: .3, 8: .35, 9: 7.6, 10: 1.5, 11: .25, 12: 6.2, 13: .75, 14: .55, 15: 2.6, 16: .2, 17: .15, 18: .35, 19: .35, 20: .3, 21: .3, 22: 1.6, 23: -.4, 24: 1.0, 25: 2.0, 26: .5, 27: .15, 28: 8.4, 29: 1.0, 30: .5, 31: .45, 32: .45, 33: 3.3}
TAIL = 2.6
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def low(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def high(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def load(f, rms=.13):
    x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1); x = resample(x, int(len(x) * SR / r)); x = high(x, 80); loud = np.abs(x) > .02 * 1
    x *= rms / (np.sqrt(np.mean(x[loud] ** 2)) + 1e-9); x = np.tanh(x * 1.5) / 1.5; n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
clips, now, lines = {}, 0.0, []
for n, (who, words) in enumerate(script, 1):
    x = load(TAKES / f"{n:02d}-{PICK[n]}.wav")
    if who == "mc": x = band(x, 260, 5200) * 1.35; d = int(.16 * SR); y = np.concatenate([x, np.zeros(3 * d)]); y[d:d + len(x)] += .2 * x; y[2 * d:2 * d + len(x)] += .09 * x; x, m = y, len(x)
    else: m = len(x)
    s = now + GAP[n]; clips[n] = (s, x); now = s + m / SR; lines.append([round(s, 3), round(now, 3), who, words])
LEN = round(now + TAIL, 2); N = int(LEN * SR); L = [None] + lines; S = lambda n: L[n][0]; E = lambda n: L[n][1]; at = lambda n, p: S(n) + (E(n) - S(n)) * p
voice = np.zeros((N, 2)); level = {}
PAN = {"songha": -.08, "hour": .10, "mae": .14, "teacher": .08, "grandma": -.05, "kid": .2, "mc": 0}
for n, (s, x) in clips.items():
    i, p, who = int(s * SR), PAN[script[n - 1][0]], script[n - 1][0]; x = x[:N - i]; voice[i:i + len(x), 0] += x * (1 - p); voice[i:i + len(x), 1] += x * (1 + p); level.setdefault(who, np.zeros(N))[i:i + len(x)] += x
M = dict(freeze=E(2) + .15, card=E(2) + 1.35, home=E(2) + 2.45, glitch=at(4, .52), ride=E(8) + .25, river=E(8) + 3.6, gate=S(9) - .55, plaza=E(9) + .1, dance=E(11) + .1, pots=S(12) - 1.6, bonk=S(13) - .22, laugh=E(14) + .05, teacher=S(15) - 1.35, pitch=S(18) - .1, app=S(19) - .15, count=S(22) - 1.1, press=S(24) - .42, boom=at(24, .36), party=E(27) + .1, morning=S(28) - 3.0, buffalo=S(29) - .75, moo=E(32) + .35, end=S(33) - .75, length=LEN)

# ---------- instruments ----------
T = lambda s: np.arange(int(SR * s)) / SR; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
music, fx = np.zeros((N, 2)), np.zeros((N, 2))
def put(tr, when, x, vol=1, pan=0):
    i = int(when * SR)
    if i < 0: x = x[-i:]; i = 0
    k = min(len(x), N - i)
    if k > 0: tr[i:i + k, 0] += x[:k] * vol * (1 - pan); tr[i:i + k, 1] += x[:k] * vol * (1 + pan)
cache = {}
def memo(f):
    def g(*a):
        if (f, a) not in cache: cache[(f, a)] = f(*a)
        return cache[(f, a)]
    return g
@memo
def roneat(n, hard=1.0):                                # wooden xylophone
    x = T(.55); f = hz(n); y = np.sin(2 * np.pi * f * x) * np.exp(-x * 9) + .42 * np.sin(2 * np.pi * f * 3.94 * x) * np.exp(-x * 26) + .16 * np.sin(2 * np.pi * f * 9.1 * x) * np.exp(-x * 60); k = rng.standard_normal(len(x)) * np.exp(-x * 260) * .35 * hard; return (y + low(k, 5000)) * np.minimum(1, x / .001)
@memo
def kong(n):                                            # small gongs in a ring
    x = T(1.7); f = hz(n); return sum(a * np.sin(2 * np.pi * f * r * x + p) * np.exp(-x * d) for r, a, d, p in ((1, 1, 2.6, 0), (1.006, .5, 2.9, 1), (2.03, .38, 4.5, 0), (2.74, .26, 6, 2), (4.1, .12, 11, 0))) * np.minimum(1, x / .003) * .6
@memo
def chhing(open_):                                      # hand cymbals: open "chhing", closed "chhap"
    x = T(.9 if open_ else .09); return sum(np.sin(2 * np.pi * f * x + i) * np.exp(-x * (5 + i) if open_ else -x * 55) for i, f in enumerate((3130, 3170, 5240, 7480, 9410))) * .2 * np.minimum(1, x / .0006)
@memo
def skor(f, decay, slap):                               # drums
    x = T(.6); y = np.sin(2 * np.pi * (f * x + f * .055 * (1 - np.exp(-x * 34)) * .7)) * np.exp(-x * decay); k = band(rng.standard_normal(len(x)), 900, 5200) * np.exp(-x * 70) * slap; return (y + k) * np.minimum(1, x / .0008)
thom, tock, ting = lambda: skor(72, 7, .35), lambda: skor(168, 15, .8), lambda: skor(310, 24, 1.1)
def tro(notes, step, glide=.05, bright=2600):           # two-string fiddle, notes slide into each other
    tot = sum(d for _, d in notes) * step; x = T(tot + .25); f = np.zeros(len(x)); env = np.zeros(len(x)); t = 0; last = None
    for n, d in notes:
        i, j = int(t * SR), min(len(x), int((t + d * step) * SR))
        if n is not None:
            g = int(glide * SR); f[i:j] = hz(n)
            if last: k = min(g, j - i); f[i:i + k] = hz(last) + (hz(n) - hz(last)) * (.5 - .5 * np.cos(np.pi * np.arange(k) / g))
            q = np.arange(j - i) / SR; env[i:j] = np.minimum(1, q / .045) * np.minimum(1, (d * step - q) / .05).clip(0) * (.82 + .18 * np.exp(-q * 3)); last = n
        else: f[i:j] = hz(last or 69)
        t += d * step
    f[f == 0] = hz(last or 69); f *= 1 + .0075 * np.sin(2 * np.pi * 5.6 * x) * np.minimum(1, (x % 1.0) / .3); p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * p) / k ** 1.05 for k in range(1, 13)); y = low(y, bright) + .5 * band(y, 900, 1700); return y * env * .38 + band(rng.standard_normal(len(x)), 2500, 6000) * env * .018
def khloy(notes, step):                                 # bamboo flute
    out = np.zeros(int((sum(d for _, d in notes) * step + .4) * SR)); t = 0
    for n, d in notes:
        if n is not None: x = T(d * step + .06); v = 1 + .006 * np.sin(2 * np.pi * 5 * x) * np.minimum(1, x / .35); p = 2 * np.pi * np.cumsum(hz(n) * v * (1 - .03 * np.exp(-x * 45))) / SR; e = np.minimum(1, x / .05) * np.minimum(1, (x[-1] - x) / .07); y = (np.sin(p) + .22 * np.sin(2 * p) + .06 * np.sin(3 * p) + .07 * band(rng.standard_normal(len(x)), hz(n) * .9, hz(n) * 2.4)) * e; i = int(t * SR); out[i:i + len(y)] += y[:len(out) - i]
        t += d * step
    return out * .5
@memo
def bass(n): x = T(.42); f = hz(n); return (np.sin(2 * np.pi * f * x) + .45 * np.sin(4 * np.pi * f * x) + .15 * np.sin(6 * np.pi * f * x)) * np.exp(-x * 6) * np.minimum(1, x / .004)
@memo
def clap(): x = T(.16); y = band(rng.standard_normal(len(x)), 900, 3200); return y * (np.exp(-x * 40) + .7 * np.exp(-np.abs(x - .012) * 300) + .7 * np.exp(-np.abs(x - .024) * 300))
@memo
def pluck(n): x = T(1.3); f = hz(n); return sum(np.sin(2 * np.pi * f * k * x) / k ** 1.5 * np.exp(-x * (2.2 + k)) for k in range(1, 7)) * np.minimum(1, x / .004)

# ---------- ramvong: 2 bars of 4 beats per phrase, in G, five notes. Our own tune. ----------
G = 67
TUNE = [[(0, 1), (2, 1), (4, 2), (7, 1), (4, 1), (2, 2), (4, 1), (7, 1), (9, 2), (7, 2), (4, 2)], [(9, 1), (12, 1), (9, 2), (7, 1), (9, 1), (7, 2), (4, 1), (2, 1), (4, 2), (0, 4)],
        [(12, 2), (14, 1), (12, 1), (9, 2), (7, 2), (9, 1), (7, 1), (4, 1), (7, 1), (2, 4)], [(4, 1), (7, 1), (9, 1), (12, 1), (9, 1), (7, 1), (4, 2), (2, 1), (4, 1), (2, 1), (-3, 1), (0, 4)]]
ROOT = [[0, 0, 5, 0], [9, 7, 2, 0], [5, 0, 9, 7], [0, 5, 7, 0]]
def ramvong(a, b, bpm=116, vol=1.0, lead="both", drums=1.0, start=0, up=0):
    e = 30 / bpm; k = 0; t = a                         # e = one eighth
    while t < b - .05:
        ph = (start + k) % 4
        def on(j): return t + j * e
        pos = 0
        for n, d in TUNE[ph]:
            if on(pos) < b:
                if lead in ("both", "roneat"):
                    put(music, on(pos), roneat(G + up + n + 12), .17 * vol, -.25); put(music, on(pos), roneat(G + up + n), .15 * vol, -.25)
                    if d >= 2: [put(music, on(pos) + q * e / 2, roneat(G + up + n + (12 if q % 2 else 0), .6), .085 * vol, -.25) for q in range(2, 2 * d)]
            pos += d
        if lead in ("both", "tro") and b - t > e * 4: x = tro([(G + up + n, d) for n, d in TUNE[ph]], e); x = x[:int((b - t) * SR)]; put(music, t, x, .13 * vol, .28)
        for j in range(16):
            if on(j) >= b: break
            put(music, on(j), chhing(j % 4 == 0), (.10 if j % 4 == 0 else .13) * vol * (j % 2 == 0), .12); r = ROOT[ph][j // 4]
            if j % 4 in (0, 3): put(music, on(j), bass(G + up - 24 + r - (12 if r > 6 else 0)), .30 * vol)
            if j % 4 == 2: put(music, on(j), kong(G + up - 12 + r + 4), .055 * vol, .35); put(music, on(j), kong(G + up - 12 + r + 7), .05 * vol, .35)
            if drums:
                hit = "T.tkT.tkT.TktkTk"[j]; v = drums * vol
                if hit == "T": put(music, on(j), thom(), .50 * v)
                if hit == "t": put(music, on(j), tock(), .26 * v, -.12)
                if hit == "k": put(music, on(j), ting(), .17 * v, .18)
                if j % 8 == 4: put(music, on(j), clap(), .20 * v, .05)
                if ph == 3 and j >= 12: put(music, on(j) + e / 2, tock(), .22 * v)
        t += 16 * e; k += 1
def chhayam(a, b, bpm=132, vol=1.0):                    # long-drum parade
    e = 15 / bpm; j = 0
    while a + j * e < b:
        t = a + j * e; h = "T.ktT.k.T.ktTktk"[j % 16]
        if h == "T": put(music, t, thom(), .5 * vol)
        if h == "k": put(music, t, tock(), .3 * vol, -.2)
        if h == "t": put(music, t, ting(), .24 * vol, .2)
        if j % 4 == 0: put(music, t, chhing(j % 8 == 0), .13 * vol, .1)
        if j % 8 == 4: put(music, t, clap(), .17 * vol)
        j += 1
def roll(a, b, v0, v1):
    t = a
    while t < b: u = (t - a) / (b - a); put(music, t, tock(), (v0 + (v1 - v0) * u) * rng.uniform(.8, 1), rng.uniform(-.2, .2)); t += .085 - .03 * u
def sad(a, b, vol=1.0):                                 # slow and lonely, our own tune
    mel = [(76, 3), (74, 1), (72, 2), (69, 2), (72, 1), (74, 1), (76, 2), (71, 4), (69, 3), (71, 1), (72, 2), (67, 2), (69, 4)]; e = .34; x = tro(mel, e, .11, 1900)[:int((b - a) * SR)]; f = int(.02 * SR); x[-f:] *= np.linspace(1, 0, f); put(music, a, x, .30 * vol, .05)
    for i in range(int((b - a) / (e * 1)) + 1):
        ch = [[57, 64, 69, 72], [53, 60, 65, 69], [55, 62, 67, 71], [57, 64, 69, 76]][(i // 8) % 4]; 
        if a + i * e < b: y = pluck(ch[i % 4])[:int((b - a - i * e) * SR)]; put(music, a + i * e, y, .13 * vol, -.15)
def sneaky(a, b, vol=1.0):                              # light comedy under talking
    e = .21; p = [55, None, 62, None, 60, None, 58, 57, 55, None, 50, None, 53, 54, 55, None]; j = 0
    while a + j * e < b:
        n = p[j % 16]
        if n: put(music, a + j * e, roneat(n + 12), .15 * vol, -.1); put(music, a + j * e, bass(n - 12), .12 * vol)
        if j % 4 == 2: put(music, a + j * e, chhing(False), .1 * vol)
        j += 1

# ---------- the score ----------
m = M
roll(0, S(2) + .1, .10, .30); chhayam(0, m["freeze"] - .05, 138, .75); [put(music, at(1, (i + .02) / 4), thom(), .7) for i in range(4)]
sad(m["home"] - .5, m["glitch"]); 
g = music[int((m["glitch"] - .16) * SR):int(m["glitch"] * SR)].copy()         # the song freezes together with the computer
for i in range(7): k = int((m["glitch"] + i * .16) * SR); music[k:k + len(g)] += g * (1 - i * .07)
sneaky(S(5) - .1, E(8), .8)
ramvong(m["ride"], m["river"], 126, 1.05, start=1)
x = khloy([(79, 2), (83, 1), (86, 3), (88, 1), (86, 1), (83, 2), (81, 2), (79, 4)], .27); put(music, m["river"], x[:int((m["gate"] + .5 - m["river"]) * SR)], .30, .2)
for i, n in enumerate([55, 62, 67, 71, 74, 71, 67, 62, 60, 64, 67, 72, 76, 72, 67, 64]):
    if m["river"] + i * .27 < m["gate"]: put(music, m["river"] + i * .27, kong(n), .11, -.2); put(music, m["river"] + i * .27, roneat(n + 12, .4), .07, .2)
roll(m["gate"] - .7, m["gate"], .05, .3)
ramvong(m["gate"], m["pots"], 118, 1.0)
chhayam(m["pots"], m["bonk"] - .9, 124, .75); roll(m["bonk"] - .95, m["bonk"], .1, .34); sneaky(S(14) - .3, E(14), .9); chhayam(m["laugh"] + .1, m["teacher"], 132, .7)
sneaky(m["teacher"], m["pitch"] - .1, .85)
ramvong(m["pitch"], m["count"], 112, .85, lead="roneat", drums=.5, start=2)
roll(m["count"], S(23) + .1, .06, .30); chhayam(m["count"] + .6, S(24) - .85, 144, .8); [put(music, at(22, (i + .02) / 4), thom(), .7) for i in range(4)]
ramvong(m["boom"], m["morning"] - .1, 128, 1.22, start=0, up=2); chhayam(m["boom"], m["morning"] - .1, 128, .55)
x = khloy([(76, 3), (74, 1), (72, 2), (69, 4)], .32); put(music, m["morning"] + 1.0, x, .15, .2)
sneaky(S(28) - .05, m["buffalo"], 1.0); sad(m["buffalo"] + .1, S(30) - .1, .75); sneaky(S(30), S(32) - .15, .7)
ramvong(m["end"], LEN - .55, 118, .95, start=3); put(music, LEN - .62, kong(67), .35); put(music, LEN - .62, kong(74), .25); put(music, LEN - .62, thom(), .7)

# ---------- effects ----------
def sweep(a, b, s): x = T(s); return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (x / s)) / SR) * np.sin(np.pi * x / s)
def noise(s, lo, hi, d=0): x = T(s); y = band(rng.standard_normal(len(x)), lo, hi); return y * (np.exp(-x * d) if d else np.sin(np.pi * x / s) ** 2)
def whoosh(s=.45): return noise(s, 300, 3500) * .8
def ding(f=1568, d=5): x = T(.9); return (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 1.5 * x) * (x > .07)) * np.exp(-x * d) * np.minimum(1, x / .003)
def pop(f=520): x = T(.09); return np.sin(2 * np.pi * (f * x + 2600 * x * x)) * np.exp(-x * 38)
def boom_(): x = T(2.2); return low(rng.standard_normal(len(x)), 220) * np.exp(-x * 2.6) * 3 + noise(2.2, 1500, 9000, 3.4) * .22 + np.sin(2 * np.pi * (46 * x + 3 * (1 - np.exp(-x * 14)))) * np.exp(-x * 4)
def crackle(): x = T(1.4); return high(rng.standard_normal(len(x)) * (rng.random(len(x)) > .9975) * 6, 2500) * np.exp(-x * 1.8)
def bonk(): x = T(.5); return np.sin(2 * np.pi * (330 * x + 5 * (1 - np.exp(-x * 40)))) * np.exp(-x * 13) + .6 * np.sin(2 * np.pi * 742 * x) * np.exp(-x * 20) + noise(.5, 700, 4000, 90) * .8
def scratch(): x = T(.42); return band(rng.standard_normal(len(x)), 500, 5200) * np.abs(np.sin(2 * np.pi * (3 * x + 9 * x * x))) * 1.4 + .3 * np.sin(2 * np.pi * np.cumsum(900 * np.abs(np.sin(2 * np.pi * 3.2 * x)) + 120) / SR)
def engine(s): x = T(s); f = 62 + 26 * np.minimum(1, x / 1.2) + 5 * np.sin(x * 3); p = 2 * np.pi * np.cumsum(f) / SR; return low(np.sign(np.sin(p)) * .5 + np.sin(2 * p) * .4 + rng.standard_normal(len(x)) * .25, 900) * np.minimum(1, x / .25) * np.minimum(1, (s - x) / .5)
def moo(): x = T(1.55); f = 118 + 46 * np.sin(np.pi * np.minimum(1, x / 1.3)) ** .7; p = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(k * p) / k ** .8 for k in range(1, 16)); return (band(y, 180, 620) + .35 * band(y, 900, 1500)) * np.minimum(1, x / .16) * np.minimum(1, (1.55 - x) / .4)
def rooster(): return np.concatenate([(lambda x, f0, f1: band(sum(np.sin(k * 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.sin(np.pi * x / x[-1])) / SR) / k for k in range(1, 10)), 700, 4200) * np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** .5)(T(d), a, b) for d, a, b in ((.16, 480, 640), (.13, 600, 760), (.2, 640, 900), (.75, 620, 980))])
def cheer(kinds, s, n, spread):
    out = np.zeros(int((s + 2) * SR)); files = [f for k in kinds for f in sorted(TAKES.glob(f"crowd-{k:02d}-*.wav"))]
    if not files: return out
    clips_ = [load(f, .1) for f in files]
    for i in range(n): x = clips_[i % len(clips_)]; q = rng.uniform(.84, 1.2); x = np.interp(np.arange(0, len(x) - 1, q), np.arange(len(x)), x); k = int(rng.uniform(0, spread) * SR); x = x[:len(out) - k]; out[k:k + len(x)] += x * rng.uniform(.3, 1)
    return high(out, 180) / max(1, n ** .55)
crowd = low(band(rng.standard_normal(N), 250, 1400), 1100) * (.7 + .3 * np.interp(np.arange(N), np.arange(0, N, SR // 3), rng.random(len(range(0, N, SR // 3)))))     # murmur
for a, b, v in ((0, m["freeze"], .05), (m["gate"], m["count"], .035), (m["count"], m["morning"], .055)): i, j = int(a * SR), int(b * SR); fx[i:j] += (crowd[i:j] * v)[:, None]
crick = np.sin(2 * np.pi * 4300 * np.arange(N) / SR) * (np.sin(2 * np.pi * 27 * np.arange(N) / SR) > .2) * (np.sin(2 * np.pi * 1.1 * np.arange(N) / SR) > .1); i, j = int(m["home"] * SR), int(m["ride"] * SR); fx[i:j] += (crick[i:j] * .006)[:, None]; i, j = int((m["freeze"] + .4) * SR), int(m["card"] * SR); fx[i:j] += (crick[i:j] * .03)[:, None]
C = lambda t, x, v, p=0: put(fx, t, x, v, p)
C(S(2) - .25, whoosh(), .3); C(m["freeze"], scratch(), .35); C(m["card"], whoosh(.6), .4); C(m["card"] + .1, sweep(1400, 200, .5), .12); C(m["glitch"], ding(330, 7), .2); C(m["glitch"] + .3, ding(262, 7), .2)
for n in (5, 6, 7, 8): C(S(n) - .12, whoosh(.22), .12)
C(S(7) - .15, pop(300), .4); C(E(6) - .05, sweep(300, 90, .3), .15); C(m["ride"] - .25, engine(m["river"] - m["ride"] + .5), .20); [C(m["ride"] + d, ding(620, 9), .14) for d in (.5, .72)]
C(m["gate"] - .3, whoosh(.7), .3); C(m["gate"] + .1, cheer((1, 2, 3, 4), 2, 26, .9), .42); C(m["dance"] + .2, cheer((1, 3, 4), 2, 16, 1.4), .32); C(m["dance"] + .1, np.concatenate([load(f) for f in sorted(TAKES.glob("crowd-10-1.wav"))] or [np.zeros(9)]), .5)
C(m["bonk"] - .28, sweep(300, 1100, .26), .22); C(m["bonk"], bonk(), .85); [C(m["bonk"] + .2 + i * .13, ding(2300 + 260 * (i % 3), 12), .06, .3 * (-1) ** i) for i in range(12)]; C(m["laugh"], cheer((5, 6, 7, 8, 9), 2, 22, .7), .5)
D = [m["teacher"] + .1, m["teacher"] + .45, m["teacher"] + .7] + list(np.linspace(S(16), E(17), 24)); [C(t, ding((1568, 1760, 1976)[i % 3], 9), .10, .4 * (-1) ** i) for i, t in enumerate(D)]
C(m["pitch"], whoosh(.5), .35); [C(m["pitch"] + i * .07, ding(f, 5), .1) for i, f in enumerate((784, 988, 1175, 1568))]; [C(at(19, p), pop(420 + 120 * i), .45) for i, p in enumerate((.02, .33, .52))]; C(at(20, .1), whoosh(.4), .3); C(at(20, .32), pop(640), .5); [C(at(20, .42) + i * .06, ding(1568 + 90 * i, 10), .06, rng.uniform(-.6, .6)) for i in range(9)]
C(m["count"], whoosh(.5), .3); C(S(23) - .2, whoosh(.4), .3); C(m["press"], pop(260), .8); C(m["press"] + .04, thom(), .5)
B = [(0, 1), (.32, .6), (.75, .8), (1.3, .7), (1.75, .9), (2.5, .7), (3.2, .8), (4.3, .7), (5.2, .8), (6.3, .8), (7.6, .9), (8.7, .8), (9.9, .9), (11.0, .8), (12.2, 1), (13.0, .8)]
for i, (d, v) in enumerate(B):
    t = m["boom"] + d
    if t < m["morning"] - .4: C(t, boom_(), .34 * v, rng.uniform(-.4, .4)); C(t + .35, crackle(), .3 * v, rng.uniform(-.5, .5)); C(t - .55, sweep(700, 2100, .5), .035)
[C(m["boom"] + .75 + i * .07, ding((1568, 1760, 1976, 2349)[i % 4], 9), .10, rng.uniform(-.8, .8)) for i in range(16)]
C(m["boom"], cheer((1, 2, 3, 4), 4, 60, 2.2), .75); C(m["party"], cheer((1, 2, 3, 4), 4, 34, 2.6), .42); [C(S(26) - .1 + i * .3, ding(1760, 7), .16) for i in range(3)]
C(m["morning"] + .2, rooster(), .22, -.2); [C(m["morning"] + 1.6 + i * .31 + .08 * (i % 3), sweep(2600 + 300 * (i % 3), 3400, .09), .05, .5 * (-1) ** i) for i in range(9)]; [C(S(28) - .5 + i * .17, tock(), .16) for i in range(14)]; C(m["buffalo"] - .02, scratch(), .16); C(m["moo"], moo(), .55); C(E(32) + .1, pop(200), .4); C(m["end"] - .2, whoosh(.6), .4); C(m["end"] + .15, cheer((1, 2, 4), 2, 14, .6), .2)

# ---------- room, mix ----------
ir = rng.standard_normal((int(1.5 * SR), 2)) * np.exp(-np.arange(int(1.5 * SR)) / SR * 4.6)[:, None]; ir = np.stack([low(high(ir[:, c], 250), 5200) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda x, k: x + k * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
music, fx = wet(music, .22), wet(fx, .16); vm = np.abs(voice).mean(1); w = int(.16 * SR); env = np.convolve(vm, np.ones(w) / w, "same"); duck = 1 - .58 * np.clip(env / .035, 0, 1)
bed = np.tanh((music * 1.0 * duck[:, None] + fx * (.35 + .65 * duck)[:, None]) * 1.15) * .82; f = int(.4 * SR); bed[-f:] *= np.linspace(1, 0, f)[:, None]
va = wet(voice, .035); va = np.tanh(va * 2.3) / 1.35
assert np.isfinite(bed).all() and np.abs(bed).max() > .05 and np.isfinite(va).all(), "broken sound"
sf.write(HERE / "voice/voice.wav", np.clip(va, -.98, .98), SR, subtype="PCM_16"); sf.write(HERE / "voice/beat.wav", bed, SR, subtype="PCM_16")
mouth = {}
for who, x in level.items():
    st = SR // 30; r = np.array([np.sqrt(np.mean(x[i:i + st] ** 2)) for i in range(0, N, st)]); top = np.percentile(r[r > .01], 88); mouth[who] = [round(float(v), 2) for v in np.clip(r / top - .10, 0, 1) ** .75]
(HERE / "voice/timing.js").write_text("window.TIMING=" + json.dumps(dict(length=LEN, lines=lines, marks={k: round(v, 3) for k, v in M.items()}, bursts=[round(m["boom"] + d, 2) for d, _ in B], mouth=mouth), ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
page = HERE / "index.html"; h = page.read_text(encoding="utf-8"); h = re.sub(r'(data-duration=")[^"]*', rf"\g<1>{LEN}", h); page.write_text(h, encoding="utf-8")
print("length", LEN, {k: round(v, 2) for k, v in M.items()}); [print(i, *l) for i, l in enumerate(lines, 1)]
