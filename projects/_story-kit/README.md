# The story kit

One story file in, one finished video with voices and music out. The map, people, voices, cameras, music and checks are ready. **The agent only writes the story.**

```bash
python3 tools/story.py list                                  # every name you may use
python3 tools/story.py places                                # built-in places, grown places, and free buildings/land
python3 tools/story.py new 2027-01-05-lost-phone             # makes projects/2027-01-05-lost-phone/story.json
python3 tools/story.py check projects/2027-01-05-lost-phone  # finds mistakes in seconds
python3 tools/story.py add-places projects/NAME              # add new_places to the map (no Blender) + day/night picture
python3 tools/story.py make projects/2027-01-05-lost-phone   # output/2027-01-05-lost-phone.mp4
```

Look at the pictures: `pictures/places.jpg`, `pictures/new-places.jpg`, `pictures/loklak-shop.jpg`, `pictures/night-market.jpg`, `pictures/people.jpg`, `pictures/parts.jpg`, `pictures/parts-2.jpg`, `pictures/parts-3.jpg`, `pictures/sets.jpg`. A full example is `story-example.json`.

## story.json

| At the top | |
|---|---|
| `title`, `end` | Khmer words on the first and last screen |
| `title_en` | Short English name. It becomes the file name |
| `style` | Always `2d` (flat people, black lines). You can leave it out. `3d` is refused: Songha's rule |
| `music` | `fun`, `festive`, `calm`, `sad`, `tense`, `none`. A new tune is made for every story |

Each item in `scenes`:

| Word | |
|---|---|
| `place` | One name from the list. Must be there |
| `cast` | 1 to 6 people: `"songha"` or `{"who": "songha", "enter": "walk", "hold": "flower", "face": "happy", "pose": "hips", "sit": true}` |
| `time` | `day`, `golden` (last hour before evening: low sun, long shadows, sun rays), `sunset`, `night` |
| `rain` | `true` |
| `sky` | `fireworks` |
| `mood` | `sad` or `warm`: changes the colours |
| `music` | Another music for this scene |
| `extras` | How many people stand behind |
| `props` | Any reusable part: `{"part": "ducks", "at": [-1.5, 1], "to": [1.5, 1], "turn": 90, "size": 1, "sec": 5}`. `at` is metres right and forward of the middle. `to` makes it move |
| `ride` | The cast rides and the camera drives with them. 2 people: `true` (old bicycle), `bike_city`, `bike_pink`, `moto_dream`, `moto_scooter`. Up to 4 people, the first one drives: `remork` (motorbike with trailer), `tuktuk_khmer`, `oxcart` (two cows pull it). Best at `country_road`, `country_street` and `field_road` |
| `walk` | `true`: everybody walks along the road and talks, and the camera walks in front of them. Best at `country_road`, `country_street` and `field_road` |
| `still` | `true`: nobody takes small steps or changes gestures (a sad or very quiet scene) |
| `travel` | The camera flies over the village to this place. It works by itself. `false` turns it off, a number such as `4` makes it that many seconds |
| `beats` | What happens, in order |

Each item in `beats` (everything is optional):

| Word | |
|---|---|
| `who`, `say` | Who speaks and the Khmer line. Use `nar` for a narrator. Write numbers and English words in Khmer letters |
| `text` | The caption, if it must look different from `say` (for example `$5`) |
| `face`, `pose`, `hold`, `do` | How the speaker looks and moves |
| `react` | What others do: `{"mae": "shock"}` or `{"mae": {"face": "angry", "do": "jump"}}` |
| `shot` | The camera. New: `chase` (from behind, down the road), `orbit` (round the people), `side` (only for a ride), `away` (back and up, good for the end). `air` shows a big view first (mountain places and the big houses). Leave it out and the kit chooses |
| `move`, `runTo` | Somebody walks or runs to a point while the line is spoken: `"runTo": {"kid": [1.2, 0.5]}`. Metres right and forward of the middle. `from` in `cast` is where a person starts: `{"who": "kid", "from": [-2, -1.5], "at": [1, 0]}` walks there when the scene opens |
| `sfx` | A sound. On a ride, `boing` is a hole in the road: the vehicle and the people fly up. `"bump": true` does it without the sound |
| `card` | Big words on the screen |
| `sec` | Length of a moment without words |
| `wait` | A pause before the line |

## What makes a good story

8 to 16 short lines, 30 to 60 seconds. One person wants one simple thing, it gets worse twice, and the last line turns it around. Put a moment without words (`"face": "blank"`, `"sfx": "crickets"`) before the joke. Everyone listening should react.

## Nobody only stands and talks

Songha, 2 January 2027: "don't make character standing and talk like that". In every scene people do something while they talk.

- **Scene:** let them `ride`, `walk`, cook, eat, carry or look for something. A row of people facing the camera is the last choice.
- **Beats:** in at least half of the beats somebody uses `move`, `runTo`, `do` or `hold`. Somebody comes in, runs to the thing they talk about, steps back, hides, leaves.
- **Show who is talked about.** If the line says "that man wants money", the man walks in with his hand out.
- **Front and back:** give people different `at` depths, not one straight line.
- The kit adds by itself: a new gesture about every second, a small step to the listener, nodding, and a driver with one hand on the handlebar. `story.py check` says when a scene is still too quiet.
- Good example: `projects/2027-01-01-remork-lotus-pond/story.json`.

## Stand where real people stand

Songha, 2 January 2027, for every video: a badminton picture had both players on the same side, looking at the camera. "Why not on another side, like realistic and logic?"

Ask for every scene: where would each person really be, what are they doing, and who do they look at? Then set `at`, `to` and `shot`.

- **Sport:** opponents on opposite sides, facing each other. Who only watches stands outside the court.
- **Shop or stall:** the seller behind the counter, the buyer in front.
- **Eating:** round the table, not in a row behind it. **Cooking:** at the stove.
- **Vehicle:** the driver in front, the others on the seats.
- **Talking:** they look at each other. A quarrel: face to face. A secret: close together.
- **Who comes or goes** uses the door, the road or the path. Nobody stands in a wall, a net, a table or in the middle of traffic.
- Look at every picture from `look` with this question before you make the video.

## Combine parts like toy blocks

A **part** is one thing (chair, lantern, boat). A **set** is many parts with one name (`wedding_table`, `small_shop`). Use both the same way in `props`. Pictures: `pictures/parts.jpg`, `pictures/parts-2.jpg`, `pictures/parts-3.jpg`, `pictures/sets.jpg`.

| Word | |
|---|---|
| `at` | `[right, forward]` in metres from the middle. Behind the people is negative |
| `turn`, `size` | Degrees, and how big (`1` is normal) |
| `color` | `red blue green yellow pink white orange purple brown cream black teal gold grey sky mint lilac rose` or `#ff8800` |
| `row: [5, 0.6]` | 5 in a line, 0.6 m apart. Also `circle: [8, 1.5]` (8 around, 1.5 m from the middle) and `grid: [3, 2, 1]` |
| `hang: 2.6` | Hangs at this height on a cord, from the roof above or from its own pole |
| `on: "table_round"` | Stands on that part. Put the table first in the list |
| `up` | Lifts it by hand, for example a roof on walls: `2.5` |

**Gravity works by itself.** A small thing at the same place as a table stands on the table. Boats and `lantern_lotus` float where there is water. Lamps and lanterns give light at night.

Make your own set inside `story.json`:

```json
"sets": {"my_shop": {"parts": [{"part": "small_shop", "at": [0, -2]}, {"part": "flower_basket", "at": [0, 0], "row": [4, 0.6], "color": "pink"}]}},
```

Then use `{"part": "my_shop", "at": [0, -1]}`. A set can use other sets. If it is good, add it to `sets.js` so everyone has it.

## The world is alive

People who are not in the story do their own work in the background, and dogs, bicycles and motorbikes pass by. `"extras": 0` makes a place empty, for sad scenes. Homes, work and families are in `docs/UNIVERSE.md`.

**Animals live here too:** cows, buffaloes, pigs, goats, dogs, cats, hens, ducks, egrets, pigeons and elephants walk, eat, sleep and fly by themselves (`animals.js`). In `props`, `dog`, `cat`, `cow`, `buffalo`, `pig`, `goat`, `hen`, `rooster`, `ducks`, `egret`, `pigeon`, `elephant` are alive too.

## New Year, flowers and Khmer lights

Pictures: `pictures/new-places.jpg`.

- **New Year places:** `festival`, `festival_gate`, `festival_stage`, `festival_food`, `festival_sound`, `palace`, `palace_river`, `palace_year`, `cafe_pp`, `cafe_pp_inside`, `coding_room`. Next year, change `YEAR` in `map.js`: every sign and big number changes.
- **Flowers:** `flower_garden`, `tulip_field`, `lotus_lake`, `lotus_pavilion`, `field_road`. Parts: `lotus_bed`, `lotus_open`, `vase_lotus`, `tulips`, `tulip_pot`, `tulip_row_red` (also yellow, pink, white, orange, lilac).
- **Khmer lights** glow at night: `kbach_panel`, `kbach_crown`, `naga_light`, `star_khmer`, `prateep` (light boat of the Water Festival, needs water).

## The camera flies between places

A story starts high over the village and comes down to the people. When the next scene is at another outdoor place, the camera rises, flies there and lands (`travel.js`, 2 to 3.2 seconds each). Use 3 or 4 different outdoor places to show the village well. Rooms have no flight. Stories with a real song or exact scene times have no flight, so the beat stays right. Pictures: `pictures/camera-flight.jpg`. If the land behind a place is empty, give the place `low: true` in `places.js`: the camera comes in low and the houses hide it (`cafe_pp`). The indoor rooms are drawn only in indoor scenes, so a high camera never shows them.

## How the picture is made

| Effect | Where |
|---|---|
| **The real look:** natural colours, real leaves on trees and pots, grass, small stones and dry leaves on open ground | `real.js` |
| Procedural noise and normal maps for every surface | `KIND` in `engine.js` |
| HDRI sky, made here for each time of day. Your own `.hdr` also works | `sky.js` |
| Reflections, light through leaves, petals and skin, glow, film colours (`GRADE`) | `engine.js` |
| Motion blur on fast things | `motion.js` |

## The world looks real, the people are 2D

The user decided this on 1 January 2027. It works by itself at every place, also at new ones, because it follows the names of the materials in the map.

- No black lines on the world. Only the people have them.
- A new material in Blender gets its natural colour from `real()` in `real.js`. Add its name to `FIX` if the colour is wrong.
- A crown made of `leaf_t*` or `leaf_m*` becomes real leaves if the name of the thing has `tree`, `bush`, `pot`, `hedge` or `planter` in it (`leafSize()`).
- Grass grows by itself on `grass`, `lawn` and `bank`, small stones lie on `dirt` and `yard`. Never under a floor, a road or a table.
- A room without a ceiling gets one, and its floor goes on behind the camera (`map.js`).

## The moving camera

In one scene the camera does not cut. It glides in a bow from person to person and always turns a little. If a wall or a person is in the way, the kit cuts there. A very angry or shocked face gets a fast move. The last outdoor moment of a story goes back and up by itself. `"cut": true` on a beat makes one cut, `"camera": "cut"` at the top of `story.json` gives the old cuts back.

## The country road

Red earth, sugar palms, houses on legs, lotus ponds, golden fields, cows, roadside stalls. All names are in `pictures/country-road.jpg`. The time is `golden` if you do not write `time`.

- `country_road` (red road, for a ride), `country_palms` (looks down the road), `country_village` (house on legs), `country_pond` (lotus), `country_street` (paved road, for a ride), `country_stall`, `country_noodles` (big open hall), `country_shops`.
- On a ride, other traffic comes the other way and people walk beside the road. `"extras": 0` makes the road empty.
- `grass.js` grows grass where the map has a mark `grasszone_gold_N`, `grasszone_reed_N` or `grasszone_lawn_N`. The size of the mark is the size of the field. No grass grows in `grassfree_N`.

## The big night market

47 places, all shown with their names in `pictures/night-market-places.jpg`. Change the place for every scene, so one story can use many of them. The time is night if you do not write `time`. Every name starts with `night_market_`, only the main street is just `night_market`:

- **Big views:** `gate`, `food` (mats), `show` (stage), `wheel`, `carousel`, `castle`, `roof` (terrace over everything), `river` (deck on the water), `pier`.
- **Stalls:** `seafood`, `grill`, `noodles`, `fried`, `insects`, `corn`, `bread`, `sweets`, `icecream`, `fruit`, `shakes`, `sugarcane`, `milktea`, `clothes`, `shoes`, `bags`, `krama`, `phones`, `toys`, `flowers`.
- **Games and fun:** `games` (balloon darts), `rings`, `arcade`, `ghost`, `fortune`, `photo` (wings of light), `massage`, `candy`, `eggs`, `coffee`.
- **Quiet corners:** `alley` (behind the stalls), `parking`.
- **Inside:** `cabin` (in the big wheel), `ghost_inside`, `arcade_inside`, `fortune_inside`, `backstage`.

A stall between the camera and the people steps aside by itself, with its sign. The crowd does not stand in front of the camera.

The wheel, the carousel, the smoke, the sellers and the people walking are there by themselves (`market.js`). `"extras": 0` in a scene makes the market empty of people. Rain sends them home too.

To build your own stall anywhere, put two parts at the same point: `stall_red` (or `blue`, `yellow`, `pink`, `khmer`, `green`, `purple`, `neon_rose`, `neon_sky`) and `sell_grill` (or `seafood`, `noodles`, `sugarcane`, `shakes`, `sweets`, `fruit`, `insects`, `icecream`, `shirts`, `shoes`, `toys`, `phones`, `krama`, `bags`, `flowers`, `corn`, `bread`, `fried`, `milktea`, `darts`, `rings`).

## Grow the map without Blender (`new_places`)

If a story needs a new shop, stall, home or place that is not already on the map, add `"new_places"` at the top of `story.json` instead of hiding it only in one scene's `props`. Look first with `python3 tools/story.py places`: if the map already has it, use it.

```json
"new_places": {
  "coconut_cafe": {
    "about": "Coconut coffee shop across from the night market",
    "kind": "shop",
    "sign": ["កាហ្វេដូង", "#5b3424", "#fff1d0"],
    "parts": [{"part": "counter", "at": [-1.2, -1.75]}, {"part": "food_drinks", "at": [-1.2, -1.75]}, {"part": "bulb_string", "at": [0, -1.9]}],
    "people": {"barista": {"night": "serve"}}
  }
}
```

- `kind`: `shop` (takes an empty town shophouse first, or free flat land with a patio), `stall` (empty market stall), `home` (empty village house), or `open` (free flat land). Add `"land": "open"` to force open land, and `"zone": "town"` or `"village"`.
- `sign`: required for a `shop`. Write `"Khmer text"` or `["Khmer text", "#bg", "#text"]`. Empty shophouses repaint their built-in sign; open-land places and stalls get a framed 3D signboard automatically.
- `people`: optional `{ "person": { "day"|"sunset"|"night": "doing" } }` so someone lives or works there in future videos and `tools/walk.py`.
- `tools/story.py add-places projects/NAME` (also run automatically by `look` and `make`) assigns an empty building or verified clear land, saves it permanently to `added-places.json`, adds a line to `../_village-map/MAP.md`, and takes a day/sunset/night picture `pictures/place-NAME.jpg`. Use `preview-place NAME` to take a fresh picture or `remove-place NAME` to remove a grown place.

## Badminton: rent a court, and a match like on TV

Places: `badminton_hall` (the building by the town road), `badminton_desk` (rent a court, rackets, shuttles), `badminton_rent` (a blue court for rent) and `badminton_court` (the green tournament court). Sizes follow the BWF rules for international halls. Code: `badminton.js`.

On `badminton_court`, a scene with `"match": true` is a real match. The first person in `cast` plays near the camera and the second plays far away (with 4 people: 1 and 3 against 2 and 4). They face the net, run, hit and smash, and the crowd cheers. Between the points they talk across the net, each on the own side. This is automatic on `badminton_court` and `badminton_rent` for two or more people, also without `match`, when nobody has `at`, `from`, `enter` or `sit`. Give them `"hold": "racket"`.

```json
{ "place": "badminton_court", "match": { "names": ["ឡុងហេង", "អាលាភ"], "score": [19, 20] },
  "cast": [{ "who": "longheng", "hold": "racket" }, { "who": "leap", "hold": "racket" }],
  "beats": [
    { "shot": "bwf_beauty", "sec": 2.4 },
    { "who": "leap", "say": "...", "shot": "two" },
    { "rally": true, "winner": "leap", "sec": 7.6 },
    { "replay": true, "sec": 2.8 },
    { "shot": "bwf_hand", "sec": 1.3 } ] }
```

- `rally`: they play for `sec` seconds, and `winner` gets the point. `replay`: the last hit again in slow motion. `names` and `score` draw the score in the corner. Leave them out for no score.
- Somebody who only watches stands beside the umpire by itself. To choose the place, use the left side, for example `"at": [-3.3, 0.75]`. On the right side they block the net camera.
- Cameras, as in the BWF plan for television. Without `shot`, the kit chooses:

| Camera | What it shows | When |
|---|---|---|
| `bwf_main` | High behind the back line. It never moves | Every rally |
| `bwf_follow` | Closer, follows the shuttle | A rally, for a change |
| `bwf_net`, `bwf_back`, `bwf_side` | At the net, low behind the back line, from the side | Replays |
| `bwf_hand` | In the hands, close to the winner | After the point |
| `two`, `wide` | At the end of the net: one player on each side, the net between them | Talking |
| `medium`, `close` | One face, looking over the net | Talking |
| `bwf_reverse` | High from the other end | For a change |
| `bwf_beauty` | The crane, the whole hall | The start |

- Keep the order of TV: wide hall, rally in one shot, faces, replay. Never cut during a rally.
- The court model is by another person (CC BY 4.0). Add the line from `assets/CREDITS.md` to the post.

## Parts you can use again

Every decoration is a part with a name. The same part is used all over the map and can be used in any story with `props` or `new_places`. No Blender is needed.

To add a **new** 3D part or custom architecture, use the strong computer with Blender: see `../_village-map/MAP.md`. After that everyone can use it.

## Normal laptops

- **Memory below 20 GB:** light mode starts by itself (`--light` switches it on by hand). The picture is a little softer.
- **No voice tools** (they need about 10 GB of disk): `check` works with Python only. `make` then marks the story WAITING. Save the story folder to GitHub. On the strong computer, run `python3 tools/story.py make-waiting`. It makes all waiting videos, one after another.

## Files

`engine.js` light, surfaces, water, fog, fireflies, fireworks · `real.js` the real look · `beyond.js` the land behind the country road · `map.js` loads the map, its parts and `added-places.json` · `places.js` built-in places · `added-places.json` places added from stories without Blender · `people2d.js`, `people3d.js` the cast · `player.js` acting and cameras · `build.js` combines parts · `sets.js` ready sets · `world.js` who lives where · `life.js` waterfall, splashes, smoke · `overlay.js` captions, title, last screen · `voice.py`, `listen.py` voices · `sound.py` music and timing · `shots.mjs` still pictures

To make a person better for every future video, change it here, not in one project.

## A real song and exact scene times

- `"song": {"file": "references/<name>/song.wav", "from": 98.3, "credit": "Song - Singer"}` in `story.json` uses a real song in place of new music. `from` is the second where it starts. Only with permission from its owner.
- `"sec": 5.67` on a scene without spoken words makes the scene exactly that long, so it can change on the beat.
- `"light": false` on a prop that gives light turns its light off.
