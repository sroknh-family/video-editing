#!/bin/bash
# After render.sh: glow, words, voice, final file.   bash finish.sh OUT.mp4
set -e; cd "$(dirname "$0")"
ffmpeg -v error -y -framerate 30 -i drafts/frames/%04d.png -filter_complex "[0]format=gbrp,split=3[a][b][c];[b]curves=all='0/0 0.55/0 1/1',gblur=sigma=7.5:steps=3[b1];[c]curves=all='0/0 0.5/0 1/1',scale=270:480,gblur=sigma=8:steps=3,scale=1080:1920:flags=bicubic,format=gbrp[c1];[a][b1]blend=all_mode=screen:all_opacity=0.40[x];[x][c1]blend=all_mode=screen:all_opacity=0.55,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 10 -preset fast -g 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart assets/boat-film.mp4
[ -n "$1" ] || exit 0
[ -e "$1" ] && { echo "exists: $1"; exit 1; }
HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes render . -q high -o "$1"
