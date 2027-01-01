"""The New Year places from the videos of 31 December 2026, now in the shared map for every story:
the festival square west of the village, the palace riverside and cafe of Phnom Penh at the end of the main street, and two rooms: cafe inside, coding room.
The year on the signs is one word in _story-kit/map.js (YEAR). Run once, after 11_vehicles_trees.py."""
import re
exec(open(PARTS).read()); R2.seed(1212); save_list()
n_ = [500]; FZ = .12
for n, c in dict(tile_sand="#d8c3a0", cloth_green="#4e9a5a", cloth_orange="#ee8a36", cloth_blue="#3c6fc4", lacquer="#a8242e").items():
    if n not in MATS: mat(n, c, two=n.startswith("cloth"))
def part(k, x, y, rz=0, z=0, s=1): n_[0] += 1; return place(KIND[k], f"decor_{k}_{n_[0]}", "Decor", (x, y, z), rz, s)
def STALL(name, x, y, rz, kind, cl, z=FZ):      # a market stall that stands on the raised ground
    old = set(bpy.data.objects); stall(name, x, y, rz, kind, cl, "Festival")
    for o in set(bpy.data.objects) - old: o.location.z += z
def year(x, y, z, s, text="2027"): [part(f"number_{c}", x + (i - 1.5) * .92 * s, y, 0, z, s) for i, c in enumerate(text)]
def grid(m, x0, y0, x1, y1, z, step, mt, w=.06): [m.box((x0 + a * step, (y0 + y1) / 2, z), (w, y1 - y0, .012), mt) for a in range(int((x1 - x0) / step) + 1)]; [m.box(((x0 + x1) / 2, y0 + a * step, z), (x1 - x0, w, .012), mt) for a in range(int((y1 - y0) / step) + 1)]
# ================= 1. FESTIVAL SQUARE =================
FX, FZ = -88, .12
free = [(-112, 30), (-112, 52), (-113, 41), (-66, 58)]
for o in [o for o in bpy.data.objects if re.search("tree", o.name) and -106 < o.location.x < -70 and 18 < o.location.y < 68]: print("MOVED", o.name, tuple(o.location)[:2]); o.location.x, o.location.y = free.pop(0)
for o in bpy.data.objects:
    if re.match(r"palm|town_palm", o.name) and math.hypot(o.location.x + 80, o.location.y - 6) < 3: o.location.y = -2
road("road_festival", [(-45, 0), (-64, 1), (-78, 7), (-86, 13), (-88, 20)], 4.8, "dirt", .07)
m = M(); m.box((FX, 38, FZ / 2), (32.6, 36.6, FZ), "kerb"); m.box((FX, 38, FZ / 2 + .01), (32, 36, FZ), "brick"); grid(m, -104, 20, -72, 56, FZ + .012, 4, "ivory", .09)
for r, c in ((5.2, "ivory"), (5.0, "petal_red"), (3.4, "ivory"), (3.2, "gold_cloth")): m.cyl((FX, 40, FZ + .015), (FX, 40, FZ + .02 + (5.3 - r) * .004), r, r, c if r in (5.2, 3.4) else "brick", 40)
m.obj("festival_square", "Roads"); part("festival_stage", FX, 51.4, 0, FZ)
sign("sign_festival", "Festival", 5.4, .74, (FX, 49.12, FZ + 5.03), 0)
part("flower_balls", FX - 3.9, 43.2, 0, FZ, 1.1); part("sound_desk", -79.6, 46.2, -.5, FZ); part("loudspeaker_pole", -79.3, 49.4, .5, FZ); part("loudspeaker_pole", -96.7, 49.4, -.5, FZ)
for i, (n, k, w, cl) in enumerate((("shirts", "clothes", "fest_shirts", ("cloth_blue", "pale")), ("fruit", "fruit", "fest_fruit", ("cloth_green", "pale")), ("noodle", "noodle", "fest_noodle", ("cloth_red", "pale")), ("lantern", "fish", "fest_lantern", ("cloth_orange", "pale")), ("grill", "fish", "fest_grill", ("cloth_red", "pale")), ("drinks", "drinks", "fest_drinks", ("cloth_blue", "pale")))):
    w_, j = i < 3, i % 3; x, y, rz = (-101.3 if w_ else -74.7), 26.6 + j * 7.2, (pi / 2 if w_ else -pi / 2); STALL("stall_fest_" + n, x, y, rz, k, cl); sign("sign_" + w, "Festival", 2.5, .5, (x + (1.48 if w_ else -1.48), y, FZ + 2.72), rz); lamp(x + (.9 if w_ else -.9), y, 2.25)
def shopfront(m, x, y, w, c, c2, fl=2):      # colourful shop houses behind the square
    H = 3.3 * fl + .6; m.box((x, y + 3.5, H / 2), (w, 7, H), c); m.box((x, y - .02, H), (w + .2, .5, .34), "ivory"); m.box((x, y - .05, 3.15), (w, .3, .22), "ivory"); m.box((x, y - .03, 1.35), (w * .8, .1, 2.6), "wood_dark"); [m.box((x - w * .3 + k * w * .2, y - .1, 1.3), (w * .17, .05, 2.4), c2) for k in range(4)]
    for f in range(1, fl): [(m.box((x + a * w * .25, y - .03, 3.3 * f + 1.7), (1.2, .1, 1.5), "ivory"), m.box((x + a * w * .25, y - .07, 3.3 * f + 1.7), (1.0, .08, 1.3), "window"), m.box((x + a * w * .25, y - .35, 3.3 * f + .75), (1.5, .6, .07), "ivory"), [m.cyl((x + a * w * .25 - .7 + q * .2, y - .62, 3.3 * f + .78), (x + a * w * .25 - .7 + q * .2, y - .62, 3.3 * f + 1.35), .02, .02, "gold", 5) for q in range(8)], m.box((x + a * w * .25, y - .62, 3.3 * f + 1.36), (1.5, .05, .05), "gold")) for a in (-1, 1)]
    N_ = 8; [m.add([(x - w / 2 + w * k / N_, y - .1, 2.95), (x - w / 2 + w * (k + 1) / N_, y - .1, 2.95), (x - w / 2 + w * (k + 1) / N_, y - 1.3, 2.5), (x - w / 2 + w * k / N_, y - 1.3, 2.5)], [(0, 1, 2, 3), (3, 2, 1, 0)], (c2, "cloth_white")[k % 2]) for k in range(N_)]
m = M()
for i, (c, c2, f) in enumerate((("lit_yellow", "cloth_red", 2), ("lit_cream", "cloth_green", 3), ("lit_red", "gold_cloth", 2), ("lit_cream", "cloth_blue", 2), ("lit_yellow", "pink_cloth", 3), ("lit_gold", "cloth_red", 2))): shopfront(m, FX - 14.5 + i * 5.8, 60, 5.7, c, c2, f)
m.obj("festival_shops", "Festival")
g = M()      # gate with the year that shines
for s in (-1, 1): X = FX + s * 3.9; g.box((X, 20, .3), (1.1, 1.1, .6), "stone"); g.cyl((X, 20, .6), (X, 20, 4.5), .27, .24, "lacquer", 14); [g.cyl((X, 20, z), (X, 20, z + .14), .34, .34, "gold", 12) for z in (.6, 1.4, 3.6, 4.35)]; g.tube([(X - s * 1.3, 20, 4.5), (X - s * .5, 20, 4.1), (X - s * .15, 20, 3.4)], .08, "gold", .5, 6)
g.box((FX, 20, 4.66), (9.4, .5, .34), "lacquer"); g.box((FX, 20, 4.88), (9.7, .62, .1), "gold"); [g.tube([(FX + s * 4.6, 20, 4.9), (FX + s * 5.1, 20, 5.1), (FX + s * 5.2, 20, 5.8)], .1, "gold", .2, 6) for s in (-1, 1)]
g.obj("festival_gate", "Festival"); year(FX, 20, 4.93, 1.3); sign("sign_festival_gate", "Festival", 5.2, .8, (FX, 19.72, 4.05), 0); [part("lanternpost", FX + s * 4.9, 19.2, 0, 0, 1.1) for s in (-1, 1)]; [part("flower_bed", FX + s * 7.2, 19.3, 0, 0, 1) for s in (-1, 1)]
P = [(-103.4, 22), (-103.4, 46), (-72.6, 22), (-72.6, 46)]; [mast(x, y, 6.2) for x, y in P]
for a, b, w in (((-103.4, 22, 6.1), (-72.6, 46, 6.1), "flags"), ((-72.6, 22, 6.1), (-103.4, 46, 6.1), "flags"), ((-103.4, 22, 5.9), (-88, 49, 6.6), "lights"), ((-72.6, 22, 5.9), (-88, 49, 6.6), "lights"), ((-103.4, 34, 5.6), (-72.6, 34, 5.6), "lanterns"), ((-103.4, 46, 5.8), (-103.4, 22, 5.8), "lights"), ((-72.6, 46, 5.8), (-72.6, 22, 5.8), "lights"), ((-103.4, 27, 5.8), (-72.6, 27, 5.8), "lights")): rope(a, b, w, 1.0)
for x, y, k in ((-98, 46.5, "pot2"), (-78, 42.5, "pot0"), (-99, 23, "bench_wood"), (-77, 23.5, "bench_wood"), (-83.6, 48.1, "flower_stand"), (-92.4, 48.1, "flower_stand"), (-96.2, 45.2, "balloons"), (-76.5, 48.6, "parasol")): part(k, x, y, 0, FZ)
for i in range(3): part(("table_folding", "table_folding", "river_table")[i], -95.6 + i * .2, 24.6 + i * 6.6, .2 * i, FZ); [part("stool_plastic", -95.6 + .2 * i + a, 24.6 + i * 6.6, 0, FZ) for a in (-1.0, 1.0) if i < 2]
for x, y in ((FX - 3, 47.6), (FX + 3, 47.6), (FX, 36), (-96, 38), (-80, 38)): lamp(x, y, 5.2)
for n, x, y, z_ in (("festival", FX, 37.2, FZ), ("festival_stage", FX, 50.2, FZ + 1.1), ("festival_gate", FX, 16.2, .08), ("festival_food", -98.3, 33.8, FZ), ("festival_sound", -80.6, 43.6, FZ)): spot("spot_" + n, x, y, z_)
for i, (x, y) in enumerate(((-60, 12), (-64, -8), (-71, 12.6), (-108, 20), (-108, 40), (-68, 30), (-68, 48))): place(KIND[("tree_golden", "tree_shade", "tree_flame", "tree_round", "tree_golden", "tree_flame", "tree_round")[i]], f"tree_9{i:02d}", "Plants", (x, y, 0), i * 1.3, 1.25)
spot("spot_field_road", -27.3, -60, .07)
# ================= 2. PALACE RIVERSIDE =================
Z = .75; X0, X1 = 308, 412
MOVE = dict(tower_1=(300, -128), tower_2=(366, -138), tower_3=(330, -118), tower_4=(412, -126), tower_5=(276, -134), tower_6=(348, -150), tower_7=(388, -144), tower_8=(430, -112), tower_9=(376, -116))
for n, (x, y) in MOVE.items(): get(n).location.x, get(n).location.y = x, y; get(n).scale = (.5, .5, .42)
m = M(); m.box(((X0 + X1) / 2, 26, Z / 2 - .01), (X1 - X0, 64, Z - .02), "lawn"); m.box(((X0 + X1) / 2, 6, Z / 2), (X1 - X0, 24, Z), "tile_sand"); grid(m, X0, -6, X1, 18, Z + .004, 3, "ivory", .07); [m.box(((X0 + X1) / 2, y, Z + .02), (X1 - X0, .5, .05), "lit_red") for y in (-3.6, 16.6)]
m.add([(300, -5, .1), (X0, -5, Z), (X0, 5, Z), (300, 5, .1)], [(0, 1, 2, 3)], "asphalt"); [m.add([(300, y, 0), (X0, y, 0), (X0, y, Z), (300, y, .1)], [(0, 1, 2, 3), (3, 2, 1, 0)], "stone") for y in (-5, 5)]
m.box((356, 20, Z + .01), (9, 6, .04), "tile_sand"); m.obj("palace_ground", "Roads")
m = M()      # wall along the river: posts like vases, and lotus buds on the pillars
for k in range(27):
    x = X0 + .3 + k * 3.98; m.box((x, -5.7, Z + .5), (.42, .42, 1.0), "lit_cream"); m.box((x, -5.7, Z + 1.03), (.52, .52, .08), "ivory"); m.ball((x, -5.7, Z + 1.24), (.17, .17, .24), "gold", 9, 6)
    if k < 26: [m.cyl((x + .5 + q * .5, -5.7, Z + .1), (x + .5 + q * .5, -5.7, Z + .45), .06, .1, "ivory", 7) or m.cyl((x + .5 + q * .5, -5.7, Z + .45), (x + .5 + q * .5, -5.7, Z + .8), .1, .06, "ivory", 7) for q in range(7)]
m.box(((X0 + X1) / 2, -5.7, Z + .05), (X1 - X0, .36, .1), "stone"); m.box(((X0 + X1) / 2, -5.7, Z + .86), (X1 - X0, .34, .12), "ivory"); m.box(((X0 + X1) / 2, -6.1, .3), (X1 - X0, .5, 1.1), "stone"); m.box(((299 + X1) / 2, -58.4, .35), (X1 - 299, .8, 1.1), "stone"); m.box((299, -32, .35), (.8, 53, 1.1), "stone"); m.box((X1 + .2, -32, .35), (.8, 53, 1.1), "stone"); m.box((303.5, -6.1, .3), (9, .5, .9), "stone"); m.obj("palace_quay", "River")
w = M(); w.add([(299.4, -58, .22), (X1, -58, .22), (X1, -6.3, .22), (299.4, -6.3, .22)], [(0, 1, 2, 3)], "water_lake"); w.obj("palace_river", "River")
def merlon(m, x, y, z, s=1): m.box((x, y, z + .2 * s), (.5 * s, .26, .4 * s), "lit_cream"); m.add([(x - .25 * s, y - .13, z + .4 * s), (x + .25 * s, y - .13, z + .4 * s), (x, y - .13, z + .85 * s), (x - .25 * s, y + .13, z + .4 * s), (x + .25 * s, y + .13, z + .4 * s), (x, y + .13, z + .85 * s)], [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (3, 0, 2, 5)], "lit_cream")
m = M()
for a, b in ((314, 347.6), (364.4, 381)):
    m.box(((a + b) / 2, 23, Z + 1.35), (b - a, .5, 2.7), "lit_yellow"); m.box(((a + b) / 2, 23, Z + .25), (b - a + .1, .7, .5), "stone"); m.box(((a + b) / 2, 23, Z + 2.74), (b - a + .1, .72, .14), "ivory"); n = int((b - a) / .62); [merlon(m, a + .31 + k * (b - a) / n, 23, Z + 2.8) for k in range(n)]
    for k in range(int((b - a) / 5.5) + 1): x = a + .4 + k * 5.5; m.box((x, 22.9, Z + 1.55), (.8, .9, 3.1), "lit_cream"); m.box((x, 22.9, Z + 3.15), (1.0, 1.1, .14), "gold"); [m.cyl((x, 22.9, Z + 3.2 + q * .24), (x, 22.9, Z + 3.46 + q * .24), .34 - q * .07, .28 - q * .07, "gold", 8) for q in range(4)]
m.box((314, 44, Z + 1.35), (.5, 42, 2.7), "lit_yellow"); m.box((381, 44, Z + 1.35), (.5, 42, 2.7), "lit_yellow"); m.obj("palace_wall", "Palace")
def spire(m, x, y, z, h, r):      # tall tower of rings that gets thin: prang with a long needle
    for q in range(9): u = q / 9; rr = r * (1 - u) ** 1.15 + .12; m.box((x, y, z + h * .55 * u + h * .03), (rr * 2, rr * 2, h * .05), "lit_gold"); m.box((x, y, z + h * .55 * u + h * .03), (rr * 2.16, rr * 1.5, h * .035), "gold"); [m.add([(x + e * rr - .18 * rr, y + f * rr, z + h * .55 * u + h * .055), (x + e * rr + .18 * rr, y + f * rr, z + h * .55 * u + h * .055), (x + e * rr, y + f * rr, z + h * .55 * u + h * .1)], [(0, 1, 2), (2, 1, 0)], "gold") for e in (-.8, 0, .8) for f in (-1, 1)]
    for q in range(8): m.cyl((x, y, z + h * (.55 + q * .035)), (x, y, z + h * (.575 + q * .035)), .30 * (1 - q * .09), .2 * (1 - q * .09), "gold", 10)
    m.cyl((x, y, z + h * .8), (x, y, z + h), .09, .01, "gold", 7)
def column(m, x, y, z, h, r=.24): m.box((x, y, z + .15), (r * 2.8, r * 2.8, .3), "ivory"); m.cyl((x, y, z + .3), (x, y, z + h - .4), r, r * .86, "lit_cream", 12); m.cyl((x, y, z + h - .42), (x, y, z + h - .2), r * .95, r * 1.45, "gold", 12); m.box((x, y, z + h - .1), (r * 3, r * 3, .2), "gold"); m.cyl((x, y, z + .32), (x, y, z + .46), r * 1.18, r * 1.05, "gold", 12)
m = M(); PX, PY = 356, 26      # the open pavilion at the wall, two floors, white columns
m.box((PX, PY, Z + .25), (17.4, 9.4, .5), "stone"); m.box((PX, PY + .6, Z + 2.5), (14.4, 6.2, 4.2), "lit_yellow"); [(m.box((PX - 6 + k * 3, PY - 2.56, Z + 2.1), (1.5, .1, 2.9), "ivory"), m.box((PX - 6 + k * 3, PY - 2.62, Z + 2.05), (1.2, .08, 2.6), "window"), m.cyl((PX - 6 + k * 3, PY - 2.6, Z + 3.5), (PX - 6 + k * 3, PY - 2.66, Z + 3.5), .6, .6, "gold", 16)) for k in range(5)]
[column(m, PX - 7.8 + k * 2.6, PY + s * 4, Z + .5, 4.1, .26) for k in range(7) for s in (-1, 1)]; m.box((PX, PY, Z + 4.8), (17.2, 9.2, .4), "ivory"); m.box((PX, PY, Z + 5.02), (17.6, 9.6, .12), "gold")
for s in (-1, 1): m.box((PX, PY + s * 4.5, Z + 5.85), (17, .12, .12), "gold"); [m.cyl((PX - 8.4 + k * .48, PY + s * 4.5, Z + 5.1), (PX - 8.4 + k * .48, PY + s * 4.5, Z + 5.8), .05, .05, "ivory", 6) for k in range(36)]; m.box((PX + s * 8.45, PY, Z + 5.85), (.12, 9, .12), "gold")
[column(m, PX - 7.8 + k * 2.6, PY + s * 4, Z + 5.05, 3.9, .2) for k in range(7) for s in (-1, 1)]; m.box((PX, PY + .6, Z + 6.9), (10, 4, 3.5), "lit_gold"); [m.cyl((PX - 5.2 + k * 2.6, PY - 4.1, Z + 8.0), (PX - 5.2 + k * 2.6, PY - 4.1, Z + 8.35), .16, .22, "lamp", 9) for k in range(5)]; m.box((PX, PY, Z + 9.05), (17.4, 9.4, .36), "gold")
for w_, d_, h_, z_ in ((11, 20, 2.6, 9.2), (8, 15.5, 2.7, 10.7), (5.2, 11, 2.6, 12.4)): khroof(m, PX, PY, Z + z_, w_, d_, h_, turn=1)
for w_, d_, h_, z_ in ((7.4, 12.6, 2.9, 9.3), (5.2, 13.6, 2.5, 10.9)): khroof(m, PX, PY, Z + z_, w_, d_, h_)
spire(m, PX, PY, Z + 14, 11, 1.25); [m.box((PX, PY - 4.9 - k * .34, Z + .4 - k * .13), (6 + k * .5, .36, .14), "stone") for k in range(3)]; m.obj("palace_pavilion", "Palace")
m = M(); HX, HY = 336, 46      # the long hall behind, with many roofs
m.box((HX, HY, Z + .6), (30, 15, 1.2), "stone"); m.box((HX, HY, Z + 1.25), (30.3, 15.3, .14), "gold"); m.box((HX, HY, Z + 4.4), (24, 9.4, 6.2), "lit_yellow"); [column(m, HX - 13.4 + k * 2.68, HY + s * 6.4, Z + 1.3, 6.2, .3) for k in range(11) for s in (-1, 1)]; [(m.box((HX - 10.5 + k * 3, HY - 4.74, Z + 3.7), (1.7, .1, 4), "gold"), m.box((HX - 10.5 + k * 3, HY - 4.8, Z + 3.6), (1.3, .08, 3.5), "window")) for k in range(8)]; m.box((HX, HY, Z + 7.6), (29, 14.2, .3), "gold")
for w_, d_, h_, z_ in ((16, 32, 3.4, 7.8), (12, 27, 3.5, 9.8), (8, 21, 3.3, 12.1)): khroof(m, HX, HY, Z + z_, w_, d_, h_, turn=1)
for w_, d_, h_, z_ in ((9, 18.5, 3.5, 8.4), (6.4, 19.6, 3.0, 10.6)): khroof(m, HX, HY, Z + z_, w_, d_, h_)
spire(m, HX, HY, Z + 14.6, 19, 2.1); m.obj("palace_hall", "Palace")
m = M()      # a small silver and gold stupa in the garden
for q in range(6): u = q / 6; m.cyl((371, 42, Z + q * .8), (371, 42, Z + q * .8 + .82), 3.4 * (1 - u) + .5, 3.1 * (1 - u) + .45, ("ivory", "lit_cream")[q % 2], 16)
m.ball((371, 42, Z + 5.3), (1.15, 1.15, 1.5), "ivory", 16, 10); m.cyl((371, 42, Z + 6.6), (371, 42, Z + 11), .42, .02, "gold", 10); m.obj("palace_stupa", "Palace")
for k in range(11):
    x = 313 + k * 9.6; part("palace_lamp", x, -4.4, 0, Z); lamp(x, -4.2, Z + 2.6)
    if k not in (4, 5) and x < 384: part("palace_lamp", x + 2.5, 16.2, 0, Z); lamp(x + 2.5, 16.0, Z + 2.6)
for i in range(14):
    x = 315.5 + i * 4.9
    if not 346 < x < 366 and x < 380: part("bush_flower", x, 20.2, i, Z, 1.15); part("bush_green", x + 1.6, 20.4, i, Z, 1.0); part("flower_bed", x + .6, 18.9, 0, Z, 1)
for i, (x, y, k) in enumerate(((319, 19.8, 0), (329, 19.9, 0), (341, 19.9, 0), (369, 19.9, 0), (379, 19.8, 0), (320, 34, 0), (352, 46, 0), (360, 52, 1), (377, 34, 1), (377, 54, 0), (318, 58, 1), (352, 60, 1), (364, 36, 2), (347, 33, 2), (406, 36, 1), (392, 40, 3), (402, 50, 3), (386, 58, 1))): place(KIND[("palm_khmer", "tree_round", "tree_flame", "tree_shade")[k]], f"town_tree_9{i:02d}" if k else f"town_palm_9{i:02d}", "Plants", (x, y, Z), i * 1.1, (1, 1.3, 1.1, 1.4)[k])
for i, (x, y, rz) in enumerate(((342, -3.0, .1), (350.5, -3.1, -.15), (368, -3.0, .05))): part("river_table", x, y, rz, Z)
for i, (x, y, k) in enumerate(((331, -3.4, "bench_stone"), (375, -3.4, "bench_stone"), (338, 14.6, "bench_stone"), (374, 14.6, "bench_stone"), (346.6, 15.0, "pot2"), (365.4, 15.0, "pot2"), (361, -4.6, "balloons"), (335, -4.7, "pot0"), (379, -4.7, "pot4"))): part(k, x, y, pi if k == "bench_stone" and y < 0 else 0, Z)
STALL("stall_river_drinks", 327, 11, .25, "drinks", ("cloth_blue", "pale"), Z); sign("sign_river_drinks", "Palace", 2.5, .5, (327.36, 9.58, Z + 2.72), .25); lamp(327, 10.2, Z + 2.2); STALL("stall_river_grill", 333, 12.4, .1, "fish", ("cloth_red", "pale"), Z); sign("sign_river_grill", "Palace", 2.5, .5, (333.14, 10.94, Z + 2.72), .1); lamp(333, 11.5, Z + 2.2)
for a, b in (((313, -4.4, Z + 3.3), (332.2, -4.4, Z + 3.3)), ((332.2, -4.4, Z + 3.3), (351.4, -4.4, Z + 3.3)), ((351.4, -4.4, Z + 3.3), (370.6, -4.4, Z + 3.3)), ((370.6, -4.4, Z + 3.3), (389.8, -4.4, Z + 3.3)), ((389.8, -4.4, Z + 3.3), (409, -4.4, Z + 3.3))): rope(a, b, "lights", .5)
for x, y, rz, k in ((340, -24, .05, "boat_cruise"), (371, -33, pi + .1, "boat_cruise"), (395, -18, .1, "boat_tourist"), (322, -15, 0, "boat_row")): part(k, x, y, rz, .28)
for i in range(16): part("lantern_lotus", 334 + i * 2.9 + U(-1, 1), -9.5 - 2.6 * (i % 4) - U(0, 1), i, .24, 1.5)
year(372.5, 12.7, Z + 1.55, 1.45); m = M(); m.box((372.5, 12.8, Z + .75), (6.0, 1.3, 1.5), "lit_red"); [m.box((372.5, 12.8, Z + z), (6.2, 1.5, .1), "gold") for z in (.06, 1.5)]; [cluster(m, 369.8 + k * .6, 12.05, Z + .18, .24, [PET[k % 6], "petal_white"], 4) for k in range(10)]; m.obj("palace_year_base", "Palace")
for i in range(26): x = 303 + i * 4.4 + U(-1, 1); k = (0, 1, 0, 2, 1, 3)[i % 6]; place(KIND[("palm_khmer", "tree_round", "palm_coco", "tree_shade")[k]], f"town_{'palm' if k in (0, 2) else 'tree'}_8{i:02d}", "Plants", (x, -62 - U(0, 7), 0), i, U(.9, 1.25))
m = M(); [m.box((306 + i * 9.5, -71, 2.2 + (i % 3) * .8), (6.5, 6, 4.4 + (i % 3) * 1.6), ("lit_cream", "lit_yellow", "lit_red", "lit_gold")[i % 4]) or [m.box((306 + i * 9.5 + a, -67.95, 2.6), (1.0, .1, 1.3), "window") for a in (-2, 0, 2)] for i in range(12)]; m.obj("palace_far_bank", "Palace")
# ================= 3. CAFE OF PHNOM PENH =================
CX, CY = 395, 13.2; m = M(); m.box((CX, CY + 4, Z + 3.7), (13, 8, 7.4), "brick"); m.box((CX, CY - .1, Z + 7.3), (13.5, .7, .4), "ivory"); m.box((CX, CY - .08, Z + 3.75), (13.2, .4, .24), "ivory"); [m.box((CX + s * 6.45, CY - .06, Z + 3.7), (.5, .3, 7.4), "ivory") for s in (-1, 1)]
for k in range(5): x = CX - 4.8 + k * 2.4; m.box((x, CY - .05, Z + 5.5), (1.5, .16, 2.3), "ivory"); m.box((x, CY - .12, Z + 5.5), (1.25, .1, 2.05), "window"); m.box((x, CY - .18, Z + 5.5), (.05, .05, 2.05), "ivory"); m.box((x, CY - .18, Z + 5.7), (1.25, .05, .05), "ivory"); m.box((x, CY - .4, Z + 4.3), (1.5, .5, .3), "clay"); [cluster(m, x - .5 + q * .33, CY - .42, Z + 4.55, .17, [PET[(k + q) % 6]], 2) for q in range(4)]
m.box((CX - 3.6, CY - .1, Z + 1.55), (4.6, .2, 2.5), "wood_dark"); m.box((CX - 3.6, CY - .18, Z + 1.55), (4.3, .12, 2.25), "window"); [m.box((CX - 5.03 + q * 1.43, CY - .25, Z + 1.55), (.07, .07, 2.25), "wood_dark") for q in range(3)]; m.box((CX + 3.6, CY - .1, Z + 1.55), (4.6, .2, 2.5), "wood_dark"); m.box((CX + 3.6, CY - .18, Z + 1.55), (4.3, .12, 2.25), "window"); [m.box((CX + 2.17 + q * 1.43, CY - .25, Z + 1.55), (.07, .07, 2.25), "wood_dark") for q in range(3)]
m.box((CX, CY - .12, Z + 1.35), (1.7, .2, 2.7), "wood_dark"); [m.box((CX + s * .4, CY - .2, Z + 1.4), (.66, .12, 2.3), "window") for s in (-1, 1)]; [m.cyl((CX + s * .09, CY - .3, Z + 1.1), (CX + s * .09, CY - .3, Z + 1.6), .025, .025, "gold", 6) for s in (-1, 1)]
for k in range(22): a, b = CX - 6.2 + 12.4 * k / 22, CX - 6.2 + 12.4 * (k + 1) / 22; c = ("cloth_red", "cloth_white")[k % 2]; m.add([(a, CY - .15, Z + 3.45), (b, CY - .15, Z + 3.45), (b, CY - 1.7, Z + 2.85), (a, CY - 1.7, Z + 2.85)], [(0, 1, 2, 3), (3, 2, 1, 0)], c); m.add([(a, CY - 1.7, Z + 2.85), (b, CY - 1.7, Z + 2.85), (b - .04, CY - 1.72, Z + 2.62), ((a + b) / 2, CY - 1.72, Z + 2.52), (a + .04, CY - 1.72, Z + 2.62)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], c)
for r, c in ((1.9, "neon_gold"), (1.65, "neon_pink")): m.tube([(CX + r * 1.6 * math.cos(a), CY - .36, Z + 6.9 + r * .55 * math.sin(a)) for a in (k * pi / 16 for k in range(17))], .045, c, 1, 6)
m.obj("cafe_pp", "Palace"); sign("sign_cafe_pp", "Palace", 4.2, .52, (CX, CY - .55, Z + 3.86), 0); d = M(); [d.box((CX, CY - 7.3 + i * .4, Z + .03), (13, .39, .06), ("wood", "wood_pale", "wood")[i % 3]) for i in range(18)]; d.obj("cafe_pp_floor", "Roads")
for i, (x, y) in enumerate(((CX - 4.6, CY - 3.3), (CX + 4.6, CY - 3.3), (CX - 5.0, CY - 6.1), (CX + 5.0, CY - 6.1), (CX - 2.2, CY - 2.9))): part("cafe_table", x, y, 0, Z + .06); [part("chair_wood", x + s * .85, y, -s * pi / 2, Z + .06) for s in (-1, 1)]; part("umbrella_red", x + .1, y + .62, i, Z + .06) if i < 4 else None
for x, y, k in ((CX - 1.3, CY - .8, "pot5"), (CX + 1.3, CY - .8, "pot5"), (CX - 6.2, CY - .9, "pot2"), (CX + 6.2, CY - .9, "pot2"), (CX + 2.3, CY - 1.4, "board_menu"), (CX - 6.5, CY - 7, "planter"), (CX + 6.5, CY - 7, "planter")): part(k, x, y, 0, Z + .06)
for s in (-1, 1): mast(CX + s * 6.6, CY - 7.4, 4.4); rope((CX + s * 6.6, CY - 7.4, 4.3), (CX - s * 5.8, CY - .5, Z + 3.9), "lights", .5); rope((CX + s * 6.6, CY - 7.4, 4.3), (CX + s * 6.2, CY - .5, Z + 3.9), "lights", .3)
[lamp(x, CY - 2.2, Z + 2.5) for x in (CX - 4, CX + 4)]
for i, (x, y, rz, k) in enumerate(((384.6, 7.4, pi / 2, "moto_scooter"), (384.6, 9, pi / 2 + .1, "moto_dream"), (384.7, 5.8, pi / 2, "bike_city"), (311.5, 9.5, 0, "tuktuk_khmer"))): part(k, x, y, rz, Z)
for n, x, y, z_ in (("palace", 356, 2.2, Z), ("palace_river", 346.2, -2.9, Z), ("palace_year", 372.5, 9.2, Z), ("cafe_pp", CX, CY - 5.1, Z + .06)): spot("spot_" + n, x, y, z_)
# ================= 4. ROOMS: cafe inside, coding room =================
def shell(name, x, w, d, wall, floor, H=3.3, windows=()):
    Y = 400; m = M(); m.box((0, 0, -.1), (w + .4, d + .4, .2), floor); m.box((0, d / 2 + .1, H / 2), (w + .4, .2, H), wall); [m.box((s * (w / 2 + .1), 0, H / 2), (.2, d, H), wall) for s in (-1, 1)]; m.box((0, d / 2 - .03, .1), (w, .06, .2), "wood_dark"); [m.box((s * (w / 2 - .03), 0, .1), (.06, d, .2), "wood_dark") for s in (-1, 1)]
    for a, z, ww, hh in windows: m.box((a, d / 2 - .03, z), (ww + .25, .1, hh + .25), "wood_dark"); m.box((a, d / 2 - .06, z), (ww, .1, hh), "window"); m.box((a, d / 2 - .1, z), (.06, .08, hh), "wood_dark"); m.box((a, d / 2 - .1, z), (ww, .08, .06), "wood_dark")
    spot(f"spot_room_{name}", x, Y - .3, 0); c = M(); c.box((0, 0, H + .1), (w + .4, d + .4, .2), "wood_dark"); c.obj(f"ceiling_{name}", "Rooms", (x, Y, 0)); return m
m = shell("cafe", 400, 7.6, 5.6, "brick", "floor_wood", windows=((-2.2, 1.9, 2.2, 1.5),)); d = 2.8      # coffee bar on the right
m.box((2.1, d - .95, .55), (2.9, .6, 1.1), "wood_dark"); m.box((2.1, d - .98, 1.13), (3.1, .75, .07), "wood_pale"); [m.box((.75 + k * .27, d - 1.265, .55), (.2, .02, .9), "wood") for k in range(11)]; m.box((2.9, d - .9, 1.38), (.72, .42, .44), "chrome"); m.box((2.9, d - 1.1, 1.24), (.6, .06, .1), "tyre"); [m.cyl((2.75 + k * .3, d - 1.12, 1.3), (2.75 + k * .3, d - 1.3, 1.28), .025, .02, "tyre", 6) for k in (0, 1)]; [m.cyl((2.66 + k * .12, d - .9, 1.6), (2.66 + k * .12, d - .9, 1.7), .03, .045, "pot_white", 8) for k in range(5)]
for z in (1.75, 2.3): m.box((2.1, d - .16, z), (2.9, .26, .05), "wood"); [m.cyl((.85 + k * .23, d - .17, z + .03), (.85 + k * .23, d - .17, z + .2 + .07 * (k % 3)), .055, .05, ("glass", "petal_orange", "fur_brown", "pot_white", "coat_green", "petal_red")[(k + int(z * 2)) % 6], 9) for k in range(12)]
for x in (-2.6, -.6, 1.3, 2.9): m.cyl((x, .3 if x < 0 else d - 1.1, 2.45), (x, .3 if x < 0 else d - 1.1, 3.3), .012, .012, "tyre", 4); m.cyl((x, .3 if x < 0 else d - 1.1, 2.28), (x, .3 if x < 0 else d - 1.1, 2.5), .24, .06, "petal_orange", 14); m.ball((x, .3 if x < 0 else d - 1.1, 2.26), (.08, .08, .08), "lamp", 8, 6); lamp(400 + x, 400 + (.1 if x < 0 else d - 1.3), 2.1)
m.obj("room_cafe", "Rooms", (400, 400, 0)); sign("sign_cafe_pp_in", "Rooms", 2.3, .46, (400.1 - .35, 400 + d - .1, 2.75), 0)
for x, y in ((-2.7, 1.5), (-.9, 1.75)): part("cafe_table", 400 + x, 400 + y, 0, 0, .95); [part("chair_wood", 400 + x + s * .75, 400 + y, -s * pi / 2, 0) for s in (-1, 1)]
part("pot5", 403.3, 400.6, 0); part("pot2", 396.7, 402.3, 0); part("board_menu", 400.35, 402.3, 0); rope((396.3, 402.6, 3.1), (403.7, 402.6, 3.1), "lights", .2, .5); [part("stool_bar", 401.4 + k * .75, 401.15, 0) for k in range(3)]
m = shell("code", 440, 6, 5, "code_dark", "floor_wood", windows=((1.95, 1.95, 1.3, 1.3),)); d = 2.5
m.box((-2.2, d - .2, 2.3), (1.3, .3, .05), "wood"); [m.box((-2.72 + k * .11, d - .2, 2.46 + .02 * (k % 3)), (.085, .22, .28 + .04 * (k % 3)), ("petal_red", "petal_blue", "petal_yellow", "petal_white", "petal_orange")[k % 5]) for k in range(9)]; [m.box((-.66 + k * .2, d - .025, 2.58 - .2 * (k % 2)), (.16, .012, .16), ("petal_yellow", "petal_pink", "petal_blue")[k % 3], (0, .1 * (k % 3 - 1), 0)) for k in range(4)]
for a, b, c in (((-3, d - .04, 3.1), (3, d - .04, 3.1), "lantern_blue"), ((-2.96, d, 3.1), (-2.96, -d, 3.1), "lantern_pink"), ((2.96, d, 3.1), (2.96, -d, 3.1), "lantern_pink")): m.cyl(a, b, .025, .025, c, 6)
m.obj("room_code", "Rooms", (440, 400, 0)); part("code_desk", 439.7, 401.95, 0); part("chair_office", 439.3, 401.1, pi); part("floorlamp", 442.5, 401.9, 0); part("shelf", 437.35, 400.9, pi / 2); part("bed", 442.1, 400.2, 0, 0, .9); part("rug1", 440, 400, 0); part("cat", 441.2, 400.9, 1); part("bin", 438.0, 401.9, 0)
sign("sign_code_calendar", "Rooms", .9, .5, (440.85, 402.42, 2.62), 0); lamp(439.7, 401.2, 2.4); lamp(442.3, 401.5, 1.9); lamp(439.7, 399.6, 2.9)
OUT = [o.name for o in bpy.data.objects if o.type == "MESH" and re.match(r"(tree|town_tree|palm|bush|banana|decor_foresttree|decor_pine|tuft|decor_tuft|house)", o.name) and not re.search(r"_9\d\d$", o.name) and (-104.5 < o.location.x < -71.5 and 19 < o.location.y < 67 or 299 < o.location.x < 413 and -59 < o.location.y < 62)]; [bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True) for n in OUT if re.match("decor_|tuft", n)]
for i, n in enumerate([n for n in OUT if n.startswith("town_tree")]): bpy.data.objects[n].location = (322 + i * 26, 68 + 3 * (i % 2), 0)
for d in [d for d in bpy.data.meshes if d.users == 0]: bpy.data.meshes.remove(d)
print("NEWYEAR", OUT, "FACES", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
