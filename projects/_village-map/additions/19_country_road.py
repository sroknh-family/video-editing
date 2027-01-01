"""THE COUNTRY ROAD: 520 m in one straight line on the empty plain south of the hills (y -380 to -150). The west half is red earth between sugar palms,
houses on legs, lotus ponds and rice fields. The east half is a paved road with stalls, shops and a noodle hall. Made for "ride" and "walk" scenes, where the
camera goes in front of the people. A winding road over the hills joins it to the village. Run once, after 18_night_riverside.py."""
import re
exec(open(PARTS).read()); R2.seed(1919); save_list(); n_ = [3000]; RY = -300; E_, W_ = pi / 2, -pi / 2; MID = 92; X0, X1 = -190, 350
def part(k, x, y, rz=0, z=0, s=1): n_[0] += 1; return place(KIND[k], f"decor_{k}_{n_[0]}", "Decor", (x, y, z), rz, s)
c_ = {k: sum(o.name.startswith(f"crowd_{k}_") for o in bpy.data.objects) for k in ("sell", "eat", "look")}
def crowd(k, x, y, rz, z=0): c_[k] += 1; spot(f"crowd_{k}_{c_[k]:02d}", x, y, z, rz)
def light(x, y, z): n_[0] += 1; spot(f"lamp_{n_[0]}", x, y, z, coll="Lamps")
U2 = lambda a, b: a + (b - a) * R2.random()
def zone(k, x0, x1, y0, y1, z=0, n=[0]): n[0] += 1; o = spot(f"grasszone_{k}_{n[0]}", (x0 + x1) / 2, (y0 + y1) / 2, z); o.scale = (x1 - x0, y1 - y0, 1)
# ---------- ground and the road ----------
m = M(); [m.add([(a, b, 0), (a + 31, b, 0), (a + 31, b + 23, 0), (a, b + 23, 0)], [(0, 1, 2, 3)], "grass_gold") for a in range(-240, 410, 31) for b in range(-380, -150, 23)]; m.obj("ground_country", "Ground")
def strip(m, x0, x1, y0, y1, z, c, w=.16, q=2.0):      # a flat band with soft uneven edges
    n = int((x1 - x0) / q); a = [(x0 + (x1 - x0) * k / n, y0 + w * math.sin(k * 1.7) + U2(-w, w), z) for k in range(n + 1)]; b = [(x0 + (x1 - x0) * k / n, y1 + w * math.sin(k * 1.3 + 2) + U2(-w, w), z) for k in range(n + 1)]; m.add(a + b, [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)], c)
m = M(); strip(m, X0, MID + 4, RY - 5.2, RY + 5.2, .03, "dirt_red", .5); strip(m, MID + 1, X1, RY - 7.6, RY + 7.6, .035, "dirt_red", .35); [strip(m, X0, MID + 2, RY + y - w, RY + y + w, z, c, .07) for y in (-2.5, -1.0, 1.0, 2.5) for w, z, c in ((.46, .034, "dirt_red1"), (.24, .038, "dirt_red2"))]
m.obj("country_dirt", "Roads"); m = M(); m.box(((MID + X1) / 2, RY, .045), (X1 - MID, 7.2, .05), "asphalt"); m.obj("country_asphalt", "Roads")
m = M(); [m.add([(x, RY - .07, .073), (x + 2.2, RY - .07, .073), (x + 2.2, RY + .07, .073), (x, RY + .07, .073)], [(0, 1, 2, 3)], "petal_yellow") for x in range(MID + 4, X1, 5)]; [m.add([(MID, RY + e * 3.3 - .05, .073), (X1, RY + e * 3.3 - .05, .073), (X1, RY + e * 3.3 + .05, .073), (MID, RY + e * 3.3 + .05, .073)], [(0, 1, 2, 3)], "paint_white") for e in (-1, 1)]
for k in range(34): x, y = U2(MID + 6, X1 - 4), RY + U2(-3, 3); P = [(x + j * .45 + U2(-.1, .1), y + U2(-.5, .5) * .6 + j * .12 * (-1) ** k, .0745) for j in range(6)]; [m.add([(a[0], a[1] - .02, .0745), (b[0], b[1] - .02, .0745), (b[0], b[1] + .02, .0745), (a[0], a[1] + .02, .0745)], [(0, 1, 2, 3)], "tyre") for a, b in zip(P, P[1:])]
for k in range(13): x, y = MID + 12 + k * 19 + U2(-5, 5), RY + U2(-2, 2); m.add([(x, y - .6, .072), (x + U2(1.6, 2.6), y - .5, .072), (x + 2.1, y + .6, .072), (x - .2, y + .5, .072)], [(0, 1, 2, 3)], "dark2")
BUMPS = (128, 214, 300)
for i, x in enumerate(BUMPS): [m.add([(x - .5, RY - 3.5 + k * .5, .075), (x, RY - 3.5 + k * .5, .15), (x + .5, RY - 3.5 + k * .5, .075), (x - .5, RY - 3 + k * .5, .075), (x, RY - 3 + k * .5, .15), (x + .5, RY - 3 + k * .5, .075)], [(0, 1, 4, 3), (1, 2, 5, 4)], ("petal_yellow", "black")[k % 2]) for k in range(14)]; spot(f"bump_{i + 1}", x, RY, .07); [m.add([(x + 6 + 0, RY - 3.2 + k * .9, .074), (x + 9, RY - 3.2 + k * .9, .074), (x + 9, RY - 2.75 + k * .9, .074), (x + 6, RY - 2.75 + k * .9, .074)], [(0, 1, 2, 3)], "paint_white") for k in range(8)]
m.obj("country_paint", "Roads")
# ---------- the way over the hills to the village ----------
dg = bpy.context.evaluated_depsgraph_get(); hills = bpy.data.objects["hills"]; inv = hills.matrix_world.inverted()
def hill_z(x, y): ok, p, *_ = hills.ray_cast(inv @ Vector((x, y, 80)), Vector((0, 0, -1))); return max(0, (hills.matrix_world @ p).z) if ok else 0
P = []; N_ = 130
for k in range(N_ + 1): u = k / N_; y = -108 + (RY + 4 + 108) * u; x = 14 * math.sin(u * 7) * math.sin(u * pi); P.append((x, y, max(hill_z(x + a, y + b) for a in (-2.4, 0, 2.4) for b in (-1.2, 0, 1.2)) + .12))
for _ in range(5): P = [P[0]] + [(b[0], b[1], max(b[2], (a[2] + b[2] + c[2]) / 3)) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
m = M(); m.add([(x + e * 2.5, y, z) for x, y, z in P for e in (-1, 1)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(N_)], "dirt_red"); m.add([(x + e * q, y, z - d) for x, y, z in P for e, q, d in ((-1, 2.5, 0), (-1, 4.2, 2.2), (1, 2.5, 0), (1, 4.2, 2.2))], [f for k in range(N_) for f in ((4 * k, 4 * k + 4, 4 * k + 5, 4 * k + 1), (4 * k + 2, 4 * k + 3, 4 * k + 7, 4 * k + 6))], "grass_gold"); m.obj("country_link", "Roads")
# ---------- power line on the north side ----------
PX = list(range(-180, 350, 30)); m = M()
for x in PX: part("power_pole", x, RY + 8.9)
for a, b in zip(PX, PX[1:]):
    for y, z in ((-.85, 7.5), (-.3, 7.5), (.3, 7.5), (.85, 7.5), (-.6, 6.8), (.6, 6.8), (.1, 5.2)): Q = [(a + (b - a) * t, RY + 8.9 + y, z - .9 * 4 * t * (1 - t) * (1 + .15 * math.sin(a + y * 9))) for t in (0, .2, .4, .6, .8, 1)]; [m.cyl(p, q, .016, .016, "black", 3) for p, q in zip(Q, Q[1:])]
m.obj("power_country", "Town")
# ---------- palms, trees, houses ----------
used = []
def free(x, y, r): return all(math.hypot(x - a, y - b) > r + c for a, b, c in used)
def put_(k, x, y, r, rz=None, s=1): used.append((x, y, r)); return part(k, x, y, U2(0, 6.2) if rz is None else rz, 0, s)
PONDS = [(-132, -322, 13, 7), (-70, -275, 12, 6.5), (-8, -323, 15, 8), (52, -274, 11, 6)]; m = M(); m2 = M()
for px, py, a, b in PONDS:
    used.append((px, py, max(a, b) + .5)); E1 = [((a + .9) * math.cos(t) * (1 + .05 * math.sin(3 * t)), (b + .9) * math.sin(t) * (1 + .05 * math.sin(3 * t))) for t in (k * 2 * pi / 40 for k in range(40))]; m.add([(px + x, py + y, .025) for x, y in E1], [tuple(range(40))], "bank"); m2.add([(px + x * a / (a + .9), py + y * b / (b + .9), .05) for x, y in E1], [tuple(range(40))], "pond_water")
    for k in range(9): t, q = U2(0, 6.28), U2(.35, .82); part(PK(["lotus_bed", "lotuspads", "lotus_bed"]), px + a * q * math.cos(t), py + b * q * math.sin(t), U2(0, 6), .02, U2(.8, 1.25))
    for q in range(9): part(PK(["lotus_bed", "lotuspads"]), px - a * .7 + q * a * .175, py + b * (.55 if q % 2 else .72) * (1 - abs(q - 4) * .09), U2(0, 6), .02, U2(.8, 1.1)) if k == 8 and py < RY else None
    part("boat_row", px + a * .55, py + b * .2, U2(0, 3), .06)
m.obj("country_ponds", "Ground"); m2.obj("country_water", "River")
H_ = [("stilt_red", -158, 1), ("stilt_green", -112, -1), ("stilt_thatch", -96, 1), ("stilt_red", -44, -1), ("stilt_green", -38, 1), ("stilt_thatch", 22, 1), ("stilt_red", 30, -1), ("stilt_green", 74, -1)]
for k, x, e in H_:
    y = RY + e * 15.5; put_(k, x, y, 4.6, 0 if e > 0 else pi); part("haystack", x + 7.5, y + e * 1.5, 0, 0, U2(.85, 1.1)); used.append((x + 7.5, y + e * 1.5, 1.8)); part("bamboo_clump", x - 6.2, y + e * 2, U2(0, 6)); used.append((x - 6.2, y + e * 2, 1.6)); part("jars", x + 3.9, y - e * 2.6, 0); part("laundry", x - 4.4, y - e * 3.5, pi / 2 + .2); part("firewood", x + 1, y - e * 4.4, .3)
    crowd("look", x - 1.6, y - e * 5.4, 0 if e > 0 else pi); crowd("look", x + 1.9, y - e * 4.9, .4 if e > 0 else pi - .4); part(PK(["bike_old", "moto_basket", "oxcart"]), x + 4.4, y - e * 6.2, .4)
for x in range(-186, MID, 9):      # sugar palms along the red road
    for e in (-1, 1):
        q = x + U2(-2.5, 2.5) + (4 if e > 0 else 0); y = RY + e * U2(6.9, 8.0)
        if free(q, y, .9) and R2.random() > .18: put_("palm_khmer", q, y, 1.0, None, U2(.85, 1.2))
for _ in range(900):
    x, y = U2(-205, 375), RY + PK([-1, 1]) * U2(12, 70); d = abs(y - RY)
    if (x > MID and d < 27) or not free(x, y, 2.6) or sum(1 for u in used if len(u) == 3) > 250: continue
    k = PK(["palm_khmer", "palm_khmer", "palm_khmer", "palm_khmer", "tree_shade", "tree_tall", "tree_big", "palm_coco", "palm_banana"]); k = "palm_lite" if k == "palm_khmer" and d > 13 else k; put_(k, x, y, 3.2 if d < 30 else 4.5, None, U2(.85, 1.3))
for x in range(-180, MID, 7):
    for e in (-1, 1):
        q = x + U2(-2, 2); y = RY + e * U2(8.6, 10)
        if free(q, y, .9): put_(PK(["bush_green", "bush_green", "bush_flower", "anthill", "rail_fence", "rail_fence"]), q, y, .9, 0)
for px, py in ((-140, -283), (-20, -284), (44, -317), (84, -284)): free(px, py, 2) and (put_("anthill", px, py, 1.3, 0, 1.3))
# ---------- stalls on the red road and on the paved road ----------
def stall(k, g, x, e, who=True):
    y = RY + e * (8.3 if x < MID else 9.0); rz = 0 if e > 0 else pi; used.append((x, y, 2)); part(k, x, y, rz); part("sell_" + g, x, y, rz); who and crowd("sell", x + .3, y + e * 1.0, rz); R2.random() > .35 and crowd("look", x - .9, y - e * 1.9, rz + pi); light(x, y - e * .6, 2.2)
for k, g, x, e in (("shade_green", "sugarcane", -124, -1), ("shade_blue", "fruit", -62, 1), ("shade_orange", "corn", 2, -1), ("shade_green", "sweets", 60, 1), ("shade_blue", "fruit", 108, 1), ("shade_orange", "sugarcane", 114, 1), ("shade_green", "corn", 121, -1), ("shade_orange", "bread", 138, -1), ("shade_blue", "shakes", 150, -1), ("shade_green", "sweets", 205, 1), ("shade_orange", "fruit", 211, 1), ("shade_blue", "flowers", 224, -1), ("shade_green", "fried", 262, 1), ("shade_orange", "milktea", 270, -1), ("shade_blue", "fruit", 292, 1), ("shade_green", "sugarcane", 312, -1)): stall(k, g, x, e)
for x, e in ((-28, 1), (104, -1), (186, -1), (246, 1), (322, 1)): part("gas_stand", x, RY + e * 7.8, 0 if e > 0 else pi); part("parasol", x + 2.0, RY + e * 8.6, 0); crowd("sell", x + 2.0, RY + e * 8.9, 0 if e > 0 else pi)
SH = [(130, 1), (136, 1), (142, 1), (196, -1), (202, -1), (208, -1), (236, 1), (276, 1), (282, 1), (246, -1), (252, -1)]
for i, (x, e) in enumerate(SH): part("road_shop", x, RY + e * 11.6, 0 if e > 0 else pi); part(PK(["pot1", "pot2", "crates", "stool_plastic", "jars"]), x - 2.1, RY + e * 9.6); part(PK(["moto_dream", "moto_scooter", "bike_city", "moto_basket"]), x + 1.3, RY + e * 8.5, U2(1.2, 1.9)); i % 2 and crowd("look", x - .5, RY + e * 9.3, (0 if e > 0 else pi) + U2(-.5, .5))
HX = 168; part("road_hall", HX, RY + 9.2, 0); sign("sign_cr_noodle", "Town", 3.6, .8, (HX, RY + 8.0, 5.9), 0, "red"); light(HX, RY + 11, 2.9); light(HX - 3.6, RY + 12, 2.9); light(HX + 3.6, RY + 12, 2.9); crowd("sell", HX + 2.4, RY + 15.9, 0, .14); [crowd("eat", HX + x, RY + 9.2 + y, rz, .14) for x, y, rz in ((-4.15, 2.45, 0), (3.1, 2.45, 0), (-3.1, 5.35, 0), (4.2, .98, pi))]
for x in range(MID + 8, X1, 17):
    for e in (-1, 1):
        q, y = x + U2(-4, 4), RY + e * U2(20, 25)
        if free(q, y, 3): put_(PK(["tree_big", "tree_shade", "tree_shade", "tree_tall", "palm_khmer"]), q, y, 3.4, None, U2(1.1, 1.5))
for x, e in ((100, 1), (122, 1), (156, 1), (182, 1), (190, 1), (218, 1), (230, 1), (256, 1), (300, 1), (330, 1), (128, -1), (160, -1), (176, -1), (234, -1), (290, -1), (330, -1)): put_(PK(["tree_shade", "tree_big", "palm_khmer"]), x, RY + e * 11.5, 2.4, None, 1.15)
for k, x, y, rz in (("car_pickup", 158, RY - 9.2, 0), ("car_sedan", 226, RY + 9.6, 0), ("tuktuk_khmer", 184, RY + 8.7, .1), ("remork", 117, RY + 9.0, .05), ("oxcart", -84, RY - 9.5, .3)): part(k, x, y, rz)
for i, (x, y, k) in enumerate(((-100, -318, "buffalo"), (-92, -322, "buffalo"), (-20, -272, "cow"), (-14, -277, "cow"), (40, -327, "buffalo"), (-52, -289, "hen"), (24, -289, "dog"), (172, -290.6, "dog2"), (-150, -289, "hen"))): spot(f"zoo_{k}_{70 + i}", x, y, 0, U2(0, 6))
# ---------- the far tree line, and where grass grows ----------
m = M()
for k in range(300):
    x = -245 + k * 2.2; y = (-371 if k % 2 else -224) + U2(-5, 5); s_ = U2(1.2, 2.6); c = ("leaf_dark", "leaf_m2", "leaf_m1", "leaf_dark")[k % 4]
    for q in range(5): r = s_ * U2(.35, .7); m.ball((x + U2(-1, 1) * s_, y + U2(-.5, .5) * s_, s_ * U2(.3, 1.1)), (r * 1.2, r, r), c, 6, 4)
m.obj("country_far_trees", "Trees")
for k in range(110): part("far_palm", U2(-240, 400), PK([-1, 1]) * U2(64, 78) + RY + 2, U2(0, 6), 0, U2(.7, 1.25))
for xx in (-244, 404): [part("far_palm", xx + U2(-12, 12), U2(-368, -232), U2(0, 6), 0, U2(.7, 1.2)) for _ in range(34)]; [part(PK(["tree_shade", "palm_lite", "palm_lite"]), xx * .93 + U2(-6, 6), RY + e_ * U2(3, 30), U2(0, 6), 0, 1.3) for _ in range(7) for e_ in (-1, 1)]
for a, b in ((X0 - 20, MID), ): zone("gold", a, b, RY + 5.6, RY + 46); zone("gold", a, b, RY - 46, RY - 5.6)
for e in (-1, 1): zone("gold", MID, X1 + 20, min(RY + e * 17, RY + e * 46), max(RY + e * 17, RY + e * 46))
for a in (-180, -150, -104, -52, -16, 14, 66):
    for e in (-1, 1): zone("reed", a, a + 13, min(RY + e * 6.0, RY + e * 7.6), max(RY + e * 6.0, RY + e * 7.6))
F_ = [0]
def free_(x, y, a, b): F_[0] += 1; o = spot(f"grassfree_{F_[0]}", x, y, 0); o.scale = (a, b, 1)
for px, py, a, b in PONDS: free_(px, py, a + 1.0, b + 1.0)
for k, x, e in H_: y = RY + e * 15.5; free_(x, y + e * .5, 4.3, 3.6); free_(x, y - e * 4.6, 3.4, 3.2); free_(x + 7.5, y + e * 1.5, 1.7, 1.7)
for x, e in ((-124, -1), (-62, 1), (2, -1), (60, 1), (-28, 1)): free_(x, RY + e * 8.8, 2.9, 2.7)
for k in range(40, N_, 3): x, y, z = P[k]; y < -240 and free_(x, y, 4.0, 4.5)
free_(-8, RY - 12.4, 2.2, 1.5); free_(-84, RY - 9.5, 3, 2)
for n, x, y, rz in (("country_road", -152, RY - 1.9, 0), ("country_village", -98, RY + 1.6, 0), ("country_pond", -8, RY - 12.6, 0), ("country_palms", 46, RY - 2.0, E_), ("country_street", 98, RY - 1.8, 0), ("country_stall", 110.8, RY + 6.1, 0), ("country_noodles", HX, RY + 7.0, 0), ("country_shops", 139, RY + 5.6, 0)): spot("spot_" + n, x, y, .07, rz)
# ---------- short living grass in the old village, only where there is free grass and nobody films ----------
spots_ = [o.matrix_world.translation.copy() for o in bpy.data.objects if o.name.startswith(("spot_", "crowd_", "zoo_"))]; sc_ = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); ST = 3.0; rows = 0; cells_ = 0
def free_z(x, y):
    zs = []
    for a, b in ((0, 0), (-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)):
        ok, p, nr, ix, ob, mw = sc_.ray_cast(dg, Vector((x + a, y + b, 60)), Vector((0, 0, -1)))
        if not ok or ob.type != "MESH" or not ob.data.materials or not re.match(r"^(grass|lawn)", ob.data.materials[ob.data.polygons[ix].material_index].name) or ob.name.startswith(("hill", "mountain")): return None
        zs.append(p.z)
    return zs[0] if max(zs) - min(zs) < .05 and not any(abs(s.x - x) < 4.2 and abs(s.y - y) < 4.2 for s in spots_) else None
for iy in range(-40, 48):
    run = None
    for ix in range(-46, 80):
        x, y = ix * ST, iy * ST; z = free_z(x, y)
        if z is not None and run and abs(z - run[2]) < .05 and ix - run[1] == 1 and ix - run[0] < 8: run[1] = ix; cells_ += 1; continue
        if run: zone("lawn", run[0] * ST - 1.5, run[1] * ST + 1.5, y - 1.5, y + 1.5, run[2]); rows += 1
        run = [ix, ix, z] if z is not None else None; cells_ += z is not None
    if run: zone("lawn", run[0] * ST - 1.5, run[1] * ST + 1.5, y - 1.5, y + 1.5, run[2]); rows += 1
print("LAWN rows", rows, "cells", cells_)
for d_ in [d_ for d_ in bpy.data.meshes if d_.users == 0 and not d_.name.startswith("decor_")]: bpy.data.meshes.remove(d_)
NEW = "remork oxcart stilt_red stilt_green stilt_thatch bamboo_clump haystack anthill rail_fence power_pole shade_green shade_blue shade_orange gas_stand road_shop road_hall".split(); print("ROAD", n_[0] - 3000, c_, [(k, len(KIND[k].polygons), KIND[k].users) for k in NEW], "hill top", round(max(p[2] for p in P), 1))
