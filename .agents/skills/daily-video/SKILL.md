---
name: daily-video
description: Finds a Cambodian trend, writes funny Khmer story ideas and makes a moving cartoon video for the Sroknh Facebook page. Use when the user says "make me a video", asks for today's video, a daily video, a story idea, a trend idea, or wants characters that move instead of still pictures.
---

# Daily Khmer cartoon video

The user stops you twice: to choose an idea, and to approve the Khmer script. Do everything else without asking. `AGENTS.md` rules still apply.

## 1. Find a topic

1. Read `docs/UNIVERSE.md` (the Sroknh Comedy Universe cast and Cambodian youth-culture direction) and `docs/STORIES.md` (including the approved 10-episode slate). Use the approved episode slate and team trend links first, and never repeat a story or joke listed under "Already made".
2. Search the web for Cambodian news, holidays, weather, school and prices from the last 7 days. Search in Khmer and English.
3. Check the date of every source. Call something a trend only if a source from the last 7 days shows it. If nothing is found, say so and use daily Cambodian youth life: university, strict Khmer parents, friendships, dating, payday, rain, traffic, phones, family, food, or moving from the provinces to Phnom Penh.

Never joke about politics, religion, the royal family, borders, disasters, crime victims, real people or sad days. 7 January and 20 May are not for comedy. Do not copy another page's story, characters or jokes.

## 2. Show three ideas, then stop

For each idea give:

- **Title** in Khmer and English
- **Why today:** the trend with its link and date, or "daily life"
- **Story:** the problem, how it gets worse twice, and the surprise ending
- **Hook:** what happens in the first 2 seconds

What makes it funny: the viewer recognises their own life, the character wants one simple thing, every fix makes it worse, and the last line turns the story around. Do not explain the joke.

Most videos are only fun, with the small logo. About 2 a week can advertise `sroknh.com`, as the natural ending of the story. Do not promote `edu.sroknh.com` until the user says it is open.

**Ask the user to pick 1, 2 or 3.**

## 3. Write the script, then stop

Copy `projects/_motion-template/` to `projects/YYYY-MM-DD-name/`, delete its `voice/` files, and copy in `projects/_template/brief.md`. Fill in the brief.

Write 8 to 16 short spoken lines in `script.txt`, 30 to 60 seconds in total. Characters should talk to each other. Start a line with a narrator name to choose its voice:

```text
funny-a: Khmer line for the older character
funny-b: Khmer line for Dara
```

There are only three voices and all are male, so give women's lines to the narrator or keep them short. Show the Khmer with an English meaning beside each line. **Ask the user to approve the wording.**

## 4. Make the voice

```bash
tools/voxcpm/bin/python tools/khmer_voice.py read funny-b projects/NAME/script.txt projects/NAME/voice/voice.wav
```

`voice.srt` has the time of each line. If a scene needs a silent gag, add the gap with FFmpeg and save `voice-timed.wav`, then move the later times by the same amount. Then make the mouth movement from the final voice file:

```bash
python3 tools/mouth_track.py projects/NAME/voice/voice-timed.wav projects/NAME/voice/mouth.js
```

## 5. Animate

Change `index.html` in the copied folder. It is a complete working example. Set the length in the root `data-duration`, both `<audio>` tags and `new Film({duration})`. All times are seconds from the start of the video.

| Code | What it does |
|---|---|
| `film.scene(from, to)` | A scene. The next one starts where this one ends. |
| `BG.street(s, {night})`, `BG.room(s, {night, wall})` | Backgrounds with depth |
| `s.actor(look, {x, y, scale, face, look, pose})` | A character. `x`, `y` are the feet. The screen is 1080 x 1920 and the ground is about `y: 1420`. |
| `.walk(t, seconds, x)` | Walk to `x` |
| `.talk(from, to)` | Mouth follows the voice |
| `.pose(t, name)` | rest, hips, point, wave, cheer, shrug, scold, ears, think, phone, beg |
| `.face(t, name)` | normal, happy, laugh, sad, cry, angry, shock, worried, smug, sleepy |
| `.take(t)`, `.jump(t, height)`, `.shake(t, seconds, amount)` | Surprise, jump, tremble |
| `.look(t, v)`, `.turn(t, v)` | Eyes: -1 left, 1 right. Turn: -1 mirrors the body, so `point` goes left. |
| `.set(t, seconds, {lean, nod, x, y, scale})` | Any other movement |
| `.hold(svg, "L" or "R")` | Put something in a hand |
| `s.prop(svg, {x, y, scale, rotate, alpha, loop}, depth)` | Any object. `.set()` and `.pop(t)` move it. |
| `s.shot(t, x, y, zoom)` | Hard cut to a new view with a slow push in. A face close-up is about zoom 1.7 with `y: 1000`. |
| `s.camera(t, seconds, {x, y, zoom})`, `s.bump(t)` | Camera move, camera shake |
| `film.caption(from, to, khmer, colour)` | Caption. Use one colour for each character. |

Characters (Sroknh Comedy Universe — see `docs/UNIVERSE.md`), so each one stays the same person in every video:

| Look | Khmer name | Who |
|---|---|---|
| `dara` | តារា | Provincial university student trying to survive Phnom Penh |
| `meng` | ម៉េង | Overconfident friend with questionable advice |
| `nita` | នីតា | Clever female student (glasses) who solves everyone's problems |
| `mae` | ម៉ែ | Loving but extremely investigative Khmer mother |
| `uncle` | ពូម្ចាស់ផ្ទះ | Funny, traditional Cambodian landlord (krama) |
| `bro` | ប្រូ | Young employee who looks rich online (black & gold chain) but struggles financially |
| `songha` | អា សង្ហា | Sroknh orange-shirt friend who talks big |
| `grandma` | យាយ | Elderly homeowner / grandmother |
| `auntie` / `sophea` | មីង / សុភា | Supporting characters |

Write their names exactly as shown.

Props: `rooster`, `speaker`, `suitcase`, `tuktuk`, `bed`, `bowl`, `phone`, `burst`, `note`, `noodles`, `coffee`, `book`, `riceBag`. Draw new characters, props and places as SVG with `Puppet.shape(path, colour)`, in the same thick-outline style. If something can be used again, add it to `puppet.js` in the template too.

Rules for movement:

- Something new happens every 2 to 3 seconds: a cut, a zoom, a pose, a new face or an object arriving.
- Show what the voice says. If the line says hot sun, the picture is a hot day. Use short insert scenes for a memory, a phone screen or a before-and-after. A scene made later is drawn on top, so an insert can cover part of a longer scene.
- No shot is longer than about 3 seconds, except the ending. Mix wide, medium and close.
- No scene is only a picture with a slow zoom. Generated pictures may be backgrounds, but characters must be puppets.
- A character changes pose at the start of each line. The listener reacts too.
- Build a surprise in this order: calm, something appears, eyes and body react, short pause, then the line.
- Zoom in for feelings and out for action. Keep faces inside the picture, and keep captions off faces.
- Never use `Math.random()` or the clock. Use `t`, so every frame can be made again.

Music and sound effects must be made by us or be free to use. Keep them quieter than the voice.

## 6. Check, then make the final

```bash
HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes check projects/NAME
```

Warnings about `rotation_pivot_drift` and `container_overflow` are normal here, because joints turn at the shoulder and backgrounds are wider than the screen. Fix errors.

Render a draft, then look at two pictures per second and at full-size pictures of each caption. Look for cut faces, hidden captions, broken Khmer letters and stiff moments. Fix them, then render with `-q high` to `output/YYYY-MM-DD-NAME-v1.mp4` and do every check in `AGENTS.md`.

## 7. Hand over

Give the user the video, a short Khmer Facebook caption with 3 to 5 hashtags, and a reminder to listen to it. Add the story to `docs/STORIES.md`, and update `brief.md` and `PROGRESS.md`. The user posts it.

## When you run on a schedule

Nobody is there to answer. Do steps 1 and 2, and write the script from step 3 for your best idea. Save everything under "Waiting for approval" in `docs/STORIES.md`, then stop. Make no voice or video, and do not commit or push. If yesterday's ideas are still waiting, replace only the ones nobody has answered.
