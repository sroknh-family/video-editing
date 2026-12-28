# Progress

Every agent reads this first and updates it after each finished step.

**Last updated:** 28 December 2026, by Claude Code
**Stage:** tools and workflow ready, waiting for the first real video

## Next step

Get the user's approval of the brief and script for `projects/2026-12-28-uncle-mao-rooster/`. Do not make the voice before that.

## Working

- [x] Khmer voice: VoxCPM2 with saved narrators
- [x] Khmer captions: Krama v3, timed by phrase
- [x] English captions: Whisper, timed by word
- [x] Animated video with Khmer text: HyperFrames and Remotion
- [x] Reference downloads: yt-dlp
- [ ] Editing a real clip from the user: not tried yet
- [ ] Final-quality export: not tried yet
- [ ] `tools/setup.sh` on a teammate's new Mac: not tried yet

## Videos

| Name | Folder | Status | Next step |
|---|---|---|---|
| Voice test | `projects/2026-12-28-voice-test/` | Draft 1, old edge-tts voices | None, kept as a HyperFrames example |
| Narrator voices | `projects/2026-12-28-narrator-voices/` | Approved | None |
| Uncle Mao and the rooster | `projects/2026-12-28-uncle-mao-rooster/` | Brief and script written | User checks the Khmer script |

## User decisions, 28 December 2026

- Wants narrators like the two Facebook references: a scary storyteller and a funny one.
- Approved all three narrators with no changes: `scary`, `funny-a`, `funny-b`. Do not redesign or replace their files in `voices/`.
- Shares the work with a marketing team at `github.com/sroknh-family/video-editing` (private).
- Agents must check Git and pull first.
- Wants a clean folder and a clean workflow.

## Open questions

- What should be copied from the TikTok reference?
- What is the first real video, and who will watch it?
- Where will the team share large videos?
