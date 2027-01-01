# Team guide: make a video with one message

You write the idea. The AI does everything else and gives you **one finished video with voices and music, and a caption to copy**.

## 1. Open

Open this folder in Claude Code or Antigravity.

## 2. Write one message

> Make a funny video. Songha goes to the night market to buy one skewer, but he forgot his money. Lina is watching.

Khmer is fine too. Good to say: **who**, **where**, **what goes wrong**, and **the ending** if you know it. If you only write "make me a video", the AI chooses a story.

More examples:

> Make a video: Mae calls Dara at university. He says he is studying, but he is at karaoke.

> Make a sad and sweet video about grandpa waiting at the bus station for his grandson. Sunset, calm music.

> Make a New Year video on the river at night with fireworks. Six friends.

> Make the same video again, but at the school, and Mae is angrier.

## 3. Get the video and the caption

Copy the caption, take the video, and post. The video is in `output/`, with a clear name such as `2027-01-05-lost-phone.mp4`. If you ask for a change, you get `2027-01-05-lost-phone-v2.mp4`. Use the newest number.

## 4. Before you post

- Watch it once **with sound**. The AI cannot hear.
- Read the Khmer. The AI can make spelling and wording mistakes.
- You post it. The AI never posts.

## 5. Stop, or let another person continue

When you stop working, finished or not, write only:

> done

The AI checks the story and writes a short note for the next person. Then one of two things happens:

- **Automatic saving is on:** it is saved to GitHub for the team. You do nothing more.
- **It is off, or GitHub does not work:** the AI gives you **one file**, such as `2027-01-02-lost-phone.story.json`. Send it on Telegram, and the video if there is one.

**No GitHub account?** You can still get the newest version and work. Your AI never needs to push. For a story, say "done". If you changed something else, such as the setup for Windows, write:

> Put all my work in one file for Songha.

Send that `.work.json` file to Songha, not to the others.

**You got a `.story.json` file?** Download it and drop it into Claude Code. Press send. The AI puts it in the right place, checks it and saves it to GitHub for the team (if automatic saving is on).

To continue a story from another person, write:

> Get the newest version from GitHub and continue the story lost-phone.

If two people change the same story, the AI fixes it. If both changed the same lines, it keeps both as two stories, for example `lost-phone` and `lost-phone-b`. It is still better if one person works on a story at a time, so tell the group first.

**Switch on automatic saving (one time, one computer).** You need a GitHub login with Write permission. Write this to the AI:

> Get the newest version from GitHub. Then switch on automatic saving on this computer with tools/save_story.py and check that my GitHub login works.

## Who and where

| | |
|---|---|
| People | `projects/_story-kit/pictures/people.jpg` |
| Places | `projects/_story-kit/pictures/places.jpg` |
| Things to put in a scene | `projects/_story-kit/pictures/parts.jpg`, `parts-2.jpg` and `parts-3.jpg` |
| New Year, flower, lotus and palace places | `projects/_story-kit/pictures/new-places.jpg` |
| Ah Leap's Lok Lak shop (`loklak_shop`) | `projects/_story-kit/pictures/loklak-shop.jpg` |
| The big night market | `projects/_story-kit/pictures/night-market.jpg` |
| All 47 filming places in the night market, with their names | `projects/_story-kit/pictures/night-market-places.jpg` |
| The country road: red earth, palms, rice, lotus pond, roadside shops | `projects/_story-kit/pictures/country-road.jpg` |
| Ready sets (wedding, shop, birthday...) | `projects/_story-kit/pictures/sets.jpg` |

For a love story or a photo, use the photo bridge: `bridge_heart` (flower heart), `bridge_swing` (swing), `bridge_umbrellas`, `bridge_flowers` (flower tunnel), `bridge_gate`, `bridge` (golden pavilion), `bridge_view` (the bridge seen from the water). Just write "on the bridge, at the flower heart, at night".

Homes show money at once: `poor_house` (palm leaves), `middle_house` (old wooden house on posts), `rich_house` (big wooden mansion with gate and fountain). Just write "a very rich family" and the AI uses the right one.

People are 2D drawings in a 3D world. Say "3D people" if you want the other style.

The camera moves all the time, like in a game. For nature and a road trip, write it like this:

> Make a video: Songha, Lina and the kid ride in a remork on the country road at golden hour and talk. Then they stop at the lotus pond.

They can also ride an ox cart, a tuktuk, a motorbike or a bicycle.

The camera flies over the village when the story moves to another place. To see more of the village, name 3 or 4 places:

> Make a video: Dara and Lina ride a motorbike from the market to the flower garden, then to the bridge at sunset, and to the New Year festival at night.

Say "no flying camera" to stop the flights, or "use cuts" if you do not want the gliding camera.

## My laptop is not strong

That is fine. Write your message the same way. If your laptop cannot make the video, the AI checks your story and marks it **WAITING**. It is saved by itself if automatic saving is on. If not, say "done" and send the file. On the strong computer, someone says **"make the waiting videos"**.

## Not allowed

Politics, religion, the royal family, borders, disasters, real people, sad public events, and other pages' stories, characters or songs.

## Mix things like toy blocks

Say what you want in plain words. The AI combines the saved parts, so nothing new must be drawn. Examples:

- "A birthday at the lake at night, with `lotus_water` and `birthday`, all balloons blue."
- "Build a small flower shop in the village: `small_shop`, 4 pink flower baskets in a row, red lanterns."
- "A sad dinner for two: round table, two bowls of noodles, light strings behind."

## The map grows with your videos

Every video is filmed inside the shared village and town map. If your idea needs a new shop, stall, home or hangout that is not on the map yet, the AI adds it for good (using an empty building or clear open land, with a Khmer sign and people who work there — no Blender needed). After that, every future video and the walk page below have it too. No GitHub account? The new place is inside the `.story.json` file you send after "done", and your teammate's AI puts it on the shared map.

## Walk around the map

Run this, then open http://localhost:8123 in your browser:

```bash
python3 tools/walk.py
```

Choose a place, a person and the time of day at the top. Walk with W A S D or the arrows, run with Shift, jump with Space, look with the mouse, fly with F. Slow laptop? Open http://localhost:8123/?quality=600. Only your own computer can open the page. Stop it with Ctrl+C.
