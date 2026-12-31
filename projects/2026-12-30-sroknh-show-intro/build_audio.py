"""Compose a sleek 22.5-second, 120 BPM late-night funky/jazzy talk-show theme
plus broadcast SFX locked to every scene cut and beat of The Sroknh Show intro.

Musical structure (120.0 BPM: 1 beat = 0.500s, 1 bar = 2.000s):
  Act 1 (0.00 - 4.00s, Bars 1-2): Brand Sting — warm Rhodes intro + snaps + swoosh/click into studio
  Act 2 (4.00 - 10.00s, Bars 3-5): Going Live & Host Leap — full funky studio drums, bass, Rhodes, horns
  Act 3 (10.00 - 16.00s, Bars 6-8): Production Team — driving groove + 5 crisp credit vibes + riser/snare fill
  Act 4 (16.00 - 22.50s, Bars 9-11+): THE SROKNH SHOW — big-band funk climax -> button chord at 20.00s
"""

import json
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf

SR = 48000
BPM = 120.0
BEAT = 60.0 / BPM          # 0.500 s
BAR = 4.0 * BEAT           # 2.000 s
DURATION = 22.50
N_SAMPLES = int(DURATION * SR)

PROJ = Path(__file__).resolve().parent
RAW_WAV = PROJ / "audio" / "_theme_raw.wav"
OUT_WAV = PROJ / "audio" / "theme.wav"
BEATS_JSON = PROJ / "audio" / "beats.json"

RNG = np.random.default_rng(20261230)


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def lp_filter(x: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    wn = min(0.95, max(0.001, cutoff_hz / nyq))
    sos = signal.butter(order, wn, btype="low", output="sos")
    return signal.sosfilt(sos, x)


def hp_filter(x: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    wn = min(0.95, max(0.001, cutoff_hz / nyq))
    sos = signal.butter(order, wn, btype="high", output="sos")
    return signal.sosfilt(sos, x)


def bp_filter(x: np.ndarray, lo_hz: float, hi_hz: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    lo = min(0.92, max(0.001, lo_hz / nyq))
    hi = min(0.96, max(lo + 0.01, hi_hz / nyq))
    sos = signal.butter(order, [lo, hi], btype="band", output="sos")
    return signal.sosfilt(sos, x)


def add_stereo(buf: np.ndarray, start_s: float, sig: np.ndarray, amp: float = 1.0, pan: float = 0.0):
    i0 = int(round(start_s * SR))
    if i0 < 0 or i0 >= len(buf) or len(sig) == 0:
        return
    i1 = min(len(buf), i0 + len(sig))
    seg = sig[: i1 - i0] * amp
    if seg.ndim == 2:
        buf[i0:i1] += seg
    else:
        angle = (pan + 1.0) * (np.pi / 4.0)
        buf[i0:i1, 0] += seg * np.cos(angle)
        buf[i0:i1, 1] += seg * np.sin(angle)


# =========================================================================
# INSTRUMENTS (warm, analog-styled late-night studio tone)
# =========================================================================

def rhodes_note(midi: float, dur: float, vel: float = 0.8) -> np.ndarray:
    """Warm Fender Rhodes electric piano with tine bell attack and gentle tremolo."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = midi_to_hz(midi)
    # Soft warm fundamental + 2nd/3rd harmonics
    body = (
        1.00 * np.sin(2 * np.pi * f * t)
        + 0.24 * np.sin(2 * np.pi * 2.0 * f * t) * np.exp(-t * 3.8)
        + 0.09 * np.sin(2 * np.pi * 3.0 * f * t) * np.exp(-t * 6.5)
    )
    # Subtle glassy tine ping on attack (classic Rhodes bark)
    tine = 0.14 * vel * np.sin(2 * np.pi * 7.02 * f * t) * np.exp(-t * 28.0)
    env = (1.0 - np.exp(-t * 160.0)) * np.exp(-t * (1.35 / max(0.35, dur ** 0.4)))
    rel = np.clip((dur - t) / 0.06, 0.0, 1.0)
    trem = 1.0 - 0.08 * np.sin(2 * np.pi * 4.5 * t)
    sig = (body + tine) * env * rel * trem * vel
    return lp_filter(sig, 4200.0, 2)


def rhodes_chord(midis, dur: float, vel: float = 0.75, strum: float = 0.014) -> np.ndarray:
    n = int((dur + len(midis) * strum + 0.05) * SR)
    out = np.zeros((n, 2), dtype=np.float64)
    for k, m in enumerate(midis):
        pan = -0.35 + 0.70 * (k / max(1, len(midis) - 1))
        note = rhodes_note(m, dur, vel=vel / (len(midis) ** 0.55))
        add_stereo(out, k * strum, note, amp=1.0, pan=pan)
    return out


def funk_bass(midi: float, dur: float, accent: float = 1.0, slide_from: float | None = None) -> np.ndarray:
    """Warm punchy fingered/slap jazz-funk electric bass."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f1 = midi_to_hz(midi)
    if slide_from is not None:
        f0 = midi_to_hz(slide_from)
        f = f1 + (f0 - f1) * np.exp(-t * 32.0)
        ph = 2 * np.pi * np.cumsum(f) / SR
    else:
        ph = 2 * np.pi * f1 * t
    # Rich low-end + subtle woody mid-pluck
    raw = (
        0.92 * np.sin(ph)
        + 0.48 * np.sin(2 * ph) * np.exp(-t * 4.5)
        + 0.25 * np.sin(3 * ph) * np.exp(-t * 9.0)
        + 0.14 * np.sin(4 * ph) * np.exp(-t * 14.0) * accent
    )
    # Soft analog drive
    raw = np.tanh(raw * 1.25)
    env = (1.0 - np.exp(-t * 240.0)) * np.exp(-t * 2.8) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    return lp_filter(raw * env * accent, 1400.0 + 700.0 * accent, 2)


def brass_note(midi: float, dur: float, vel: float = 0.85, swell: bool = False) -> np.ndarray:
    """Warm brass section voice (detuned sawtooth stack through resonant brass formant filter)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = midi_to_hz(midi)
    # Slight pitch scoop on attack like real live horns
    scoop = 1.0 - 0.022 * np.exp(-t * 38.0)
    vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - 0.18) / 0.25, 0.0, 1.0)
    # 3 slightly detuned brass players
    acc = np.zeros(n, dtype=np.float64)
    for det in (-0.0045, 0.0, 0.0042):
        freq_t = f * (1.0 + det) * scoop * vib
        ph = np.cumsum(freq_t) / SR
        # Band-limited rich brass waveform (sum of harmonics 1..10)
        sig = np.zeros(n, dtype=np.float64)
        for h in range(1, 10):
            if f * h < SR * 0.42:
                amp_h = (1.0 / (h ** 0.88)) * (1.25 if h in (2, 3, 4) else 1.0)
                sig += amp_h * np.sin(2 * np.pi * h * ph)
        acc += sig / 3.0
    if swell:
        att = np.clip(t / (dur * 0.65), 0.0, 1.0) ** 1.3
    else:
        att = 1.0 - np.exp(-t * 38.0)
    rel = np.clip((dur - t) / 0.07, 0.0, 1.0)
    # Brightness opens on brass attack
    bright = lp_filter(acc, 2800.0, 2) * (0.55 + 0.45 * np.exp(-t * 4.0))
    warm = lp_filter(acc, 1150.0, 2)
    return (0.58 * bright + 0.42 * warm) * att * rel * vel * 0.52


def brass_section(midis, dur: float, vel: float = 0.85, swell: bool = False) -> np.ndarray:
    n = int((dur + 0.08) * SR)
    out = np.zeros((n, 2), dtype=np.float64)
    for k, m in enumerate(midis):
        pan = -0.45 + 0.90 * (k / max(1, len(midis) - 1))
        human = k * 0.006
        note = brass_note(m, dur, vel=vel / (len(midis) ** 0.52), swell=swell)
        add_stereo(out, human, note, amp=1.0, pan=pan)
    return out


def vibraphone(midi: float, dur: float = 0.65, vel: float = 0.7) -> np.ndarray:
    """Clean jazzy vibraphone / studio chime for credit pops & accents."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = midi_to_hz(midi)
    sig = (
        0.82 * np.sin(2 * np.pi * f * t)
        + 0.14 * np.sin(2 * np.pi * 4.0 * f * t) * np.exp(-t * 14.0)
        + 0.04 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 35.0)
    )
    env = (1.0 - np.exp(-t * 320.0)) * np.exp(-t * 4.2) * np.clip((dur - t) / 0.05, 0.0, 1.0)
    trem = 1.0 - 0.12 * np.sin(2 * np.pi * 5.8 * t)
    return sig * env * trem * vel


# =========================================================================
# STUDIO DRUM KIT (punchy late-night acoustic-funk feel)
# =========================================================================

def kick(vel: float = 1.0) -> np.ndarray:
    dur = 0.34
    t = np.arange(int(dur * SR)) / SR
    # Pitch drop 145Hz -> 49Hz
    freq = 49.0 + 96.0 * np.exp(-t * 42.0)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    body = np.sin(ph) * np.exp(-t * 10.5)
    # Beater click
    click = lp_filter(RNG.standard_normal(len(t)), 2600.0, 2) * np.exp(-t * 150.0) * 0.25
    sig = np.tanh((body + click) * 1.45) * (1.0 - np.exp(-t * 600.0))
    return sig * vel


def snare(vel: float = 1.0, ghost: bool = False) -> np.ndarray:
    dur = 0.22 if not ghost else 0.11
    t = np.arange(int(dur * SR)) / SR
    # Shell tone ~195Hz -> 165Hz
    freq = 165.0 + 48.0 * np.exp(-t * 55.0)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    tone = np.sin(ph) * np.exp(-t * (22.0 if not ghost else 38.0)) * 0.58
    # Crisp snare wires
    wires = bp_filter(RNG.standard_normal(len(t)), 1400.0, 7800.0, 2) * np.exp(-t * (17.0 if not ghost else 34.0)) * 0.72
    sig = np.tanh((tone + wires) * 1.25) * (1.0 - np.exp(-t * 700.0))
    return sig * vel


def rim_snap(vel: float = 0.8) -> np.ndarray:
    """Warm jazzy finger-snap / studio sidestick for Act 1 anticipation."""
    dur = 0.08
    t = np.arange(int(dur * SR)) / SR
    wood = np.sin(2 * np.pi * 860.0 * t) * np.exp(-t * 68.0) * 0.45
    snap = bp_filter(RNG.standard_normal(len(t)), 1600.0, 5200.0, 2) * np.exp(-t * 52.0) * 0.75
    return (wood + snap) * (1.0 - np.exp(-t * 900.0)) * vel


def hihat(vel: float = 0.5, open_hat: bool = False) -> np.ndarray:
    dur = 0.26 if open_hat else 0.055
    t = np.arange(int(dur * SR)) / SR
    n = RNG.standard_normal(len(t))
    # Metallic shimmer + high-pass sheen
    metal = sum(np.sin(2 * np.pi * f * t) for f in (3120, 4490, 5810, 7340)) * 0.08
    hat = hp_filter(n * 0.85 + metal, 6400.0, 2)
    decay = 11.0 if open_hat else 65.0
    env = (1.0 - np.exp(-t * 800.0)) * np.exp(-t * decay)
    return hat * env * vel


def tom(freq: float = 130.0, vel: float = 0.8) -> np.ndarray:
    dur = 0.28
    t = np.arange(int(dur * SR)) / SR
    f = freq * (0.82 + 0.32 * np.exp(-t * 28.0))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-t * 11.5) * (1.0 - np.exp(-t * 500.0))
    return lp_filter(sig, 1800.0, 2) * vel


def crash_cymbal(dur: float = 2.2, vel: float = 0.55) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    n = RNG.standard_normal(len(t))
    shimmer = sum(np.sin(2 * np.pi * f * t) for f in (2940, 3810, 4920, 6210, 7890)) * 0.045
    cym = bp_filter(n + shimmer, 3800.0, 12500.0, 2)
    env = (1.0 - np.exp(-t * 90.0)) * np.exp(-t * (1.95 / max(1.0, dur * 0.5))) * np.clip((dur - t) / 0.25, 0, 1)
    # Wide stereo shimmer
    cym_r = bp_filter(RNG.standard_normal(len(t)) + shimmer, 4000.0, 12200.0, 2)
    return np.column_stack([cym * env * vel, cym_r * env * vel])


# =========================================================================
# BROADCAST TRANSITION SFX (sleek, clean, never cheesy)
# =========================================================================

def swoosh(dur: float = 0.42, up: bool = True, vel: float = 0.45) -> np.ndarray:
    """Silky resonant air-whoosh for broadcast wipes."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = RNG.standard_normal(n)
    # Sweep bands by blending low->high filtered noise
    low = bp_filter(noise, 180.0, 750.0, 2)
    mid = bp_filter(noise, 600.0, 2200.0, 2)
    high = bp_filter(noise, 1800.0, 6500.0, 2)
    p = t / dur if up else 1.0 - (t / dur)
    w_lo = np.clip(1.0 - p * 1.6, 0.0, 1.0)
    w_md = np.sin(np.pi * p)
    w_hi = np.clip(p * 1.6 - 0.6, 0.0, 1.0)
    env = (np.sin(np.pi * t / dur) ** 1.2) * vel
    sig = (low * w_lo + mid * w_md + high * w_hi) * env
    # Slight stereo sweep left->right
    l = sig * np.cos(p * np.pi * 0.45)
    r = sig * np.sin(p * np.pi * 0.45 + 0.15)
    return np.column_stack([l, r])


def relay_click(vel: float = 0.55) -> np.ndarray:
    """Crisp broadcast studio switch click + subtle ON AIR neon hum pop."""
    dur = 0.09
    t = np.arange(int(dur * SR)) / SR
    cl = bp_filter(RNG.standard_normal(len(t)), 1800.0, 6200.0, 2) * np.exp(-t * 140.0) * 0.7
    ping = np.sin(2 * np.pi * 1320.0 * t) * np.exp(-t * 48.0) * 0.45
    return (cl + ping) * vel


def riser_sweep(dur: float = 1.0, vel: float = 0.42) -> np.ndarray:
    """Clean broadcast tension riser leading into THE SROKNH SHOW drop."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    noise = RNG.standard_normal(n)
    lo = bp_filter(noise, 300.0, 1400.0, 2)
    hi = bp_filter(noise, 1400.0, 6500.0, 2)
    shimmer = np.sin(2 * np.pi * np.cumsum(380.0 + 900.0 * (p ** 2)) / SR) * 0.18
    env = (p ** 1.8) * np.clip((dur - t) / 0.03, 0.0, 1.0) * vel
    sig = (lo * (1.0 - p) + hi * p + shimmer) * env
    return np.column_stack([sig * 0.92, sig * 0.95])


def apply_studio_reverb(stereo: np.ndarray, wet: float = 0.16) -> np.ndarray:
    """Warm short TV-studio room reverb via multi-tap stereo early reflections & soft tail."""
    ir_len = int(0.85 * SR)
    t = np.arange(ir_len) / SR
    ir_l = np.zeros(ir_len, dtype=np.float64)
    ir_r = np.zeros(ir_len, dtype=np.float64)
    # Early reflections (studio room geometry)
    taps = [
        (0.014, 0.34, 0.22), (0.023, 0.21, 0.33), (0.037, 0.26, 0.19),
        (0.052, 0.18, 0.25), (0.071, 0.16, 0.15), (0.094, 0.12, 0.14),
    ]
    for sec, gl, gr in taps:
        idx = int(sec * SR)
        ir_l[idx] += gl
        ir_r[idx] += gr
    # Smooth damped diffuse tail
    tail_env = np.exp(-t * 6.8) * np.clip((t - 0.025) / 0.03, 0.0, 1.0)
    ir_l += lp_filter(RNG.standard_normal(ir_len) * tail_env * 0.06, 3600.0, 2)
    ir_r += lp_filter(RNG.standard_normal(ir_len) * tail_env * 0.06, 3600.0, 2)

    wet_l = signal.fftconvolve(stereo[:, 0], ir_l, mode="full")[: len(stereo)]
    wet_r = signal.fftconvolve(stereo[:, 1], ir_r, mode="full")[: len(stereo)]
    return stereo * (1.0 - wet * 0.35) + np.column_stack([wet_l, wet_r]) * wet


def swing_offset(step_16: int) -> float:
    """Apply subtle late-night 16th-note swing on odd 16ths."""
    base = step_16 * (BEAT / 4.0)
    if step_16 % 2 == 1:
        base += 0.016  # tasty jazz-funk pocket
    return base


def build_track():
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)
    drums = np.zeros((N_SAMPLES, 2), dtype=np.float64)
    sfx = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # =====================================================================
    # ACT 1 (0.00 - 4.00s, Bars 1-2): BRAND STING — Warm Anticipation
    # =====================================================================
    # Opening studio sparkle chime on 0.00s + warm Rhodes Bbmaj9 -> C13 -> A7#9
    add_stereo(sfx, 0.00, swoosh(0.45, up=True, vel=0.30))
    add_stereo(mix, 0.02, vibraphone(77, 1.4, 0.32), amp=1.0, pan=-0.35)   # F5
    add_stereo(mix, 0.14, vibraphone(81, 1.4, 0.30), amp=1.0, pan=0.35)    # A5
    add_stereo(mix, 0.50, vibraphone(84, 1.2, 0.34), amp=1.0, pan=0.0)     # C6 (logo snap!)

    # Bar 1 (0.0-2.0s): Bbmaj9 (Bb3-D4-F4-A4-C5)
    add_stereo(mix, 0.00, rhodes_chord([58, 62, 65, 69, 72], 1.85, vel=0.72), amp=0.95)
    add_stereo(mix, 0.00, funk_bass(46, 0.90, accent=0.78), amp=0.85, pan=0.0)
    add_stereo(mix, 1.00, funk_bass(46, 0.45, accent=0.68), amp=0.80, pan=0.0)
    add_stereo(mix, 1.50, funk_bass(48, 0.45, accent=0.75), amp=0.82, pan=0.0)

    # Bar 2 (2.0-4.0s): C13 (C4-E4-Bb4-D5-A5) -> quick A7#9 push at 3.50s
    add_stereo(mix, 2.00, rhodes_chord([60, 64, 70, 74, 77], 1.35, vel=0.75), amp=0.95)
    add_stereo(mix, 2.00, funk_bass(48, 0.95, accent=0.80), amp=0.85, pan=0.0)
    add_stereo(mix, 3.00, funk_bass(45, 0.42, accent=0.82), amp=0.86, pan=0.0)
    add_stereo(mix, 3.50, rhodes_chord([57, 61, 67, 72], 0.44, vel=0.82, strum=0.008), amp=0.95)
    add_stereo(mix, 3.50, funk_bass(45, 0.22, accent=0.92), amp=0.92, pan=0.0)
    add_stereo(mix, 3.75, funk_bass(43, 0.22, accent=0.90), amp=0.90, pan=0.0)

    # Act 1 light studio groove: soft rim snaps on beats 2 & 4 + brushed hats
    for bar_idx in range(2):
        b0 = bar_idx * BAR
        add_stereo(drums, b0 + 0.00, kick(0.55), amp=0.72, pan=0.0)
        add_stereo(drums, b0 + 0.50, rim_snap(0.75), amp=0.85, pan=0.12)
        add_stereo(drums, b0 + 1.50, rim_snap(0.80), amp=0.88, pan=0.12)
        for s in range(0, 16, 2):
            add_stereo(drums, b0 + swing_offset(s), hihat(0.24 if s % 4 == 0 else 0.16), amp=0.75, pan=0.28)
    # Pickup snare + transition swoosh + studio ON AIR relay click into 4.00s!
    add_stereo(drums, 3.50, snare(0.68), amp=0.88, pan=-0.05)
    add_stereo(drums, 3.75, snare(0.88), amp=0.92, pan=-0.05)
    add_stereo(sfx, 3.62, swoosh(0.42, up=True, vel=0.52))
    add_stereo(sfx, 3.98, relay_click(0.72), amp=1.0, pan=0.0)

    # =====================================================================
    # CORE LATE-NIGHT FUNKY DRUM GROOVE HELPER (Bars 3-10: 4.0s - 20.0s)
    # =====================================================================
    def add_funk_drum_bar(bar_start: float, intensity: float = 1.0, fill: str = "none"):
        # Kick pattern: beat 1, & of 2 (1.25->1.375 syncopation), beat 3.5 (1.75)
        add_stereo(drums, bar_start + 0.00, kick(0.95 * intensity), amp=0.92, pan=0.0)
        add_stereo(drums, bar_start + swing_offset(6), kick(0.78 * intensity), amp=0.88, pan=0.0)
        add_stereo(drums, bar_start + 1.00, kick(0.88 * intensity), amp=0.90, pan=0.0)
        if fill == "none":
            add_stereo(drums, bar_start + swing_offset(14), kick(0.68 * intensity), amp=0.85, pan=0.0)

        # Crisp Snare on 2 (0.50s) & 4 (1.50s) + subtle funk ghost notes
        add_stereo(drums, bar_start + 0.50, snare(0.92 * intensity), amp=0.92, pan=-0.06)
        add_stereo(drums, bar_start + swing_offset(7), snare(0.32 * intensity, ghost=True), amp=0.80, pan=-0.08)
        add_stereo(drums, bar_start + swing_offset(9), snare(0.28 * intensity, ghost=True), amp=0.80, pan=-0.08)
        add_stereo(drums, bar_start + 1.50, snare(0.95 * intensity), amp=0.94, pan=-0.06)

        # Swung 16th hi-hats with open-hat lift on & of 4
        for s in range(16):
            if fill == "riser" and s >= 8:
                continue
            is_open = (s == 14 and fill == "none")
            vel = (0.42 if s % 4 == 0 else (0.30 if s % 2 == 0 else 0.19)) * intensity
            add_stereo(drums, bar_start + swing_offset(s), hihat(vel, open_hat=is_open), amp=0.82, pan=0.30)

        # Special bar-end fills
        if fill == "tom_funk":
            add_stereo(drums, bar_start + 1.25, snare(0.72), amp=0.90, pan=-0.06)
            add_stereo(drums, bar_start + 1.50, tom(185, 0.85), amp=0.90, pan=-0.22)
            add_stereo(drums, bar_start + 1.625, tom(150, 0.85), amp=0.90, pan=0.05)
            add_stereo(drums, bar_start + 1.75, tom(118, 0.92), amp=0.92, pan=0.28)
            add_stereo(drums, bar_start + 1.875, snare(0.88), amp=0.92, pan=-0.05)
        elif fill == "riser":
            # Accelerating snare build into the big title drop at 16.00s!
            hits = [1.00, 1.25, 1.50, 1.625, 1.75, 1.875]
            vels = [0.55, 0.65, 0.78, 0.84, 0.92, 1.00]
            for h, v in zip(hits, vels):
                add_stereo(drums, bar_start + h, snare(v), amp=0.95, pan=-0.04)
        elif fill == "climax_turn":
            add_stereo(drums, bar_start + 1.625, kick(0.95), amp=0.95, pan=0.0)
            add_stereo(drums, bar_start + 1.75, snare(0.96), amp=0.95, pan=-0.04)
            add_stereo(drums, bar_start + 1.875, tom(145, 0.88), amp=0.92, pan=0.20)

    # =====================================================================
    # ACT 2 (4.00 - 10.00s, Bars 3-5): GOING LIVE & HOST LEAP
    # =====================================================================
    # 4.00s: Crash shimmer + studio groove ignition!
    add_stereo(drums, 4.00, crash_cymbal(1.7, vel=0.38))
    add_funk_drum_bar(4.00, intensity=0.92)
    add_funk_drum_bar(6.00, intensity=0.98)
    add_funk_drum_bar(8.00, intensity=1.00, fill="tom_funk")

    # 4.50s: Warm neon ON AIR tally chime!
    add_stereo(mix, 4.50, vibraphone(81, 0.75, 0.36), amp=1.0, pan=-0.25)
    add_stereo(mix, 4.58, vibraphone(86, 0.85, 0.34), amp=1.0, pan=0.25)

    # Bar 3 (4.0-6.0s): Dm9 funk groove
    add_stereo(mix, 4.00, rhodes_chord([53, 57, 60, 64, 69], 0.90, vel=0.80), amp=0.92)
    add_stereo(mix, 5.25, rhodes_chord([53, 57, 60, 64, 69], 0.65, vel=0.72), amp=0.90)
    add_stereo(mix, 4.00, brass_section([62, 65, 69, 72], 0.36, vel=0.78), amp=0.88)
    add_stereo(mix, 5.75, brass_section([64, 67, 71, 74], 0.22, vel=0.74), amp=0.85)
    # Funk bass Bar 3 (D2=38, F2=41, G2=43, A2=45, C3=48, D3=50)
    for dt, note, d, acc in [(0.00, 38, 0.42, 1.0), (0.50, 50, 0.20, 0.82), (0.75, 48, 0.20, 0.78),
                             (1.00, 38, 0.36, 0.94), (1.375, 41, 0.24, 0.85), (1.625, 43, 0.18, 0.88), (1.75, 45, 0.22, 0.92)]:
        add_stereo(mix, 4.00 + dt, funk_bass(note, d, acc), amp=0.92, pan=0.0)

    # Bar 4 (6.0-8.0s): G13 — Host Leap reveal at 6.00s!
    add_stereo(mix, 6.00, rhodes_chord([55, 59, 64, 65, 69], 0.88, vel=0.82), amp=0.94)
    add_stereo(mix, 7.25, rhodes_chord([55, 59, 64, 65, 69], 0.65, vel=0.75), amp=0.92)
    add_stereo(mix, 6.00, brass_section([65, 69, 71, 76], 0.42, vel=0.85), amp=0.94)
    add_stereo(mix, 6.50, brass_section([67, 71, 74, 79], 0.24, vel=0.80), amp=0.90)  # punch on LEAP lower-third!
    # Catchy signature late-night horn/vibe hook!
    for t_m, n_m, d_m in [(6.75, 76, 0.22), (7.00, 79, 0.24), (7.25, 81, 0.32), (7.625, 79, 0.28)]:
        add_stereo(mix, t_m, brass_note(n_m, d_m, vel=0.58), amp=0.90, pan=0.22)
        add_stereo(mix, t_m, vibraphone(n_m, d_m + 0.15, vel=0.30), amp=0.85, pan=-0.22)
    for dt, note, d, acc in [(0.00, 43, 0.42, 1.0), (0.50, 55, 0.20, 0.84), (0.75, 53, 0.20, 0.80),
                             (1.00, 43, 0.36, 0.94), (1.375, 47, 0.22, 0.86), (1.625, 50, 0.18, 0.88), (1.75, 48, 0.22, 0.90)]:
        add_stereo(mix, 6.00 + dt, funk_bass(note, d, acc), amp=0.92, pan=0.0)

    # Bar 5 (8.0-10.0s): Bbmaj9 -> A7alt turnaround into Production Team
    add_stereo(mix, 8.00, rhodes_chord([58, 62, 65, 69, 72], 0.90, vel=0.80), amp=0.92)
    add_stereo(mix, 9.00, rhodes_chord([57, 61, 67, 70, 76], 0.88, vel=0.84), amp=0.94)
    add_stereo(mix, 8.00, brass_section([65, 69, 72, 74], 0.34, vel=0.78), amp=0.88)
    add_stereo(mix, 9.00, brass_section([67, 70, 73, 76], 0.38, vel=0.84), amp=0.90)
    for dt, note, d, acc in [(0.00, 46, 0.42, 1.0), (0.50, 46, 0.22, 0.84), (0.75, 48, 0.22, 0.85),
                             (1.00, 45, 0.40, 0.96), (1.50, 43, 0.22, 0.88), (1.75, 40, 0.22, 0.92)]:
        add_stereo(mix, 8.00 + dt, funk_bass(note, d, acc), amp=0.92, pan=0.0)
    # Transition swoosh into Act 3 (10.00s)
    add_stereo(sfx, 9.58, swoosh(0.44, up=True, vel=0.50))

    # =====================================================================
    # ACT 3 (10.00 - 16.00s, Bars 6-8): PRODUCTION TEAM + KRAMA FOX
    # =====================================================================
    add_stereo(drums, 10.00, crash_cymbal(1.6, vel=0.35))
    add_funk_drum_bar(10.00, intensity=0.96)
    add_funk_drum_bar(12.00, intensity=1.00)
    add_funk_drum_bar(14.00, intensity=1.05, fill="riser")

    # Bar 6 (10.0-12.0s): Dm9
    add_stereo(mix, 10.00, rhodes_chord([53, 57, 60, 64, 69], 0.88, vel=0.78), amp=0.90)
    add_stereo(mix, 11.25, rhodes_chord([53, 57, 60, 64, 69], 0.65, vel=0.74), amp=0.88)
    for dt, note, d, acc in [(0.00, 38, 0.42, 1.0), (0.50, 50, 0.20, 0.85), (0.75, 48, 0.20, 0.80),
                             (1.00, 38, 0.36, 0.95), (1.375, 41, 0.24, 0.86), (1.75, 45, 0.22, 0.92)]:
        add_stereo(mix, 10.00 + dt, funk_bass(note, d, acc), amp=0.92, pan=0.0)

    # Bar 7 (12.0-14.0s): G13
    add_stereo(mix, 12.00, rhodes_chord([55, 59, 64, 65, 69], 0.88, vel=0.80), amp=0.92)
    add_stereo(mix, 13.25, rhodes_chord([55, 59, 64, 65, 69], 0.65, vel=0.76), amp=0.90)
    add_stereo(mix, 13.50, brass_section([65, 69, 71, 76], 0.32, vel=0.78), amp=0.88)
    for dt, note, d, acc in [(0.00, 43, 0.42, 1.0), (0.50, 55, 0.20, 0.85), (0.75, 53, 0.20, 0.82),
                             (1.00, 43, 0.36, 0.95), (1.375, 47, 0.22, 0.88), (1.75, 48, 0.22, 0.92)]:
        add_stereo(mix, 12.00 + dt, funk_bass(note, d, acc), amp=0.92, pan=0.0)

    # 5 ascending jazzy vibraphone pops locked EXACTLY to the 5 team member names!
    # 10.50, 11.00, 11.50, 12.00, 12.50s (D minor pentatonic climb: D5, F5, G5, A5, C6)
    for idx, (t_pop, note_m) in enumerate([(10.50, 74), (11.00, 77), (11.50, 79), (12.00, 81), (12.50, 84)]):
        pan = -0.35 + idx * 0.12
        add_stereo(mix, t_pop, vibraphone(note_m, 0.52, vel=0.42), amp=1.0, pan=pan)

    # Bar 8 (14.0-16.0s): Bbmaj9 -> C13sus4 RISING SWELL into THE SROKNH SHOW!
    add_stereo(mix, 14.00, rhodes_chord([58, 62, 65, 69, 72], 0.92, vel=0.84), amp=0.94)
    add_stereo(mix, 15.00, rhodes_chord([60, 65, 70, 74, 77], 0.95, vel=0.90), amp=0.98)
    add_stereo(mix, 14.00, funk_bass(46, 0.48, 0.95), amp=0.94, pan=0.0)
    add_stereo(mix, 14.50, funk_bass(46, 0.46, 0.92), amp=0.94, pan=0.0)
    add_stereo(mix, 15.00, funk_bass(48, 0.46, 1.00), amp=0.98, pan=0.0)
    add_stereo(mix, 15.50, funk_bass(48, 0.24, 1.00), amp=1.00, pan=0.0)
    add_stereo(mix, 15.75, funk_bass(50, 0.24, 1.00), amp=1.00, pan=0.0)
    # Big rising horn swell + broadcast sweep into 16.00s!
    add_stereo(mix, 14.85, brass_section([65, 70, 74, 77], 1.12, vel=0.95, swell=True), amp=0.98)
    add_stereo(sfx, 14.95, riser_sweep(1.05, vel=0.52))

    # =====================================================================
    # ACT 4 (16.00 - 22.50s, Bars 9-11+): GRAND FINALE — THE SROKNH SHOW!
    # =====================================================================
    add_stereo(drums, 16.00, crash_cymbal(2.1, vel=0.52))
    add_funk_drum_bar(16.00, intensity=1.10)
    add_funk_drum_bar(18.00, intensity=1.12, fill="climax_turn")

    # Bar 9 (16.0-18.0s): Fmaj9 — Heroic triumphant late-night brass stabs!
    # 16.00 (THE + Emblem), 16.50 (SROKNH), 17.00 (SHOW!)
    add_stereo(mix, 16.00, rhodes_chord([53, 57, 60, 64, 67, 72], 1.85, vel=0.92), amp=0.98)
    add_stereo(mix, 16.00, brass_section([65, 69, 72, 76, 81], 0.44, vel=1.04), amp=1.06)
    add_stereo(mix, 16.50, brass_section([67, 72, 76, 79], 0.34, vel=0.98), amp=1.02)
    add_stereo(mix, 17.00, brass_section([69, 72, 76, 81], 0.62, vel=1.06), amp=1.08)
    # Triumphant brass melody call-back (17.50 - 18.00)
    add_stereo(mix, 17.50, brass_note(81, 0.22, vel=0.70), amp=0.95, pan=0.15)
    add_stereo(mix, 17.75, brass_note(84, 0.26, vel=0.74), amp=0.98, pan=-0.15)
    for dt, note, d, acc in [(0.00, 41, 0.46, 1.05), (0.50, 53, 0.22, 0.92), (0.75, 52, 0.20, 0.88),
                             (1.00, 41, 0.38, 1.00), (1.375, 45, 0.22, 0.90), (1.75, 48, 0.24, 0.96)]:
        add_stereo(mix, 16.00 + dt, funk_bass(note, d, acc), amp=0.98, pan=0.0)

    # Bar 10 (18.0-20.0s): Dm9 -> G13 -> C13 triumphant resolution setup!
    # 18.00 (SERIOUS TALK. SOMETIMES.), 19.00 (HOSTED BY LEAP)
    add_stereo(mix, 18.00, rhodes_chord([53, 57, 60, 64, 69], 0.92, vel=0.88), amp=0.96)
    add_stereo(mix, 19.00, rhodes_chord([55, 59, 64, 65, 69], 0.48, vel=0.90), amp=0.96)
    add_stereo(mix, 19.50, rhodes_chord([58, 62, 64, 69, 72], 0.46, vel=0.92), amp=0.98)
    add_stereo(mix, 18.00, brass_section([62, 65, 69, 74], 0.40, vel=0.92), amp=0.96)
    add_stereo(mix, 19.00, brass_section([65, 69, 71, 76], 0.38, vel=0.94), amp=0.98)
    add_stereo(mix, 19.50, brass_section([67, 70, 74, 79], 0.44, vel=1.00), amp=1.02)
    for dt, note, d, acc in [(0.00, 38, 0.44, 1.00), (0.50, 45, 0.44, 0.94),
                             (1.00, 43, 0.44, 0.98), (1.50, 48, 0.44, 1.04)]:
        add_stereo(mix, 18.00 + dt, funk_bass(note, d, acc), amp=0.98, pan=0.0)

    # Beat 41 (20.00s): ICONIC LATE-NIGHT BIG-BAND BUTTON CHORD! (Fmaj9/13 — warm & proud!)
    add_stereo(drums, 20.00, kick(1.12), amp=1.02, pan=0.0)
    add_stereo(drums, 20.00, snare(0.95), amp=0.92, pan=-0.04)
    add_stereo(drums, 20.00, crash_cymbal(2.35, vel=0.58))
    add_stereo(mix, 20.00, funk_bass(41, 2.20, accent=1.06), amp=1.04, pan=0.0)
    add_stereo(mix, 20.00, rhodes_chord([53, 57, 60, 64, 67, 74, 77], 2.25, vel=0.96, strum=0.016), amp=1.04)
    add_stereo(mix, 20.00, brass_section([65, 69, 72, 76, 79, 81], 1.30, vel=1.08), amp=1.06)
    # Shimmering late-night sparkle arpeggio tail (20.00 - 20.50s)
    for k, m in enumerate([77, 81, 84, 88, 93]):
        add_stereo(mix, 20.04 + k * 0.08, vibraphone(m, 1.85, vel=0.36), amp=0.95, pan=-0.4 + k * 0.2)

    # =====================================================================
    # MIXING, STUDIO REVERB, SMOOTH FADE-OUT & LOUDNESS NORMALIZATION
    # =====================================================================
    wet_music = apply_studio_reverb(mix, wet=0.20)
    wet_drums = apply_studio_reverb(drums, wet=0.11)
    master = wet_music * 0.80 + wet_drums * 0.72 + sfx * 0.85

    # Gentle warm master compression/saturation
    master = np.tanh(master * 1.12) * 0.92

    # Clean fade-out tail (21.90s -> 22.48s) so zero abrupt click at end
    fade_start = int(21.85 * SR)
    fade_end = int(22.48 * SR)
    fade_curve = np.linspace(1.0, 0.0, fade_end - fade_start) ** 1.6
    master[fade_start:fade_end] *= fade_curve[:, None]
    master[fade_end:] = 0.0

    # Peak safety before loudnorm
    peak = np.max(np.abs(master))
    if peak > 0:
        master = master / peak * 0.92

    RAW_WAV.parent.mkdir(parents=True, exist_ok=True)
    sf.write(RAW_WAV, master, SR, subtype="PCM_16")

    # Broadcast loudness normalize (-14.5 LUFS, true peak -1.5 dBTP) via FFmpeg
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(RAW_WAV),
            "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=8",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(OUT_WAV),
        ],
        check=True,
    )
    RAW_WAV.unlink(missing_ok=True)

    # Save beat/cue manifest for deterministic visual sync
    manifest = {
        "bpm": BPM,
        "beat_s": BEAT,
        "bar_s": BAR,
        "duration_s": DURATION,
        "acts": [
            {"id": "brand", "start": 0.0, "end": 4.0, "label": "Sroknh Presents"},
            {"id": "studio", "start": 4.0, "end": 10.0, "label": "ON AIR + Host Leap"},
            {"id": "team", "start": 10.0, "end": 16.0, "label": "Production Team + Krama Fox"},
            {"id": "finale", "start": 16.0, "end": 22.5, "label": "The Sroknh Show Finale"},
        ],
        "cues": {
            "logo_hit": 0.50,
            "presents_in": 1.50,
            "wipe_to_studio": 3.70,
            "studio_drop": 4.00,
            "on_air_glow": 4.50,
            "host_reveal": 6.00,
            "host_lower_third": 6.50,
            "wipe_to_team": 9.65,
            "team_drop": 10.00,
            "team_names": [10.50, 11.00, 11.50, 12.00, 12.50],
            "riser_start": 15.00,
            "finale_drop": 16.00,
            "word_sroknh": 16.50,
            "word_show": 17.00,
            "tagline_in": 18.00,
            "host_badge_in": 19.00,
            "button_chord": 20.00,
            "fade_out": 21.85,
        },
    }
    BEATS_JSON.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Built {OUT_WAV} ({DURATION:.2f}s @ {SR}Hz stereo) and {BEATS_JSON}")


if __name__ == "__main__":
    build_track()
