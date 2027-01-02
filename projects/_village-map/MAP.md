# The village and town map

One 3D Khmer village and town for many stories. **For a normal story, do not work here: use `../_story-kit/README.md`.** Made in Blender, used by HyperFrames through Three.js. See `map.png` for the places.

| File | What it is |
|---|---|
| `village.blend` | The map. Open it in Blender to look or change things by hand |
| `assets/village.glb` | The copy the video tool reads. Export again after a change in Blender |
| `build_village.py` | Built the first map. Do not run it with `--force` once the map has been changed: it replaces everything |
| `parts.py` | The parts library: every reusable decoration, once, with a name |
| `additions/` | What was added, in order: `01_town`, `02_rooms`, `03_decor`, `04_life`, `05_shops_and_rooms` (each shop and room has its own architecture), `06_homes` (poor, middle and very rich family), `07` to `10` (see Limits), `11_vehicles_trees`, `12_new_year`, `13_flower_garden`, `14_animals`, `15_khmer_lights`, `16_loklak_shop`, `17_night_market`. Already in the map, do not run them again |
| `add_to_village.py` | Adds new things and keeps the rest. Saves the old map in `drafts/` first |
| `village.js` | Loads the map: light, sky, drawn lines, Khmer signs, camera path |
| `people.js` | The flat stick people: `dara`, `mae` |
| `film.js`, `index.html` | The tour. Use them as the start of a new story |

## New story

1. Copy this folder to `projects/YYYY-MM-DD-<name>/`. Leave out `drafts/` and `.hyperframes/`. Add `brief.md` and `script.txt` from `_template`.
2. In `film.js`, choose the light (`day`, `sunset`, `night`), put people on spots, and write the camera path.
3. `village.get("name")` finds anything by name, so it can move. `village.spot("name")` gives a place to stand.
4. A place every story can use goes in the main map here. A thing for one story goes in that story's copy.

Blender uses x = east, y = north, z = up, in metres. The video uses x = east, y = up, z = **south**. So Blender (4, 11, 0) is video (4, 0, -11).

## Add something that everyone can use again

**Without Blender (recommended for new shops, stalls, homes or open places made from existing parts):** add `"new_places"` in `story.json` and run `python3 tools/story.py add-places projects/NAME` (or `look` / `make`). It gives each place an empty building or verified clear open land, saves it in `../_story-kit/added-places.json`, renders a day/sunset/night picture, and adds a row below. See `../_story-kit/README.md`.

**With Blender (for brand-new 3D shapes or custom architecture):** do it on the strong computer, then save the new `village.glb` to GitHub so every laptop has it.

1. Write the new part in `parts.py`: `@kind("name")` and a function that builds it round (0, 0, 0), front facing south.
2. Write a file in `additions/` that starts with `exec(open(PARTS).read())`, then `put("name", x, y)` or `hang("name", x, y, z, rz)`. A part must stand on the map at least once, because stories take it from there.
3. Run it as shown below. The old map is saved in `drafts/` first.
4. A new place also needs a `spot_name` here and one line in `../_story-kit/places.js`.

## Add something

Write a short file, for example `additions/hospital.py`, then run this from the map folder:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b village.blend --python add_to_village.py -- additions/hospital.py
```

`house("house_11", -44, 40, 0, "wood_green", "thatch")` adds a house. The top of `add_to_village.py` lists the other tools. Names must be new.

## Spots for people

- Homes: `spot_house_mae`, `spot_house_02` to `spot_house_10`, `spot_house_river`. Add `_porch` for the porch, for example `spot_house_mae_porch`. Porches are high, so use the spot's `y` too.
- Market: `spot_market_center`, `spot_market_entrance`, `spot_stall_fruit`, `_noodle`, `_drinks`, `_fish`, `_clothes`, `_cakes`, `_fruit_2`, `_drinks_2`
- Village: `spot_crossroads`, `spot_big_tree`, `spot_well`, `spot_coffee_shop`, `spot_school_yard`, `spot_rice_field`, `spot_bridge`, `spot_pier`
- Pagoda: `spot_pagoda_gate`, `spot_pagoda_steps`, `spot_lotus_pond`

## Things that can move

Every house door (`house_mae_door`), `boat_01` to `03`, `motorbike_01` to `04`, `ox_cart`, `ice_cart`, `cow_01` and `02`, `buffalo_01` and `02`, `chicken_01` to `06`, `basket_01` to `07`, `flag`, and all stools (`table_01_stool_1`).

## Signs

Khmer words are written by `village.js`, not Blender, because Blender does not join Khmer letters well. Signs: `sign_market`, `sign_market_back`, `sign_coffee`, `sign_school`, `sign_pagoda`. Change one with `loadVillage(scene, { signs: { sign_coffee: ["text", "#5b3424", "#fff1d0"] } })`.

Homes by money: `spot_poor_house`, `spot_middle_house`, `spot_middle_house_porch`, `spot_rich_gate`, `spot_rich_house`, `spot_rich_steps`. The middle and rich houses follow two photos from the user.

The town is east of the river (x = 106 to 300). The rooms stand at y = 400.

## Limits

- Mountains (`additions/07_mountains.py`), north of the village: `mountain, forest, waterfall, hanging_bridge, camp, viewpoint, mountain_hut, lake`. Water runs downhill: spring, waterfall, pool, stream, lake.
- `08_gravity.py` gives a cord or a post to everything that hung in the air. Run it again after big changes (rename its `gravity_rods` first).
- `10_photo_bridge.py` is the photo bridge (37 m) in place of the old one, x 36 to 73, y 0. Places: `bridge, bridge_gate, bridge_umbrellas, bridge_flowers, bridge_heart, bridge_swing, bridge_view`. `bridge_view` is the photo deck at the pier, with the whole middle of the bridge behind the people.
- `09_parts_store.py` keeps one of every new part far away at (900, 900), so stories can use it.
- `12_new_year.py`: festival square (west, x -88) and palace (east, x 300 to 412). `13_flower_garden.py`: lake at (-106, -46), pavilion, tulips, seven-headed nagas at the pagoda steps. `15_khmer_lights.py`: lamps on the roofs and light boats.
- `14_animals.py`: the body pieces of the animals stand far away at x 1100. An animal lives where there is a mark `zoo_<animal>_<number>`, for example `zoo_cow_07`. Add a mark to add an animal.
- `16_loklak_shop.py`: Ah Leap's Lok Lak shop (`loklak_shop`) in the second noodle shophouse at `spot_shop_noodle_2` (x 243, across from the night market), sign `sign_shop_noodle_2` («បាយឡុកឡាក់ អាលាភ»), street kitchen + stove fire (`stove: [.15, -1.75]`), dining table, stools, and Khmer stars. Ah Leap cooks here by day and night; Pu Hour films here at night. Picture: `../_story-kit/pictures/loklak-shop.jpg`.
- `17_night_market.py`: the big night market takes the place of the small one, on the whole block x 241 to 288, y -59 to -10. Great gate, 37 open stalls and 4 empty ones (`spot_night_stall_1` to `_4`, signs say "stall for rent"), food square with mats, stage, big wheel, carousel, games, bouncy castle, coffee truck. Places: `night_market_gate, night_market, night_market_food, night_market_show, night_market_wheel, night_market_carousel, night_market_games, night_market_castle, night_market_seafood, night_market_grill, night_market_clothes, night_market_insects`. Picture: `../_story-kit/pictures/night-market.jpg`.
- `18_night_riverside.py`: part 2 of the night market. Every stall got its own place, and the market grew east to the river (x 288 to 309, y -58 to -11): fortune teller, ghost house, game hall, photo wall, foot massage, 4 carts, deck and pier on the water, lotus lamps. Also a back alley (x 278 to 281, y -41 to -27), a roof terrace above the coffee shop (259.5, 15.6, z 8.2) and five rooms at y 400 (x 480 to 640). A bench, a planter and some balloons of addition 17 were taken out of the alley. Picture with all names: `projects/_story-kit/pictures/night-market-places.jpg`.
- `19_country_road.py`: the country road on the plain south of the hills (x -240 to 410, y -380 to -150; the road is at y -300). West of x 92 it is red earth, east of it asphalt with shops and the noodle hall (`sign_cr_noodle`). A road over the hills joins it to the village. 8 places `country_*`, 18 new parts (`remork`, `oxcart`, `stilt_*`, `shade_*`, `haystack`, `bamboo_clump`, `road_hall`...). `palm_lite` and `far_palm` are for far away only. It also put short grass (`grasszone_lawn_*`) on the free grass of the old village. Picture: `../_story-kit/pictures/country-road.jpg`.
- West end of the country road (added without Blender, `projects/_story-kit/beyond.js`): the red road goes on round a bend to x -422, with palms, 5 houses on legs, rice fields and trees. Long hills stand behind the west, south and east sides, so the camera never sees an empty field.
- **The colours in Blender are not the colours in the video.** `../_story-kit/real.js` makes them natural and puts leaves, grass and stones on the map. Check a new thing with `tools/story.py preview-place`, not in Blender.
- **The map file is packed:** `shrink()` in `build_village.py` stores points as whole numbers, and `unpackMap()` in `map.js` and `village.js` makes them metres again. A new loader must call `unpackMap()` too.
  - New parts: `stall_*` (9 empty stalls), `sell_*` (22 kinds of goods: put one at the same point as a stall), `night_*` (gate, stage, carousel, castle, truck, mat...). Signs `sign_nm_<goods>_<number>` get their Khmer words from `NIGHT` in `map.js`.
  - It moves with `../_story-kit/market.js`: objects `ride_*` turn, `smoke_*` marks give smoke, `crowd_sell_*`, `crowd_eat_*` and `crowd_look_*` marks say where the crowd stands. Add a mark to add a person.
- `village.glb` is 61 MB. GitHub stops at 100 MB, so make it lighter before you add another place this big.
- The doors of the houses do not lead inside. Rooms are separate places.
- **Badminton hall** (made in code, `../_story-kit/badminton.js`, not in Blender): building at (146, -115), x 124 to 168, z -154 to -108, sign «ជួលតារាងវាយសី». Places: `badminton_hall` (outside; Meng is there at sunset), `badminton_desk` (rental desk at (770, -400), a clerk works there), `badminton_court` and `badminton_rent` (the hall inside at (720, -400), with judges and a crowd). It replaces the small outdoor court that stood at (134, -116).
- Check the camera path with many stills. It can fly through walls and trees.
- To make `map.png` again, copy this folder to a temporary place, rename `map-page.txt` to `index.html` there, and take a snapshot.
