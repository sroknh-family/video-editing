# New Year in the village (Sroknh Edu)

- **Make:** A funny story in the 3D village with flat 2D stick people. Ah Songha works on Sroknh Edu until midnight on 31 December, and his friend Chhenghour drags him to the village festival.
- **For:** TikTok and Facebook, 1080x1920
- **Watched by:** Young Khmer people, part-time teachers and students
- **Length:** 2 minutes 20 seconds
- **Voices:** Made-up voices only. Songha, Chhenghour and the teacher use narrators from `voices/`; the announcer, Mae, grandma and the kid use new made-up voices in `voice/cast/`.
- **Reference:** `references/tiktok-ZSth3737Q/`. Style only: night market, string lights, reflections, clean camera, small captions.
- **Must have:** Khmer culture (ramvong, chhayam drums, Apsara, pot game, lotus lamps), many characters, strong hook, what Sroknh Edu does (one shared schedule: move a class once and every student knows)
- **Avoid:** The song «គាំង» (someone else's recording), anything copied from the reference, the user's own recorded voice
- **Status:** script approved by the user on 31 December 2026 (slang version). Final v2 made on 31 December 2026: `output/2026-12-31-new-year-village-v2.mp4`. The user has not watched or listened yet. Do not post v1 (a pole crosses the camera twice).
- **Final sound:** made by mixing `voice/voice.wav` and `voice/beat.wav` with FFmpeg (`amix=normalize=0`, `volume=-0.9dB`, `alimiter=limit=0.82`), not by the HyperFrames mix, which is too loud.
- **Not used by this video:** `village.blend`, `add_to_village.py` and `build_village.py` here are copies from `projects/_village-map/`.

## How to make it again

1. `make_voice.py` records the takes in `drafts/takes/`, `check_voice.py` scores them. `picks.json` changes which take is used.
2. `build_audio.py` makes the voices, music and sounds, and writes `voice/timing.js`. All scene times come from this file.
3. `film.js` has the shots, `overlay.js` the captions and phone, `cast.js` the people, `festival.js` the festival, `world.js` the light and reflections.
4. `node shots.mjs FOLDER 12.5 60` saves quick still pictures at those seconds.
