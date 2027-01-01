---
name: daily-video
description: Turns one message into one finished Khmer cartoon story video with voices and music, using the saved 3D village and town, cast and voices. Use when the user or a teammate says "make me a video", gives a story idea, asks for today's video, a daily video, or says "make the waiting videos".
---

# One message, one finished video

The person gives an idea, or only says "make me a video". You give back **one** finished video with voices and music. Do not stop for approval in between. `AGENTS.md` rules still apply.

Everything except the story is ready in `projects/_story-kit/`. Do not draw people, build places, write animation code or make music. Only write `story.json`.

If they say "make the waiting videos", run `python3 tools/story.py make-waiting` and go to step 5.

## 1. Choose the story

- **They gave an idea:** use it. Fill the gaps yourself.
- **They gave no idea:** read `docs/STORIES.md` and `docs/UNIVERSE.md`. Take the next approved idea there, or write a new one from daily Cambodian life: family, school, work, food, love, phones, payday, rain, traffic. You may look for a trend from the last 7 days. Call it a trend only with a dated source.

Never repeat a story under "Already made". Never joke about politics, religion, the royal family, borders, disasters, crime victims, real people or sad days. 7 January and 20 May are not for comedy. Do not copy another page's story, characters or jokes. If the idea breaks these rules, say so and offer a close idea that does not.

## 2. Write it

```bash
python3 tools/story.py list
python3 tools/story.py new YYYY-MM-DD-short-english-name
```

Read `projects/_story-kit/README.md` once, then replace everything in the new `story.json`.

- 8 to 16 short spoken lines, 2 to 5 scenes, 30 to 60 seconds.
- First line in the first 2 seconds, and it must be funny, loud or strange.
- One simple wish, it gets worse twice, the last line turns it around. Do not explain the joke.
- Natural spoken Khmer, as friends and family talk. Numbers and English words in Khmer letters in `say`.
- Everyone listening reacts. Use faces, actions, sounds and silent moments.
- Keep each person's home, work and family from `docs/UNIVERSE.md`.
- Build the scene by combining parts and sets ("Combine parts like toy blocks" in the kit README). Do not write new drawing code.
- Use different places, times of day and parts (`props`) from the last videos.
- A story without words is fine (a sad music video): use beats with `sec` and no `say`. Never put a song or its lyrics in without permission from the owner.
- Most videos are only fun. About 2 a week can lead to `sroknh.com`. Do not promote `edu.sroknh.com` until the user says it is open.

## 3. Check and look

```bash
python3 tools/story.py check projects/NAME
python3 tools/story.py look projects/NAME
```

Open `projects/NAME/look.jpg`. Look for hidden faces, people inside objects, broken Khmer letters and a boring row of the same shot. Fix `story.json` and look again.

## 4. Make

```bash
python3 tools/story.py make projects/NAME
```

It can take many minutes, so run it in the background. It makes the voices, music and video, does the checks in `AGENTS.md`, and saves one file in `output/`. If it says NOT ready, fix the cause and run it again. If it says WAITING, this computer has no voice tools: tell the person, and ask if they want the story saved to GitHub for the strong computer.

Look at the new `look.jpg`, made from the finished video.

## 5. Give

Give **only one file**, and in the same message:

1. The name of the video.
2. A short Khmer caption for Facebook with 3 to 5 hashtags.
3. The Khmer lines with an English meaning, so they can check the wording.
4. "Please listen once before you post. I cannot hear."

Then add the story under "Already made" in `docs/STORIES.md` and one line in `PROGRESS.md`. Do not commit, push or post.

If they want a change, change `story.json` and run `make` again. It saves `-v2` and keeps the old video.

## On a schedule

Do everything above for one story. Nobody is there to answer, so do not ask questions, commit, push or post.
