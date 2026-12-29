"""Synthesize a clean, gentle comedy backing bed + beat-synced SFX for the Phnom Penh Room Hunt video.

Reads voice/voice-level.wav to compute an exact sidechain ducking envelope so the
Khmer narration always stays crisp and clearly louder than the music and SFX.
Outputs: voice/music-sfx.wav (48 kHz stereo, 68.0 s).
"""
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
DURATION = 68.0
N = int(SR * DURATION)

PROJ = Path(__file__).resolve().parent
VOICE_PATH = PROJ / "voice" / "voice-level.wav"
OUT_PATH = PROJ / "voice" / "music-sfx.wav"


def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def add_stereo(buf, start_s, sig, amp=1.0, pan=0.0):
    i0 = int(start_s * SR)
    if i0 >= len(buf) or len(sig) == 0:
        return
    i1 = min(len(buf), i0 + len(sig))
    s = sig[: i1 - i0] * amp
    lg = np.cos((pan + 1) * np.pi / 4)
    rg = np.sin((pan + 1) * np.pi / 4)
    buf[i0:i1, 0] += s * lg
    buf[i0:i1, 1] += s * rg


def marimba_note(freq, dur=0.45):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 9.5) * (1.0 - np.exp(-t * 220.0))
    # Warm fundamental + gentle 4th-harmonic marimba body (low-passed feel)
    sig = 0.85 * np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 24.0)
    return sig * env


def bass_pluck(freq, dur=0.40):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 7.5) * (1.0 - np.exp(-t * 150.0))
    sig = 0.8 * np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 14.0)
    return sig * env


def bell_chime(freq, dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 4.2) * (1.0 - np.exp(-t * 300.0))
    sig = (
        0.70 * np.sin(2 * np.pi * freq * t)
        + 0.22 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 6.0)
        + 0.08 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 10.0)
    )
    return sig * env


def soft_pad_chord(freqs, dur=2.5):
    t = np.arange(int(dur * SR)) / SR
    attack = np.clip(t / 0.25, 0, 1)
    release = np.clip((dur - t) / 0.6, 0, 1)
    env = attack * release
    sig = np.zeros_like(t)
    for f in freqs:
        sig += np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * f * 2.0 * t)
    return (sig / max(1, len(freqs))) * env


def whoosh(dur=0.28, f0=220, f1=680):
    rng = np.random.default_rng(42)
    t = np.arange(int(dur * SR)) / SR
    noise = rng.standard_normal(len(t))
    # Simple moving-average smoothing + sine sweep
    kernel = np.ones(24) / 24.0
    smooth = np.convolve(noise, kernel, mode="same")
    sweep = np.sin(2 * np.pi * (f0 + (f1 - f0) * (t / dur) * 0.5) * t)
    env = np.sin(np.pi * t / dur) ** 1.6
    return (0.45 * smooth + 0.55 * sweep) * env


def slide_down(f0=740, f1=210, dur=0.55):
    t = np.arange(int(dur * SR)) / SR
    freq = f0 * ((f1 / f0) ** (t / dur))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 2.2) * (1.0 - np.exp(-t * 180.0)) * np.clip((dur - t) / 0.08, 0, 1)
    return np.sin(phase) * env


def comic_pop(f0=320, f1=720, dur=0.11):
    t = np.arange(int(dur * SR)) / SR
    freq = f0 + (f1 - f0) * (t / dur)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 22.0) * (1.0 - np.exp(-t * 400.0))
    return np.sin(phase) * env


def dun_dun(dur=0.75):
    # Classic two-hit comedy dramatic reveal (low warm brass/timpani thump)
    sig = np.zeros(int(dur * SR))
    for offset, f, d, a in [(0.0, 130.8, 0.28, 0.7), (0.20, 98.0, 0.52, 1.0)]:
        i0 = int(offset * SR)
        t = np.arange(int(d * SR)) / SR
        f_drop = f * (1.0 + 0.12 * np.exp(-t * 25.0))
        phase = 2 * np.pi * np.cumsum(f_drop) / SR
        env = np.exp(-t * 5.0) * (1.0 - np.exp(-t * 200.0))
        note = (0.75 * np.sin(phase) + 0.25 * np.sin(2 * phase) * np.exp(-t * 8.0)) * env * a
        i1 = min(len(sig), i0 + len(note))
        sig[i0:i1] += note[: i1 - i0]
    return sig


def phone_ring():
    # Crisp cheerful modern notification double-chime (E6 -> B6)
    sig = np.zeros(int(0.85 * SR))
    for offset, f in [(0.0, 1318.5), (0.14, 1568.0), (0.36, 1318.5), (0.50, 1975.5)]:
        n = bell_chime(f, 0.35)
        i0 = int(offset * SR)
        i1 = min(len(sig), i0 + len(n))
        sig[i0:i1] += n[: i1 - i0]
    return sig


def build_music():
    bed = np.zeros((N, 2), dtype=np.float64)
    # 112 BPM -> beat = 0.5357s (bouncy lighthearted comedy tempo)
    beat = 60.0 / 112.0

    # Act 1 (0.0 -> 13.4s): Sunny hopeful Phnom Penh arrival (C major pentatonic bounce)
    prog1 = [
        (48, [64, 67, 72, 67]),  # C
        (55, [67, 71, 74, 71]),  # G
        (57, [64, 69, 72, 69]),  # Am
        (53, [65, 69, 72, 69]),  # F
    ]
    t = 0.0
    bar = 0
    while t < 13.4:
        bass_m, arp = prog1[bar % len(prog1)]
        for step in range(4):
            ts = t + step * (beat * 0.5)
            if ts >= 13.4:
                break
            if step in (0, 2):
                add_stereo(bed, ts, bass_pluck(midi_to_hz(bass_m), 0.35), amp=0.28, pan=-0.1)
            add_stereo(bed, ts, marimba_note(midi_to_hz(arp[step]), 0.32), amp=0.22, pan=0.2 if step % 2 else -0.2)
        t += beat * 2.0
        bar += 1

    # Act 2 (13.6 -> 35.8s): Cheeky comedic misadventures (playful pizzicato bounce)
    prog2 = [
        (50, [62, 65, 69, 65]),  # Dm
        (55, [67, 71, 74, 67]),  # G
        (48, [64, 67, 72, 64]),  # C
        (57, [64, 69, 72, 67]),  # Am
    ]
    t = 13.6
    bar = 0
    while t < 35.8:
        bass_m, arp = prog2[bar % len(prog2)]
        for step in range(4):
            ts = t + step * (beat * 0.5)
            if ts >= 35.8:
                break
            if step == 0:
                add_stereo(bed, ts, bass_pluck(midi_to_hz(bass_m), 0.30), amp=0.26, pan=0.0)
            if step in (1, 3):
                add_stereo(bed, ts, marimba_note(midi_to_hz(arp[step]), 0.24), amp=0.20, pan=0.25 if step == 1 else -0.25)
        t += beat * 2.0
        bar += 1

    # Act 3 (36.0 -> 39.5s): Comedic dusk despair (gentle minor sigh)
    add_stereo(bed, 36.05, soft_pad_chord([midi_to_hz(57), midi_to_hz(60), midi_to_hz(64)], 3.4), amp=0.22, pan=0.0)

    # Act 4 (39.8 -> 67.6s): Bright uplifting turnaround & Sroknh triumph (F -> G -> C -> Am -> F -> G -> C!)
    prog4 = [
        (53, [65, 69, 72, 77]),  # F
        (55, [67, 71, 74, 79]),  # G
        (48, [64, 67, 72, 76]),  # C
        (57, [64, 69, 72, 76]),  # Am
    ]
    t = 40.0
    bar = 0
    while t < 66.2:
        bass_m, arp = prog4[bar % len(prog4)]
        for step in range(4):
            ts = t + step * (beat * 0.5)
            if ts >= 66.2:
                break
            if step in (0, 2):
                add_stereo(bed, ts, bass_pluck(midi_to_hz(bass_m), 0.36), amp=0.30, pan=-0.1)
            add_stereo(bed, ts, marimba_note(midi_to_hz(arp[step]), 0.34), amp=0.24, pan=0.22 if step % 2 else -0.22)
        t += beat * 2.0
        bar += 1

    # Warm celebratory resolving C-major chord on the final outro
    add_stereo(bed, 65.4, soft_pad_chord([midi_to_hz(48), midi_to_hz(60), midi_to_hz(64), midi_to_hz(67), midi_to_hz(72)], 2.4), amp=0.32, pan=0.0)
    return bed


def build_sfx():
    sfx = np.zeros((N, 2), dtype=np.float64)

    # 0.05s: Bright sunny opening sparkle
    for idx, m in enumerate([72, 76, 79, 84]):
        add_stereo(sfx, 0.05 + idx * 0.07, bell_chime(midi_to_hz(m), 0.65), amp=0.20, pan=-0.3 + idx * 0.2)

    # 8.40s: Scene 1 -> 2 whoosh
    add_stereo(sfx, 8.38, whoosh(0.24, 240, 620), amp=0.22)

    # 12.02s: "$50/month" cash ding!
    add_stereo(sfx, 12.02, bell_chime(midi_to_hz(84), 0.55), amp=0.28, pan=0.15)
    add_stereo(sfx, 12.10, bell_chime(midi_to_hz(88), 0.65), amp=0.28, pan=-0.15)

    # 13.52s: Tiny fridge-sized room reveal — funny cartoon slide down!
    add_stereo(sfx, 13.52, slide_down(760, 220, 0.52), amp=0.26)

    # 17.85s: Scene 2 -> 3 whoosh
    add_stereo(sfx, 17.82, whoosh(0.24, 260, 680), amp=0.22)

    # 20.05s: Dreamy Facebook luxury hotel photo shimmer!
    for idx, m in enumerate([72, 76, 79, 83, 88]):
        add_stereo(sfx, 20.02 + idx * 0.06, bell_chime(midi_to_hz(m), 0.8), amp=0.18, pan=-0.4 + idx * 0.2)

    # 21.85s: Reality check + GIANT GECKO dramatic "dun-DUN!"
    add_stereo(sfx, 21.85, dun_dun(0.75), amp=0.45)

    # 26.35s: 5th floor stairs — tired descending steps
    for idx, m in enumerate([67, 65, 64, 62, 60]):
        add_stereo(sfx, 26.35 + idx * 0.11, marimba_note(midi_to_hz(m), 0.25), amp=0.28, pan=-0.2 + idx * 0.1)

    # 31.25s: Boss-battle strict Auntie Landlord reveal
    add_stereo(sfx, 31.25, dun_dun(0.72), amp=0.42)
    # Funny comic pops on her 3 strict rules badges!
    add_stereo(sfx, 32.30, comic_pop(360, 740, 0.10), amp=0.28, pan=-0.2)
    add_stereo(sfx, 33.40, comic_pop(360, 740, 0.10), amp=0.28, pan=0.2)
    add_stereo(sfx, 34.45, comic_pop(360, 740, 0.10), amp=0.28, pan=0.0)

    # 39.62s: Friend calls! Modern smartphone chime
    add_stereo(sfx, 39.58, phone_ring(), amp=0.30)

    # 43.48s: sroknh.com phone UI rises with bright uplifting harp sparkle!
    for idx, m in enumerate([69, 72, 76, 79, 84]):
        add_stereo(sfx, 43.48 + idx * 0.06, bell_chime(midi_to_hz(m), 0.75), amp=0.20, pan=-0.3 + idx * 0.15)

    # UI tap pops on sroknh.com search + cards
    add_stereo(sfx, 45.20, comic_pop(440, 880, 0.09), amp=0.22)
    add_stereo(sfx, 47.90, comic_pop(480, 960, 0.09), amp=0.22)
    add_stereo(sfx, 49.80, comic_pop(520, 1040, 0.09), amp=0.24)

    # 51.82s: Dream room victory celebration sparkle fanfare!
    for idx, m in enumerate([72, 76, 79, 84, 88]):
        add_stereo(sfx, 51.82 + idx * 0.07, bell_chime(midi_to_hz(m), 0.95), amp=0.25, pan=-0.35 + idx * 0.17)

    # 60.68s: Outro slide whoosh
    add_stereo(sfx, 60.68, whoosh(0.28, 300, 820), amp=0.20)

    # 63.58s: Final sroknh.com CTA chime
    for idx, m in enumerate([76, 79, 84]):
        add_stereo(sfx, 63.58 + idx * 0.08, bell_chime(midi_to_hz(m), 1.1), amp=0.24, pan=-0.2 + idx * 0.2)

    return sfx


def compute_ducking_envelope():
    voice, sr = sf.read(VOICE_PATH)
    assert sr == SR
    mono = voice.mean(axis=1) if voice.ndim == 2 else voice
    # Pad to N
    v = np.zeros(N, dtype=np.float64)
    v[: min(N, len(mono))] = np.abs(mono[: min(N, len(mono))])

    # Smooth RMS envelope (~120ms window)
    win = int(0.12 * SR)
    kernel = np.ones(win) / win
    env = np.convolve(v, kernel, mode="same")
    # Speech active where env > 0.015
    speaking = np.clip((env - 0.010) / 0.030, 0.0, 1.0)
    # Smooth gain transitions (~200ms)
    win2 = int(0.20 * SR)
    speaking = np.convolve(speaking, np.ones(win2) / win2, mode="same")
    # Music gain: 0.24 under speech (~ -24 dB below voice), 0.58 in pauses/outro
    return 0.58 - 0.34 * speaking


def main():
    bed = build_music()
    sfx = build_sfx()
    duck = compute_ducking_envelope()[:, None]

    mix = bed * duck + sfx * 0.65

    # Gentle fade-out on final 0.8s
    fade = int(0.8 * SR)
    mix[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]

    # Soft peak safety
    peak = np.max(np.abs(mix))
    if peak > 0.75:
        mix *= 0.75 / peak

    sf.write(OUT_PATH, mix.astype(np.float32), SR)
    print(f"Wrote {OUT_PATH}: {DURATION:.1f}s, peak={np.max(np.abs(mix)):.3f}")


if __name__ == "__main__":
    main()
