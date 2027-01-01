"""Animals that live on the map. The video kit makes them move (animals.js). Every empty object "zoo_<animal>_<number>" is the home of one animal:
add a new one in Blender, or with zoo("cow", x, y), and it lives there. Run once, after 13_flower_garden.py."""
import re
exec(open(PARTS).read()); R2.seed(1414); save_list(); N_ = {}
def zoo(k, x, y, z=0, rz=None): N_[k] = N_.get(k, 0) + 1; spot(f"zoo_{k}_{N_[k]:02d}", x, y, z, R2.uniform(0, 6.28) if rz is None else rz)
# the pieces of every animal wait far away from the village; "rig_" marks say where each piece turns
for i, nm in enumerate(RIG):
    X, Y = 1100 + i * 6, 0; seen = {}
    for p, at, e in pieces(nm):
        k = f"beast_{nm}_{p}"
        if k not in seen: seen[k] = 0; place(KIND[k], k, "Decor", (X, Y + 4 * len(seen), 0), 0, 1)
        seen[k] += 1; spot(f"rig_{nm}_{p}_{seen[k]}_{'p' if e > 0 else 'n'}", X + at[0], Y + at[1] - 20, at[2])
for i, nm in enumerate(("cow", "buffalo", "pig", "goat", "elephant", "rooster", "hen", "hen_chicks", "egret", "pigeon", "dog", "dog2", "cat", "cat2", "ducks")): place(KIND[nm], f"decor_{nm}_900", "Decor", (1100 + i * 6, 40, 0), 0, 1)
# the old still animals go, living ones take their homes
OLD = dict(cow="cow", buffalo="buffalo", chicken="hen", decor_dog="dog", decor_dog2="dog2", decor_cat="cat", decor_cat2="cat2", decor_ducks="duck")
for o in [o for o in bpy.data.objects if o.type == "MESH" and re.match(r"(cow|buffalo|chicken|decor_(dog2?|cat2?|ducks))_\d+$", o.name) and o.location.x < 1000]:
    k = OLD[re.sub(r"_\d+$", "", o.name)]; x, y, z = o.location
    if y < 300: zoo(k, x, y, z); k == "duck" and [zoo("duckling", x + R2.uniform(-.7, .7), y + .6 + .4 * j, z) for j in range(3)]
    else: continue      # inside rooms they stay as they are
    bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o.type == "MESH" and re.match(r"decor_(dog2?|cat2?|ducks)_\d+$", o.name)]: o.data = KIND[re.sub(r"decor_|_\d+$", "", o.name)]
W_ = -.56      # the river
for k, L in dict(
    cow=[(-60, -12), (-66, -16), (-62, -20), (-72, -10), (-22, -14), (-84, -6), (30, 30), (-58, 62)], calf=[(-63, -14), (-23, -11)], buffalo=[(-33, -58), (-36, -50), (-64, -34), (-70, -38), (-40, -36)],
    pig=[(15, -73), (16.5, -74.5), (-13, -48), (22, 17)], piglet=[(15.6, -72), (16.4, -72.6), (15, -74), (17, -73.4)], goat=[(-52, 96), (-56, 99), (-49, 101), (-30, 108), (-34, 112), (-12, 20)],
    hen=[(5, 7), (-5, -27), (3, -45), (12, -66), (-20, 2), (14, 19), (-8, 6)], chick=[(5.5, 6.4), (5.2, 7.5), (4.6, 6.7), (-5.5, -26.3), (-4.6, -27.5), (12.5, -66.6), (11.6, -65.5)], rooster=[(-7, -19), (6, 10.5), (-20, 6), (8, -70), (76, 2)],
    dog=[(3, -6), (12, -17), (122, -4), (-10, 41), (255, 3), (-85, 30)], dog2=[(28, -17), (140, 3), (172, -80), (262, -28), (-100, -64)], cat=[(25, -16), (-13, 1), (148, -4), (134, 38)], cat2=[(18, -19), (-3, 41), (250, -28)],
    egret=[(-31, -40), (-38, -46), (-24, -56), (-44, -62), (-35, -66), (-122, -62), (-92, -34), (66, -50)], pigeon=[(-4, 39.5), (-2.5, 41), (3, 40), (4.2, 42), (-3.4, 43), (-91, 24), (-89, 26), (-86, 25), (-85, 27.5), (-90, 28.5), (350, 6), (352, 7), (354, 6), (351, 9), (355, 8.4), (357, 7), (193, 20), (195, 22), (198, 21), (199, 23.5)],
    elephant=[(-30, 128), (-6, 130)]).items(): [zoo(k, x, y, 0) for x, y in L]
for y in (-20, 16, -58, 30): [zoo("duckswim", 58 + 5 * math.sin(y / 26) + R2.uniform(-2, 2), y + 1.1 * j, W_) for j in range(2)]; [zoo("ducklingswim", 58 + 5 * math.sin(y / 26) + R2.uniform(-1, 1), y - 1 - .6 * j, W_) for j in range(3)]
[zoo("duckswim", x, y, .12) for x, y in ((-117, -52), (-96, -38), (-118, -41))]
for d in [d for d in bpy.data.meshes if d.users == 0]: bpy.data.meshes.remove(d)
print("ZOO", N_, sum(N_.values()))
