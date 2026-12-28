#!/bin/bash
# Installs everything on a Mac with Homebrew. Safe to run again: finished parts are skipped.
set -euo pipefail
cd "$(dirname "$0")/.."

for tool in ffmpeg node yt-dlp whisper-cli python3.12; do
  case $tool in whisper-cli) package=whisper-cpp ;; python3.12) package=python@3.12 ;; *) package=$tool ;; esac
  command -v "$tool" >/dev/null || brew install "$package"
done

[ -d node_modules ] || npm ci
[ -d remotion/node_modules ] || npm --prefix remotion ci

if [ ! -d tools/voxcpm ]; then
  python3.12 -m venv tools/voxcpm
  tools/voxcpm/bin/pip install torch==2.8.0 torchaudio==2.8.0 voxcpm==2.0.3 soundfile
fi
if [ ! -d tools/khmer-asr ]; then
  python3.12 -m venv tools/khmer-asr
  tools/khmer-asr/bin/pip install faster-whisper==1.2.1 transformers==5.27.1 torch==2.16.0 soxr soundfile
fi

fetch() { # Hugging Face repository, folder, files
  local repo=$1 folder=$2 file; shift 2
  mkdir -p "$folder"
  for file in "$@"; do
    [ -f "$folder/$file" ] && continue
    curl -fL --retry 5 -o "$folder/$file.part" "https://huggingface.co/$repo/resolve/main/$file"
    mv "$folder/$file.part" "$folder/$file"
  done
}
fetch openbmb/VoxCPM2 tools/models/voxcpm2 config.json audiovae.pth model.safetensors \
  special_tokens_map.json tokenization_voxcpm2.py tokenizer.json tokenizer_config.json
fetch Nukthean/krama-asr-khmer tools/models/krama-asr config.json krama_asr.py model.safetensors vocab.json
fetch ggerganov/whisper.cpp tools/models ggml-large-v3-turbo.bin
echo "All tools are ready."
