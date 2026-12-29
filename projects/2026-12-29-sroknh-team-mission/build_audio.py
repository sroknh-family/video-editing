"""Build timed multi-speaker voice track with emotional & comic pauses,
plus a mood-shifting cartoon music bed (funny 2AM -> heartfelt emotional ->
warm playful office + stomach growl -> joyful uplifting finale) & SFX.
"""
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PROJ = Path(__file__).resolve().parent
RAW_WAV = PROJ / "voice" / "voice.wav"
RAW_SRT = PROJ / "voice" / "voice.srt"
TIMED_RAW = PROJ / "voice" / "_voice-timed-raw.wav"
TIMED_WAV = PROJ / "voice" / "voice-timed.wav"
TIMINGS_JSON = PROJ / "voice" / "timings.json"
BEAT_WAV = PROJ / "voice" / "beat.wav"

EXTRA_GAPS = {
    1: 0.55,   # 2:00 AM clock tick, sleepy Ah Songha nods off
    2: 0.45,   # Ah Songha springs awake in shock (boing!)
    3: 0.70,   # Emotional cut to Grandma waiting alone by paper gate sign
    5: 0.65,   # Emotional cut to homesick student Dara in evening rain
    7: 0.65,   # Warm bright cut back to Sroknh team office
    9: 0.78,   # SILENT COMIC GAG: cartoon stomach growl rumble!
    10: 0.60,  # Uplifting transition to Grandma tapping sroknh.com
    12: 0.60,  # Heartwarming golden key handover in sunlit room
    13: 0.55,  # Whole cast mission outro
}
OUTRO_TAIL = 2.20


def parse_srt_time(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000.0


def parse_srt(path):
    items = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip()):
        lines = block.strip().splitlines()
        if len(lines) >= 3:
            idx = int(lines[0].strip())
            a, b = lines[1].split("-->")
            items.append((idx, parse_srt_time(a.strip()), parse_srt_time(b.strip()), " ".join(lines[2:]).strip()))
    return items


def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def add_stereo(buf, start_s, sig, amp=1.0, pan=0.0):
    i0 = int(start_s * SR)
    if i0 < 0 or i0 >= len(buf) or len(sig) == 0:
        return
    i1 = min(len(buf), i0 + len(sig))
    s = sig[: i1 - i0] * amp
    lg = np.cos((pan + 1) * np.pi / 4)
    rg = np.sin((pan + 1) * np.pi / 4)
    buf[i0:i1, 0] += s * lg
    buf[i0:i1, 1] += s * rg


def marimba(freq, dur=0.40):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 9.5) * (1.0 - np.exp(-t * 240.0))
    return (0.85 * np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 24.0)) * env


def warm_piano(freq, dur=1.9):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 1.65) * (1.0 - np.exp(-t * 140.0)) * np.clip((dur - t) / 0.15, 0, 1)
    sig = (
        0.68 * np.sin(2 * np.pi * freq * t)
        + 0.22 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.4)
        + 0.10 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 4.0)
    )
    return sig * env


def pizz_bass(freq, dur=0.36):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 7.5) * (1.0 - np.exp(-t * 170.0))
    return (0.82 * np.sin(2 * np.pi * freq * t) + 0.18 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 15.0)) * env


def woodblock(freq=900, dur=0.06):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 55.0) * (1.0 - np.exp(-t * 800.0))
    return (0.75 * np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 1.48 * t)) * env


def chime(freq, dur=0.85):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 4.2) * (1.0 - np.exp(-t * 320.0))
    return (0.72 * np.sin(2 * np.pi * freq * t) + 0.20 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 6.5) + 0.08 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 11.0)) * env


def boing(f0=185, f1=450, dur=0.36):
    t = np.arange(int(dur * SR)) / SR
    wobble = 1.0 + 0.16 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4.5)
    freq = (f0 + (f1 - f0) * (1.0 - np.exp(-t * 8.0))) * wobble
    ph = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 5.0) * (1.0 - np.exp(-t * 300.0))
    return np.sin(ph) * env


def stomach_growl(dur=0.68):
    # Funny low bubbling cartoon tummy rumble!
    t = np.arange(int(dur * SR)) / SR
    f = 95.0 + 28.0 * np.sin(2 * np.pi * 13 * t) - 22.0 * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    am = 0.65 + 0.35 * np.sin(2 * np.pi * 19 * t)
    env = np.sin(np.pi * t / dur) ** 0.75
    return (0.72 * np.sin(ph) + 0.28 * np.sin(2 * ph)) * am * env


def pop_sfx(f0=380, f1=840, dur=0.10):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * (t / dur)) / SR
    env = np.exp(-t * 24.0) * (1.0 - np.exp(-t * 450.0))
    return np.sin(ph) * env


def whoosh(dur=0.36):
    n = int(dur * SR)
    noise = np.convolve(np.random.default_rng(7).standard_normal(n), np.ones(24) / 24, mode="same")
    return noise * np.sin(np.pi * np.arange(n) / n) ** 2


def putter(dur=1.7):  # tuk-tuk going past
    t = np.arange(int(dur * SR)) / SR
    pulse = np.maximum(0, np.sin(2 * np.pi * 21 * t)) ** 6
    return np.sin(2 * np.pi * 92 * t) * pulse * np.sin(np.pi * t / dur) ** 1.5


def pad_chord(freqs, dur=2.6):
    t = np.arange(int(dur * SR)) / SR
    env = np.clip(t / 0.25, 0, 1) * np.clip((dur - t) / 0.75, 0, 1)
    sig = sum(np.sin(2 * np.pi * f * t) + 0.16 * np.sin(2 * np.pi * f * 2 * t) for f in freqs) / len(freqs)
    return sig * env


def main():
    raw, sr = sf.read(RAW_WAV)
    assert sr == SR
    if raw.ndim > 1:
        raw = raw.mean(axis=1)

    srt_items = parse_srt(RAW_SRT)
    parts, timings = [], []
    now = 0.0
    for idx, a, b, text in srt_items:
        gap = EXTRA_GAPS.get(idx, 0.0)
        if gap > 0:
            parts.append(np.zeros(int(round(gap * SR)), dtype=raw.dtype))
            now += gap
        seg = raw[int(round(a * SR)) : int(round(b * SR))]
        seg_len = len(seg) / SR
        timings.append({"id": idx, "start": round(now, 3), "end": round(now + seg_len, 3), "text": text})
        parts.append(seg)
        now += seg_len
        pause = 0.25
        parts.append(np.zeros(int(round(pause * SR)), dtype=raw.dtype))
        now += pause

    parts.append(np.zeros(int(round(OUTRO_TAIL * SR)), dtype=raw.dtype))
    now += OUTRO_TAIL
    total_dur = round(now, 2)
    N = int(round(total_dur * SR))

    timed = np.concatenate(parts)
    timed = np.pad(timed, (0, max(0, N - len(timed))))[:N]
    sf.write(TIMED_RAW, timed, SR)

    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-v", "error",
        "-i", str(TIMED_RAW),
        "-af", "aformat=sample_fmts=fltp,highpass=f=80,loudnorm=I=-14.5:TP=-1.5:LRA=7,volume=2.6dB,alimiter=limit=0.84:level=false",
        "-ar", str(SR), "-ac", "2", str(TIMED_WAV),
    ], check=True)
    TIMED_RAW.unlink(missing_ok=True)
    TIMINGS_JSON.write_text(json.dumps({"duration": total_dur, "lines": timings}, ensure_ascii=False, indent=2), encoding="utf-8")

    L = {x["id"]: x for x in timings}
    bed = np.zeros((N, 2), dtype=np.float64)
    sfx = np.zeros((N, 2), dtype=np.float64)

    t_sad_start = L[3]["start"] - 0.70
    t_team_back = L[7]["start"] - 0.65
    t_payoff = L[10]["start"] - 0.60
    t_outro_end = total_dur - 2.3

    # 1. ACT 1 (0 -> t_sad_start): Playful late-night 2 AM quirky pizzicato bounce
    beat_fun = 60.0 / 114.0
    prog_fun = [(48, [64, 67, 72, 67]), (55, [67, 71, 74, 71]), (57, [64, 69, 72, 69]), (53, [65, 69, 72, 69])]
    t, bar = 0.4, 0
    while t < t_sad_start - 0.15:
        bm, arp = prog_fun[bar % len(prog_fun)]
        for step in range(4):
            ts = t + step * (beat_fun * 0.5)
            if ts >= t_sad_start - 0.15:
                break
            if step in (0, 2):
                add_stereo(bed, ts, pizz_bass(midi_to_hz(bm), 0.30), amp=0.26)
            add_stereo(bed, ts, marimba(midi_to_hz(arp[step]), 0.28), amp=0.20, pan=0.2 if step % 2 else -0.2)
        t += beat_fun * 2.0
        bar += 1

    # 2. ACT 2 (t_sad_start -> t_team_back): Gentle emotional piano arpeggios (Am - F - C - G)
    # Touching, warm, never melodramatic or harsh!
    emo_chords = [
        [57, 60, 64, 69],  # Am
        [53, 57, 60, 65],  # F
        [48, 55, 60, 64],  # C
        [55, 59, 62, 67],  # G
    ]
    t, bar = t_sad_start + 0.05, 0
    while t < t_team_back - 0.2:
        ch = emo_chords[bar % len(emo_chords)]
        add_stereo(bed, t, warm_piano(midi_to_hz(ch[0] - 12), 2.3), amp=0.22, pan=-0.1)
        for k, note in enumerate(ch):
            ts = t + k * 0.45
            if ts < t_team_back - 0.15:
                add_stereo(bed, ts, warm_piano(midi_to_hz(note), 1.7), amp=0.18, pan=-0.2 + k * 0.14)
        t += 1.95
        bar += 1

    # 3. ACT 3 (t_team_back -> t_payoff): Warm cheerful team building groove!
    t, bar = t_team_back + 0.1, 0
    while t < t_payoff - 0.15:
        bm, arp = prog_fun[bar % len(prog_fun)]
        for step in range(4):
            ts = t + step * (beat_fun * 0.5)
            if ts >= t_payoff - 0.15 or (L[9]["start"] - 0.78 <= ts < L[9]["start"]):
                continue
            if step in (0, 2):
                add_stereo(bed, ts, pizz_bass(midi_to_hz(bm), 0.30), amp=0.26)
            add_stereo(bed, ts, marimba(midi_to_hz(arp[step]), 0.28), amp=0.21, pan=0.2 if step % 2 else -0.2)
            if step in (1, 3):
                add_stereo(bed, ts, woodblock(920 if step == 1 else 760), amp=0.06)
        t += beat_fun * 2.0
        bar += 1

    # 4. ACT 4 (t_payoff -> t_outro_end): Uplifting warm inspiring major-key piano + marimba!
    prog_up = [
        (53, [65, 69, 72, 77]),  # F
        (55, [67, 71, 74, 79]),  # G
        (48, [64, 67, 72, 76]),  # C
        (57, [64, 69, 72, 76]),  # Am
    ]
    t, bar = t_payoff + 0.05, 0
    while t < t_outro_end:
        bm, arp = prog_up[bar % len(prog_up)]
        add_stereo(bed, t, warm_piano(midi_to_hz(bm), 1.4), amp=0.22)
        for step in range(4):
            ts = t + step * (beat_fun * 0.5)
            if ts >= t_outro_end:
                break
            add_stereo(bed, ts, marimba(midi_to_hz(arp[step]), 0.32), amp=0.22, pan=0.2 if step % 2 else -0.2)
        t += beat_fun * 2.0
        bar += 1

    # Warm heartfelt resolving final C-major chord
    add_stereo(bed, total_dur - 2.6, pad_chord([midi_to_hz(48), midi_to_hz(60), midi_to_hz(64), midi_to_hz(67), midi_to_hz(72), midi_to_hz(76)], 2.4), amp=0.34)

    # ===== BEAT-SYNCED SFX =====
    # 2 AM clock tick-tock at start
    add_stereo(sfx, 0.08, woodblock(1150), amp=0.22, pan=-0.2)
    add_stereo(sfx, 0.38, woodblock(860), amp=0.20, pan=0.2)
    # Ah Songha jumps awake!
    add_stereo(sfx, L[2]["start"] - 0.38, boing(195, 480, 0.34), amp=0.30)
    # Back to office chime
    for k, m in enumerate([72, 76, 79]):
        add_stereo(sfx, t_team_back + 0.08 + k * 0.06, chime(midi_to_hz(m), 0.55), amp=0.18)
    # SILENT COMIC STOMACH GROWL before Line 9!
    add_stereo(sfx, L[9]["start"] - 0.72, stomach_growl(0.62), amp=0.52)
    add_stereo(sfx, L[9]["start"] - 0.14, boing(210, 500, 0.25), amp=0.25)
    # Grandma posts on sroknh.com: bright uplifting harp + UI tap!
    for k, m in enumerate([69, 72, 76, 79, 84]):
        add_stereo(sfx, t_payoff + 0.05 + k * 0.055, chime(midi_to_hz(m), 0.70), amp=0.20)
    add_stereo(sfx, L[10]["start"] + 1.5, pop_sfx(480, 960), amp=0.26)
    add_stereo(sfx, L[11]["start"] + 1.8, pop_sfx(520, 1040), amp=0.28)
    # Golden key handover sparkle fanfare!
    for k, m in enumerate([72, 76, 79, 84, 88]):
        add_stereo(sfx, L[12]["start"] - 0.52 + k * 0.065, chime(midi_to_hz(m), 0.90), amp=0.24)
    # Final mission glow chime
    for k, m in enumerate([76, 79, 84]):
        add_stereo(sfx, L[13]["end"] - 0.8 + k * 0.08, chime(midi_to_hz(m), 1.1), amp=0.22)

    # Version 2: sounds for the new shots
    for ts in (26.58, 39.93, 49.18, 53.13):
        add_stereo(sfx, ts, whoosh(), amp=0.55)
    add_stereo(sfx, 8.25, putter(1.6), amp=0.30, pan=0.3)
    add_stereo(sfx, 23.1, putter(1.7), amp=0.24, pan=-0.2)
    for ts in (6.10, 6.44):
        add_stereo(sfx, ts, woodblock(420), amp=0.30)
    add_stereo(sfx, 6.72, boing(260, 620, 0.30), amp=0.26)
    add_stereo(sfx, 7.12, pop_sfx(520, 1040), amp=0.30)
    for k in range(4):
        add_stereo(sfx, 12.95 + k * 0.5, woodblock(980), amp=0.13)
    add_stereo(sfx, 15.92, boing(330, 140, 0.32), amp=0.18)
    add_stereo(sfx, 24.92, pop_sfx(), amp=0.24)
    add_stereo(sfx, 25.72, boing(220, 110, 0.34), amp=0.30)
    for k, m in enumerate([72, 76, 79]):
        add_stereo(sfx, 32.25 + k * 0.22, pop_sfx(midi_to_hz(m) * .7, midi_to_hz(m) * 1.4), amp=0.24)
    add_stereo(sfx, 38.22, chime(midi_to_hz(84), 0.8), amp=0.22)

    # Automatic sidechain ducking from voice
    v_audio, _ = sf.read(TIMED_WAV)
    mono = v_audio.mean(axis=1) if v_audio.ndim == 2 else v_audio
    v = np.zeros(N, dtype=np.float64)
    v[: min(N, len(mono))] = np.abs(mono[: min(N, len(mono))])
    env = np.convolve(v, np.ones(int(0.11 * SR)) / int(0.11 * SR), mode="same")
    speaking = np.clip((env - 0.010) / 0.030, 0.0, 1.0)
    speaking = np.convolve(speaking, np.ones(int(0.18 * SR)) / int(0.18 * SR), mode="same")
    duck = (0.58 - 0.35 * speaking)[:, None]

    mix = bed * duck + sfx * 0.72
    fade = int(0.8 * SR)
    mix[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]
    peak = np.max(np.abs(mix))
    if peak > 0.78:
        mix *= 0.78 / peak

    sf.write(BEAT_WAV, mix.astype(np.float32), SR)
    print(f"Total duration: {total_dur:.2f}s | {len(timings)} lines")
    for x in timings:
        print(f"  L{x['id']:02d}: {x['start']:6.3f} --> {x['end']:6.3f} | {x['text']}")


if __name__ == "__main__":
    main()
