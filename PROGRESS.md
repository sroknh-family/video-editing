# Progress

Every agent reads this first and updates it after each finished step.

**Last updated:** 2 January 2027, by Claude Code
**Stage:** New: the whole world looks real (light, grass, leaves, stones, wood, water) at all 148 places, and the people stay 2D drawings. Saved to GitHub main on 1 January 2027, when the user asked. The user wants no more changes to this look for now.

## Next step

User watches `projects/_village-map/drafts/real-look-demo.mp4` (24 s, only on this computer) and looks at `projects/_story-kit/pictures/places.jpg`, if they have not yet. The look itself is finished: do not change it unless the user asks.

Still waiting from before: User looks at the demo clip (`projects/_village-map/drafts/country-road-demo.mp4`, only on this computer) and `projects/_story-kit/pictures/country-road.jpg` and confirms the Khmer sign «គុយទាវ តាមផ្លូវ». Older signs are still waiting for a yes too (see below). The user did not want the offered story ideas: wait for their own idea.

## Recent work

**No floating rooms in the flying shots (Claude Code on Longheng's Windows computer, 2 January 2027).** The person there saw the flight to the cafe in badminton v4: indoor rooms floating far away, a wall that stops and empty land.

- Fixed for every story: the indoor rooms (z = -400) are drawn only in indoor scenes (`map.js`, `player.js`). New `low: true` for a place in `places.js`: the camera comes in low (`travel.js`). Used for `cafe_pp`.
- Checked with pictures: flights to the cafe, palace and festival, five other places, and the walk page.
- Joined on Songha's Mac from `2027-01-02-112013.work.json` (Claude Code, 2 January 2027). Every changed line was read. Checked there with pictures: all 20 indoor rooms, flights to six outdoor places, the badminton story and the walk page; all stories pass `story.py check`. No video was made on the Mac. Saved to GitHub main on 2 January 2027, when Songha asked.
- Newest badminton video: `output/2027-01-01-longheng-japanese-and-badminton-v5.mp4` (82 s, 1080x1920, 30 fps, -13.9 LUFS, made in 13 minutes). FFprobe, black and silence checks passed, pictures were looked at. The person said v4 was good except this shot. Do not post v2, v3 or v4. One next step: Longheng watches v5 and posts it.

**Badminton players stand on opposite sides of the net (Claude Code, 2 January 2027).** Songha saw both players side by side facing the camera: "why not side on another side? like realistic and logic", and then: "save that rule for every video shoot". Saved to GitHub main on 2 January 2027, when Songha asked.

- Fixed in `badminton.js` and `player.js`: between the points players talk across the net, each on the own side, with new cameras at the end of the net. Automatic on both courts. Watchers stand beside the umpire. `preview-place` uses it too.
- Longheng's badminton story: only Hour's two positions changed. Same spoken lines.
- New rule for every video: "Stand where real people stand" (`AGENTS.md`, kit README, daily-video skill), and a note from `story.py check` for courts.
- Checked with pictures on the Mac: talking, rally, replay, winner, four players, a watcher, both courts. No video was made.

**Longheng's badminton hall joined on Songha's Mac (Claude Code, 2 January 2027).** Came as `2027-01-02-085049.work.json`. Every changed line was read first. Saved to GitHub main on 2 January 2027, when Songha asked.

- Changed while joining: a board in the hall showed `edu.sroknh.com`, which may not be promoted yet, so it now shows `sroknh.com`. The old outdoor court was removed by hand, as in Longheng's version: `save_story.py --open` keeps removed places.
- Checked on the Mac: all nine stories with `story.py check`; pictures of the badminton story, the hall by day, sunset and night, the desk, the blue court, four other places and the remork story; the walk page without errors. No full video was made.
- Open: credit line for the court model in every badminton post (`assets/CREDITS.md`), Khmer on the hall's signs, badminton video `-v2`, and two remork stories (`-b` is Longheng's older version).

**Badminton hall for rent, with TV cameras (Claude Code on Longheng's Windows computer, 2 January 2027).** The person there gave a court model (`badminton_court.glb`, by AwareClock1737, CC BY 4.0) and asked for a professional place that rents courts, like a tournament, with BWF camera work. Not pushed.

- New: `projects/_story-kit/badminton.js` (hall, desk, three courts, judges, crowd, rallies, cameras), `assets/badminton_court.glb`, `assets/CREDITS.md`. Hooks in `map.js`, `player.js`, `places.js`, `world.js`, `walk.js`, `overlay.js` (score, replay band), `sound.py` (hits, crowd), `engine.js` (light `arena`, surface `clean`) and `tools/story.py` (checks). How to use it: kit README, "Badminton".
- Places: `badminton_hall`, `badminton_desk`, `badminton_rent`, `badminton_court`. The old outdoor court at (134, -116) is removed, and `added-places.json` is empty again.
- Longheng's badminton story uses it in scene 3. Same spoken lines.
- Checked on Windows: pictures of all places (hall by day, sunset and night), every camera, a 14-second moving test (`projects/2027-01-01-longheng-japanese-badminton/drafts/badminton-hall-test.mp4`, no sound, only on that computer), the story's 21 pictures, five other places, the walk page, and the check of Longheng's three stories. The new sounds (hits, crowd) are measured, but nobody has listened.
- Video made: `output/2027-01-01-longheng-japanese-and-badminton-v4.mp4` (82 s, 1080x1920, 30 fps, -13.9 LUFS, made in 16 minutes), with Songha's `sroknh.com` board and the rule "Stand where real people stand": players talk across the net, and Longheng sits at a cafe table. Do not post `-v2` (`edu.sroknh.com` board) or `-v3` (players side by side). FFprobe, black and silence checks passed, and pictures every 2 seconds were looked at. Scene 2 also got more action. The first video is kept.
- Not done: listening to the voices and new sounds, Khmer on the signs confirmed by a person.

**Longheng's two videos (made on Longheng's Windows computer, Claude Code, 1 to 2 January 2027).** The person at that computer asked to continue them. Nothing is pushed: there is no GitHub login there, so the changes go to Songha with `tools/save_story.py --pack-all`.

- Remork: DONE, `output/2027-01-01-remork-to-the-lotus-pond.mp4` (69 s, 1080x1920, 30 fps, -13.8 LUFS, made in 18 minutes). First full story video made on Windows, so `hyperframes render` works there. FFprobe, black and silence checks passed, and stills were looked at. Three shots were changed in `story.json`. Nobody has listened to it and the Khmer is not confirmed. Caption is in its `note.md`.
- Badminton: DONE, `output/2027-01-01-longheng-japanese-and-badminton.mp4` (71 s, 1080x1920, 30 fps, -13.9 LUFS, made in 12 minutes after the voices). Same checks passed. New for every story: a 2D `racket` to hold (`people2d.js`). Caption is in its `note.md`.
- Both videos are only on that computer. One next step: Longheng listens to both and checks the Khmer, then sends the `.work.json` file to Songha.
- Remork has two versions after the team's update: Songha's in `2027-01-01-remork-lotus-pond`, and the one from this computer in `2027-01-01-remork-lotus-pond-b`.

**Remork video faults fixed, and nobody only stands and talks (Claude Code, 2 January 2027).** Songha sent the first remork video and asked about: people standing and talking, glitches, a remork that did not move at the start, and nothing at the back. Saved to GitHub main on 2 January 2027, when Songha asked.

- Remork: it now drives from the first picture, and the camera comes down over the road. `boing` or `bump` on a ride is a real hole. The driver keeps a hand on the handlebar (`player.js`, `travel.js`).
- Empty back: new `projects/_story-kit/beyond.js` (road, palms, houses, rice fields and hills west of the country road).
- Glitches: stripes on the road (`engine.js`), palms and poles broken beside people (`motion.js`), a tree trunk in front of the camera, a spinning camera before a new place (`travel.js`), flat yellow mountains (`engine.js`).
- Acting: new gestures while talking, small steps, scene option `walk`, `still` to turn it off, a warning in `story.py check`, and rules in `AGENTS.md`, the kit README and the daily-video skill.
- Checked with pictures on the Mac: the ride, the pond, walking by day and night, two older stories, light mode, and the walk page. All seven 2027-01-01 stories pass the check. Not tested on Windows.
- Video made: `output/2027-01-01-remork-to-the-lotus-pond-v2.mp4` (74.5 s, 1080x1920, 30 fps, -13.8 LUFS, no silent or black part in the middle; pictures looked at every 2 seconds). This also tests the last step of Longheng's changed `story.py` on a Mac. Nobody has listened to it yet, and the Khmer is not confirmed. Small weak point: in close side shots the kid covers part of Ah Leap.
- Next: Songha listens to the video and checks the Khmer before posting. The team gets the newest version, and the first new video on a Windows laptop shows if the fixes work there.

**Windows support and Longheng's two stories (from a teammate's computer, joined by Claude Code, 1 January 2027).** Came as the first real `.work.json` file, so `--pack-all` works on Windows.

- Windows: `tools/story.py`, `listen.py` and `shots.mjs` find the Windows voice tools, print Khmer, and choose a fast graphics mode. Steps are in `docs/SETUP.md`. On a Mac nothing should change.
- New: character `longheng` (2D and 3D, voice `funny-a`), place `badminton_court`, stories `2027-01-01-remork-lotus-pond` and `2027-01-01-longheng-japanese-badminton`. The teammate's file says the real person gave permission.
- Fixed here: living grass grew through the floor of new places (`map.js`).
- **People are always 2D** (Songha: "don't make the characer 3d please put the rule"). `style: 3d` is refused by `tools/story.py` and ignored by `player.js`. `people3d.js` stays only because the stools come from it.
- Khmer wording of both stories and the sign «តារាងវាយសី» is not confirmed by the user.
- Checked on the Mac: all seven 2027-01-01 stories with `story.py check`, pictures of the new place and of `longheng`. The full test video was stopped because Songha did not want it, so the last step (`hyperframes render`) with the changed `story.py` is not tested on a Mac. Do not make this video again unless Songha asks.
- Each story has a `note.md` for the next person. Saved to GitHub main on 1 January 2027, when Songha asked.

**Backup plan for a computer without a GitHub login (Claude Code, 1 January 2027).** Songha: "why don't u make the backup plan?" New: `tools/save_story.py --pack-all` puts all work that is not on GitHub, also tools and local commits, in one `.work.json` file for Songha. `--open` joins it on Songha's computer and saves nothing by itself. Waiting for the first real file: the Windows setup from a teammate's computer. Not tested on Windows. Saved to GitHub main on 1 January 2027, when Songha asked.

**One prompt gives one video and one caption (Claude Code, 1 January 2027).** Songha: "they can just give one prompt then got the video and caption to post". Changed in the daily-video skill, `AGENTS.md` and `docs/TEAM-GUIDE.md`. Only the rules changed; no new video was made with them yet.

- **Windows cannot make the video with the version on GitHub:** `tools/story.py` looks for the voice tools in `bin/python`, and Windows has `Scripts/python.exe`, so every story becomes WAITING. A teammate's Claude has Windows changes that are only on that computer (+466 -15 lines). Next: get them as a patch file, check them on this Mac, then save them for everyone.

**Automatic saving and "done" (Claude Code, 1 January 2027).** Songha wants one teammate's finished stories to go to GitHub without asking, and wants "done" to mean "I stop, another person can continue".

- New: `tools/save_story.py` (off on every computer until someone runs it with `--on`), one file to hand over a story (`--pack` and `--open`), rules in `AGENTS.md` and the daily-video skill, section 5 in `docs/TEAM-GUIDE.md`.
- Checked on a Mac with copies and a pretend GitHub: off, on, two people writing in `PROGRESS.md` (both lines stay), two people changing the same story (nothing replaced, it stops), no permission, then saving again, wrong folder, deleted file. One-file handover: new story, continued story, same file twice, both people changed it (it stops), and a wrong file.
- **Conflicts are fixed without asking** (Songha: "don't ask them. just prepare fix everything for them. their job is just tell u the story"). `--get` replaces `git pull`. Checked with pretend computers: different scenes joined, same lines kept as two stories, same new story name, two shops in one building, two places with one name, unsaved tool changes, a dropped file, GitHub refusing and saving later, Windows line ends, one worker in two shops (the tool tells the AI to repair it), a story that comes back to the person who sent it. A new shop inside a handed-over file also reached the shared map. Saved to GitHub main on 1 January 2027, when Songha asked.
- Not checked: Windows, the real GitHub login on the teammate's computer, and a real file dropped into Claude Code. The "done" routine was done once on Songha's Mac with Ah Leap's story (`note.md` is in its folder).
- Everyone works on `main` only (Songha, 1 January 2027).
- Saved to GitHub main on 1 January 2027, when Songha asked.
- A story marked WAITING keeps that mark in the handover file and is saved by itself too. Saved to GitHub main on 1 January 2027, when Songha asked.
- The teammate's GitHub account has Write permission now. Next: switch automatic saving on at that computer, then try one real handover.

**Real look at every place (Claude Code, 1 January 2027).** The user said: "make the world look real broo on every place. but the rule is use 2d character".

- Kit: `real.js` (new: natural colours, leaves, grass, stones), light and surfaces in `engine.js`, no black lines on the world, ceilings and longer floors for rooms in `map.js`, `park` turned round so the fountain is behind the people (`places.js`), neutral foot shadow (`people2d.js`). `village.glb` was not changed.
- Checked: pictures of all 148 places at their normal time, and 88 outdoor places at night, in rain, at sunset or golden hour; light mode at 4 places; `story.py check` on the five 2027-01-01 stories; two full test videos in a copy outside this folder (22 s with voices, and 24 s without words: 1080x1920, 30 fps, about -14 LUFS, made in about 2 minutes each). In the second: no sudden jump, no black or long silent part.
- After those pictures the dirt colour and the grass edge were changed (a green line on the road was repaired). Checked again at 12 places, so `places.jpg` shows slightly darker dirt.
- Walk page, old and new: big tree 37 and 33 pictures a second, forest 61 and 56, country road 29 and 30, night market 33 and 31, home 61 and 61.
- Not checked: nobody listened to the test videos; no weak laptop was tried. Finished videos in `output/` keep the old look. The other pictures in `pictures/` still show the old look.
- Animals, fruit, clouds and some buildings still have simple toy-like shapes. That is the 3D model, not the surface. Real photo textures or better models would need a download, so ask the user first.
- Backup: `projects/_village-map/drafts/before-real-look/` (only on this computer).

**Country road, game camera, golden light (Claude Code, 1 January 2027).** The user sent two Wobble Animation videos (camera, map, "like a game and high shader") and said "they can show their village nature. and we don't have that". Made our own way: no story, words, people or exact place was copied.

- Map: `additions/19_country_road.py`, 18 new parts (430 now). `village.glb` is 61 MB. It also put short grass on the free grass of the old village.
- Kit: `grass.js` (new), time `golden` and sun rays (`engine.js`), gliding camera, `RIDE` and `DRIVE` tables and shots `chase`, `orbit`, `side`, `away` (`player.js`), people on the road (`market.js`), 8 places, `tools/story.py` knows all of it. `"camera": "cut"` in a story gives the old cuts back.
- Checked: pictures of the 8 places, and some by day and night; older places; the camera path of 4 test stories measured at 30 points a second (one real jump was found and repaired); all five 2027-01-01 stories with `story.py check`; a 36 s test story with `story.py make` in a copy outside this folder (1080x1920, -14.0 LUFS, no black or silent part). After that clip the palms far from the road got a lighter shape; that was checked with pictures only.
- Walk page: about 40 pictures a second in the village, 33 on the country road (was 43 to 59).
- Not checked: nobody listened to the clip; no weak laptop was tried; no story with spoken lines was made with the new camera yet; `"camera": "cut"` was not tried in a full video.
- Backup: `projects/_village-map/drafts/before-country-road/` (only on this computer).

**Night market, part 2 (Claude Code, 1 January 2027).** The user asked: "make it more detail. and i think should add more. so when the story there is gonna have alot shooting place".

- Map: `additions/18_night_riverside.py`, 17 new parts (412 now), 35 new places in `places.js`, sign words in `map.js`. `village.glb` went from 74 MB to 56 MB, because points are now stored as whole numbers (`shrink()` and `unpackMap()`).
- Kit: stalls, their signs and the alley wall step aside for the camera (`map.stalls`, `player.js`); the crowd keeps out of the real camera line; 26 walkers, two of the lanes at the river.
- Checked: pictures of all 47 places at night and 14 by day; a flight roof, milk tea, ghost house, river, ring game; older places (village, palace, bridge, home, school, market, Ah Leap's shop); `story.py check` on the 2027-01-01 stories; walk page 43 to 59 frames a second.
- A complete 21 s test story (light mode: roof, ghost house outside and inside) was made in a copy outside this folder and passed all checks (1080x1920, -14.1 LUFS). After it, one line in `player.js` was added so the crowd keeps out of angled camera lines; that was checked with pictures only.
- Not checked: the Khmer signs are not confirmed by the user (new: «មើលជោគជតា», «ខ្មោច», «ហ្គេម», «ម៉ាស្សាជើង»); nobody listened to a test sound; no weak laptop was tried.
- Backup: `projects/_village-map/drafts/before-night-river/` (only on this computer).

**Big night market (Claude Code, 1 January 2027).** The user asked: "make the big nightmarket in it. and put every detail in it too". The small market was enlarged to the whole block; no second market was made.

- Map: `projects/_village-map/additions/17_night_market.py`, new parts at the end of `parts.py` (395 parts now). Gate, 37 open stalls with 22 kinds of goods, 4 empty stalls for `new_places`, food mats, stage, big wheel, carousel, games, bouncy castle, coffee truck. `village.glb` is 74 MB (GitHub stops at 100 MB).
- Kit: new `market.js` (wheel and carousel turn, smoke, sellers, walking crowd), 12 places in `places.js`, sign words in `map.js`, night places of lina, meng, waiter, chef and mc in `world.js`, `EMPTY_NIGHT_STALLS` in `tools/story.py` is now 4.
- Checked: pictures of all 12 places at night and some by day, sunset and rain; a flight through the market; 9 older places; all 5 stories with `story.py check`; walk page (47 to 55 frames a second).
- A complete 22 s test story (light mode, with a rented stall through `new_places`) was made in a copy outside this folder: all checks passed. After it, the gate and wheel cameras were changed so subtitles do not cover faces; that was checked with pictures only.
- Not checked: Khmer sign words are not confirmed by the user; nobody listened to the test sound; no weak laptop was tried; the local picture AI (`qwen3-vl:30b`) gave an empty answer.
- Backup: `projects/_village-map/drafts/before-night-market/` (only on this computer).

**Ah Leap's shop + Blender-free growing map + unified studio flow (1 January 2027, Antigravity — completed Claude Code handover):**

- **Ah Leap's shop (`loklak_shop`) installed in the real map and kit:**
  - Ran `projects/_village-map/additions/16_loklak_shop.py` (without the oversized jars) via `add_to_village.py` on `village.blend` → `assets/village.glb` (61 MB; backup in `projects/_village-map/drafts/village-before-20270101-1229*.blend`).
  - Wired `loklak_shop` (`spot_shop_noodle_2`, x 243 across from the night market) into `projects/_story-kit/places.js`, `map.js` (sign «បាយឡុកឡាក់ អាលាភ»), `world.js` (Ah Leap cooks day & night, Pu Hour films at night, town traffic), `player.js` (automatic stove flame/steam), `tools/story.py`, `docs/UNIVERSE.md`, and `projects/_village-map/MAP.md`.
  - Checked: day, sunset, and night stills saved at `projects/_story-kit/pictures/loklak-shop.jpg` (clean counter, crisp Khmer sign, sizzling flame/steam, `noodle_shop` untouched) and checked in `tools/walk.py` by day, night, and side angle (Ah Leap & Pu Hour appear on schedule). Khmer sign «បាយឡុកឡាក់ អាលាភ» is not yet confirmed by the user.
- **Blender-free growing map built, enforced, and verified:**
  - Added `projects/_story-kit/added-places.json` (starts `{}`), loaded in `map.js` (`PLACES`, `world.js` `registerPlace`, unique `pid`/`sway` for ink outlines and wall collision, automatic night lamps, optional tiled patio pad on open land, and matte 3D Khmer signboards when no built-in shop sign exists).
  - Updated `tools/story.py` (`places`, `check`, `add-places`, `preview-place`, `remove-place`, `look`, `make`) to enforce every `AGENTS.md` rule: validates `"new_places"` (Khmer sign required for shops, `people` required for shops/stalls/homes, blocks resident schedule clashes, blocks parts sticking into the road, blocks redefining built-in or other-story places, warns if a whole building set is put in one-off `props`), allocates empty buildings first (`7` shops, `15` stalls, `9` houses) or verified clear open flat land (`10` town roadside + `8` village + geometric grid check against `village.glb`), unfolds story-local sets, syncs `MAP.md`, prints the next flow command, and renders day/sunset/night previews. Also updated `shots.mjs`, `sound.py`, and `tools/walk.py`.
  - Unified workflow docs (`AGENTS.md`, `README.md`, `projects/_story-kit/README.md`, `.agents/skills/daily-video/SKILL.md`, `docs/TEAM-GUIDE.md`, `docs/GUIDE.md`) and removed a stray 1-frame `.mp4` (`projects/2027-01-01-ah-leap-luk-lok-lak.mp4`).
  - Checked end-to-end with 3 temporary test places (empty shophouse, open-land `small_shop`, night-market stall): verified day/sunset/night pictures (fixed night bloom glare on custom signboards), verified `walk.py` dropdown + wall collision + resident schedules, verified idempotency and all validation/no-dumping guards, and cleanly removed all test places and files.

**Big map and film update (Claude Code, 1 January 2027, 12:14).** Installed in the real map and kit. The user asked on 1 January 2027 to push everything: the village, story kit, guides and Antigravity's three stories are on GitHub. Finished videos and songs are not.

- New in the map (additions 11 to 15): detailed motorbikes, bicycles, cars, tuk-tuk, bus and trees; New Year square, palace, cafe and coding room with year numbers; lotus lake, tulip garden, seven-headed nagas; 160 living animals; glowing Khmer patterns, star lamps and light boats. 94 places, 355 parts.
- New in the kit: `animals.js`, `sky.js`, `motion.js`, `travel.js`; `ride` and `travel` in story.json; noise, normal maps, HDRI sky, reflections, light through thin things, glow, motion blur, film colours. `tools/story.py` now also finds a white flash. Antigravity's kit changes (up to v4 of Ah Leap) were kept.
- Checked: a 61 s test story made from start to end (1080x1920, -13.7 LUFS, all checks passed), stills of the new places, flights watched as a clip, walk page, `--light` mode (a full video in 87 seconds on this computer), a story with a motorbike ride and a room.
- Not checked: nobody has listened to the flight wind sound; no real weak laptop or Windows; new Khmer signs are not confirmed. Small fault: at `lotus_lake` the railing covers the legs of the person on the right.
- Backup from before: `projects/_village-map/drafts/village-before-20270101-121*.blend` and `.glb`, and `drafts/kit-before-20270101-121*/`. Backups are only on this computer.
- Videos made before this keep the old look. Making one again gives the new look and the flights.
- The user also asked for another local AI: `qwen3-vl:30b` (19.6 GB, Ollama) for checking pictures.

## Waiting for user review

Ah Leap Luk Lok Lak / Bro V debut v4 (Antigravity): user watches and listens to `output/2027-01-01-ah-leap-luk-lok-lak-v4.mp4` («អាលាភលក់ឡុកឡាក់!» — 63.8 s, 1080x1920, 30 fps, -14.0 LUFS; do not post v1, v2, or v3), checks the Khmer wording, Live chat comments, comedy music, and 6 voices (`leap`, `songha`, `hour`, `lina`, `sophea`, `uncle`), then posts it or asks for v5. Checked: FFprobe, loudness (-14.0 LUFS), black/silence checks, Krama read-back (all 12 lines ≤ 0.149 CER, 2 exact), and 16 final MP4 stills (`look.jpg`). Reference style guide saved at `references/2027-01-01-tiktok-7565755503347879186/style.md` (video stays out of Git). Nobody has listened.

Story kit comedy (Antigravity): user watches and listens to `output/2027-01-01-dont-believe-the-story.mp4` («កុំជឿស្តូរីពេក!» — 56.3 s, 1080x1920, 30 fps, -13.8 LUFS), checks the Khmer wording and 5 voices, then posts it or asks for v2. Checked: FFprobe, loudness, black/silence checks, Krama read-back (all 13 lines ≤ 0.118 CER, 6 exact), and 17 final MP4 stills (`look.jpg`). Nobody has listened.

Poor boy, rich girl music video (Antigravity): user watches and listens to `output/2027-01-01-poor-boy-rich-girl.mp4` (49.9 s, 1080x1920, 30 fps, -14.0 LUFS), confirms the Khmer title/end card wording and that permission from Tena (and YCN Rakhie) covers «បងក្រ Feat. YCN Rakhie» (`3:19.88`–`4:09.76` cut), then posts it or asks for v2. Song stays in `references/2027-01-01-bong-kror-tena/`, not in Git. Checked: FFprobe, loudness, black/silence checks, and 24 stills from the finished MP4. Nobody has listened.

Story kit (Claude Code): user listens to `output/2027-01-01-the-last-time-v2.mp4` (sad music video with the real song "Why" by Tena). The user said on 1 January 2027 that Tena agreed to the use of the song. v2 is the one to post.

- Done: `projects/_story-kit/` (30 people, 78 places, 232 parts, 27 sets), `tools/story.py`, `docs/TEAM-GUIDE.md`, `daily-video` skill, labelled pictures in `projects/_story-kit/pictures/`.
- Map: additions 01 to 09 are in the real map: shops, rooms, 3 family homes, mountains with flowing water, gravity fixes, the building set. Backups in `projects/_village-map/drafts/`. `village.glb` was 59 MB (GitHub warns above 50 MB, limit 100 MB).
- Parts combine: colour, row, circle, grid, stacking, hanging, floating (`build.js`, `sets.js`). Living world: `world.js`, `life.js`.
- Sad video: v1 has new music from the kit. v2 has the song "Why" by Tena from 1:38 to 2:37, because the user said "use tena music" on 1 January 2027; the scenes change on the song's beat. The user confirmed on 1 January 2027 that Tena agreed (the user's word; no written copy is saved here). The song stays in `references/2027-01-01-why-tena/`, not in Git. v2 checked: 58.8 s, 1080x1920, 30 fps, -13.3 LUFS, no black or silent parts, pictures looked at. Nobody has listened.
- Photo bridge, 1 January 2027: the user asked for a longer, decorated river bridge that is good for photos from every angle. `additions/10_photo_bridge.py` is in the real map (backup `drafts/village-before-20270101-1043*.blend`). 7 places (`bridge`, `bridge_gate`, `bridge_umbrellas`, `bridge_flowers`, `bridge_heart`, `bridge_swing`, `bridge_view`), 16 new parts, 5 new sets, pictures `bridge-day.jpg`, `bridge-night.jpg`, `parts-3.jpg`. Checked: pictures by day, sunset and night, walked across in the browser. The name on the gate «ស្ពានស្នេហ៍» (Love Bridge) was confirmed by the user on 1 January 2027. `village.glb` is now 67 MB. Videos made before this show the old bridge.
- GitHub: on 1 January 2027 the user asked to push everything to main: the map, the story kit, the cast voices, the guides and the two stories. Not in Git: finished videos (`output/`), songs, downloaded videos, the user's own voice recordings.
- Walk in the map: `python3 tools/walk.py`, then http://localhost:8123 (`projects/_story-kit/walk.html`, `walk.js`). Checked: all 72 places can be walked in, jump, run, night, fly, one room. Not checked on Windows or a weak laptop.
- Checked: stills of all places, people, parts and sets. Not checked: nobody has listened; not tried on a real weak laptop or Windows; Khmer shop signs and titles not confirmed. The fish sauce video was not remade with the new world; use its `-v2`, not the first file.
- User decisions, 1 January 2027: one message gives one finished file with music; 2D people by default; everything is a part that combines; normal laptops must work; shops, rooms and homes recognisable at once; nature follows real rules; people live in the world.

New Year 2027 boat video (Claude Code): user watches and listens to `output/2027-01-01-new-year-boat-v1.mp4` (15.0 s, 1080x1920, 30 fps, -14.6 LUFS), then posts it or asks for v2. Script approved. FFprobe, black/frozen/silence checks, stills and Khmer read-back passed. Not listened to by a person. Small known faults are in its `brief.md`. Not on GitHub yet.

New Year 2027 poster (Claude Code, one still picture): user looks at `output/2026-12-31-new-year-poster-v1-facebook.jpg` (post), `-v1-story.jpg` (story) and `-v1-big.png` (4320x5400), confirms the Khmer on the poster and in `projects/2026-12-31-new-year-poster/caption.txt`, then posts it at 00:00 or asks for v2. Checked: sizes and a close look at the finished pictures. Not on GitHub yet.

Two Friends, One Song (Claude Code, Part 2 of the palace story): user watches and listens to `output/2027-01-01-songha-hour-sad-night-v1.mp4`, checks the Khmer and the singer credit, then approves it or asks for v2. Project files are on GitHub (31 December 2026); the finished videos and the song files are not.

Songha Waits (Claude Code, Part 3 of the palace story): user watches and listens to `output/2027-01-02-songha-waits-v1.mp4`, checks the Khmer (also the new screen words: title, voice message, call card, end card) and the voices, then approves it or asks for v2. Project files are on GitHub (31 December 2026); the finished videos and the song files are not.

Alone in Front of the Palace (v3 by Claude Code): user watches and listens to `output/2026-12-31-songha-palace-nye-v3.mp4` and the short clip `-v3-crying-scene.mp4`, confirms that Nick IT's permission also covers «បួងសួង», then approves or asks for v4. Project files are on GitHub (31 December 2026); the finished videos and the song files are not.

Call me Thang Phu Hour! (Antigravity): user watches and listens to `output/2026-12-31-pu-hour-v1.mp4` (and `-v1-no-music.mp4` if adding a TikTok song), checks the Khmer wording and pronunciation of `លី ឆេងហ៊ួរ`, `ថាងផូហ៊ួរ`, and `ពូហ៊ួរ`, then approves it or asks for v2. Not on GitHub yet.

The mic is still on (Claude Code): user watches and listens to `output/2026-12-31-the-mic-is-on-v2.mp4`, checks the Khmer and the spelling of ឆេងហួរ, then approves it or asks for v3. Not on GitHub yet.

The Sroknh Show intro (Antigravity): user watches and listens to `output/2026-12-30-sroknh-show-intro-v1.mp4`, approves it or asks for v2 edits. Not on GitHub yet.

3D village (Claude Code): user watches `output/2026-12-30-village-map-tour-v1.mp4`, looks at `projects/_village-map/map.png`, says what to change, and picks the first story. Not on GitHub yet.

Hospital roast (Claude Code): user watches and listens to `output/2026-12-29-hospital-roast-v1.mp4`, mainly the new woman's voice `woman-a` and the last line, then approves it or asks for v2. Not on GitHub yet.

Uncle Mao rooster story (Claude Code): user watches and listens to `output/2026-12-28-uncle-mao-rooster-v2.mp4`, then approves it or asks for v3. Its project files are on GitHub; the finished video is not.

Login guide (Claude Code): finished and approved, `output/2026-12-29-sroknh-login-guide-v3.mp4`. The user posts it.

Comedy Universe (Antigravity): Ep. 3 final rendered (`output/2026-12-30-ep03-moms-video-call-v1.mp4`, 51.0s, -15.0 LUFS, 3-speaker with `woman-a` for Mom; all QA passed, not listened to). User watches and listens to Ep. 1, Ep. 2, and Ep. 3 to confirm audio + Khmer wording, approves or asks for v2, and picks Episode #4–#10 (`docs/STORIES.md`). Also waiting on user review of `output/2026-12-29-sroknh-team-mission-v2.mp4`.

## Working

- [x] Khmer voice: VoxCPM2 with saved narrators
- [x] Khmer captions: Krama v3, timed by phrase
- [x] English captions: Whisper, timed by word
- [x] Animated video with Khmer text: HyperFrames and Remotion
- [x] Reference downloads: yt-dlp
- [x] Moving characters: puppet kit in `projects/_motion-template/`. Example `output/2026-12-29-motion-example-v1.mp4` (11.5 s, draft quality) passed the HyperFrames check, FFprobe and a look at still pictures. Nobody has listened to it, and its Khmer is not confirmed.
- [x] Reusable 3D village: Blender 5.1.2 (already on this Mac) to `village.glb` to Three.js inside HyperFrames. Guide: `projects/_village-map/MAP.md`. `add_to_village.py` was tested on a copy: it added a house, moved a cart and refused a used name.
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
| Village map | `projects/_village-map/` | Map v1 and tour v1 (`output/2026-12-30-village-map-tour-v1.mp4`, 19.0 s, 1080x1920, 30 fps, no sound on purpose). 396 named objects, day, sunset and night light. HyperFrames check passed (warnings: no sound, picture fills the frame), FFprobe, black/frozen checks and stills passed. Khmer signs not confirmed: ផ្សារភូមិ, កាហ្វេ, សាលាបឋមសិក្សា, វត្តភូមិ. Not built: rooms inside houses, walking people, side views of people. | User gives an opinion and picks a story |
| 3D night market test | `projects/2026-12-30-3d-night-market-test/` | Test v1 rendered (`output/2026-12-30-3d-night-market-test-v1.mp4`, 10.0 s, 1080x1920, 30 fps, no sound on purpose). Style only from a Wobble-Clips TikTok; our own market, Dara and Mae as stick people. Three.js 0.188.0 (MIT) is in the project's `assets/three/`, drawn inside HyperFrames. `market.js` = place, `people.js` = characters, `film.js` = camera path. HyperFrames check (1 edge warning: the picture fills the frame on purpose), FFprobe, black/frozen checks and stills passed. Khmer signs not confirmed. | User gives an opinion on the style |
| Hospital roast | `projects/2026-12-29-hospital-roast/` | Final v1 rendered (`output/2026-12-29-hospital-roast-v1.mp4`, 35.0 s, 1080x1920, 30 fps, -15.5 LUFS). Our own story, characters and jokes, inspired by a TGM Cartoon TikTok. New made-up voice `woman-a` with `funny-b`. Krama read-back 2.6% different; it never heard ជិត in the last line in 13 takes. `build_audio.py` writes the timing, captions and music. HyperFrames check, FFprobe, black/silence checks, stills and caption text match passed. Not listened to. | User watches and listens, approves or asks for v2 |
| Mom roasts Dara | `projects/2026-12-29-mom-roasts-dara/` | Brief and script only. The user wanted the hospital story instead | Parked. Use only if the user asks |
| Phnom Penh room hunt (`sroknh.com`) | `projects/2026-12-29-phnom-penh-room-hunt/` | Final v1 rendered (`output/2026-12-29-phnom-penh-room-hunt-v1.mp4`), pushed to GitHub | Kept as still-art v1; superseded by moving cartoon version |
| Phnom Penh room hunt — Cartoon Motion (`sroknh.com`) | `projects/2026-12-29-phnom-penh-room-hunt-motion/` | Final v1 rendered (`output/2026-12-29-phnom-penh-room-hunt-motion-v1.mp4`, 59.7s, -16.0 LUFS), puppet kit + lip-sync + full visual/audio QA passed | User listens to audio, checks Khmer wording, approves or asks for v2 / push |
| Sroknh Team Mission — Built With Care (`sroknh.com`) | `projects/2026-12-29-sroknh-team-mission/` | Final v2 rendered (`output/2026-12-29-sroknh-team-mission-v2.mp4`, 60.6 s, -15.3 LUFS). Same script and voice as v1, about 39 shots instead of 8, new insert scenes and sound effects. HyperFrames check, FFprobe, black/frozen/silence checks and stills passed. Not listened to. | User listens, checks the Khmer, approves or asks for v3. v1 source is only on this Mac in `drafts/v1-source/`. |
| Login guide for older people (`sroknh.com`) | `projects/2026-12-29-sroknh-login-guide/` | Approved. Final v3 (`output/2026-12-29-sroknh-login-guide-v3.mp4`, 75.5 s, -14.5 LUFS, narrator `my-voice`), Telegram login only, 6 steps. HyperFrames check, FFprobe, loudness, black/silence checks and stills passed. Steps 5 and 6 are cartoons; no agent has seen the Telegram app screen. | User posts v3. Do not post v1 or v2 (password way). If the website later brings people back after Telegram, remove step 6. |
| Ep. 1: កូនអ្នកខេត្តចូលភ្នំពេញ — The Provincial Student | `projects/2026-12-29-ep01-provincial-student/` | Final v1 rendered (`output/2026-12-29-ep01-provincial-student-v1.mp4`, 49.5s, 1080×1920, 30 fps, -14.8 LUFS, 0 black/freeze/silence issues). HyperFrames check (0 errors, 7/7 WCAG AA), 2-fps contact sheet + full-size stills + final Krama ASR caption sync passed. Not listened to. | User listens to audio, checks Khmer, approves or asks for v2; then pick Ep. #2–#10 |
| Ep. 2: ប្រាក់ខែចេញបាន៥នាទី — Five Minutes After Payday | `projects/2026-12-29-ep02-five-min-payday/` | Final v1 rendered (`output/2026-12-29-ep02-five-min-payday-v1.mp4`, 53.5s, 1080×1920, 30 fps, -14.3 LUFS, 0 black/freeze/silence issues). Live draining payday balance meter (`$350` → `$11.50`), HyperFrames check (0 errors), 2-fps contact sheets + full-size stills + final Krama ASR caption sync passed. Not listened to. | User listens to audio, checks Khmer, approves or asks for v2; then pick Ep. #3–#10 |
| Ep. 3: មករៀន ឬមកដើរលេង? — Mom's Video Call | `projects/2026-12-30-ep03-moms-video-call/` | Final v1 rendered (`output/2026-12-30-ep03-moms-video-call-v1.mp4`, 51.0s, 1080×1920, 30 fps, -15.0 LUFS, 0 black/freeze/silence issues). 3-speaker dialogue with `woman-a` for Mom, HyperFrames check (0 errors, 10/10 WCAG AA, 0 craft/safe-zone warnings), 2-fps contact sheets + full-size stills + final Krama ASR caption sync passed. Not listened to. | User listens to audio (especially `woman-a`), checks Khmer, approves or asks for v2; then pick Ep. #4–#10 |
| The Sroknh Show — Talk Show Intro | `projects/2026-12-30-sroknh-show-intro/` | Final v1 rendered (`output/2026-12-30-sroknh-show-intro-v1.mp4`, 22.5s, 1920×1080, 30 fps, 5.6 Mbps, -13.6 LUFS, 0 black/freeze/silence issues). Rebuilt from user upload `sroknh_show_full_intro_v2.mp4` in Sleek Late-Night TV Motion Graphics style (`Oswald` + `Montserrat`), unified geometric artworks (Host Leap studio + Phnom Penh skyline, geometric Krama Fox + Khmer-roof Ferris wheel, hero mic emblem), new 120 BPM late-night funk/jazz theme + SFX (`build_audio.py`), HyperFrames check passed (0 errors, 13/13 WCAG AA, 0 craft/motion/audio warnings) and stills checked. | User watches and listens, approves or asks for v2 edits |
| New Year in the village (`edu.sroknh.com`) | `projects/2026-12-31-new-year-village/` | **Rejected by the user, do not post.** Final v2 (`output/2026-12-31-new-year-village-v2.mp4`, 140.5 s, 1080x1920, 30 fps, -13.9 LUFS, 179 MB). Script approved. 3D village with reflections, flat stick people, 7 speakers, our own Khmer-style music. HyperFrames check passed (1 warning: picture fills the frame on purpose), FFprobe, black, frozen and silence checks and stills at the scene changes passed. Krama heard v1 back (same sound as v2): most lines match; weakest are the two countdowns, 26 and 27. Not listened to. Do not post v1. The phone screen is a drawing of Sroknh Edu, not a screenshot. | User watches and listens, approves or asks for v3 |
| The mic is still on (`edu.sroknh.com`) | `projects/2026-12-31-the-mic-is-on/` | Final v2 (`output/2026-12-31-the-mic-is-on-v2.mp4`, 129 s, 1080x1920, 30 fps, -13.7 LUFS, peak -0.8 dB) and `-v2-no-music.mp4`. HyperFrames check passed (1 warning: picture fills the frame on purpose). No black or frozen parts. Stills looked at across the whole film. Krama read the finished sound back: 25 of 32 lines nearly exact, 7 less clear (3, 9, 10, 11, 13, 29, 31), partly because the loudspeaker effect and the crowd are on them. Nobody has listened. Do not use v1 (sound). |
| Call me Thang Phu Hour! «ហៅខ្ញុំថា ថាងផូហ៊ួរ!» (Part 2 — New Year 2027) | `projects/2026-12-31-pu-hour/` | Final v1 (`output/2026-12-31-pu-hour-v1.mp4`, 128.5 s, 1080×1920, 30 fps, 10.3 Mbps, -14.0 LUFS, -2.1 dBTP) and `-v1-no-music.mp4` (-15.6 LUFS). Direct sequel to *The mic is still on!* with upgraded 3D shaders (luminous bokeh DoF, wet brick & rippling canal reflections, new Khmer arched canal bridge, volumetric stage spotlight, stall steam), shades/goldfan/teacup/angpao/stool props, `sompeah` pose, and viral live-stream phone POV. HyperFrames check passed (0 errors, 1 expected full-bleed canvas warning), FFprobe, loudness, black/frozen/silence checks (0 issues), and 24-scene + final MP4 stills passed. Krama v3 final-mix read-back: 21/27 lines ≤ 0.12 CER (lines 2, 8, 9, 10, 19, 26 higher due to horn effect, crowd, or rare name `ថាងផូហ៊ួរ`). Nobody has listened. | User watches and listens (especially `ថាងផូហ៊ួរ` / `ពូហ៊ួរ`), confirms Khmer wording, approves or asks for v2. |
| Alone in Front of the Palace «ផឹកម្នាក់ឯងមុខវាំង» (New Year 2027 — `sroknh.com` & `edu.sroknh.com`) | `projects/2026-12-31-songha-palace-nye/` | Final v1 (`output/2026-12-31-songha-palace-nye-v1.mp4`, 183.5 s, 1080×1920, 30 fps, 10.2 Mbps, -15.0 LUFS, -1.5 dBTP) and `-v1-no-music.mp4` (-16.2 LUFS). Fun-and-sad NYE story across 3 high-shader 3D locations (Phnom Penh Royal Palace Moonlight Pavilion + Throne Hall golden spire + Chaktomuk River reflections + volumetric floodlights, 12 Dec dev coding desk, 14 Dec date café) with 8 featured characters (`songha`, `lina`, `hour`, `uncle`, `dara`, `nita`, `teacher`, `student`) + 16 riverside visitors. Krama v3 scored all 30 spoken lines (29/30 ≤ 0.07 error, 19 exact `0.00`). HyperFrames check (0 errors, 1 expected full-bleed canvas warning), FFprobe, loudness, black/frozen/silence checks (0 issues), subtitle-voice sync, and pre/post-render stills all passed. Nobody has listened. | User watches and listens (especially new voices `lina`, `uncle`, `dara`, `student`), confirms Khmer wording, approves or asks for v2. |
| Alone in Front of the Palace, v2 with the song | same folder | Final v2 (`output/2026-12-31-songha-palace-nye-v2.mp4`, 194.9 s, 1080x1920, 30 fps, -15.2 LUFS, -1.6 dB peak) and `-v2-no-music.mp4` (-16.3 LUFS). «គាំង» plays in Songha's sad scenes (0:00-0:14, 0:40-0:55, 1:47-2:27). New scene 1:47-1:59: he listens with headphones and cries. Song credit at the start, in that scene and on the end card. Other scenes keep our own music. HyperFrames check, FFprobe, black, frozen and silence checks and stills passed. Not listened to. v1 source: `drafts/v1-source/` (this Mac only). | User watches and listens |
| Alone in Front of the Palace, v3 crying scene | same folder | Final v3 (`output/2026-12-31-songha-palace-nye-v3.mp4`, 232.9 s, 1080x1920, 30 fps, -14.9 LUFS, -1.0 dB peak), `-v3-no-music.mp4` (-16.2 LUFS; silent from 1:47 to 2:37 on purpose, for adding the song in TikTok) and `-v3-crying-scene.mp4` (49.6 s, -13.9 LUFS). «បួងសួង» plays at 0:00-0:14 and in full at 1:48-2:37; «គាំង» only in the café, 0:40-0:55. Script and voices unchanged. HyperFrames check (1 warning: picture fills the frame on purpose), FFprobe, black, frozen and silence checks and stills passed. Not listened to. v2 source: `drafts/v2-source/` (this Mac only). | User watches and listens |
| Two Friends, One Song «ពូហ៊ួរក៏ខូចចិត្តដែរ» (Part 2 of the palace story) | `projects/2027-01-01-songha-hour-sad-night/` | Final v1 (`output/2027-01-01-songha-hour-sad-night-v1.mp4`, 92 s, 1080x1920, 30 fps, -14.6 LUFS, -1.8 dB peak) and `-v1-no-music.mp4`. Serious story: Songha drinks alone after Lina leaves, Pu Hour comforts him, «គាំង» makes both cry, they walk home. 14 lines, clear in Krama except the rare name in lines 13 and 14. HyperFrames check (1 expected edge warning), FFprobe, black, frozen and silence checks and stills passed. Not listened to. Song file is not in Git. | User watches and listens |
| Songha Waits «សង្ហាចាំ» (Part 3 of the palace story) | `projects/2027-01-02-songha-waits/` | Final v1 (`output/2027-01-02-songha-waits-v1.mp4`, 162.9 s, 1080x1920, 30 fps, -14.4 LUFS, -2.0 dB peak) and `-v1-no-music.mp4` (same film without the song, -15.1 LUFS). Whole song «បួងសួង» from 0:48 to 1:38. New 3D café, rain (`weather.js`), umbrella and scarf moves (`people.js`). Checked: HyperFrames check, 48 stills of the full render, no black, frozen or silent parts, voices at least 9.8 dB over the background. Speech check: most lines heard correctly; lines 9 and 13 only partly in the mix (both heard fully as single takes). Not listened to by anyone. |
| Poor boy, rich girl «បងក្រ តែស្រឡាញ់អូន» (sad music video) | `projects/2027-01-01-poor-boy-rich-girl/` | Final v1 (`output/2027-01-01-poor-boy-rich-girl.mp4`, 49.9 s, 1080x1920, 30 fps, 73 MB, -14.0 LUFS). Story-kit 2D-in-3D music video (no spoken words) synced to the viral 3:19.88–4:09.76 cut of «បងក្រ Feat. YCN Rakhie» by Tena (125 BPM beat-locked across 12 scenes: `rich_gate`, `noodle_stall`, `cafe_terrace`, `repair_shop`, `poor_house`, `clothes_shop`, `rich_house`, `poor_room`, `bridge_gate`, `bridge_heart`, `rich_gate` night, `bridge_view`). Song stays in `references/2027-01-01-bong-kror-tena/`, not in Git. FFprobe, loudness, black/silence checks and 24 stills from the finished MP4 passed. Nobody has listened. | User listens, checks Khmer text, confirms permission covers «បងក្រ Feat. YCN Rakhie», then posts or asks for v2 |
| Don't believe the story «កុំជឿស្តូរីពេក!» (Ep. 6 — Social Media vs. Reality) | `projects/2027-01-01-dont-believe-the-story/` | Final v1 (`output/2027-01-01-dont-believe-the-story.mp4`, 56.3 s, 1080x1920, 30 fps, 83 MB, -13.8 LUFS). Story-kit comedy across `rich_gate` (day), `bridge_view` (night), and `room` (night) with 5 unique voices (`bro`, `meng`, `boss`, `sophea`, `uncle`) and custom prop sets (`fake_vip`, `broke_dinner`). Checked: FFprobe, loudness, black/silence checks, Krama ASR (all 13 lines ≤ 0.118 CER, 6 exact), and 17 final MP4 stills (`look.jpg`). Nobody has listened. | User listens, checks Khmer wording, posts or asks for v2 |
| Ah Leap Luk Lok Lak «អាលាភលក់ឡុកឡាក់!» (Bro V debut) | `projects/2027-01-01-ah-leap-luk-lok-lak/` | Final v4 (`output/2027-01-01-ah-leap-luk-lok-lak-v4.mp4`, 63.8 s, 1080x1920, 30 fps, 94 MB, -14.0 LUFS). Strict 2D cast across `barber` (sunset) and `noodle_shop` (night, re-signed «បាយឡុកឡាក់ អាលាភ») with full TikTok Live HUD (`@broV_loklak`, 1.6K→1.3M climbing views, scrolling Khmer viewer chat, floating hearts), dynamic character walks/runs/chases (`from`/`move`/`runTo`), live sizzling 3D stove flame + rising steam, passing street motorbikes/bicycles/dogs, open `streetshop_kitchen` on the left, upgraded Bro V outfit + dual `wok`/`spatula`, animated flying Lok Lak explosion + Pu Hour fried-egg splatter & ground puddle, and `comedy` 3-cha remix music + slapstick SFX. Checked: FFprobe, loudness, black/silence checks, Krama ASR (all 12 lines ≤ 0.149 CER), and 16 final MP4 stills (`look.jpg`). Nobody has listened. Do not post v1, v2, or v3. | User watches & listens to v4, checks Khmer wording & Live chat, posts or asks for v5 |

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
- `edu.sroknh.com` is still in design, so do not promote it yet. (Changed for one video on 31 December, see below.)

- Gave a recording to copy as a narrator, saying it is their own voice. Private: `voices/my-voice*` is not in Git. Cleaned sample: `voices/my-voice.wav`. Second recording, more lively: `voices/my-voice-b.wav`. Six tests: `voices/candidates/my-voice-1.wav` to `-3.wav` (first recording) and `-4.wav` to `-6.wav` (second). User liked test 6, but said it is not 100% like them. Tests 7 to 9 are closer versions of it, without noise removal: sound from `my-voice-light-a.wav` (7, 8) or `my-voice-light-ab.wav` (9), prompt from `my-voice-light-b.wav`, 16 steps, cfg 2.0, 2.8 and 2.4. Their tone differs from the real voice by about 1.5 dB, and test 6 by 3.1 dB. If none is close enough, the next option is training on 5 to 10 minutes of speech; not approved, and not checked on this Mac. **User chose test 6.** Saved as narrator `my-voice` and tested in `tools/khmer_voice.py`.

- Asked to push everything on 29 December. The login guide's narration files were kept out of Git because they contain the user's own voice. Add them only if the user says yes.

- Approved the hospital roast script and a new made-up woman's voice (`woman-a`), then asked to go straight to the finished video. The voice sound itself is not approved yet.
- Asked to translate and reuse a TGM Cartoon TikTok. Claude made an original version instead and did not remove the name from their video.

## User decisions, 30 December 2026

- Wants the look of the Wobble-Clips TikTok: 3D place, flat stick people, flying camera. Approved a 10-second test: one night market, two stick people, one camera shot, no voice. The user then said it is good.
- Wants one permanent village map made in Blender by the agent. Each new story uses that map or adds to it.

## User decisions, 31 December 2026

- Asked for a video about Sroknh Edu, and the website was open that day, so this video promotes `edu.sroknh.com`. The user has not said if daily videos may promote it too: ask. The old rule is still in `.agents/skills/daily-video/SKILL.md`.
- Wants 3D places with clean, realistic light and reflections, flat stick people, clean camera moves and Khmer-culture music.
- Prefers a funnier script with more slang, and approved it.
- Gave the song «គាំង» (Nick IT ft. Chan Sreykhouch) as Songha's sad song. It is someone else's recording, so the video uses our own sad tune.

- Rejected New Year in the village v2: graphics, characters and camera not like the reference, story not interesting or funny enough. Told Claude to redo everything and decide alone, so the new script was not approved first.
- Wants the 3D detailed and clean like TikTok ZSth3737Q, with character and camera movement like it, and new music.
- Sent TikTok 7717669692457979142 (the song «គាំង») for the music only. The video has our own tune in that mood. The real song can be added inside TikTok to the no-music version.
- Changed the decision above for the palace story: wants the real song «គាំង» in the video, with Songha sad while listening and a credit to the singer. The user says the singer is happy with this use. The song file stays out of Git (`projects/**/assets/song/`). `voice/beat.wav` is our music without the song.
- Sent the TikTok sound 7720607140336356116 («បួងសួង» by Nick IT) for Songha to listen to on New Year's Eve. Wants the scene to follow the song's meaning, with crying as the main thing and sad motion.
- Defined permanent character lore for **Ly Chhenghour (`លី ឆេងហ៊ួរ`)** in `docs/UNIVERSE.md`: he tells everyone not to call him Ly Chhenghour and to call him **Thang Phu Hour (`ថាងផូហ៊ួរ`)**, and instead everyone calls him **Pu Hour (`ពូហ៊ួរ` — Uncle Hour)**. Requested a funny Khmer New Year sequel continuing from *The mic is still on!* with upgraded 3D shaders.
- Requested a fun-and-sad high-shader 3D + 2D New Year's Eve story about Ah Songha drinking alone in front of the Royal Palace of Cambodia after making his girlfriend upset back in mid-December because he was too busy updating `sroknh.com` for high-school students and building `edu.sroknh.com` (Sroknh Edu) for teachers to manage tuition classes; told the agent to manage the story, hooks, and cast freely.

- Part 2 of the palace story: chose a serious story where Pu Hour comforts Songha and the song makes Pu Hour sad too. After seeing the script, said "just give me the final output", so it went straight to the finished video.

## Known fix

- Room hunt v1: the caption at 0:36 breaks into three lines. Split it if a v2 is made.

## Open questions

- `output/2026-12-29-sroknh-team-mission-v2.mp4` is not currently in `output/` (and the spaces-only `.mp4` previously noted here is gone on disk). Check with the user if v2 needs re-exporting.
- What should be copied from the TikTok reference?
- What is the first real video, and who will watch it?
- Where will the team share large videos?
