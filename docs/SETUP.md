# Setup and commands

Run every command from the main folder.

## Install

Needs a Mac with Homebrew and about 15 GB free. It downloads about 7.5 GB of AI models.

```bash
tools/setup.sh
```

The parts were installed and tested one by one on 28 December 2026. The full script has not been run on a new Mac yet.

## Install on Windows

`tools/setup.sh` is only for a Mac. These steps were run on Windows 11 on 1 January 2027. Run them in PowerShell, from the main folder. Needs Google Chrome.

```powershell
winget install -e --id OpenJS.NodeJS
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
winget install -e --id yt-dlp.yt-dlp
npm ci
npm --prefix remotion ci
npx hyperframes browser ensure
py -3.12 -m venv tools/voxcpm
tools/voxcpm/Scripts/pip install torch==2.8.0 torchaudio==2.8.0 voxcpm==2.0.3 soundfile
py -3.12 -m venv tools/khmer-asr
tools/khmer-asr/Scripts/pip install faster-whisper==1.2.1 transformers==5.27.1 torch==2.16.0 soxr soundfile
```

- Download the same model files as at the end of `tools/setup.sh`, into the same folders in `tools/models/`.
- English captions: unpack `whisper-bin-x64.zip` from whisper.cpp release **v1.9.2** into `tools/models/whisper-cpp/`. The newest releases have no Windows file.

In the commands below, on Windows:

| Mac | Windows |
|---|---|
| `python3` | `python` |
| `tools/voxcpm/bin/python` | `tools/voxcpm/Scripts/python.exe` |
| `tools/khmer-asr/bin/python` | `tools/khmer-asr/Scripts/python.exe` |
| `whisper-cli` | `tools/models/whisper-cpp/Release/whisper-cli.exe` |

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
