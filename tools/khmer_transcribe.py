"""Khmer speech to subtitles: tools/khmer-asr/bin/python tools/khmer_transcribe.py INPUT OUTPUT.srt

Splits the sound at pauses, then reads each part with Krama v3. Times are per phrase.
Krama writes no spaces or punctuation, so a Khmer reader must check the text.
"""
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper.vad import VadOptions, get_speech_timestamps

RATE = 16000
MODEL = Path(__file__).parent / "models" / "krama-asr"


def load_krama():
    spec = importlib.util.spec_from_file_location("krama_asr", MODEL / "krama_asr.py")
    krama = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(krama)
    return krama, *krama.load_model(str(MODEL))


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main(source, target):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", source, "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32).copy()
    spans = get_speech_timestamps(
        audio, VadOptions(max_speech_duration_s=15, min_silence_duration_ms=250, speech_pad_ms=100))
    krama, model, tokens = load_krama()
    blocks = []
    with tempfile.TemporaryDirectory() as folder:
        part = str(Path(folder) / "part.wav")
        for span in spans:
            sf.write(part, audio[span["start"]:span["end"]], RATE)
            text = krama.transcribe(model, tokens, part).strip()
            if text:
                blocks.append(f"{len(blocks) + 1}\n{stamp(span['start'] / RATE)} --> {stamp(span['end'] / RATE)}\n{text}\n")
    Path(target).write_text("\n".join(blocks), encoding="utf-8")
    print(f"{len(blocks)} lines written to {target}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
