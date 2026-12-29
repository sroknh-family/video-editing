# Progress

Every agent reads this first and updates it after each finished step.

**Last updated:** 29 December 2026, by Claude Code
**Stage:** Uncle Mao rooster story final rendered (`output/2026-12-28-uncle-mao-rooster-v2.mp4`, 37.0 s, -14.1 LUFS); checks passed, not listened to

## Next step

Uncle Mao rooster story (Claude Code): user watches and listens to `output/2026-12-28-uncle-mao-rooster-v2.mp4`, then approves it or asks for v3. Its project files are on GitHub; the finished video is not.

Login guide (Claude Code): finished and approved, `output/2026-12-29-sroknh-login-guide-v3.mp4`. The user posts it.

Comedy Universe (Antigravity): User watches and listens to `output/2026-12-29-ep02-five-min-payday-v1.mp4` (and Ep. 1 `output/2026-12-29-ep01-provincial-student-v1.mp4`) to confirm audio and Khmer wording, approves or asks for v2, and picks the next episode (#3–#10 in `docs/STORIES.md`). Also waiting on user review of `output/2026-12-29-sroknh-team-mission-v2.mp4`.

## Working

- [x] Khmer voice: VoxCPM2 with saved narrators
- [x] Khmer captions: Krama v3, timed by phrase
- [x] English captions: Whisper, timed by word
- [x] Animated video with Khmer text: HyperFrames and Remotion
- [x] Reference downloads: yt-dlp
- [x] Moving characters: puppet kit in `projects/_motion-template/`. Example `output/2026-12-29-motion-example-v1.mp4` (11.5 s, draft quality) passed the HyperFrames check, FFprobe and a look at still pictures. Nobody has listened to it, and its Khmer is not confirmed.
- [x] Several speakers in one script: `tools/khmer_voice.py`, tested with `funny-a` and `funny-b`
- [ ] Daily schedule in Antigravity: the user must create and enable it
- [ ] Editing a real clip from the user: not tried yet
- [x] Final-quality export: tested and verified (`output/2026-12-29-phnom-penh-room-hunt-v1.mp4`, 1080x1920, 30 fps, 68.0s, -15.5 LUFS)
- [ ] `tools/setup.sh` on a teammate's new Mac: not tried yet

## Videos

| Name | Folder | Status | Next step |
|---|---|---|---|
| Voice test | `projects/2026-12-28-voice-test/` | Draft 1, old edge-tts voices | None, kept as a HyperFrames example |
| Narrator voices | `projects/2026-12-28-narrator-voices/` | Approved | None |
| Uncle Mao and the rooster | `projects/2026-12-28-uncle-mao-rooster/` | Final v2 rendered (`output/2026-12-28-uncle-mao-rooster-v2.mp4`, 37.0 s, 1080x1920, 30 fps, -14.1 LUFS). Script and voice approved, voice file unchanged. Music and crows made by `build_audio.py`. HyperFrames check, FFprobe, black/silence checks, stills and caption text match passed. The 0.7 s quiet at 0:32 is on purpose, before the joke. Not listened to. | User watches and listens, approves or asks for v3. Do not post v1 (one caption colour was hard to read). |
| Phnom Penh room hunt (`sroknh.com`) | `projects/2026-12-29-phnom-penh-room-hunt/` | Final v1 rendered (`output/2026-12-29-phnom-penh-room-hunt-v1.mp4`), pushed to GitHub | Kept as still-art v1; superseded by moving cartoon version |
| Phnom Penh room hunt — Cartoon Motion (`sroknh.com`) | `projects/2026-12-29-phnom-penh-room-hunt-motion/` | Final v1 rendered (`output/2026-12-29-phnom-penh-room-hunt-motion-v1.mp4`, 59.7s, -16.0 LUFS), puppet kit + lip-sync + full visual/audio QA passed | User listens to audio, checks Khmer wording, approves or asks for v2 / push |
| Sroknh Team Mission — Built With Care (`sroknh.com`) | `projects/2026-12-29-sroknh-team-mission/` | Final v2 rendered (`output/2026-12-29-sroknh-team-mission-v2.mp4`, 60.6 s, -15.3 LUFS). Same script and voice as v1, about 39 shots instead of 8, new insert scenes and sound effects. HyperFrames check, FFprobe, black/frozen/silence checks and stills passed. Not listened to. | User listens, checks the Khmer, approves or asks for v3. v1 source is only on this Mac in `drafts/v1-source/`. |
| Login guide for older people (`sroknh.com`) | `projects/2026-12-29-sroknh-login-guide/` | Approved. Final v3 (`output/2026-12-29-sroknh-login-guide-v3.mp4`, 75.5 s, -14.5 LUFS, narrator `my-voice`), Telegram login only, 6 steps. HyperFrames check, FFprobe, loudness, black/silence checks and stills passed. Steps 5 and 6 are cartoons; no agent has seen the Telegram app screen. | User posts v3. Do not post v1 or v2 (password way). If the website later brings people back after Telegram, remove step 6. |
| Ep. 1: កូនអ្នកខេត្តចូលភ្នំពេញ — The Provincial Student | `projects/2026-12-29-ep01-provincial-student/` | Final v1 rendered (`output/2026-12-29-ep01-provincial-student-v1.mp4`, 49.5s, 1080×1920, 30 fps, -14.8 LUFS, 0 black/freeze/silence issues). HyperFrames check (0 errors, 7/7 WCAG AA), 2-fps contact sheet + full-size stills + final Krama ASR caption sync passed. Not listened to. | User listens to audio, checks Khmer, approves or asks for v2; then pick Ep. #2–#10 |
| Ep. 2: ប្រាក់ខែចេញបាន៥នាទី — Five Minutes After Payday | `projects/2026-12-29-ep02-five-min-payday/` | Final v1 rendered (`output/2026-12-29-ep02-five-min-payday-v1.mp4`, 53.5s, 1080×1920, 30 fps, -14.3 LUFS, 0 black/freeze/silence issues). Live draining payday balance meter (`$350` → `$11.50`), HyperFrames check (0 errors), 2-fps contact sheets + full-size stills + final Krama ASR caption sync passed. Not listened to. | User listens to audio, checks Khmer, approves or asks for v2; then pick Ep. #3–#10 |

## User decisions, 28 December 2026

- Wants narrators like the two Facebook references: a scary storyteller and a funny one.
- Approved all three narrators with no changes: `scary`, `funny-a`, `funny-b`. Do not redesign or replace their files in `voices/`.
- Shares the work with a marketing team at `github.com/sroknh-family/video-editing` (private).
- Agents must check Git and pull first.
- Wants a clean folder and a clean workflow.

## User decisions, 29 December 2026

- Wants a new video every day for the Sroknh Facebook page, following Cambodian trends, in Khmer.
- Two approvals for a daily video: the idea and the script.
- Wants moving characters like the two new Facebook references, not still pictures.
- Asked for a character named "ah songha" (អា សង្ហា). Added as look `songha`. His personality is Claude's suggestion, not confirmed.
- Defined the **Sroknh Comedy Universe** (`docs/UNIVERSE.md`): Cambodian youth-culture comedy (not rental ads — not every episode mentions renting), 6 recurring characters (`dara`, `meng`, `nita`, `mae`, `uncle`, `bro`) added to `projects/_motion-template/puppet.js`, and the approved 10-episode slate saved in `docs/STORIES.md`.
- `edu.sroknh.com` is still in design, so do not promote it yet.

- Gave a recording to copy as a narrator, saying it is their own voice. Private: `voices/my-voice*` is not in Git. Cleaned sample: `voices/my-voice.wav`. Second recording, more lively: `voices/my-voice-b.wav`. Six tests: `voices/candidates/my-voice-1.wav` to `-3.wav` (first recording) and `-4.wav` to `-6.wav` (second). User liked test 6, but said it is not 100% like them. Tests 7 to 9 are closer versions of it, without noise removal: sound from `my-voice-light-a.wav` (7, 8) or `my-voice-light-ab.wav` (9), prompt from `my-voice-light-b.wav`, 16 steps, cfg 2.0, 2.8 and 2.4. Their tone differs from the real voice by about 1.5 dB, and test 6 by 3.1 dB. If none is close enough, the next option is training on 5 to 10 minutes of speech; not approved, and not checked on this Mac. **User chose test 6.** Saved as narrator `my-voice` and tested in `tools/khmer_voice.py`.

- Asked to push everything on 29 December. The login guide's narration files were kept out of Git because they contain the user's own voice. Add them only if the user says yes.

## Known fix

- Room hunt v1: the caption at 0:36 breaks into three lines. Split it if a v2 is made.

## Open questions

- `output/` has a file whose name is only spaces and `.mp4`. It has the same size as team mission v2, whose named file is missing. Ask the user before renaming it.
- What should be copied from the TikTok reference?
- What is the first real video, and who will watch it?
- Where will the team share large videos?
