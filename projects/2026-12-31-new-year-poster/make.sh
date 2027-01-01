#!/bin/bash
# bash make.sh post|story WIDTH SAMPLES OUT.png
set -e; cd "$(dirname "$0")"; F=$1; W=$2; H=$([ $F = post ] && echo $((W*5/4)) || echo $((W*16/9))); K=$(echo "scale=4;$W/1080"|bc)
/Applications/Blender.app/Contents/MacOS/Blender -b assets/village.blend --python build_scene.py -- $F $W $3 drafts/raw-$F.png 2>&1 | grep -E 'Error|Saved' || true
# soft lantern glow
S1=$(echo "$W*0.007"|bc); S2=$(echo "$W*0.03"|bc)
ffmpeg -v error -y -i drafts/raw-$F.png -filter_complex "[0]format=gbrp,split=3[a][b][c];[b]curves=all='0/0 0.55/0 1/1',gblur=sigma=$S1:steps=3[b1];[c]curves=all='0/0 0.5/0 1/1',gblur=sigma=$S2:steps=3[c1];[a][b1]blend=all_mode=screen:all_opacity=0.40[x];[x][c1]blend=all_mode=screen:all_opacity=0.55" -frames:v 1 drafts/glow-$F.png
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir="$TMPDIR/poster-chrome-$F" --allow-file-access-from-files --hide-scrollbars --force-device-scale-factor=$K --window-size=1080,$((H*1080/W)) --virtual-time-budget=20000 --screenshot="$PWD/$4" "file://${PWD// /%20}/poster.html?f=$F&img=drafts/glow-$F.png" 2>/dev/null
sips -g pixelWidth -g pixelHeight "$4" | tail -2
