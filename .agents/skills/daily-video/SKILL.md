---
name: daily-video
description: Turns one message into one finished Khmer cartoon story video with voices and music, using the saved 3D village and town, cast and voices. Use when the user or a teammate says "make me a video", gives a story idea, asks for today's video, a daily video, or says "make the waiting videos".
---

# One message, one finished video

The person gives an idea, or only says "make me a video". You give back **one** finished video with voices and music. Do not stop for approval in between. `AGENTS.md` rules still apply.

Everything except the story is ready in `projects/_story-kit/`. Do not draw people, build places in code, write animation code or make music. Only write `story.json`.

If they say "make the waiting videos", run `python3 tools/story.py make-waiting` and go to step 5.

## 0. Pull first

Follow "Git and the team" in `AGENTS.md` (`python3 tools/save_story.py --get`; it fixes conflicts by itself, so do not ask about them) and read `PROGRESS.md`.

## 1. Choose the story and check the map

- **They gave an idea:** use it. Fill the gaps yourself.
- **They gave no idea:** read `docs/STORIES.md` and `docs/UNIVERSE.md`. Take the next approved idea there, or write a new one from daily Cambodian life: family, school, work, food, love, phones, payday, rain, traffic. You may look for a trend from the last 7 days. Call it a trend only with a dated source.
- **Look at the map first:** run `python3 tools/story.py places` and `python3 tools/story.py list`. If the map already has the place you need, use it. Never duplicate an existing shop or home.

Never repeat a story under "Already made". Never joke about politics, religion, the royal family, borders, disasters, crime victims, real people or sad days. 7 January and 20 May are not for comedy. Do not copy another page's story, characters or jokes. If the idea breaks these rules, say so and offer a close idea that does not.

## 2. Write `story.json`

```bash
python3 tools/story.py new YYYY-MM-DD-short-english-name
```

Read `projects/_story-kit/README.md` once, then replace everything in `projects/NAME/story.json`.

- 8 to 16 short spoken lines, 2 to 5 scenes, 30 to 60 seconds.
- First line in the first 2 seconds, and it must be funny, loud or strange.
- One simple wish, it gets worse twice, the last line turns it around. Do not explain the joke.
- Natural spoken Khmer, as friends and family talk. Numbers and English words in Khmer letters in `say`.
- **Nobody only stands and talks.** People ride, walk, run, carry or do something in every scene (`walk`, `ride`, `move`, `runTo`, `do`, `hold`, `from`). Read "Nobody only stands and talks" in the kit README. Repair every warning about it from `story.py check`.
- **People stand where real people stand, in every scene.** Before you write `cast`, ask: where would each person really be, and who do they look at? Read "Stand where real people stand" in the kit README, and check it in the pictures from `look`. If it is not logical, repair it before making the video.
- Everyone listening reacts. Use faces, actions, sounds and silent moments.
- Keep each person's home, work and family from `docs/UNIVERSE.md`.
- **Camera and nature:** for village life or a trip, use the `country_*` places with `"time": "golden"`, and let people talk while they `ride` (`remork`, `oxcart`, `tuktuk_khmer` take up to 4). Leave `shot` out most of the time: the camera glides by itself. Give a scene with talking 4 or more beats, so the camera has time to move.
- **The map grows with every video (`AGENTS.md`):** if the story truly needs a new permanent shop, stall, home or open place, declare it under `"new_places"` in `story.json` (with a Khmer `sign` if it is a shop, and `people` who live or work there). It is saved to `projects/_story-kit/added-places.json` for future videos and `tools/walk.py` without Blender. Keep small one-off joke items in scene `"props"`. Never hide a whole shop or house in `"props"`.
- Use different places, times of day and parts (`props`) from the last videos.
- A story without words is fine (a sad music video): use beats with `sec` and no `say`. Never put a song or its lyrics in without permission from the owner.
- Most videos are only fun. About 2 a week can lead to `sroknh.com`. Do not promote `edu.sroknh.com` until the user says it is open.

## 3. Check and look (map first, then scenes)

```bash
python3 tools/story.py check projects/NAME
```

1. **If `story.json` defines `"new_places"`:** run `python3 tools/story.py add-places projects/NAME`. Open and inspect `projects/_story-kit/pictures/place-<place>.jpg` (day, sunset and night) to confirm the Khmer sign is readable, nothing clips or blocks a road, and the residents fit. Fix `story.json` and re-run `add-places` if needed.
2. **Check the story frames:** run `python3 tools/story.py look projects/NAME`. Open `projects/NAME/look.jpg` and check for hidden faces, people inside objects, broken Khmer letters, or a boring row of identical shots. Fix `story.json` and look again.

## 4. Make and verify the final video

```bash
python3 tools/story.py make projects/NAME
```

It can take several minutes, so run it in the background. It builds voices, music and video, runs the FFprobe/loudness/black/white-flash/silence checks from `AGENTS.md`, and saves one file in `output/`.

- If it says **NOT ready**, fix the cause and run `make` again.
- If it says **WAITING**, this computer has no voice tools: the strong computer makes the video later (`python3 tools/story.py make-waiting`). First write `note.md` with the caption (step 5). Then run `python3 tools/save_story.py projects/NAME "Add waiting story: short name"`. Give the person the caption and say in one line that the video comes later from the strong computer. If automatic saving is off, also give them the one file to send (`--pack`, see "done" in `AGENTS.md`).
- Open the final `projects/NAME/look.jpg` (captured from the finished MP4) to verify every scene.

## 5. Give and hand over

The person wants to copy, paste and post. Songha decided this on 1 January 2027. Give **only these**, with no report and no list of steps:

1. **The video:** one file from `output/`, with voices and music. Only the newest one. Show or attach it if your app can, and give its full path.
2. **The caption**, alone in a code block so it is copied with one click: one short Khmer hook from this story, one line that makes people comment or tag a friend, then 3 to 5 hashtags. Do not tell the ending. Name `sroknh.com` only if the story does.
3. One line: "Listen once and read the Khmer before you post. I cannot hear."

Give the Khmer lines with English meaning only if they ask. Write the caption also in `projects/NAME/note.md` under `## Caption`, so it is not lost. For "make the waiting videos", give each video with its own caption from its note.

Then add one row under "Already made" in `docs/STORIES.md` and update `PROGRESS.md` (with one clear next step). Then run `python3 tools/save_story.py projects/NAME "Add story: short name"`: it saves to GitHub by itself only on a computer where that is switched on, and does nothing on the others. Tell the person in one line if it was saved. Apart from that, do not commit, push or post unless asked.

If they want a change, edit `story.json` and run `make` again. It saves `-v2` and keeps the old video. Then run `tools/save_story.py` again.

## On a schedule

Do everything above for one story. Nobody is there to answer, so do not ask questions, commit, push or post.
