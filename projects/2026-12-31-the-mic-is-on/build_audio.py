"""Places every voice line, then plays our own music and sound effects around them. All music is original and made from code.
Writes voice/voice.wav, voice/beat.wav (music and effects), voice/fx.wav (effects only) and voice/timing.js.

    tools/voxcpm/bin/python projects/2026-12-31-the-mic-is-on/build_audio.py
"""
import json, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample
HERE = Path(__file__).resolve().parent; TAKES = HERE / "drafts/takes"; SR = 48000; rng = np.random.default_rng(12)
script = [l.partition(": ")[::2] for l in filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines())]
SC = json.loads((TAKES / "scores.json").read_text(encoding="utf-8")); PICK = {int(k): v[0][2] for k, v in SC.items()}
if (HERE / "picks.json").exists(): PICK.update({int(k): f"{int(k):02d}-{v}.wav" for k, v in json.loads((HERE / "picks.json").read_text()).items()})
# silence before each line, in seconds: the comic timing of the whole film
GAP = {1: .15, 2: -.25, 3: .45, 4: .75, 5: 1.5, 6: .2, 7: 1.9, 8: .7, 9: .15, 10: 1.7, 11: 2.0, 12: .7, 13: .3, 14: 1.3, 15: 1.7, 16: .2, 17: 2.0, 18: .9, 19: .9, 20: -.25, 21: .9, 22: .7, 23: 2.3, 24: .3, 25: 1.7, 26: 2.7, 27: 1.0, 28: .75, 29: 2.7, 30: 4.6, 31: 1.1, 32: 2.7}
TAIL = 3.4
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
def low(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
def high(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)
def load(f, rms=.13):
    x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1); x = high(resample(x, int(len(x) * SR / r)), 80); loud = np.abs(x) > .02
    x *= rms / (np.sqrt(np.mean(x[loud] ** 2)) + 1e-9); x = np.tanh(x * 1.5) / 1.5; n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
def horn(x, wet=.5):                                    # a voice that comes out of the village loudspeakers
    y = np.tanh(band(x, 420, 3300) * 5) / 3.2; d = int(.17 * SR); z = np.zeros(len(x) + 5 * d); z[:len(x)] += x * .9
    for i, g in enumerate((.8, .26, .13, .06)): z[i * d:i * d + len(x)] += y * g * wet
    return z
clips, now, lines = {}, 0.0, []; HORN = {2: .55, 9: .6, 10: .6, 13: .4, 16: .6, 20: .75, 23: .3, 25: .08, 27: .35, 28: .75, 30: .7}
for n, (who, words) in enumerate(script, 1):
    x = load(TAKES / PICK[n], .145 if who == "nar" else .13); m = len(x)
    if who == "mc": x = horn(band(x, 200, 6000), .45)
    if who == "teacher": x = band(x, 300, 4200) * 1.25
    if n == 25: x = x * 1.25
    if n in HORN: x = horn(x, HORN[n])
    s = now + GAP[n]; clips[n] = (s, x); now = s + m / SR; lines.append([round(s, 3), round(now, 3), who, words])
LEN = round(now + TAIL, 2); N = int(LEN * SR); L = [None] + lines; S = lambda n: L[n][0]; E = lambda n: L[n][1]; at = lambda n, p: S(n) + (E(n) - S(n)) * p
voice = np.zeros((N, 2)); level = {}; PAN = {"songha": -.06, "hour": .12, "mae": .1, "teacher": .16, "grandma": .05}
for n, (s, x) in clips.items():
    i, who = int(s * SR), script[n - 1][0]; p = PAN.get(who, 0); x = x[:N - i]; voice[i:i + len(x), 0] += x * (1 - p); voice[i:i + len(x), 1] += x * (1 + p); k = min(len(x), int((E(n) - S(n)) * SR)); level.setdefault(who, np.zeros(N))[i:i + k] += x[:k]
M = dict(freeze=E(3) + .12, title=S(4) - .1, party=E(4) + .15, micOn=E(6) + .55, left=at(9, .45), left2=at(9, .8), right=at(10, .30), back=at(10, .62), pile=E(10) + .75, grab=E(13) + .15, gone=E(14) + 1.2, rush=E(16) + .1, crash=E(16) + 1.7, stop=E(20) + .1, off=E(22) + .25, dark=E(22) + 1.9, app=S(23), hang=E(24) + .45, lonely=E(24) + .9, hour=S(26) - 1.7, realise=E(27) + .1, back2=E(28) + .1, boom=at(29, .56), fire=at(29, .60), slip=S(30), mae=S(31) - .55, chase=E(31) + .1, end=S(32) - .5, length=LEN)

T = lambda s: np.arange(int(SR * s)) / SR; hz = lambda n: 440 * 2 ** ((n - 69) / 12); music, fx = np.zeros((N, 2)), np.zeros((N, 2))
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
# ---------- instruments ----------
@memo
def string(n, sec=2.2, bright=.5, damp=.996):           # a real plucked string: a short noise that runs round and round
    p = SR / hz(n); k = int(p); b = low(rng.uniform(-1, 1, k + 8), 1500 + 7000 * bright)[8:]; b -= b.mean(); b /= np.abs(b).max() + 1e-9; m = int(sec * SR / k) + 2; out = np.zeros((m, k))
    for i in range(m): out[i] = b; b = damp * (.5 * b + .5 * np.roll(b, 1)) if i % 2 or n > 60 else damp * (.75 * b + .25 * np.roll(b, 1))
    y = out.ravel()[:int(sec * SR)]; x = np.arange(len(y)) / SR; idx = np.arange(len(y)) * (k + .5) / p; y = np.interp(idx, np.arange(len(y)), y); return y * np.minimum(1, x / .002) * np.minimum(1, (sec - x) / .08)
@memo
def piano(n, sec=2.8):
    x = T(sec); f = hz(n); y = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * x + k) / k ** 1.45 * np.exp(-x * (1.0 + .55 * k) * (f / 330) ** .4) for k in range(1, 9)); return (y + .25 * low(rng.standard_normal(len(x)), 900) * np.exp(-x * 60)) * np.minimum(1, x / .004) * np.minimum(1, (sec - x) / .2) * .5
@memo
def organ(n, sec):                                      # the small electric organ of old Khmer dance bands
    x = T(sec); f = hz(n) * (1 + .004 * np.sin(2 * np.pi * 6.2 * x)); p = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(p) + .55 * np.sin(2 * p) + .4 * np.sin(3 * p) + .22 * np.sin(4 * p) + .16 * np.sin(6 * p); return np.tanh(y * .8) * np.minimum(1, x / .006) * np.minimum(1, (sec - x) / .03).clip(0) * .5
def pad(notes, sec):                                    # soft strings
    x = T(sec); y = np.zeros((len(x), 2))
    for n in notes:
        for c, (dt, a) in enumerate(((-.05, 0), (.06, 1), (.0, .5))): p = 2 * np.pi * hz(n + dt) * x + 1.1 * np.sin(2 * np.pi * (.21 + .07 * c) * x + n); s = low(sum(np.sin(k * p) / k for k in range(1, 8)), 1500); y[:, 0] += s * (1 - a); y[:, 1] += s * a
    return y * (np.minimum(1, x / .5) * np.minimum(1, (sec - x) / .5))[:, None] / len(notes) * .5
@memo
def roneat(n, hard=1.0): x = T(.6); f = hz(n); y = np.sin(2 * np.pi * f * x) * np.exp(-x * 8) + .42 * np.sin(2 * np.pi * f * 3.94 * x) * np.exp(-x * 26) + .16 * np.sin(2 * np.pi * f * 9.1 * x) * np.exp(-x * 60); return (y + low(rng.standard_normal(len(x)), 5000) * np.exp(-x * 260) * .35 * hard) * np.minimum(1, x / .001)
@memo
def chhing(o): x = T(.9 if o else .09); return sum(np.sin(2 * np.pi * f * x + i) * np.exp(-x * (5 + i) if o else -x * 55) for i, f in enumerate((3130, 3170, 5240, 7480, 9410))) * .2 * np.minimum(1, x / .0006)
@memo
def skor(f, d, slap): x = T(.6); return (np.sin(2 * np.pi * (f * x + f * .04 * (1 - np.exp(-x * 34)))) * np.exp(-x * d) + band(rng.standard_normal(len(x)), 900, 5200) * np.exp(-x * 70) * slap) * np.minimum(1, x / .0008)
thom, tock, ting = lambda: skor(72, 8, .3), lambda: skor(168, 15, .8), lambda: skor(310, 24, 1.1)
@memo
def kick(): x = T(.35); return np.sin(2 * np.pi * (48 * x + 5.5 * (1 - np.exp(-x * 30)))) * np.exp(-x * 11) + .2 * high(rng.standard_normal(len(x)), 2500) * np.exp(-x * 300)
@memo
def snare(soft): x = T(.3); return (.5 * np.sin(2 * np.pi * 190 * x) * np.exp(-x * 26) + band(rng.standard_normal(len(x)), 1400, 9000) * np.exp(-x * (13 if soft else 20)) * .8) * np.minimum(1, x / .001)
@memo
def hat(o): x = T(.22 if o else .06); return high(rng.standard_normal(len(x)), 7000) * np.exp(-x * (16 if o else 70)) * .5
@memo
def bass(n, sec=.5): x = T(sec); p = 2 * np.pi * hz(n) * x; return low(np.sin(p) + .5 * np.sin(2 * p) + .25 * np.sin(3 * p) + .1 * np.sin(4 * p), 900) * np.exp(-x * 2.6) * np.minimum(1, x / .006) * np.minimum(1, (sec - x) / .04)
def tro(notes, step, glide=.06, bright=2400):            # two-string fiddle
    tot = sum(d for _, d in notes) * step; x = T(tot + .25); f = np.zeros(len(x)); env = np.zeros(len(x)); t = 0; last = None; vib = np.zeros(len(x))
    for n, d in notes:
        i, j = int(t * SR), min(len(x), int((t + d * step) * SR))
        if n is not None:
            f[i:j] = hz(n); q = np.arange(j - i) / SR
            if last: k = min(int(glide * SR), j - i); f[i:i + k] = hz(last) + (hz(n) - hz(last)) * (.5 - .5 * np.cos(np.pi * np.arange(k) / k))
            env[i:j] = (.55 + .45 * np.minimum(1, q / .16) if last else np.minimum(1, q / .09)) * np.minimum(1, (d * step - q) / .035 + .45); vib[i:j] = np.minimum(1, (q / .45) ** 2); last = n
        else: f[i:j] = hz(last or 69); last = None
        t += d * step
    f[f == 0] = hz(last or 69); env = low(env, 18); f *= 1 + .0085 * np.sin(2 * np.pi * 5.4 * x) * vib; p = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(k * p + .3 * k) / k ** 1.12 for k in range(1, 13)); y = low(y, bright) + .45 * band(y, 850, 1600); return (y + band(rng.standard_normal(len(x)), 2500, 6000) * .04) * env * .36

# ---------- one tune, played two ways ----------
G = 67; TUNE = [[(7, 3), (9, 1), (12, 2), (9, 2), (7, 2), (4, 2), (2, 4)], [(4, 3), (2, 1), (4, 2), (7, 2), (9, 6), (None, 2)], [(12, 3), (14, 1), (16, 2), (14, 2), (12, 2), (9, 2), (7, 4)], [(9, 2), (7, 2), (4, 2), (2, 2), (0, 6), (None, 2)]]
CH = [[(0, "M"), (7, "M")], [(9, "m"), (5, "M")], [(9, "m"), (5, "M")], [(7, "M"), (0, "M")]]
def tones(r, q): r = r - 12 if r > 5 else r; return [r, r + (4 if q == "M" else 3), r + 7]
def cut(x, sec): x = x[:int(sec * SR)].copy(); f = min(len(x), int(.02 * SR)); x[len(x) - f:] = (x[len(x) - f:].T * np.linspace(1, 0, f)).T; return x
def dance(a, b, bpm=122, vol=1.0, start=0, up=0, big=False):          # village band: organ, guitar, bass, drums, hand cymbals, fiddle
    e = 30 / bpm; k = 0; t = a
    while t < b - .05:
        ph = (start + k) % 4; on = lambda j: t + j * e; pos = 0; lead = (k // 4) % 2
        for n, d in TUNE[ph]:
            if n is not None:
                for q in range(0, d, 2 if d > 2 else d):       # long notes are struck again: it makes people dance
                    w = min(d - q, 2) * e
                    if on(pos + q) < b:
                        if big or lead == 0: put(music, on(pos + q), organ(G + up + n, round(w * .82, 3)), .105 * vol, -.2)
                        put(music, on(pos + q), roneat(G + up + n + 12), .13 * vol, .3); put(music, on(pos + q) + e, roneat(G + up + n), .07 * vol * (w > e * 1.5), .3)
            pos += d
        if (big or lead == 1) and b - t > e * 4: put(music, t, cut(tro([(None if n is None else G + up + n, d) for n, d in TUNE[ph]], e), b - t), .17 * vol, .15)
        for j in range(16):
            if on(j) >= b: break
            r, q = CH[ph][j // 8]; c = tones(r, q); u = on(j)
            if j % 8 in (0, 3, 6): put(music, u, bass(G + up - 24 + c[0] + (0 if j % 8 < 6 else 7), .34), .34 * vol)
            if j % 2: [put(music, u, cut(string(G + up - 12 + n, 1.0, .8), e * .55), .10 * vol, -.35) for n in c]         # guitar on the off beat
            if j % 8 in (0, 5): put(music, u, kick(), .55 * vol)
            if j % 4 == 2: put(music, u, snare(False), .20 * vol, .05)
            put(music, u, hat(j % 4 == 3), .10 * vol, .25); 
            if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .11 * vol, -.1)
            h = "T.tk.tT.T.tkTktk"[j]
            if h == "T": put(music, u, thom(), .24 * vol, .1)
            if h in "tk": put(music, u, tock() if h == "t" else ting(), .16 * vol, -.25 if h == "t" else .3)
            if ph == 3 and j > 11: put(music, u + e / 2, tock(), .17 * vol, .2)
        t += 16 * e; k += 1
def ballad(a, b, bpm=78, vol=1.0, start=0, drums=True, lead=True):     # the same tune, slow and lonely
    e = 30 / bpm; k = 0; t = a
    while t < b - .1:
        ph = (start + k) % 4
        if lead: put(music, t, cut(tro([(None if n is None else G - 12 + n + (0 if n > 3 else 0), d) for n, d in TUNE[ph]], e, .13, 1900), b - t), .27 * vol, .08)
        for h in range(2):
            r, q = CH[ph][h]; r, q = {0: (9, "m"), 7: (5, "M")}.get(r, (r, q)) if ph == 0 else (r, q); c = tones(r, q); u = t + h * 8 * e
            if u >= b: break
            put(music, u, cut(pad([G - 12 + n for n in c] + [G + c[0]], 8 * e + .5), b - u + .4), .17 * vol); put(music, u, cut(bass(G - 24 + c[0], round(6 * e, 3)), b - u + .3), .30 * vol)
            for j, n in enumerate((c[0] - 12, c[2] - 12, c[0], c[1], c[2], c[1], c[0], c[2] - 12)):
                if u + j * e < b: put(music, u + j * e, cut(string(G + n, 2.2, .45), b - u - j * e + .5), .21 * vol, -.25)
            for j in (0, 4): 
                if u + j * e < b: [put(music, u + j * e + .012 * i, cut(piano(G + n), b - u - j * e + .5), .10 * vol, .22) for i, n in enumerate(c)]
            if drums:
                for j in range(8):
                    if u + j * e < b: put(music, u + j * e, hat(False), .05 * vol, .2); (j in (0, 5)) and put(music, u + j * e, kick(), .34 * vol); (j == 4) and put(music, u + j * e, snare(True), .13 * vol)
        t += 16 * e; k += 1
def sneak(a, b, vol=1.0):                               # quiet and curious, under the talking
    e = 60 / 122 / 2; p = [0, None, 7, None, 4, None, 7, 9, 0, None, 7, None, 2, 4, 2, None]; j = 0
    while a + j * e < b:
        u, n = a + j * e, p[j % 16]
        if n is not None: put(music, u, cut(string(G - 12 + n, 1.0, .5), .32), .24 * vol, -.15); put(music, u, roneat(G + n), .09 * vol, .25)
        if j % 8 == 0: put(music, u, bass(G - 24, .4), .28 * vol)
        if j % 8 == 4: put(music, u, bass(G - 17, .4), .24 * vol); put(music, u, snare(False), .07 * vol)
        if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .07 * vol)
        j += 1
def roll(a, b, v0, v1):
    t = a
    while t < b: u = (t - a) / (b - a); put(music, t, tock(), (v0 + (v1 - v0) * u) * rng.uniform(.8, 1), rng.uniform(-.2, .2)); t += .085 - .03 * u
m = M
# ---------- the score ----------
roll(0, S(2) + .05, .14, .34); [put(music, at(1, i / 3 + .02), thom(), .6) for i in range(3)]
dance(m["party"], m["micOn"] - .1, vol=.95); sneak(m["micOn"] + .7, m["left"] - .1, .9)
dance(m["left"], m["pile"], vol=.8, start=2); sneak(S(11) - .1, m["grab"] - .1); dance(m["grab"], m["gone"], 138, .65, start=2); sneak(m["gone"] + .2, m["rush"] - .05)
dance(m["rush"], m["crash"], 150, .85, start=2, big=True); sneak(E(17) + .2, S(19) - .35)
roll(S(19) - .2, S(20) + .05, .16, .36); [put(music, at(19, i / 3 + .02), thom(), .65) for i in range(3)]
ballad(S(21) - .2, m["dark"] - .1, 78, .75, 0, False); sneak(S(23) - .3, m["hang"], .85); ballad(E(25) + .15, S(27) - .1, 78, 1.1, 0)
roll(m["back2"] + .4, m["boom"], .10, .36); [put(music, at(29, i * .2 + .02), thom(), .65) for i in range(3)]
dance(m["boom"], S(30) - .3, 126, 1.05, 2, 2, True); put(music, S(30) - .2, string(G + 2, 2.2, .5), .25); put(music, S(30), string(G - 5, 2.2, .5), .25)
dance(m["chase"], m["end"] + .1, 150, .8, 2, 2, True); ballad(m["end"] + .1, LEN - .2, 88, .9, 2, True)
fade = np.ones(N); q = int(1.4 * SR); fade[-q:] = np.linspace(1, 0, q); music *= fade[:, None]

# ---------- sound effects ----------
noise = lambda s: rng.standard_normal(int(s * SR))
def whoosh(s, lo=300, hi=2600): x = T(s); return band(noise(s)[:len(x)], lo, hi) * np.sin(np.pi * x / s) ** 2
def pop(f=520): x = T(.12); return np.sin(2 * np.pi * (f * x + 380 * x * x * 6)) * np.exp(-x * 34)
def click(): x = T(.05); return high(noise(.05)[:len(x)], 1800) * np.exp(-x * 180)
def boom(): x = T(2.2); return np.sin(2 * np.pi * (44 * x + 6 * (1 - np.exp(-x * 14)))) * np.exp(-x * 3) * 1.1 + low(noise(2.2)[:len(x)], 700) * np.exp(-x * 3.4) * .8
def crackle(): x = T(1.6); y = np.zeros(len(x)); [y.__setitem__(slice(i, i + 200), rng.uniform(-1, 1, 200) * np.exp(-np.arange(200) / 40)) for i in rng.integers(0, len(x) - 300, 90)]; return high(y, 1800) * np.exp(-x * 1.6)
def squeal(): x = T(1.25); f = 1350 + 500 * np.minimum(1, x / .5); y = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .6 * np.sin(2 * np.pi * np.cumsum(f * 1.52) / SR)); return y * np.minimum(1, (x / .45) ** 2) * np.minimum(1, (1.25 - x) / .12)
def ping(n): x = T(.8); f = hz(n); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7) * np.minimum(1, x / .002)
def clang(): x = T(1.1); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, d in ((410, 6), (1130, 8), (1710, 11), (2860, 15))) * .4
def scratch(): x = T(.45); return band(noise(.45)[:len(x)], 500, 4500) * np.abs(np.sin(2 * np.pi * (3 * x + 9 * x * x))) * np.minimum(1, (.45 - x) / .05)
def clunk(): x = T(.35); return np.sin(2 * np.pi * 92 * x) * np.exp(-x * 18) + .5 * band(noise(.35)[:len(x)], 600, 3000) * np.exp(-x * 60)
def steps(a, b, rate, vol):
    t = a
    while t < b: x = T(.09); put(fx, t, band(noise(.09)[:len(x)], 180, 1500) * np.exp(-x * 45), vol * rng.uniform(.5, 1), rng.uniform(-.5, .5)); t += rng.uniform(.4, 1.6) / rate
C = {}
for f in sorted(TAKES.glob("crowd-*.wav")): C.setdefault(int(f.stem.split("-")[1]), []).append(load(f, .1))
def crowd(when, who, vol, spread=.3, n=8, pitch=(.86, 1.18)):          # many people from a few voices
    for i in range(n):
        x = C[who[i % len(who)]][(i // len(who)) % len(C[who[i % len(who)]])]; r = rng.uniform(*pitch); x = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x); put(fx, when + rng.uniform(0, spread), x, vol * rng.uniform(.6, 1), rng.uniform(-.7, .7))
def hum(a, b, vol):                                     # people talking far away
    x = T(b - a); y = sum(band(noise(b - a)[:len(x)], f, f * 1.5) * (.6 + .4 * np.sin(2 * np.pi * r * x + f)) for f, r in ((260, 2.1), (520, 3.3), (900, 2.7), (1500, 4.1))); put(fx, a, y * np.minimum(1, x / .4) * np.minimum(1, (b - a - x) / .5), vol)
def crickets(a, b, vol):
    x = T(b - a); y = np.zeros(len(x)); 
    for f, r, p in ((4300, 2.3, 0), (4750, 1.7, 1), (3900, 2.9, 2)): y += np.sin(2 * np.pi * f * x) * (np.sin(2 * np.pi * 31 * x) > 0) * np.clip(np.sin(2 * np.pi * r * x / 2 + p) * 3 - 1.2, 0, 1)
    put(fx, a, low(y, 6500) * np.minimum(1, x / .8) * np.minimum(1, (b - a - x) / .3), vol)
hum(0, S(2), .10); crowd(.1, [1, 7], .16, .8, 8); crowd(S(3) - .25, [14, 10, 4], .20, .4, 6); put(fx, m["freeze"], scratch(), .5); put(fx, m["title"], pop(), .3)
hum(m["party"], m["micOn"], .07); crowd(m["party"] + .1, [1, 7, 6], .16, .9, 9); put(fx, S(6) - .1, ping(79), .16); put(fx, S(6) + .12, ping(84), .16)
put(fx, m["micOn"], click(), .7); put(fx, m["micOn"] + .02, clunk(), .3); put(fx, m["micOn"] + .12, squeal(), .11); crowd(m["micOn"] + .6, [4, 14], .12, .4, 5)
for k in ("left", "left2", "right", "back"): put(fx, m[k] + .15, whoosh(.55), .30); steps(m[k] + .15, m[k] + 1.0, 34, .5)
steps(m["back"] + .6, m["pile"], 40, .5); [put(fx, m["pile"] + i * .11, clunk(), .5 - .05 * i) for i in range(5)]; crowd(m["pile"], [4, 5, 10], .22, .5, 9)
put(fx, m["grab"], whoosh(.4), .5); put(fx, m["grab"] + .3, clunk(), .5); steps(m["grab"] + .5, m["gone"], 14, .5)
steps(m["rush"], m["crash"] + .2, 60, .75); crowd(m["rush"], [1, 2, 7, 3], .2, 1.3, 16); put(fx, m["crash"], boom(), .35); put(fx, m["crash"] + .1, clang(), .3); crowd(m["crash"], [4, 5], .16, .4, 5)
hum(S(19) - .4, S(20), .10); crowd(S(19), [1, 7], .12, .8, 7); put(fx, m["stop"], scratch(), .45); crowd(m["stop"] + .25, [11, 12, 13], .21, .55, 8, (.92, 1.1))
[put(fx, m["off"] + .25 + i * .33, clunk(), .5) for i in range(5)]; steps(m["off"], m["dark"], 16, .35); crowd(m["off"], [10, 4], .10, 1.0, 5)
[put(fx, at(23, .62) + i * .09, ping(79 + [0, 4, 7, 12, 16][i % 5]), .09, (-.5, .5, -.2, .3, 0)[i % 5]) for i in range(10)]; put(fx, at(23, .5), pop(420), .25); put(fx, m["hang"], pop(300), .25)
crickets(m["dark"], S(28), .022); put(fx, m["hour"], whoosh(.5, 800, 5000), .25); put(fx, m["realise"], thom(), 1.1); put(fx, m["realise"] + .02, ping(48), .2)
steps(m["back2"], S(29) - .1, 70, .8); [put(fx, m["back2"] + .3 + i * .2, clunk(), .35) for i in range(6)]; crowd(m["back2"] + .5, [1, 3, 2], .18, 1.6, 14)
crowd(m["boom"] - .1, [1, 2, 7, 6, 8, 9], .24, 1.6, 26); [put(fx, m["fire"] + d, boom(), v, p) for d, v, p in ((0, .55, 0), (.55, .32, -.4), (1.1, .4, .4), (1.7, .3, -.2), (2.4, .4, .2), (3.2, .3, 0))]; [put(fx, m["fire"] + d + .12, crackle(), .3, p) for d, p in ((0, 0), (.55, -.4), (1.1, .4), (1.7, -.2), (2.4, .2), (3.2, 0))]
put(fx, at(30, .95), squeal() * .5, .08); crowd(E(30) + .15, [14, 4], .15, .3, 6); put(fx, m["mae"], thom(), 1.0); put(fx, m["mae"] + .1, clang(), .3); steps(m["chase"], m["end"], 22, .55); crowd(m["chase"] + .2, [6, 7, 8, 9], .2, 1.4, 14); put(fx, m["chase"] + 1.3, clang(), .4); put(fx, m["end"], whoosh(.7), .4); put(fx, m["end"] + .5, ping(79), .12); put(fx, m["end"] + .62, ping(86), .12)
def room(x, sec, wet): n = int(sec * SR); ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 5.5 / sec)[:, None]; ir = low(high(ir, 250), 5200); ir /= np.sqrt((ir ** 2).sum(0)); return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
music = room(music, 1.9, .24); fx = room(fx, 1.1, .16)
talk = np.abs(voice).max(1); env = low(np.convolve(talk, np.ones(2400) / 2400, "same"), 5); duck = 1 - .76 * np.clip(env / .035, 0, 1); music *= duck[:, None]; fx *= (1 - .6 * np.clip(env / .035, 0, 1))[:, None]
out = lambda x: np.tanh(x * 1.1) / 1.1; mus = out(music * .95 + fx * .9); fxo = out(fx * .9); voice = np.tanh(voice * 1.45) / 1.3
assert np.isfinite(mus).all() and np.isfinite(voice).all() and np.sqrt((mus ** 2).mean()) > .01 and np.sqrt((voice ** 2).mean()) > .01, "broken or silent sound"
sf.write(HERE / "voice/voice.wav", voice, SR); sf.write(HERE / "voice/beat.wav", mus, SR); sf.write(HERE / "voice/fx.wav", fxo, SR)
mouth = {w: [round(float(v), 2) for v in np.clip(np.sqrt(np.add.reduceat(x ** 2, np.arange(0, N, SR // 30)) / (SR // 30)) / .16, 0, 1)] for w, x in level.items()}
(HERE / "voice/timing.js").write_text("window.TIMING=" + json.dumps(dict(lines=lines, marks={k: round(v, 3) for k, v in M.items()}, mouth=mouth), ensure_ascii=False) + ";\n", encoding="utf-8")
h = HERE / "index.html"
if h.exists(): h.write_text(re.sub(r'data-duration="[\d.]+"', f'data-duration="{LEN}"', h.read_text(encoding="utf-8")), encoding="utf-8")
print("length", LEN); [print(i, *l) for i, l in enumerate(lines, 1)]; print(json.dumps({k: round(v, 2) for k, v in M.items()}))
