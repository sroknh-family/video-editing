# Setup and commands

Run every command from the main folder.

## Install

Needs a Mac with Homebrew and about 15 GB free. It downloads about 7.5 GB of AI models.

```bash
tools/setup.sh
```

The parts were installed and tested one by one on 28 December 2026. The full script has not been run on a new Mac yet.

## Everyday commands

Khmer voice-over. Put one sentence on each line of the script. It makes a `.wav` and a matching `.srt`:

```bash
tools/voxcpm/bin/python tools/khmer_voice.py read scary projects/NAME/script.txt projects/NAME/voice/voice.wav
```

New narrator. Describe it in `voices/voices.json`, make candidates, then copy the best to `voices/NAME.wav`:

```bash
tools/voxcpm/bin/python tools/khmer_voice.py design NAME 1 2 3
```

Khmer captions from someone speaking:

```bash
tools/khmer-asr/bin/python tools/khmer_transcribe.py input/clip.mp4 projects/NAME/captions.srt
```

HyperFrames draft. Use `-q high` for the final video:

```bash
HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes render projects/NAME -q draft -o projects/NAME/drafts/draft1.mp4
```

Remotion:

```bash
cd remotion && npx remotion render src/index.ts TestClip ../output/clip.mp4
```

Cut a clip from 4 to 10 seconds:

```bash
ffmpeg -ss 4 -to 10 -i input/clip.mp4 -c:v libx264 -c:a aac output/cut.mp4
```

Download a reference you have the right to use:

```bash
yt-dlp --no-playlist -S "res:1080" --merge-output-format mp4 -o "references/NAME/video.%(ext)s" "LINK"
```

English captions with word times need a 16 kHz sound file:

```bash
ffmpeg -i input/clip.mp4 -ar 16000 -ac 1 projects/NAME/clip.wav
```

```bash
whisper-cli -m tools/models/ggml-large-v3-turbo.bin -f projects/NAME/clip.wav -l en -ml 1 -sow -osrt -of projects/NAME/clip
```

## Known limits

- FFmpeg here cannot draw text. Use HyperFrames or Remotion for all text.
- Standard Whisper fails on Khmer. Use `khmer_transcribe.py`.
- Khmer captions are timed by phrase, not by word, and have no spaces.
- VoxCPM2 needs Python 3.12 and torch 2.8. It fails on Python 3.14.
- edge-tts (`tools/venv`) made the first test voices and is no longer part of the setup.
