"""Mouth movement from a voice file, for the puppet kit. Needs only FFmpeg.

    python3 tools/mouth_track.py projects/NAME/voice/voice.wav projects/NAME/voice/mouth.js

Writes how open the mouth is (0 to 1), 30 times a second.
"""
import array
import json
import subprocess
import sys

RATE, FPS = 24000, 30


def main(source, target):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", source, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
        check=True, capture_output=True).stdout
    sound = array.array("h", raw[:len(raw) // 2 * 2])
    if sys.byteorder == "big":
        sound.byteswap()
    step = RATE // FPS
    level = [(sum(x * x for x in sound[i:i + step]) / step) ** .5 for i in range(0, len(sound), step)]
    loud = sorted(level)[int(len(level) * .95)] if level else 0
    if loud < 50:
        raise SystemExit("The voice file is silent.")
    values = [round(min(1, max(0, x / loud - .06) ** .7), 2) for x in level]
    with open(target, "w", encoding="utf-8") as f:
        f.write("window.MOUTH=" + json.dumps({"fps": FPS, "values": values}, separators=(",", ":")) + ";\n")
    print(f"{target}: {len(values) / FPS:.1f} seconds")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
