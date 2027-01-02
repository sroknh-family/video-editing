"""Makes the sound of a story: puts the voices in order, writes new music for it, adds sound effects.

Started by tools/story.py. All music and effects are made here from numbers, so nothing is copied.
    tools/voxcpm/bin/python projects/_story-kit/sound.py PROJECT
"""
import json, re, sys, zlib
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample

P = Path(sys.argv[1]).resolve(); OUT = P / "build/sound"; OUT.mkdir(parents=True, exist_ok=True)
story = json.loads((P / "build/story.json").read_text(encoding="utf-8")); SR = 48000; seed = zlib.crc32(story["title"].encode()); rng = np.random.default_rng(seed)
band = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
low = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
high = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)

def load(f, rms=.135):
    x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1); x = high(resample(x, int(len(x) * SR / r)), 80); loud = np.abs(x) > .02
    x = np.tanh(x * rms / (np.sqrt(np.mean(x[loud] ** 2)) + 1e-9) * 1.5) / 1.5; n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x

# ---------- time of every line and action ----------
SEC = {"walk_in": 1.9, "run_in": 1.2, "walk_out": 1.9, "run_out": 1.3, "faint": 1.7, "fall": 1.7, "bow": 1.5, "dance": 2.4, "steav": 2.6, "cook": 2.0, "spill": 1.6, "jump": 1.1}
LEAD = {"walk_in": .9, "run_in": .6, "come_close": .5}
for i, sc in enumerate(story["scenes"]):      # "sec" on a scene: its moments without words are stretched until the scene has exactly this length
    if sc.get("sec") and not any(b.get("say") for b in sc["beats"]):
        fixed = (.55 if i == 0 else .40) + (.5 if any(c.get("enter") for c in sc["cast"]) else 0) + sum(b.get("wait", 0) for b in sc["beats"]) + .16 * (len(sc["beats"]) - 1) + sc.get("hold", .35); have = sum(b.get("sec", 1.3) for b in sc["beats"])
        assert sc["sec"] > fixed + .4 * len(sc["beats"]), f"scene {i + 1}: sec is too short"
        for b in sc["beats"]: b["sec"] = b.get("sec", 1.3) * (sc["sec"] - fixed) / have
_added_file = Path(__file__).resolve().parent / "added-places.json"
ROOMS = set(re.findall(r"(\w+): \{[^{}]*?room: true", (Path(__file__).resolve().parent / "places.js").read_text(encoding="utf-8"))) | {k for k, v in (json.loads(_added_file.read_text(encoding="utf-8")) if _added_file.exists() else {}).items() if v.get("room")}
def travel(i, sc):      # seconds of flying over the village before this scene. "travel": false or a number on a scene changes it
    if "travel" in sc: return float(sc["travel"] or 0)
    if story.get("song") or any(s.get("sec") for s in story["scenes"]) or sc["place"] in ROOMS: return 0
    if i == 0: return 3.2
    b = story["scenes"][i - 1]["place"]; return 0 if b == sc["place"] else 2.0 if b in ROOMS else 3.0
now = 0.0; n = 0; spoken = []
for i, sc in enumerate(story["scenes"]):
    sc["travel"] = travel(i, sc); now += sc["travel"]
    sc["start"] = round(now, 3); now += .55 if i == 0 else .40
    if any(c.get("enter") for c in sc["cast"]): now += .5
    for j, b in enumerate(sc["beats"]):
        b["n"] = n; n += 1; acts = list((b.get("acts") or {}).values()); now += b.get("wait", 0) + (.16 if j else 0)
        if b.get("say"):
            x = load(P / b["take"], .145 if b["who"] == "nar" else .135); b["start"] = round(now, 3); lead = max([LEAD.get(a, 0) for a in acts] + [0]) if not j or b["who"] in (b.get("acts") or {}) else 0
            b["start"] = round(now + lead, 3); now = b["start"] + len(x) / SR; spoken.append((b, x))
        else: b["start"] = round(now, 3); now += b.get("sec") or (7.0 if b.get("rally") else 2.6 if b.get("replay") else 0) or max([SEC.get(a, 1.3) for a in acts] + [1.3 if b.get("card") or acts else 1.0])
        if b.get("rally"): now = max(now, b["start"] + 4.6)      # a rally needs time for at least three hits
        b["end"] = round(now, 3)
    now += sc.get("hold", .35); sc["end"] = round(now, 3)
story["endAt"] = round(now, 3); LEN = story["length"] = round(now + 4.0, 2); N = int(LEN * SR)

voice = np.zeros((N, 2)); level = {}
for b, x in spoken:
    i = int(b["start"] * SR); k = min(len(x), N - i); sc = next(s for s in story["scenes"] if b in s["beats"]); who = [c["who"] for c in sc["cast"]]; p = 0 if b["who"] not in who or len(who) < 2 else (who.index(b["who"]) / (len(who) - 1) - .5) * .26
    voice[i:i + k, 0] += x[:k] * (1 - p); voice[i:i + k, 1] += x[:k] * (1 + p); level.setdefault(b["who"], np.zeros(N))[i:i + k] += x[:k]
music, fx = np.zeros((N, 2)), np.zeros((N, 2))

# ---------- instruments ----------
T = lambda s: np.arange(int(SR * s)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)

def put(tr, when, x, vol=1, pan=0):
    i = int(when * SR)
    if i < 0: x = x[-i:]; i = 0
    k = min(len(x), len(tr) - i)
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


# ---------- a new tune for every story, in a Khmer five-note scale ----------
G = 65 + seed % 6; STEP = [-5, -3, 0, 2, 4, 7, 9, 12, 14]; BEATS = [(2, 2, 3, 1, 2, 2, 4), (2, 2, 2, 2, 6, 2), (3, 1, 2, 2, 4, 4), (4, 2, 2, 3, 1, 4), (2, 2, 4, 2, 2, 4)]
def phrase(a, z):
    b = BEATS[rng.integers(len(BEATS))]; p = a; out = []
    for i, d in enumerate(b): out.append((STEP[p], d)); p = int(np.clip(p + rng.choice([-2, -1, -1, 1, 1, 2]), 1, 8)); p = z if i == len(b) - 2 else p
    return out
TUNE = [phrase(2, 4), phrase(5, 2), phrase(6, 5), phrase(5, 2)]; CH = [[(0, "M"), (7, "M")], [(9, "m"), (0, "M")], [(5, "M"), (9, "m")], [(7, "M"), (0, "M")]]
SNEAK = [0, None] + [None if rng.random() < .38 else int(rng.choice([0, 2, 4, 7, 9])) for _ in range(14)]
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

def sneak(a, b, bpm=122, vol=1.0):
    e = 30 / bpm; p = SNEAK; j = 0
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


def tense(a, b):
    t = a; k = 0
    while t < b - .1:
        d = min(4.2, b - t + .4); put(music, t, cut(pad([G - 24, G - 17, G - 12 + (3 if k % 2 else 1)], d), min(d, b - t + .3)), .30)
        for q in np.arange(0, min(4, b - t), 1.0): put(music, t + q, thom(), .30); put(music, t + q + .24, thom(), .18)
        for q in (1.5, 3.25):
            if t + q < b: put(music, t + q, cut(string(G + 12 + int(rng.choice([0, 1, 3])), 1.4, .6), 1.2), .10, rng.uniform(-.4, .4))
        t += 4; k += 1
def comedy(a, b, bpm=136, vol=1.0, start=0):
    """Bouncy cartoon slapstick + punchy Khmer 3-Cha / Steav remix bass groove!"""
    e = 30 / bpm; k = 0; t = a
    # Quirky comic pizzicato/xylophone riff + heavy upbeat 3-cha kick-clap-bass drop
    RIFF = [0, 4, 7, 12, 11, 12, 9, None, 7, 9, 7, 4, 2, 0, 4, None]
    while t < b - .05:
        ph = (start + k) % 4; on = lambda j: t + j * e; drop = (k % 2 == 1)
        for j in range(16):
            u = on(j)
            if u >= b: break
            r, q = CH[ph][j // 8]; c = tones(r, q)
            # Punchy 3-cha / comedy bass bounce (oom-pah-pah-boom!)
            if j % 4 == 0: put(music, u, kick(), (.68 if drop else .46) * vol); put(music, u, bass(G - 24 + c[0], .24), .42 * vol)
            elif j % 4 == 2: put(music, u, snare(False), (.28 if drop else .18) * vol, .06); put(music, u, bass(G - 17 + c[0], .20), .30 * vol)
            if drop and j % 8 in (3, 6): put(music, u, kick(), .48 * vol)
            if j % 2 == 1: put(music, u, hat(j % 4 == 3), .12 * vol, .28)
            # Cheeky staccato roneat / cartoon xylophone lead
            n = RIFF[(j + ph * 4) % 16]
            if n is not None:
                put(music, u, roneat(G + 12 + n, 1.3), (.20 if drop else .15) * vol, .22 if j % 2 else -.22)
                if drop and j % 2 == 0: put(music, u, organ(G + n, round(e * .72, 3)), .14 * vol, -.18)
            # Playful Khmer skor + chhing slapstick syncopation
            if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .12 * vol, -.12)
            h = "T.tkT.tkTtk.Tktk"[j]
            if h == "T": put(music, u, thom(), .26 * vol, .08)
            elif h in "tk": put(music, u, tock() if h == "t" else ting(), .18 * vol, -.24 if h == "t" else .24)
        t += 16 * e; k += 1

def play(mood, a, b, k):
    if mood == "festive": dance(a, b, 128, .9, start=k, big=True)
    elif mood == "comedy": comedy(a, b, 136, .95, start=k)
    elif mood == "fun": (sneak if k % 2 == 0 else lambda x, y, *_: dance(x, y, 118, .72, start=k))(a, b)
    elif mood == "sad": ballad(a, b, 70, 1.0)
    elif mood == "calm": ballad(a, b, 92, .85)
    elif mood == "tense": tense(a, b)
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


def cheer(a, sec=1.6, vol=.16):
    x = T(sec); y = np.zeros(len(x))
    for _ in range(26): f = rng.uniform(210, 620) * (1 + .12 * np.sin(2 * np.pi * rng.uniform(.5, 2) * x + rng.uniform(0, 6))); y += np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.clip(np.sin(np.pi * x / sec) * rng.uniform(.4, 1), 0, 1)
    put(fx, a, band(y, 500, 3200) / 9, vol)
def boing():
    x = T(.55); f = 140 + 340 * (1 - np.exp(-x * 7)) + 45 * np.sin(2 * np.pi * 19 * x) * np.exp(-x * 4)
    p = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(p) + .45 * np.sin(2 * p) + .2 * np.sin(3 * p)) * np.exp(-x * 4.2) * np.minimum(1, x / .006) * .55

def sizzle():
    x = T(.95); hiss = high(noise(.95)[:len(x)], 2800) * (.32 + .18 * np.sin(2 * np.pi * 12 * x)) * np.minimum(1, x / .05) * np.minimum(1, (.95 - x) / .2)
    cl = clang()[:int(.35 * SR)] * .35; hiss[:len(cl)] += cl
    return hiss

def splat():
    x = T(.45); thump = np.sin(2 * np.pi * (120 * x * np.exp(-x * 6))) * np.exp(-x * 16) * .7
    squelch = band(noise(.45)[:len(x)], 400, 3400) * (1 + .7 * np.sin(2 * np.pi * 24 * x)) * np.exp(-x * 10) * .85
    return np.tanh((thump + squelch) * 1.2) * .65

def record():
    x = T(.38); f = 950 - 780 * (x / .38) + 260 * np.sin(2 * np.pi * 22 * x)
    p = 2 * np.pi * np.cumsum(np.maximum(80, f)) / SR
    return (np.tanh(2.2 * np.sin(p)) * .45 + band(noise(.38)[:len(x)], 900, 5200) * .55) * np.minimum(1, x / .01) * np.minimum(1, (.38 - x) / .04) * .65

def wah():
    # Classic descending slapstick comedy trombone: Bb -> A -> Ab -> G!
    out = np.zeros(int(1.65 * SR)); notes = [(58, .32), (57, .32), (56, .32), (55, .64)]; t0 = 0
    for idx, (n, d) in enumerate(notes):
        x = T(d); f = hz(n) * (1 - (.06 * x / d if idx == 3 else 0) + (.018 * np.sin(2 * np.pi * 6.5 * x) if idx == 3 else 0))
        p = 2 * np.pi * np.cumsum(f) / SR
        y = low(sum(np.sin(k * p) / k ** .85 for k in range(1, 9)), 1400) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .06) * .38
        i = int(t0 * SR); out[i:i + len(y)] += y; t0 += d
    return out

# badminton: the hit, the smash, shoes on the floor, the hall full of people. The times are the same as in badminton.js (FIRST, HIT, LAND, AFTER)
def shot_(hard=False): x = T(.16 if hard else .11); return (np.sin(2 * np.pi * (340 if hard else 520) * x) * np.exp(-x * 60) + .9 * band(noise(.2)[:len(x)], 1400, 7500) * np.exp(-x * (70 if hard else 105))) * (1.25 if hard else .8)
def squeak(): x = T(.10); return np.sin(2 * np.pi * (1900 * x + 3800 * x * x)) * np.sin(np.pi * x / .10) ** 2 * .5
def crowd(a, z, vol): n = int((z - a) * SR); x = band(rng.standard_normal(n), 220, 1500); x *= 1 + .3 * np.sin(2 * np.pi * .23 * np.arange(n) / SR); q = min(n // 2, int(.4 * SR)); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); put(fx, a, x, vol)
def rally(b):
    L = b["end"] - b["start"]; n = max(2, int((L - .9 - .62 - 1.0) / 1.0) + 1)
    for k in range(n):
        t, hard = b["start"] + .9 + k, k == n - 1 or (k > 1 and k % 4 == 3); put(fx, t, shot_(hard), .85 if hard else .55, .12 if k % 2 else -.12)
        if k: put(fx, t - .28, squeak(), .10, rng.uniform(-.4, .4))
    land = b["start"] + .9 + (n - 1) + .62; put(fx, land, shot_(), .18); cheer(land + .08, 1.7, .22)

EFFECT = {"whoosh": lambda t: put(fx, t, whoosh(.5), .4), "pop": lambda t: put(fx, t, pop(600), .3), "boom": lambda t: put(fx, t, boom(), .45), "ding": lambda t: put(fx, t, ping(84), .24), "clang": lambda t: put(fx, t, clang(), .4), "scratch": lambda t: put(fx, t, scratch(), .5), "crickets": lambda t: crickets(t, min(LEN, t + 1.8), .04), "gong": lambda t: put(fx, t, gong(), .6), "cheer": cheer, "phone": lambda t: [put(fx, t + q, ping(n), .16) for q, n in ((0, 84), (.14, 88), (.28, 91), (.7, 84), (.84, 88), (.98, 91))], "knock": lambda t: [put(fx, t + q, tock(), .6) for q in (0, .2, .4)], "drum": lambda t: [put(fx, t + q, thom(), .6) for q in (0, .18, .36)], "boing": lambda t: put(fx, t, boing(), .55), "sizzle": lambda t: put(fx, t, sizzle(), .45), "splat": lambda t: put(fx, t, splat(), .65), "record": lambda t: put(fx, t, record(), .65), "wah": lambda t: put(fx, t, wah(), .55)}
ACT = {"jump": "pop", "faint": "clang", "fall": "clang", "spin": "whoosh", "idea": "ding", "confused": "pop", "love": "ding", "bow": "pop", "cook": "sizzle"}
last = None; runs = []
for i, sc in enumerate(story["scenes"]):
    a, z = sc["start"] - sc["travel"], sc["end"]; mood = sc.get("music") or story["music"]      # the music plays during the flight too
    if sc["travel"]: put(fx, a + .1, whoosh(sc["travel"] - .2, 140, 900), .20)      # soft wind
    if runs and runs[-1][0] == mood: runs[-1][2] = z
    else: runs.append([mood, a, z])
    where = (sc["place"], sc.get("time"))
    if i and where != last: put(fx, a - .16, whoosh(.4), .26)
    last = where; indoor = sc.get("room")
    if sc.get("rain"): x = rng.standard_normal((int((z - a) * SR), 2)); x = low(high(x, 700), 6500) * .05; q = int(.25 * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; x[-q:] *= np.linspace(1, 0, q)[:, None]; put(fx, a, x, 1)
    elif sc.get("time") == "night" and not indoor: crickets(a, z, .010)
    elif not indoor:
        for _ in range(int((z - a) / 2.4)): q = T(.16); put(fx, rng.uniform(a, z), np.sin(2 * np.pi * (rng.uniform(2600, 3900) * q + 900 * q * q)) * np.sin(np.pi * q / .16), .012, rng.uniform(-.8, .8))
    if sc.get("sky") == "fireworks":
        for q in np.arange(a + .3, z, 1.35): put(fx, q, boom(), .26, rng.uniform(-.5, .5)); put(fx, q + .12, crackle(), .2)
    if sc["place"] in ("badminton_court", "badminton_rent"): crowd(a, z, .030 if sc.get("match") else .016)
    for c in sc["cast"]:
        if c.get("enter"): steps(a, a + 1.1, 12, .30)
    for b in sc["beats"]:
        for act in (b.get("acts") or {}).values():
            if act in ACT: EFFECT[ACT[act]](b["start"] + (.28 if act in ("faint", "fall") else 0))
            if act == "spill": EFFECT["boing"](b["start"] + 1.15); EFFECT["splat"](b["start"] + 1.82); EFFECT["clang"](b["start"] + 1.88)
            if act.endswith(("_in", "_out")): steps(b["start"], b["start"] + 1.1, 20 if act.startswith("run") else 11, .36)
        if b.get("card"): EFFECT["pop"](b["start"])
        if b.get("rally"): rally(b)
        if b.get("replay"): put(fx, b["start"] - .3, whoosh(.55), .4); put(fx, b["start"] + (b["end"] - b["start"]) * .44, boom(), .22); put(fx, b["end"] - .2, whoosh(.5), .32)
        if b.get("sfx"): EFFECT[b["sfx"]](b["start"])
SONG = story.get("song")      # a real song instead of new music: only with permission from its owner
for k, (mood, a, z) in enumerate([] if SONG else runs):
    if mood != "none": play(mood, a, z, k)
# Dramatic comedy record-scratch dead-stop: mute background music on any "record" / "wah" silent beat!
for sc in story["scenes"]:
    for b in sc["beats"]:
        if b.get("sfx") in ("record", "wah") and not b.get("say"):
            i0, i1 = int(b["start"] * SR), min(N, int(b["end"] * SR)); music[i0:i1] *= .03
E = story["endAt"]; put(fx, E, whoosh(.5), .3); final = runs[-1][0] if runs else "fun"
if SONG: pass
elif final in ("sad", "calm"): ballad(E, LEN - .1, 80, 1.0)
elif final == "comedy": comedy(E, LEN - .1, 136, .95)
elif final != "none": dance(E, LEN - .1, 124, .9, big=True)
q = int(1.2 * SR); music[-q:] *= np.linspace(1, 0, q)[:, None]

def room(x, sec, wet):
    n = int(sec * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 5.5 / sec)[:, None]
    ir = low(high(ir, 250), 5200); ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


music = room(music, 1.7, .2); fx = room(fx, 1.0, .15); talk = np.abs(voice).max(1); env = low(np.convolve(talk, np.ones(2400) / 2400, "same"), 5)
music *= (1 - .72 * np.clip(env / .035, 0, 1))[:, None]; fx *= (1 - .55 * np.clip(env / .035, 0, 1))[:, None]
mus = np.tanh((music * .94 + fx * .9) * 1.1) / 1.1; voice = np.tanh(voice * 1.42) / 1.3
if SONG:
    root = Path(__file__).resolve().parents[2]; info = sf.info(root / SONG["file"]); x, r = sf.read(root / SONG["file"], start=int(SONG.get("from", 0) * info.samplerate), frames=int(LEN * info.samplerate), always_2d=True); x = x[:, [0, -1]]
    x = x if r == SR else resample(x, int(len(x) * SR / r)); s = np.zeros((N, 2)); s[:min(N, len(x))] = x[:N]; a, z = int(.05 * SR), int(SONG.get("fade", 1.8) * SR); s[:a] *= np.linspace(0, 1, a)[:, None]; s[-z:] *= np.linspace(1, 0, z)[:, None] ** 1.5
    s *= (1 - .6 * np.clip(env / .035, 0, 1))[:, None]; mus = s * .8 + fx * SONG.get("effects", .3); mus *= min(1, .97 / np.abs(mus).max())
assert np.isfinite(mus).all() and np.sqrt((mus ** 2).mean()) > .004, "the music is silent or broken"
assert not spoken or np.sqrt((voice ** 2).mean()) > .01, "the voice is silent or broken"
sf.write(OUT / "voice.wav", voice, SR); sf.write(OUT / "music.wav", mus, SR)
story["mouth"] = {w: [round(float(v), 2) for v in np.clip(np.sqrt(np.add.reduceat(x ** 2, np.arange(0, N, SR // 30)) / (SR // 30)) / .16, 0, 1)] for w, x in level.items()}
(P / "build/story.js").write_text("window.STORY=" + json.dumps(story, ensure_ascii=False) + ";\n", encoding="utf-8"); print("length", LEN)
