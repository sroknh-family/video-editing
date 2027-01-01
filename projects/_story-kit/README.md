# The story kit

One story file in, one finished video with voices and music out. The map, people, voices, cameras, music and checks are ready. **The agent only writes the story.**

```bash
python3 tools/story.py list                                  # every name you may use
python3 tools/story.py new 2027-01-05-lost-phone             # makes projects/2027-01-05-lost-phone/story.json
python3 tools/story.py check projects/2027-01-05-lost-phone  # finds mistakes in seconds
python3 tools/story.py make projects/2027-01-05-lost-phone   # output/2027-01-05-lost-phone.mp4
```

Look at the pictures: `pictures/places.jpg`, `pictures/people.jpg`, `pictures/parts.jpg`, `pictures/parts-2.jpg`, `pictures/parts-3.jpg`, `pictures/sets.jpg`. A full example is `story-example.json`.

## story.json

| At the top | |
|---|---|
| `title`, `end` | Khmer words on the first and last screen |
| `title_en` | Short English name. It becomes the file name |
| `style` | `2d` (normal: flat people, black lines) or `3d` only when the user asks |
| `music` | `fun`, `festive`, `calm`, `sad`, `tense`, `none`. A new tune is made for every story |

Each item in `scenes`:

| Word | |
|---|---|
| `place` | One name from the list. Must be there |
| `cast` | 1 to 6 people: `"songha"` or `{"who": "songha", "enter": "walk", "hold": "flower", "face": "happy", "pose": "hips", "sit": true}` |
| `time` | `day`, `sunset`, `night` |
| `rain` | `true` |
| `sky` | `fireworks` |
| `mood` | `sad` or `warm`: changes the colours |
| `music` | Another music for this scene |
| `extras` | How many people stand behind |
| `props` | Any reusable part: `{"part": "ducks", "at": [-1.5, 1], "to": [1.5, 1], "turn": 90, "size": 1, "sec": 5}`. `at` is metres right and forward of the middle. `to` makes it move |
| `ride` | The first two people ride and the camera goes with them: `true` (old bicycle) or `bike_city`, `bike_pink`, `moto_dream`, `moto_scooter`. Best at `field_road` |
| `travel` | The camera flies over the village to this place. It works by itself. `false` turns it off, a number such as `4` makes it that many seconds |
| `beats` | What happens, in order |

Each item in `beats` (everything is optional):

| Word | |
|---|---|
| `who`, `say` | Who speaks and the Khmer line. Use `nar` for a narrator. Write numbers and English words in Khmer letters |
| `text` | The caption, if it must look different from `say` (for example `$5`) |
| `face`, `pose`, `hold`, `do` | How the speaker looks and moves |
| `react` | What others do: `{"mae": "shock"}` or `{"mae": {"face": "angry", "do": "jump"}}` |
| `shot` | The camera. `air` shows a big view first (mountain places and the big houses). Leave it out and the kit chooses |
| `sfx` | A sound |
| `card` | Big words on the screen |
| `sec` | Length of a moment without words |
| `wait` | A pause before the line |

## What makes a good story

8 to 16 short lines, 30 to 60 seconds. One person wants one simple thing, it gets worse twice, and the last line turns it around. Put a moment without words (`"face": "blank"`, `"sfx": "crickets"`) before the joke. Everyone listening should react.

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

A story starts high over the village and comes down to the people. When the next scene is at another outdoor place, the camera rises, flies there and lands (`travel.js`, 2 to 3.2 seconds each). Use 3 or 4 different outdoor places to show the village well. Rooms have no flight. Stories with a real song or exact scene times have no flight, so the beat stays right. Pictures: `pictures/camera-flight.jpg`.

## How the picture is made

| Effect | Where |
|---|---|
| Procedural noise and normal maps for every surface | `KIND` in `engine.js` |
| HDRI sky, made here for each time of day. Your own `.hdr` also works | `sky.js` |
| Reflections, light through leaves, petals and skin, glow, film colours (`GRADE`) | `engine.js` |
| Motion blur on fast things | `motion.js` |

## Parts you can use again

Every decoration is a part with a name. The same part is used all over the map and can be used in any story with `props`. No Blender is needed.

To add a **new** part or place, use the strong computer with Blender: see `../_village-map/MAP.md`. After that everyone can use it.

## Normal laptops

- **Memory below 20 GB:** light mode starts by itself (`--light` switches it on by hand). The picture is a little softer.
- **No voice tools** (they need about 10 GB of disk): `check` works with Python only. `make` then marks the story WAITING. Save the story folder to GitHub. On the strong computer, run `python3 tools/story.py make-waiting`. It makes all waiting videos, one after another.

## Files

`engine.js` light, surfaces, water, fog, ink lines, fireflies, fireworks · `map.js` loads the map and its parts · `places.js` names of places · `people2d.js`, `people3d.js` the cast · `player.js` acting and cameras · `build.js` combines parts · `sets.js` ready sets · `world.js` who lives where · `life.js` waterfall, splashes, smoke · `overlay.js` captions, title, last screen · `voice.py`, `listen.py` voices · `sound.py` music and timing · `shots.mjs` still pictures

To make a person better for every future video, change it here, not in one project.

## A real song and exact scene times

- `"song": {"file": "references/<name>/song.wav", "from": 98.3, "credit": "Song - Singer"}` in `story.json` uses a real song in place of new music. `from` is the second where it starts. Only with permission from its owner.
- `"sec": 5.67` on a scene without spoken words makes the scene exactly that long, so it can change on the beat.
- `"light": false` on a prop that gives light turns its light off.
