# Call me Thang Phu Hour! «ហៅខ្ញុំថា ថាងផូហ៊ួរ!» (Part 2 — New Year 2027)

- **Make:** Direct New Year 2027 continuation of *The mic is still on!* (`2026-12-31-the-mic-is-on`) in the upgraded 3D Khmer night festival village with flat 2D stick people. After getting "deleted" (carried off) because nobody knew who he was, Ly Chhenghour (`លី ឆេងហ៊ួរ`) steps onstage to rebrand himself with the cool alias **Thang Phu Hour** (`ថាងផូហ៊ួរ`) — and the entire village immediately mishears it as **Pu Hour** (`ពូហ៊ួរ`, "Uncle Hour") and treats him like a respected older uncle.
- **For:** TikTok and Facebook, 1080x1920, 30 fps
- **Watched by:** Young Khmer people and Sroknh followers
- **Length:** 2 minutes 8.5 seconds (128.5 s)
- **Voices:** Made-up voices only — same cast voices as *The mic is still on!* (`scary`, `funny-a`, `funny-b`, `woman-a` from `voices/`, plus `mc`, `mae`, `grandma`, `kid` from `voice/cast/`).
- **Reference:** Picture style: `references/tiktok-ZSth3737Q/` (rich 3D night market, Khmer arched bridge over water, wet-brick & canal reflections, soft bokeh depth-of-field, flat 2D stick people, live phone POV). Music mood: Khmer village ramvong/chhayam festival band + slow tro fiddle sad cue (100% original synthesized score).
- **Must have:** Continuation from Mae chasing Songha over the broken pot; Ly Chhenghour introducing himself as `ថាងផូហ៊ួរ`; the entire village calling him `ពូហ៊ួរ`; upgraded shaders (DoF bokeh, enhanced wet bricks & river water reflections, volumetric stage spotlight, Khmer bridge, warm rim glow); funny Khmer voices and callback ending.
- **Avoid:** Copyrighted songs, the user's own recorded voice, forced product ads.
- **Status:** Final v1 rendered on 31 December 2026: `output/2026-12-31-pu-hour-v1.mp4` (128.5 s, 1080×1920, 30 fps, 10.3 Mbps, -14.0 LUFS, -2.1 dBTP) and `output/2026-12-31-pu-hour-v1-no-music.mp4` (-15.6 LUFS, -2.5 dBTP). HyperFrames check passed (0 errors; 1 intentional full-bleed canvas warning), 0 black/frozen/silence issues, 24 scene stills + final MP4 stills inspected. Krama v3 final-mix read-back: 21/27 lines ≤ 0.12 CER (6 louder/horn/rare-name lines higher: 2, 8, 9, 10, 19, 26). User has not watched, listened, or confirmed Khmer wording yet.
- **Files:** `output/2026-12-31-pu-hour-v1.mp4` and `output/2026-12-31-pu-hour-v1-no-music.mp4`.

## How to make it again

1. `make_voice.py` records takes in `drafts/takes/`, `check_voice.py` scores them with Krama v3, `picks.json` overrides any selected take.
2. `build_audio.py` builds `voice/voice.wav`, `voice/beat.wav`, `voice/fx.wav`, and `voice/timing.js`.
3. `engine.js` (upgraded shaders: DoF bokeh, wet-brick & canal mirror, volumetric glow, ink outlines), `set.js` (festival square + Khmer arched bridge + stage spotlight + dynamic LED screen), `people.js` (cast + shades/goldfan/teacup/angpao/stool props + sompeah pose), `film.js` (timeline & shots), `overlay.js` (captions, live-stream phone POV, speech bubbles, title & end cards).
4. Render with HyperFrames (`-q high --max-bitrate 10M --browser-gpu`), then mix `voice/voice.wav` with `voice/beat.wav` (or `voice/fx.wav` for no music) in FFmpeg with limiter and loudness check.
