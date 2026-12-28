# Progress

Every agent reads this first and updates it after each finished step.

**Last updated:** 28 December 2026, by Claude Code
**Stage:** tools and workflow ready, waiting for the first real video

## Next step

Ask the user which narrators they like, then start the first real video from `projects/_template/`.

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
| Narrator voices | `projects/2026-12-28-narrator-voices/` | Samples made | User listens and chooses |

## User decisions, 28 December 2026

- Wants narrators like the two Facebook references: a scary storyteller and a funny one.
- Shares the work with a marketing team at `github.com/sroknh-family/video-editing` (private).
- Agents must check Git and pull first.
- Wants a clean folder and a clean workflow.

## Open questions

- Which narrators to keep: `scary`, `funny-a`, `funny-b`?
- What should be copied from the TikTok reference?
- What is the first real video, and who will watch it?
- Where will the team share large videos?
