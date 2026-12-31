# The mic is still on! «មីក្រូនៅបើក!» (Sroknh Edu)

- **Make:** A funny New Year story in a detailed 3D village with flat 2D stick people. Ah Songha runs the festival sound and takes a "5 minute" call to teach a teacher Sroknh Edu. His mic is on, so the whole village obeys his software instructions.
- **For:** TikTok and Facebook, 1080x1920
- **Watched by:** Young Khmer people, part-time teachers and students
- **Length:** 2 minutes 9 seconds
- **Voices:** Made-up voices only: narrators from `voices/` and the new cast in `voice/cast/`.
- **Reference:** Picture style: `references/tiktok-ZSth3737Q/`. Music mood only: `references/tiktok-7717669692457979142/`. Nothing is copied from either.
- **Must have:** Khmer festival, many characters, strong hook, what Sroknh Edu does (change once, everybody knows)
- **Avoid:** The song «គាំង» (someone else's recording), the user's own recorded voice
- **Status:** v2 made on 31 December 2026. The user said "just do what u can think", so the script was not shown for approval first. The user has not watched, listened or confirmed the Khmer yet.
- **Files:** `output/2026-12-31-the-mic-is-on-v2.mp4` and `-v2-no-music.mp4` (voices and effects only, to add a song inside TikTok). Do not use v1: its sound peaks are too high and the sad music starts over Songha's line.

## How to make it again

1. `make_voice.py` records takes in `drafts/takes/`, `check_voice.py` scores them, `picks.json` changes which take is used.
2. `build_audio.py` makes voices, music and effects, and writes `voice/timing.js`. All scene times come from it.
3. `film.js` has the acting and shots, `people.js` the characters, `set.js` the place, `engine.js` the light and ink lines, `overlay.js` the captions and call window.
4. Render with HyperFrames (`-q high --max-bitrate 10M --browser-gpu`), then mix `voice/voice.wav` with `voice/beat.wav` (or `voice/fx.wav` for no music) in FFmpeg: `amix=inputs=2:normalize=0,volume=1.3dB,alimiter=limit=0.70:attack=2:release=50:level=false`.
