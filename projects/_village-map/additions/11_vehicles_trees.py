"""Detailed bicycles, motorbikes, cars, tuk-tuks, buses, trees, palms and bushes, in the place of the simple ones. Nothing moves: each one gets a better shape.
Also lighter small flowers, so the map stays easy for a normal laptop. Run once, after 10_photo_bridge.py."""
import re
for d in [d for d in bpy.data.meshes if re.fullmatch(r"decor_(flowers\d|lotuspads|vase_lotus|naga)", d.name)]: d.name = "old_" + d.name
exec(open(PARTS).read()); R2.seed(1111); save_list()
OB = lambda rx: sorted([o for o in bpy.data.objects if o.type == "MESH" and re.fullmatch(rx, o.name)], key=lambda o: o.name)
def mesh(name, f): m = M(); f(m); o = m.obj("tmp_" + name, "Decor"); d = o.data; d.name = name; bpy.data.objects.remove(o); return d
def swap(o, d, k=1, rz=0): o.data = d; o.scale = [s * k for s in o.scale]; o.rotation_euler.z += rz
# ---------- bicycles, motorbikes, tuk-tuks, cars, buses ----------
BK = [KIND["bike_city"], KIND["bike_old"], KIND["bike_pink"]]
for i, o in enumerate(OB(r"bicycle_\d+")): swap(o, BK[i % 3])
MB = [KIND["moto_dream"], KIND["moto_scooter"], KIND["moto_basket"]] + [mesh(n, f) for n, f in (("moto_dream_black", lambda m: motorbike(m, "coat_black", "coat_silver", False)), ("moto_scooter_red", lambda m: motorbike(m, "coat_red", "coat_white", True)), ("moto_dream_navy", lambda m: motorbike(m, "coat_navy", "coat_silver", False)), ("moto_scooter_mint", lambda m: motorbike(m, "coat_mint", "coat_white", True)))]
for i, o in enumerate(OB(r"motorbike_\d+")): swap(o, MB[i % 7])
TT = [KIND["tuktuk_khmer"]] + [mesh(n, f) for n, f in (("tuktuk_green", lambda m: tuktuk(m, "coat_green", "coat_yellow")), ("tuktuk_blue", lambda m: tuktuk(m, "coat_blue", "coat_orange")))]
for i, o in enumerate(OB(r"tuktuk_\d+")): swap(o, TT[i % 3])
CARS = dict(car_01=("coat_white", "sedan"), car_02=("coat_wine", "suv"), car_03=("coat_silver", "pickup"), car_04=("coat_blue", "sedan"), car_05=("coat_black", "suv"), car_06=("coat_red", "sedan"), car_81=("coat_black", "suv"), car_91=("coat_white", "suv")); done = {}
for n, (c, s) in CARS.items():
    for o in OB(n): done[c, s] = done.get((c, s)) or mesh(f"{s}_{c[5:]}", lambda m: car(m, c, s)); swap(o, done[c, s], 1, -pi / 2 if n in ("car_81", "car_91") else 0)
for o in OB(r"bus_\d+"): swap(o, KIND["bus_city"])
# ---------- trees ----------
T = lambda *n: [KIND["tree_" + k] for k in n]; town, wild = T("round", "shade", "flame", "round", "tall", "shade", "golden"), T("round", "shade", "tall", "round", "shade", "golden", "round", "tall", "flame")
for i, o in enumerate(OB(r"tree_\d+")): x, y = o.location.x, o.location.y; near = -46 < x < -8 and -74 < y < 2; swap(o, KIND["tree_golden"] if near and i % 3 else wild[i % 9], 1.14)
for i, o in enumerate(OB(r"town_tree_.*")): swap(o, town[i % 7], 1.12)
for o in OB(r"big_tree"): swap(o, KIND["tree_big"], 1.14)
for o in OB(r"tree_mango_.*"): swap(o, KIND["tree_fruit"], 1.72)
for o in OB(r"palm_sugar_\d+|town_palm.*"): swap(o, KIND["palm_khmer"])
for o in OB(r"palm_coconut_\d+|palm_\d+|town_coco.*"): swap(o, KIND["palm_coco"])
for o in OB(r"banana_\d+"): swap(o, KIND["palm_banana"])
for o in OB(r"bush_\d+|town_bush.*"): swap(o, KIND["bush_flower"])
for o in OB(r"bush_leaf.*"): swap(o, KIND["bush_green"])
for o in OB(r"decor_foresttree.*"): swap(o, KIND["tree_wild"])
for k in (0, 1):
    for o in OB(rf"decor_pine{k}.*"): swap(o, KIND[f"tree_pine{k}"])
for k in range(6):
    for o in OB(rf"decor_flowers{k}.*"): swap(o, KIND[f"flowers{k}"])
for k in ("lotuspads", "vase_lotus", "naga"):
    for o in OB(rf"decor_{k}.*"): swap(o, KIND[k])
# ---------- one of every new part for stories, far away ----------
have = {re.sub(r"_\d+$", "", re.sub(r"^decor_", "", o.name)) for o in bpy.data.objects}; n = 0
for k in KIND:
    if k in have or f"decor_{k}_001" in bpy.data.objects: continue
    place(KIND[k], f"decor_{k}_001", "Decor", (900 + (n % 9) * 15, 1030 + n // 9 * 15, 0)); n += 1
for d in [d for d in bpy.data.meshes if d.users == 0]: bpy.data.meshes.remove(d)
print("NEWPARTS", n, "FACES", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
