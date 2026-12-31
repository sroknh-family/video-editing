# The village map

One 3D Khmer village for many stories. Made in Blender, used by HyperFrames through Three.js. See `map.png` for the places.

| File | What it is |
|---|---|
| `village.blend` | The map. Open it in Blender to look or change things by hand |
| `assets/village.glb` | The copy the video tool reads. Export again after a change in Blender |
| `build_village.py` | Built the first map. Do not run it with `--force` once the map has been changed: it replaces everything |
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

## Limits

- Houses have no rooms inside yet. People have only a front view and do not walk yet.
- Check the camera path with many stills. It can fly through walls and trees.
- To make `map.png` again, copy this folder to a temporary place, rename `map-page.txt` to `index.html` there, and take a snapshot.
