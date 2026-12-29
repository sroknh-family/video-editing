"""Makes voice/beat.wav: our own music and sound effects. The approved voice.wav is only read, never changed.

    tools/voxcpm/bin/python projects/2026-12-28-uncle-mao-rooster/build_audio.py
"""
import pathlib
import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).parent / "voice"
SR, LENGTH = 48000, 37.0
N = int(SR * LENGTH)
music, fx = np.zeros(N), np.zeros(N)
noise = np.random.default_rng(7)


def put(track, at, sound, volume=1.0):
    i = int(at * SR); n = min(len(sound), N - i)
    if n > 0: track[i:i + n] += sound[:n] * volume


def pluck(freq, length=.35):
    t = np.arange(int(SR * length)) / SR
    return sum(np.sin(2 * np.pi * freq * k * t) / k ** 1.6 for k in (1, 2, 3, 4)) * np.exp(-t * 11) * np.minimum(1, t / .004)


def crow(stretch=1.0):
    """Cock-a-doodle-doo: four calls, the last one long."""
    parts = []
    for length, low, high in ((.17, 520, 760), (.13, 700, 860), (.2, 780, 1040), (.85, 1080, 560)):
        t = np.arange(int(SR * length * stretch)) / SR; p = t / t[-1]
        f = low + (high - low) * p ** (1.8 if length > .5 else .8)
        f = f * (1 + .025 * np.sin(2 * np.pi * 23 * t))
        phase = 2 * np.pi * np.cumsum(f) / SR
        s = sum(np.sin(phase * k) * a for k, a in ((1, .7), (2, 1), (3, .75), (4, .4), (5, .25), (6, .12)))
        parts += [s * np.minimum(1, t / .015) * np.minimum(1, (t[-1] - t) / .05), np.zeros(int(SR * .03))]
    s = np.concatenate(parts); return s / np.abs(s).max()


def sweep(a, b, length):
    t = np.arange(int(SR * length)) / SR; f = a * (b / a) ** (t / length)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / length)


def thud():
    t = np.arange(int(SR * .35)) / SR
    return np.sin(2 * np.pi * (60 * t + 6 * (1 - np.exp(-t * 25)))) * np.exp(-t * 11)


def ding(f=1568):
    t = np.arange(int(SR * .7)) / SR
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 7)


def tune(start, end, notes, step, bass, volume):
    for i in range(int((end - start) / step)):
        n = notes[i % len(notes)]
        if n is not None: put(music, start + i * step, pluck(440 * 2 ** ((n - 69) / 12)), volume)
        if i % 4 == 0: put(music, start + i * step, pluck(440 * 2 ** ((bass[(i // 4) % len(bass)] - 69) / 12), .5), volume * 1.2)
        if i % 4 == 2: put(music, start + i * step, noise.standard_normal(1400) * np.exp(-np.arange(1400) / 260), volume * .16)


day = [72, None, 76, 79, 76, None, 74, 72, 69, None, 72, 76, 74, 72, 69, None]
night = [69, None, None, 76, None, None, 72, None]
lullaby = [72, 76, 79, 76, 77, 81, 79, None]
tune(0, 2.2, day, .19, [48, 53], .2)
tune(2.2, 6.4, night, .3, [45, 41], .15)
tune(6.5, 10.5, day, .19, [48, 53, 45, 55], .2)
tune(10.55, 15.4, lullaby, .3, [48, 53], .16)
tune(17.0, 18.6, night, .2, [45, 44], .16)
tune(21.8, 29.3, day, .17, [48, 53, 45, 55], .19)
tune(29.4, 32.5, day, .19, [48, 53], .15)

for at, volume, stretch in ((2.12, .30, .9), (15.5, .62, .8), (17.05, .34, .7), (18.75, .2, .8), (35.0, .85, 1.1)):
    put(fx, at, crow(stretch), volume)
for at in (15.5, 18.72, 35.0): put(fx, at, thud(), .7)
for at in (.05, 1.2, 9.0, 22.0): put(fx, at, sweep(300, 900, .22), .16)
for at in (9.35, 26.05, 30.5, 31.6): put(fx, at, ding(), .2)
put(fx, 27.32, sweep(900, 260, .4), .22)
put(fx, 33.08, sweep(700, 180, .5), .2)

# Quieter while the narrator is speaking
voice, rate = sf.read(HERE / "voice.wav")
if voice.ndim > 1: voice = voice.mean(1)
level = np.interp(np.arange(N) / SR, np.arange(len(voice)) / rate, np.abs(voice), right=0)
k = int(SR * .12); smooth = np.convolve(level, np.ones(k) / k, "same")
duck = 1 - .5 * np.clip(smooth / .05, 0, 1)
mix = np.tanh((music * duck + fx * (.35 + .65 * duck)) * .9) * .8
mix[-int(SR * .15):] *= np.linspace(1, 0, int(SR * .15))
sf.write(HERE / "beat.wav", mix, SR, subtype="PCM_16")
print("beat.wav", LENGTH, "seconds, peak", round(float(np.abs(mix).max()), 2))
