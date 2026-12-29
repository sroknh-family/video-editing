"""Build timed multi-speaker voice track with silent comic reaction gags,
plus a lively ducked cartoon comedy beat & beat-synced cartoon SFX.

Outputs:
  voice/voice-timed.wav  (48 kHz stereo, leveled cleanly)
  voice/timings.json     (exact start/end seconds of all 14 lines + total duration)
  voice/beat.wav         (48 kHz stereo ducked cartoon comedy beat + SFX)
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

# Extra silent comic reaction beat inserted BEFORE line index (1-based)
EXTRA_GAPS = {
    1: 0.65,   # Dara walks onto Phnom Penh street before cheering
    3: 0.45,   # Cut to Uncle Landlord waving smugly
    4: 0.85,   # Tiny room slams closed around Dara -> eyes bug out -> pause -> shout!
    5: 0.35,   # Cut to Dara scrolling Facebook on phone
    6: 1.25,   # Bulb flickers -> giant tokay gecko drops & blinks -> Dara jumps -> scream!
    7: 0.90,   # Dara trudges up endless 5-floor stairs -> collapses -> gasps!
    8: 0.35,   # Cut to strict landlord wagging finger
    9: 0.80,   # Dusk street under tree -> raincloud rolls in -> sad line
    10: 0.85,  # Phone rings -> Friend runs in waving glowing phone -> golden burst!
    11: 0.35,  # Interactive sroknh.com phone zooms center
    12: 0.80,  # Sunlit room AC breeze + confetti -> Dara leaps cheering!
    14: 0.50,  # Brand outro transition
}
OUTRO_TAIL = 2.20


def parse_srt_time(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000.0


def parse_srt(path):
    text = path.read_text(encoding="utf-8").strip()
    items = []
    for block in re.split(r"\n\s*\n", text):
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


def marimba(freq, dur=0.38):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 10.0) * (1.0 - np.exp(-t * 240.0))
    return (0.85 * np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 26.0)) * env


def pizz_bass(freq, dur=0.35):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 8.0) * (1.0 - np.exp(-t * 180.0))
    return (0.8 * np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 16.0)) * env


def woodblock(freq=920, dur=0.065):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 52.0) * (1.0 - np.exp(-t * 800.0))
    return (0.75 * np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 1.48 * t)) * env


def chime(freq, dur=0.8):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 4.5) * (1.0 - np.exp(-t * 320.0))
    return (0.72 * np.sin(2 * np.pi * freq * t) + 0.20 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 7.0) + 0.08 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 12.0)) * env


def boing(f0=180, f1=420, dur=0.36):
    t = np.arange(int(dur * SR)) / SR
    wobble = 1.0 + 0.16 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4.5)
    freq = (f0 + (f1 - f0) * (1.0 - np.exp(-t * 8.0))) * wobble
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 5.0) * (1.0 - np.exp(-t * 300.0))
    return np.sin(phase) * env


def slide_down(f0=780, f1=195, dur=0.52):
    t = np.arange(int(dur * SR)) / SR
    freq = f0 * ((f1 / f0) ** (t / dur))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 2.2) * (1.0 - np.exp(-t * 200.0)) * np.clip((dur - t) / 0.08, 0, 1)
    return np.sin(phase) * env


def pop_sfx(f0=340, f1=780, dur=0.10):
    t = np.arange(int(dur * SR)) / SR
    phase = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * (t / dur)) / SR
    env = np.exp(-t * 24.0) * (1.0 - np.exp(-t * 450.0))
    return np.sin(phase) * env


def gecko_chirp():
    # Playful cartoonish two-note "tok-kae!" chirp
    sig = np.zeros(int(0.45 * SR))
    for off, f0, f1, d in [(0.0, 520, 380, 0.12), (0.17, 680, 340, 0.22)]:
        t = np.arange(int(d * SR)) / SR
        freq = f0 + (f1 - f0) * (t / d)
        ph = 2 * np.pi * np.cumsum(freq) / SR
        env = np.sin(np.pi * t / d) ** 0.8
        n = (0.75 * np.sin(ph) + 0.25 * np.sin(2 * ph)) * env
        i0 = int(off * SR)
        sig[i0 : i0 + len(n)] += n
    return sig


def dun_dun():
    sig = np.zeros(int(0.68 * SR))
    for off, f, d, a in [(0.0, 138.6, 0.24, 0.72), (0.18, 98.0, 0.48, 1.0)]:
        t = np.arange(int(d * SR)) / SR
        f_drop = f * (1.0 + 0.14 * np.exp(-t * 28.0))
        ph = 2 * np.pi * np.cumsum(f_drop) / SR
        env = np.exp(-t * 5.2) * (1.0 - np.exp(-t * 220.0))
        n = (0.76 * np.sin(ph) + 0.24 * np.sin(2 * ph) * np.exp(-t * 9.0)) * env * a
        i0 = int(off * SR)
        sig[i0 : i0 + len(n)] += n
    return sig


def phone_ring():
    sig = np.zeros(int(0.75 * SR))
    for off, f in [(0.0, 1318.5), (0.12, 1568.0), (0.32, 1318.5), (0.44, 1975.5)]:
        n = chime(f, 0.30)
        i0 = int(off * SR)
        i1 = min(len(sig), i0 + len(n))
        sig[i0:i1] += n[: i1 - i0]
    return sig


def pad_chord(freqs, dur=2.2):
    t = np.arange(int(dur * SR)) / SR
    env = np.clip(t / 0.2, 0, 1) * np.clip((dur - t) / 0.55, 0, 1)
    sig = sum(np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 2 * t) for f in freqs) / len(freqs)
    return sig * env


def main():
    raw, sr = sf.read(RAW_WAV)
    assert sr == SR
    if raw.ndim > 1:
        raw = raw.mean(axis=1)

    srt_items = parse_srt(RAW_SRT)
    parts = []
    timings = []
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
        # Standard crisp cartoon inter-line pause (0.25s)
        pause = 0.25
        parts.append(np.zeros(int(round(pause * SR)), dtype=raw.dtype))
        now += pause

    # Outro tail
    parts.append(np.zeros(int(round(OUTRO_TAIL * SR)), dtype=raw.dtype))
    now += OUTRO_TAIL
    total_dur = round(now, 2)
    N = int(round(total_dur * SR))

    timed = np.concatenate(parts)
    if len(timed) < N:
        timed = np.pad(timed, (0, N - len(timed)))
    else:
        timed = timed[:N]

    sf.write(TIMED_RAW, timed, SR)
    # Level cleanly in float with zero clipping to -14.5 LUFS stereo
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-v", "error",
        "-i", str(TIMED_RAW),
        "-af", "aformat=sample_fmts=fltp,highpass=f=80,loudnorm=I=-14.5:TP=-1.5:LRA=7",
        "-ar", str(SR), "-ac", "2", str(TIMED_WAV),
    ], check=True)
    TIMED_RAW.unlink(missing_ok=True)

    # Save exact timings for index.html
    out_meta = {"duration": total_dur, "lines": timings}
    TIMINGS_JSON.write_text(json.dumps(out_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    # Build cartoon comedy beat + SFX synced to the exact timings!
    L = {x["id"]: x for x in timings}
    bed = np.zeros((N, 2), dtype=np.float64)
    sfx = np.zeros((N, 2), dtype=np.float64)
    beat = 60.0 / 118.0  # bouncy cartoon 118 BPM

    # Act 1 (0 -> L[4] start - 0.85): Sunny hopeful arrival & Uncle pitch
    t_s2_shock = L[4]["start"] - 0.85
    t_sad_start = L[9]["start"] - 0.80
    t_rescue = L[10]["start"] - 0.85
    t_outro = L[14]["start"] - 0.50

    prog_happy = [
        (48, [64, 67, 72, 67]),  # C
        (55, [67, 71, 74, 71]),  # G
        (57, [64, 69, 72, 69]),  # Am
        (53, [65, 69, 72, 69]),  # F
    ]
    prog_comic = [
        (50, [62, 65, 69, 65]),  # Dm
        (55, [67, 71, 74, 67]),  # G
        (48, [64, 67, 72, 64]),  # C
        (57, [64, 69, 72, 67]),  # Am
    ]

    t, bar = 0.0, 0
    while t < total_dur - 1.8:
        if t_sad_start <= t < t_rescue:
            t += beat * 2.0
            continue
        prog = prog_comic if (t_s2_shock <= t < t_sad_start) else prog_happy
        bass_m, arp = prog[bar % len(prog)]
        for step in range(4):
            ts = t + step * (beat * 0.5)
            if ts >= total_dur - 1.8 or (t_sad_start <= ts < t_rescue):
                break
            if step in (0, 2):
                add_stereo(bed, ts, pizz_bass(midi_to_hz(bass_m), 0.30), amp=0.28, pan=-0.1)
            add_stereo(bed, ts, marimba(midi_to_hz(arp[step]), 0.28), amp=0.22, pan=0.22 if step % 2 else -0.22)
            if step in (1, 3):
                add_stereo(bed, ts, woodblock(950 if step == 1 else 780), amp=0.07, pan=-0.15 if step == 1 else 0.15)
        t += beat * 2.0
        bar += 1

    # Sad twilight minor chord under tree
    add_stereo(bed, t_sad_start + 0.05, pad_chord([midi_to_hz(57), midi_to_hz(60), midi_to_hz(64)], max(1.5, t_rescue - t_sad_start)), amp=0.24)
    # Final cheerful resolving C-major chord on outro
    add_stereo(bed, total_dur - 2.4, pad_chord([midi_to_hz(48), midi_to_hz(60), midi_to_hz(64), midi_to_hz(67), midi_to_hz(72)], 2.2), amp=0.34)

    # ===== BEAT-SYNCED CARTOON SFX =====
    # 0.05s: Opening footsteps & happy jump sparkle
    for k in range(3):
        add_stereo(sfx, 0.12 + k * 0.18, woodblock(420 + k * 40), amp=0.18)
    for k, m in enumerate([72, 76, 79, 84]):
        add_stereo(sfx, L[1]["start"] - 0.05 + k * 0.06, chime(midi_to_hz(m), 0.55), amp=0.20)

    # Line 3: Uncle cash register ding on "$50"
    add_stereo(sfx, L[3]["start"] + 1.5, chime(midi_to_hz(84), 0.45), amp=0.28, pan=0.2)
    add_stereo(sfx, L[3]["start"] + 1.58, chime(midi_to_hz(88), 0.55), amp=0.28, pan=-0.2)

    # Silent gag before Line 4: Tiny room slams shut -> slide whistle down + comic boing!
    add_stereo(sfx, L[4]["start"] - 0.80, slide_down(760, 210, 0.48), amp=0.32)
    add_stereo(sfx, L[4]["start"] - 0.30, boing(190, 460, 0.30), amp=0.28)

    # Line 5: Dreamy Facebook room sparkle
    for k, m in enumerate([72, 76, 79, 83, 88]):
        add_stereo(sfx, L[5]["start"] + 1.3 + k * 0.05, chime(midi_to_hz(m), 0.65), amp=0.18)

    # Silent gag before Line 6: Flicker buzz -> GIANT GECKO drops + "tok-kae!" + dun-dun + jump boing!
    add_stereo(sfx, L[6]["start"] - 1.15, dun_dun(), amp=0.45)
    add_stereo(sfx, L[6]["start"] - 0.62, gecko_chirp(), amp=0.40, pan=-0.25)
    add_stereo(sfx, L[6]["start"] - 0.25, boing(220, 520, 0.30), amp=0.30, pan=0.2)

    # Silent gag before Line 7: Climbing stairs footsteps + exhausted slide down
    for k in range(5):
        add_stereo(sfx, L[7]["start"] - 0.85 + k * 0.13, marimba(midi_to_hz(68 - k * 2), 0.20), amp=0.26)

    # Line 8: Strict landlord boss thump + 3 red rule stamp pops!
    add_stereo(sfx, L[8]["start"] - 0.25, dun_dun(), amp=0.38)
    for k, off in enumerate([0.35, 1.35, 2.20]):
        add_stereo(sfx, L[8]["start"] + off, pop_sfx(360 + k * 40, 760 + k * 60), amp=0.30)

    # Silent gag before Line 10: Incoming phone ring!
    add_stereo(sfx, L[10]["start"] - 0.82, phone_ring(), amp=0.35)

    # Line 11: Interactive sroknh.com phone rises + UI tap bloops!
    for k, m in enumerate([69, 72, 76, 79, 84]):
        add_stereo(sfx, L[11]["start"] - 0.30 + k * 0.055, chime(midi_to_hz(m), 0.65), amp=0.20)
    add_stereo(sfx, L[11]["start"] + 0.90, pop_sfx(480, 920), amp=0.26)
    add_stereo(sfx, L[11]["start"] + 2.40, pop_sfx(540, 1080), amp=0.28)

    # Silent gag before Line 12: Dream room celebration fanfare + happy bounce!
    for k, m in enumerate([72, 76, 79, 84, 88]):
        add_stereo(sfx, L[12]["start"] - 0.72 + k * 0.065, chime(midi_to_hz(m), 0.90), amp=0.26)
    add_stereo(sfx, L[12]["start"] - 0.40, boing(240, 560, 0.32), amp=0.24)

    # Line 14: Outro brand shimmer
    for k, m in enumerate([76, 79, 84]):
        add_stereo(sfx, L[14]["end"] - 1.1 + k * 0.08, chime(midi_to_hz(m), 1.0), amp=0.24)

    # Sidechain duck music bed directly from the leveled voice!
    v_audio, _ = sf.read(TIMED_WAV)
    mono = v_audio.mean(axis=1) if v_audio.ndim == 2 else v_audio
    v = np.zeros(N, dtype=np.float64)
    v[: min(N, len(mono))] = np.abs(mono[: min(N, len(mono))])
    env = np.convolve(v, np.ones(int(0.11 * SR)) / int(0.11 * SR), mode="same")
    speaking = np.clip((env - 0.010) / 0.030, 0.0, 1.0)
    speaking = np.convolve(speaking, np.ones(int(0.18 * SR)) / int(0.18 * SR), mode="same")
    duck = (0.58 - 0.35 * speaking)[:, None]

    mix = bed * duck + sfx * 0.72
    fade = int(0.75 * SR)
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
