#!/bin/bash
cd "$(dirname "$0")"
for k in 0 1 2; do /Applications/Blender.app/Contents/MacOS/Blender -b assets/village.blend --python film.py -- 1080 32 drafts/frames "1-450/3+$k" > drafts/r$k.log 2>&1 & done; wait
