"""Builds voice/voice.wav, voice/beat.wav, voice/fx.wav, and voice/timing.js for 'Alone in Front of the Palace'.
100% original synthesized Khmer emotional ballad, playful street groove, fireworks, and SFX.

    tools/voxcpm/bin/python projects/2026-12-31-songha-palace-nye/build_audio.py
"""
import json, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample

HERE = Path(__file__).resolve().parent
TAKES = HERE / "drafts/takes"
SR = 48000
rng = np.random.default_rng(77)

script = [l.partition(": ")[::2] for l in filter(None, (HERE / "script.txt").read_text(encoding="utf-8").splitlines())]
SC = json.loads((TAKES / "scores.json").read_text(encoding="utf-8"))
PICK = {int(k): v[0][2] for k, v in SC.items()}
if (HERE / "picks.json").exists():
    PICK.update({int(k): f"{int(k):02d}-{v}.wav" for k, v in json.loads((HERE / "picks.json").read_text()).items()})

# Comedic & emotional pacing pauses (seconds) before each line
GAP = {
    1: .75,   # Cold open: quiet Royal Palace riverfront -> Songha clinks can against empty cup
    2: .55,   # Sweeping title & Royal Palace reveal -> Narrator hook
    3: .80,   # Tape rewind whoosh -> 12 December coding room!
    4: .40,   # Songha coding furiously at dual monitors (Sroknh & Sroknh Edu)
    5: .45,   # Phone buzzes -> Lina calling on 12 Dec
    6: .25,   # Songha distracted typing: "Wait 5 minutes!"
    7: 1.55,  # Cut to 14 Dec Café -> clock spins 6:00 -> 8:30 -> Songha sprints in with open laptop!
    8: .45,   # Lina hurt & disappointed: "Do you love your computer more than me?"
    9: .35,   # Lina stands up firmly & walks out: "Stay with Sroknh!"
    10: 2.35, # Heartbreak phone overlay "Seen • 14 Dec (17 days)" -> sweep back to 31 Dec Palace!
    11: .70,  # Uncle Vendor walks over with tray: "Two or alone?"
    12: .30,  # Songha acting cool: "Just alone! I love my freedom!"
    13: .45,  # Uncle clunks empty stool away & drops tissue box! "Heartbreak Combo!"
    14: .45,  # Songha deadpan: "Selling drinks or emotional damage?"
    15: 1.10, # Dara & Nita bounce in with sparklers asking for a couple photo!
    16: .55,  # Songha holds phone -> shutter FLASH -> deadpan "heart is shattered"
    17: .95,  # Chhenghour ("Pu Hour") bursts into frame with grilled corn!
    18: .30,  # Songha exasperated: "Calling yourself Pu Hour now?!"
    19: .32,  # Hour laughing warmly: "Famous across the village! Watch the fireworks!"
    20: 50.6, # Songha listens to all of «បួងសួង» and cries (no talking) -> then speaks quietly
    21: .80,  # Warm surprise: Teacher recognizes Songha's Sroknh badge & thanks him!
    22: .30,  # High-school student beams & thanks him for the new Sroknh update!
    23: .45,  # Songha touched, gentle smile: "December wasn't for nothing."
    24: 1.10, # Midnight countdown over Royal Palace! 5-4-3-2-1-2027!!
    25: 2.85, # Huge fireworks -> 00:00 PING from Lina -> Songha spins around -> Lina holding two milk teas!
    26: .45,  # Lina stepping closer: "Don't make me wait 5 minutes again!"
    27: .35,  # Songha beaming goofy vow: "Just 2 minutes!"
    28: .28,  # Lina instant comical snap: "Ah Songha!!"
    29: .45,  # Pu Hour photobombs crying happy tears asking Uncle for the tissue box!
    30: .85,  # Grand sweeping Royal Palace fireworks finale & Narrator closing message
}
TAIL = 3.6

def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
def low(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
def high(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)

def load(f, rms=.132):
    x, r = sf.read(f)
    x = x if x.ndim == 1 else x.mean(1)
    x = high(resample(x, int(len(x) * SR / r)), 80)
    loud = np.abs(x) > .02
    x *= rms / (np.sqrt(np.mean(x[loud] ** 2)) + 1e-9)
    x = np.tanh(x * 1.5) / 1.5
    n = int(.008 * SR)
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x

def phone_fx(x):
    return np.tanh(band(x, 380, 3400) * 2.2) / 1.9

def speaker_fx(x, wet=.48):
    y = np.tanh(band(x, 420, 3300) * 4.2) / 3.1
    d = int(.18 * SR)
    z = np.zeros(len(x) + 4 * d)
    z[:len(x)] += x * .90
    for i, g in enumerate((.68, .25, .12, .05)):
        z[i * d:i * d + len(x)] += y * g * wet
    return z

clips, now, lines = {}, 0.0, []
for n, (who, words) in enumerate(script, 1):
    x = load(TAKES / PICK[n], .144 if who == "nar" else .134)
    m = len(x)
    if n == 5:
        x = phone_fx(x)
    elif who == "mc":
        x = speaker_fx(x, .50)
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
PAN = {"songha": -.06, "lina": .10, "uncle": .14, "dara": .12, "hour": .10, "teacher": .14, "student": -.10}
for n, (s, x) in clips.items():
    i, who = int(s * SR), script[n - 1][0]
    p = PAN.get(who, 0)
    x = x[:N - i]
    voice[i:i + len(x), 0] += x * (1 - p)
    voice[i:i + len(x), 1] += x * (1 + p)
    k = min(len(x), int((E(n) - S(n)) * SR))
    level.setdefault(who, np.zeros(N))[i:i + k] += x[:k]

# Unified Timeline Story Marks (shared identically between audio score & 3D animation!)
M = dict(
    title=S(2) - .30,
    rewind=E(2) + .12,
    dec12=S(3) - .10,
    dec14=E(6) + .15,
    seen=E(9) + .22,
    seenEnd=S(10) - .28,
    palace=S(10) - .25,
    uncleIn=S(11) - .55,
    stoolGrab=S(13) + .35,
    coupleIn=S(15) - .85,
    flash=at(16, .48),
    hourIn=S(17) - .75,
    # The song scene. Every mark follows a part of «បួងសួង», which starts at sadTurn.
    sadTurn=E(19) + .60,
    photos=E(19) + .60 + 6.0,    # he misses her: old photos on the phone
    cry=E(19) + .60 + 12.2,      # the first New Year prayer: he breaks down
    pray=E(19) + .60 + 18.4,     # a new start: he prays by the river
    memory=E(19) + .60 + 23.4,   # wishing she was only away for a while: he sees her
    gone=E(19) + .60 + 30.4,     # he reaches out and she disappears
    walk=E(19) + .60 + 34.2,     # the second prayer: he walks alone past the couples
    fall=E(19) + .60 + 38.6,     # wishing her happiness without him: he falls and sobs
    far=E(19) + .60 + 44.2,      # the camera leaves him small and alone
    thanks=S(21) - .60,
    countdown=S(24) - .85,
    fire=E(24) - .35,
    ping=E(24) + .95,
    linaReveal=S(25) - .55,
    snap=S(28) - .12,
    hourCry=S(29) - .28,
    end=S(30) - .35,
    length=LEN,
)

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

def busy_code(a, b, bpm=126, vol=.85):
    e = 30 / bpm; pat = [0, 4, 7, 4, 9, 7, 4, 2, 0, 4, 7, 12, 9, 7, 4, None]; j = 0
    while a + j * e < b:
        u, n = a + j * e, pat[j % 16]
        if n is not None:
            put(music, u, roneat(ROOT_N + n, .75), .14 * vol, .24)
            put(music, u, cut(string(ROOT_N - 12 + n, .8, .65), .25), .18 * vol, -.22)
        if j % 4 == 0: put(music, u, bass(ROOT_N - 24 + (0 if j % 16 < 8 else 5), .35), .26 * vol)
        if j % 2 == 0: put(music, u, hat(False), .08 * vol, .2)
        j += 1

def playful_street(a, b, bpm=118, vol=.88):
    e = 30 / bpm; k = 0; t = a
    while t < b - .05:
        ph = k % 4; on = lambda j: t + j * e; pos = 0
        for n, d in FUN_TUNE[ph]:
            if n is not None and on(pos) < b:
                put(music, on(pos), roneat(ROOT_N + n), .13 * vol, .26)
                put(music, on(pos), cut(string(ROOT_N - 12 + n, 1.0, .72), d * e * .85), .18 * vol, -.26)
            pos += d
        for j in range(16):
            if on(j) >= b: break
            r, q = FUN_CH[ph][j // 8]; c = tones(r, q); u = on(j)
            if j % 8 in (0, 3, 6): put(music, u, bass(ROOT_N - 24 + c[0], .34), .30 * vol)
            if j % 8 in (0, 5): put(music, u, kick(), .40 * vol)
            if j % 4 == 2: put(music, u, snare(True), .16 * vol)
            if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .09 * vol, -.12)
        t += 16 * e; k += 1

def grand_finale(a, b, bpm=124, vol=.95):
    e = 30 / bpm; k = 0; t = a
    while t < b - .05:
        ph = k % 4; on = lambda j: t + j * e; pos = 0
        for n, d in FUN_TUNE[ph]:
            if n is not None and on(pos) < b:
                put(music, on(pos), roneat(ROOT_N + 12 + n), .14 * vol, .28)
                put(music, on(pos), cut(piano(ROOT_N + n, 1.2), d * e * .9), .24 * vol, -.2)
            pos += d
        if b - t > e * 4:
            put(music, t, cut(tro([(None if n is None else ROOT_N + n, d) for n, d in FUN_TUNE[ph]], e), b - t), .19 * vol, .12)
        for j in range(16):
            if on(j) >= b: break
            r, q = FUN_CH[ph][j // 8]; c = tones(r, q); u = on(j)
            if j % 8 == 0: put(music, u, cut(pad([ROOT_N - 12 + n for n in c], 8 * e + .4), b - u + .3), .17 * vol)
            if j % 8 in (0, 3, 6): put(music, u, bass(ROOT_N - 24 + c[0], .36), .34 * vol)
            if j % 8 in (0, 5): put(music, u, kick(), .50 * vol)
            if j % 4 == 2: put(music, u, snare(False), .20 * vol)
            put(music, u, hat(j % 4 == 3), .09 * vol, .25)
            if j % 2 == 0: put(music, u, chhing(j % 4 == 0), .11 * vol)
            h = "T.tk.tT.T.tkTktk"[j]
            if h == "T": put(music, u, thom(), .22 * vol, .1)
            if h in "tk": put(music, u, tock() if h == "t" else ting(), .14 * vol, -.2 if h == "t" else .25)
        t += 16 * e; k += 1

def drum_roll(a, b, v0, v1):
    t = a
    while t < b:
        u = (t - a) / max(.01, b - a)
        put(music, t, tock(), (v0 + (v1 - v0) * u) * rng.uniform(.8, 1), rng.uniform(-.2, .2))
        t += .082 - .032 * u

# ---------- Musical Score Timeline ----------
busy_code(M["dec12"], M["dec14"] - .10, 126, .84)                    # Dec 12 frantic Sroknh & Sroknh Edu coding crunch
playful_street(M["palace"], M["sadTurn"] - .15, 118, .86)            # Dec 31 Royal Palace comic solo-drinking torture!
drum_roll(M["countdown"], M["fire"], .18, .44)                       # Midnight countdown build-up!
ballad(M["linaReveal"], M["snap"] - .08, 78, .92, lead_tro=True, start=1)     # Romantic sweet Lina midnight reunion!
grand_finale(M["hourCry"], LEN - .15, 124, .96)                      # Joyful Khmer New Year 2027 Royal Palace finale!
fade = np.ones(N); q = int(1.6 * SR); fade[-q:] = np.linspace(1, 0, q); music *= fade[:, None]

ballad(S(20) - .30, M["countdown"] - .15, 74, .85, lead_tro=False, start=0)   # quiet piano after the song, under the talking

# ---------- Two real songs by Nick IT ----------
# «បួងសួង»: New Year's Eve (the opening and the long crying scene). «គាំង» ft. Chan Sreykhouch: the 14 December break-up.
# assets/song/ is not in Git: it is the singer's recording, used with permission the user reported.
song = np.zeros((N, 2))
def read_song(name):
    x, r = sf.read(HERE / "assets/song" / name, always_2d=True)
    x = resample(x, int(len(x) * SR / r)); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    return x * .20 / np.sqrt((x ** 2).mean())  # both songs equally loud
KANG, PRAY = read_song("kang-nick-it.mp3"), read_song("buong-suong-nick-it.mp3")
def play_song(raw, a, b, start, vol, fade_in=.15, fade_out=1.2, muffled=0):
    i, k = int(a * SR), int(start * SR); m = min(int((b - a) * SR), len(raw) - k); x = raw[k:k + m].copy()
    if muffled:  # heard from the headphones first, then it fills the whole scene
        u = np.clip((np.arange(m) / SR - .6) / muffled, 0, 1)[:, None]
        x = band(x, 500, 3200) * .8 * (1 - u) + x * u
    f, g = int(fade_in * SR), int(fade_out * SR)
    x[:f] *= np.linspace(0, 1, f)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]
    song[i:i + m] += x * vol
play_song(PRAY, 0, M["rewind"] + .1, 34.2, .50, fade_out=.5)
play_song(KANG, M["dec14"] + .3, M["palace"] + .5, 32.0, .50)
play_song(PRAY, M["sadTurn"], S(20) - .1, 0, .78, fade_out=1.0, muffled=1.6)

# ---------- Sound Effects & Crowd Vocals ----------
noise = lambda s: rng.standard_normal(int(s * SR))
def whoosh(s, lo=280, hi=2800): x = T(s); return band(noise(s)[:len(x)], lo, hi) * np.sin(np.pi * x / s) ** 2
def rewind_fx():
    x = T(.55); f = 320 + 1800 * (x / .55) ** 2
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .28 + band(noise(.55)[:len(x)], 900, 4800) * .45) * np.sin(np.pi * x / .55)
def can_clink():
    x = T(.38)
    return (np.sin(2 * np.pi * 2420 * x) * np.exp(-x * 16) + .65 * np.sin(2 * np.pi * 4120 * x) * np.exp(-x * 22) + .4 * np.sin(2 * np.pi * 6200 * x) * np.exp(-x * 32)) * .38 * np.minimum(1, x / .001)
def pop(f=560): x = T(.12); return np.sin(2 * np.pi * (f * x + 360 * x * x * 6)) * np.exp(-x * 34)
def ping(n): x = T(.75); f = hz(n); return (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7) * np.minimum(1, x / .002)
def shutter():
    x = T(.14); return (band(noise(.14)[:len(x)], 1800, 7500) * np.exp(-x * 48) + np.sin(2 * np.pi * 1200 * x) * np.exp(-x * 65) * .6) * .8
def clunk(): x = T(.34); return np.sin(2 * np.pi * 92 * x) * np.exp(-x * 18) + .5 * band(noise(.34)[:len(x)], 600, 3000) * np.exp(-x * 58)
def boom(): x = T(2.2); return np.sin(2 * np.pi * (44 * x + 6 * (1 - np.exp(-x * 14)))) * np.exp(-x * 3) * 1.1 + low(noise(2.2)[:len(x)], 680) * np.exp(-x * 3.4) * .82
def crackle():
    x = T(1.65); y = np.zeros(len(x))
    for i in rng.integers(0, len(x) - 300, 95): y[i:i + 200] = rng.uniform(-1, 1, 200) * np.exp(-np.arange(200) / 38)
    return high(y, 1800) * np.exp(-x * 1.55)
def tick(): x = T(.06); return band(noise(.06)[:len(x)], 2200, 6200) * np.exp(-x * 90) * .7
def steps(a, b, rate, vol):
    t = a
    while t < b:
        x = T(.09); put(fx, t, band(noise(.09)[:len(x)], 180, 1500) * np.exp(-x * 45), vol * rng.uniform(.5, 1), rng.uniform(-.5, .5))
        t += rng.uniform(.4, 1.5) / rate

C = {}
for f in sorted(TAKES.glob("crowd-*.wav")):
    C.setdefault(int(f.stem.split("-")[1]), []).append(load(f, .10))

def crowd(when, who, vol, spread=.45, n=10, pitch=(.88, 1.16)):
    avail = [w for w in who if w in C]
    if not avail: return
    for i in range(n):
        w = avail[i % len(avail)]
        x = C[w][(i // len(avail)) % len(C[w])]
        r = rng.uniform(*pitch)
        x = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
        put(fx, when + rng.uniform(0, spread), x, vol * rng.uniform(.6, 1), rng.uniform(-.7, .7))

# SFX Cue Sheet
put(fx, .42, can_clink(), .75)
put(fx, M["title"], whoosh(.55), .32)
put(fx, M["rewind"], rewind_fx(), .55)
for i in range(18): put(fx, S(4) + i * .16, tick(), .12, -.15)  # Dec 12 rapid keyboard typing!
put(fx, S(5) - .32, ping(79), .22); put(fx, S(5) - .18, ping(84), .24)  # Lina calling!
for i in range(8): put(fx, M["dec14"] + i * .13, tick(), .26, -.25)     # Dec 14 Café clock spinning 6:00 -> 8:30!
steps(M["dec14"] + .85, S(7) - .05, 22, .45)                            # Songha sprinting in with laptop!
put(fx, M["seen"] + .1, ping(72), .18)                                  # Heartbreaking "Seen • 14 Dec" chime
put(fx, M["palace"], whoosh(.55), .36)
put(fx, M["stoolGrab"], clunk(), .55); put(fx, M["stoolGrab"] + .55, pop(520), .35)  # Uncle removes stool + drops tissues!
put(fx, S(14) - .12, thom(), .78)                                       # Comic deadpan beat!
put(fx, M["coupleIn"] + .1, whoosh(.35), .25)
put(fx, M["flash"], shutter(), .72); put(fx, M["flash"] + .04, ping(88), .18)  # Couple camera flash!
put(fx, M["hourIn"], whoosh(.42), .40); crowd(S(19) - .1, [3, 7], .18, .4, 5)
put(fx, M["thanks"], ping(81), .16)
# MASSIVE Royal Palace Midnight Fireworks!
FW_BEATS = [0, .55, 1.15, 1.85, 2.50, 3.25, 4.10, 5.20, 6.40, 7.80, 9.20, 10.6, 12.2, 13.8, 15.4, 17.0, 18.8]
for idx, d in enumerate(FW_BEATS):
    if M["fire"] + d < LEN - 1.0:
        pan = [-.35, .35, 0, -.5, .5, -.2, .2][idx % 7]
        v = .52 if idx < 5 else .32
        put(fx, M["fire"] + d, boom(), v, pan)
        put(fx, M["fire"] + d + .14, crackle(), v * .65, pan)
crowd(M["fire"] + .05, [1, 2, 5, 8], .24, 1.6, 18)
put(fx, M["ping"], ping(84), .32); put(fx, M["ping"] + .14, ping(88), .34)  # 00:00 Lina message PING!
put(fx, M["snap"], thom(), .95)                                             # Comic "Ah Songha!!" ear-pull beat!
crowd(M["hourCry"] + .2, [3, 4, 7], .18, .8, 8)
crowd(M["end"] + .15, [1, 2, 5, 8], .22, 1.8, 16)
put(fx, M["end"], whoosh(.65), .35)

# Warm outdoor riverside reverb + smooth voice ducking
def room(x, sec, wet):
    n = int(sec * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 5.2 / sec)[:, None]
    ir = low(high(ir, 240), 5000); ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)

music = room(music, 1.8, .22)
fx = room(fx, 1.1, .16)
talk = np.abs(voice).max(1)
env = low(np.convolve(talk, np.ones(2400) / 2400, "same"), 5)
duck = 1 - .74 * np.clip(env / .035, 0, 1)
music *= duck[:, None]
# The song has singing in it, so it stays low for the whole of every spoken line, not only on loud words
sg, tt = np.ones(N), np.arange(N) / SR
for a, b, *_ in lines:
    sg = np.minimum(sg, np.interp(tt, [a - .35, a - .02, b + .05, b + .7], [1, .22, .22, 1]))
song *= sg[:, None]
fx *= (1 - .56 * np.clip(env / .035, 0, 1))[:, None]

out = lambda x: np.tanh(x * 1.1) / 1.1
mus = out(music * .92 + fx * .86)
mus_song = out(music * .92 + fx * .86 + song)
fxo = out(fx * .86)
voice = np.tanh(voice * 1.40) / 1.30
assert np.isfinite(mus).all() and np.isfinite(voice).all() and np.sqrt((mus ** 2).mean()) > .01 and np.sqrt((voice ** 2).mean()) > .01, "broken or silent sound"

sf.write(HERE / "voice/voice.wav", voice, SR)
sf.write(HERE / "voice/beat.wav", mus, SR)
sf.write(HERE / "voice/fx.wav", fxo, SR)
sf.write(HERE / "assets/song/beat-with-song.wav", mus_song, SR)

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
