"""THE BIG NIGHT MARKET. It takes the place of the small one, on the same city block (x 241 to 288, y -59 to -12), across the road from Ah Leap's shop.
A great gate, three walking streets with stalls, a food square with mats, a stage, a big wheel that turns, and a fun fair. Run once, after 16_loklak_shop.py.
Marks: crowd_sell_*, crowd_eat_*, crowd_look_* = where people of the crowd stand. smoke_* = where smoke goes up. ride_* = things that turn (see market.js)."""
import re
exec(open(PARTS).read()); R2.seed(1717); save_list(); n_ = [1700]; Z = .12
# ---------- the old small market goes away ----------
for o in list(bpy.data.objects):
    p = o.matrix_world.translation; inside = 240.5 < p.x < 288.5 and -59.3 < p.y < -11.4
    if re.match(r"night_|sign_night_market|spot_night_", o.name) or inside and re.match(r"decor_|bulb_|lamp_|town_(tree|bush|palm|coco)", o.name) or re.match(r"lamp_90[0-5]$", o.name) or re.match(r"decor_(lanterns_(122|125|128|131)|mast_(120|121|123|124|126|127|129|130))$", o.name): bpy.data.objects.remove(o)
def part(k, x, y, rz=0, z=Z, s=1, name=None): n_[0] += 1; return place(KIND[k], name or f"decor_{k}_{n_[0]}", "Decor", (x, y, z), rz, s)
c_ = {"sell": 0, "eat": 0, "look": 0}
def crowd(k, x, y, rz): c_[k] += 1; spot(f"crowd_{k}_{c_[k]:02d}", x, y, Z, rz)
def light(x, y, z): n_[0] += 1; spot(f"lamp_{n_[0]}", x, y, z, coll="Lamps")
# ---------- floor ----------
m = M()
for x0, y0, x1, y1 in ((241.5, -59, 277.6, -9.98), (277.6, -49.4, 287.6, -9.98)): m.box(((x0 + x1) / 2, (y0 + y1) / 2, .05), (x1 - x0, y1 - y0, .13), "tile_red")
m.obj("night_market_floor", "Town"); m = M()
for x in (245.9, 258, 271.4):
    for k in range(27 if x != 258 else 34): y = -14.5 - k * 1.1; m.box((x, y, .117), (.46, .46, .01), ("petal_yellow", "petal_orange")[k % 2], (0, 0, pi / 4)); [m.box((x + e * .62, y - .55, .117), (.16, .16, .01), "petal_white", (0, 0, pi / 4)) for e in (-1, 1)]
m.box((0, 0, -3), (.01, .01, .01), "petal_white"); m.obj("night_market_lines", "Town")
# ---------- gate ----------
part("night_gate", 258, -12.9, pi); sign("sign_night_market", "Town", 6.4, 1.15, (258, -12.36, 5.1 + Z), pi, "red"); sign("sign_night_market_back", "Town", 6.4, 1.15, (258, -13.44, 5.1 + Z), 0, "red")
for x in (250.5, 265.5): part("night_totem", x, -12.9, pi)
for x in (252, 264): part("naga_light", x, -11.9, pi, .1, 1.1)
for x in (243.5, 246.6, 269.6, 272.8, 276): part(PK(["planter", "pot2", "pot1", "flower_bed"]), x, -12.9, pi)
# ---------- the stalls ----------
TOP = {"red": (-1.42, 2.60), "blue": (-1.42, 2.60), "yellow": (-1.56, 2.56), "pink": (-1.56, 2.56), "khmer": (-1.60, 2.68), "green": (-1.46, 2.66), "purple": (-1.46, 2.66), "neon_rose": (-1.50, 2.66), "neon_sky": (-1.50, 2.66)}
used = {}; empty = [0]; at_ = lambda x, y, rz, a, b: (x + a * math.cos(rz) - b * math.sin(rz), y + a * math.sin(rz) + b * math.cos(rz))
def shop(frame, goods, x, y, rz, buyers=1):
    part("stall_" + frame, x, y, rz); b, z = TOP[frame]
    if goods: part("sell_" + goods, x, y, rz); used[goods] = used.get(goods, 0) + 1; nm = f"sign_nm_{goods}_{used[goods]}"; crowd("sell", *at_(x, y, rz, U(-.5, .5), .25), rz)
    else: empty[0] += 1; nm = f"sign_night_stall_{empty[0]}"; spot(f"spot_night_stall_{empty[0]}", *at_(x, y, rz, 0, -2.5), Z, rz)
    sign(nm, "Town", 2.5, .42, (*at_(x, y, rz, 0, b), z + Z), rz, "red"); light(*at_(x, y, rz, 0, -1.2), 2.2)
    if goods in ("grill", "corn", "noodles", "fried"): spot(f"smoke_{goods}_{used[goods]}", *at_(x, y, rz, -.5, -.6), Z + 1.15)
    for k in range(buyers if goods else 0): crowd("look", *at_(x, y, rz, U(-1.1, 1.1) if buyers == 1 else -.8 + 1.5 * k, -1.75 - U(0, .25)), rz + pi)
Y = [-18.2 - 3.9 * i for i in range(7)]; E_, W_ = pi / 2, -pi / 2      # E_ looks to the east, W_ looks to the west
for y, (f, g), b in zip(Y, (("red", "fruit"), ("yellow", "sugarcane"), ("neon_rose", "milktea"), ("blue", "icecream"), ("khmer", "krama"), ("purple", "toys"), ("red", "grill")), (1, 1, 0, 1, 0, 1, 1)): shop(f, g, 253.5, y, E_, b)
for y, (f, g), b in zip(Y, (("pink", "flowers"), ("blue", "shakes"), ("khmer", "sweets"), ("green", "bread"), ("red", "fried"), ("neon_sky", "phones"), ("yellow", "noodles")), (0, 1, 1, 0, 1, 1, 0)): shop(f, g, 262.5, y, W_, b)
for y, (f, g), b in zip(Y, (("purple", "shirts"), ("red", "shoes"), ("green", "bags"), ("pink", "toys"), ("neon_rose", "phones"), ("yellow", "shirts"), ("blue", "krama")), (1, 0, 1, 0, 0, 1, 0)): shop(f, g, 265.6, y, E_, b)
for y, (f, g), b in zip(Y, (("khmer", "flowers"), ("yellow", "bags"), (None, None), ("blue", "insects"), ("red", "corn"), ("pink", "sweets"), ("green", "shakes")), (0, 1, 0, 2, 0, 0, 1)):
    if f: shop(f, g, 277.1, y, W_, b)
for y, (f, g), b in zip(Y, (("green", None), ("red", "insects"), ("pink", None), ("yellow", "corn"), ("blue", None), ("purple", "fried"), ("khmer", None)), (0, 1, 0, 0, 0, 1, 0)): shop(f, g, 250.4, y, W_, b)
# ---------- food square ----------
for y, f, g, b in ((-46.6, "khmer", "seafood", 2), (-50.6, "red", "grill", 1), (-54.6, "neon_sky", "noodles", 1)): shop(f, g, 275.6, y, W_, b)
part("night_stage", 244.4, -51.0, E_)
for i, (x, y) in enumerate(((251.6, -46.4), (255.0, -46.9), (251.4, -49.9), (254.8, -50.4), (251.6, -53.4), (261.4, -46.6), (265.0, -47.2), (268.6, -46.5), (261.6, -50.2), (265.2, -50.6), (268.8, -50.0), (265.4, -54.0), (269.2, -53.6))):
    part("night_mat", x, y, U(-.12, .12))
    if i % 2 == 0: crowd("eat", x + .9, y + .35, -pi / 2 if x < 258 else pi / 2)
    if i % 3 == 0: crowd("eat", x - .85, y - .2, -pi / 2 if x < 258 else pi / 2)
for i, (x, y) in enumerate(((273.4, -48.6), (273.4, -52.6), (273.4, -56.8))): n_[0] += 1; part("table_folding", x, y, pi / 2); [part("food_" + PK(["noodles", "drinks", "rice", "fish", "hotpot"]), x, y + d, 0, Z + .72) for d in (-.3, .3)]; [part("stool_plastic", x + e * .65, y + d, 0) for e in (-1, 1) for d in (-.3, .3)]
# ---------- the big wheel ----------
WX, WY, WZ = 258, -56.9, 8.5 + Z; part("night_wheelbase", WX, WY, pi); m = M(); bigwheel(m); m.obj("ride_wheel", "Movable", (WX, WY, WZ))
for k in range(10): m = M(); cabin(("petal_red", "petal_yellow", "petal_blue", "petal_pink", "leaf_light")[k % 5])(m); a = k * 2 * pi / 10; m.obj(f"ride_cabin_{k}", "Movable", (WX + 5.9 * math.cos(a), WY, WZ + 5.9 * math.sin(a)))
part("night_ticket", 262.6, -54.6, pi); crowd("look", 261.5, -53.2, pi); crowd("look", 260.6, -52.9, pi)
# ---------- fun fair, east ----------
CX, CY = 282.9, -19.0; part("night_carousel", CX, CY)
for k in range(8): m = M(); horse(("petal_white", "fur_cream", "petal_pink", "fur_brown")[k % 4], ("petal_yellow", "petal_red", "petal_purple", "petal_white")[k % 4])(m); a = k * 2 * pi / 8; r = 2.35; m.obj(f"ride_horse_{k}", "Movable", (CX + r * math.cos(a), CY + r * math.sin(a), 1.4 + Z), a + pi / 2)
part("night_ticket", 280.4, -24.6, W_); shop("blue", "darts", 285.9, -26.6, W_, 1); shop("pink", "rings", 285.9, -30.6, W_, 1); shop("purple", "toys", 285.9, -34.6, W_, 0)
part("night_castle", 282.9, -43.6, 0); crowd("look", 281.0, -39.6, pi); crowd("look", 284.2, -39.8, pi); part("balloons", 279.4, -39.4); part("bench_wood", 279.8, -33.6, E_)
# ---------- west side: coffee truck, tables, motorbikes ----------
part("night_truck", 243.2, -38.6, E_); crowd("sell", 243.3, -38.1, E_); crowd("look", 245.6, -38.4, -pi / 2)
for y in (-29.6, -33.2): part("cafe_table", 243.3, y); part("umbrella_red", 242.6, y); part("food_drinks", 243.3, y, 0, Z + .74); [part("stool_plastic", 243.3 + a, y + b) for a, b in ((.75, 0), (-.1, .75), (-.1, -.75))]
for k in range(7): part(("moto_dream", "moto_scooter", "moto_basket")[k % 3], 242.8, -15.4 - k * 1.25, .25)
part("tuktuk_khmer", 243.6, -25.6, -pi / 2) if "tuktuk_khmer" in KIND else None
# ---------- light strings over the streets ----------
def string(a, b, sag=.7, cs=("neon_milk", "neon_amber", "neon_milk", "neon_gold")):
    a, b = Vector(a), Vector(b); n = max(4, int((b - a).length / .55)); P = [a.lerp(b, k / n) - Vector((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]; [m.cyl(P[k], P[k + 1], .012, .012, "black", 3) for k in range(n)]; [m.ball(P[k] - Vector((0, 0, .07)), (.055, .055, .07), cs[k % len(cs)], 6, 4) for k in range(1, n)]
m = M(); H = 4.9
for y in [-16.3 - 3.9 * i for i in range(8)]:
    for x0, x1 in ((254.6, 261.4), (267.5, 275.4), (242.0, 248.5)): string((x0, y, H), (x1, y, H), .55)
    for x in (254.6, 261.4, 267.5, 275.4, 248.5, 242.0): m.cyl((x, y, .1), (x, y, H + .15), .05, .04, "wood_dark", 6); m.ball((x, y, H + .2), (.11, .11, .13), ("lantern_red", "lantern_gold")[int(x) % 2], 8, 6)
for i in range(3): string((263.4, -52.4, 7.0), (246.25, -47.6 - 3.4 * i, 5.3), .9)      # to the stage
for i in (0, 1, 2, 6, 7): a = i * 2 * pi / 8 + .2; string((263.4, -52.4, 7.0), (262.0 + 12.5 * math.cos(a), -49.4 + 5.4 * math.sin(a), 4.3), .8); m.cyl((262.0 + 12.5 * math.cos(a), -49.4 + 5.4 * math.sin(a), .1), (262.0 + 12.5 * math.cos(a), -49.4 + 5.4 * math.sin(a), 4.4), .05, .04, "wood_dark", 6)
m.cyl((263.4, -52.4, .1), (263.4, -52.4, 7.2), .1, .07, "petal_red", 8); m.ball((263.4, -52.4, 7.35), (.3, .3, .34), "lantern_gold", 12, 8)
m.obj("night_lights", "Town"); m = M()
for x0, x1 in ((254.6, 261.4), (267.5, 275.4)):
    for i in range(4):
        y = -18.2 - 7.8 * i; m.cyl((x0, y, H + .05), (x1, y, H + .05), .01, .01, "black", 3)
        for k in range(4): x = x0 + (x1 - x0) * (k + .5) / 4; c = ("lantern_red", "lantern_gold", "lantern_pink", "lantern_blue")[(k + i) % 4]; m.cyl((x, y, H - .25), (x, y, H + .05), .008, .008, "black", 3); m.ball((x, y, H - .5), (.23, .23, .2), c, 12, 8); [m.cyl((x, y, z), (x, y, z + .04), .11, .11, "gold", 9) for z in (H - .3, H - .74)]; m.cyl((x, y, H - .95), (x, y, H - .74), .012, .035, "gold", 5)
m.obj("night_lanterns", "Town")
for x, y in ((258, -22), (258, -32), (258, -42), (270.7, -24), (270.7, -36), (245.6, -30), (263, -52), (252, -50), (270, -51), (282.9, -24), (282, -37)): light(x, y, 4.2)
for x, y in ((254.9, -44.6), (261.2, -44.6), (274.2, -43.9), (248.9, -44.8), (278.0, -28.4)): part("bin", x, y)
for x, y in ((278.4, -14.6), (286.9, -14.4), (278.4, -37.4), (287.0, -38.2)): part(PK(["pot1", "pot2", "planter"]), x, y)
# ---------- places for stories: they look at the best view ----------
spot("spot_night_market_gate", 258, -8.5, .14, pi); spot("spot_night_market", 258, -24.5, .14, pi)      # the street with the big wheel at the end
spot("spot_night_food", 258.6, -48.2, .14, W_); spot("spot_night_show", 249.6, -50.6, .14, E_); spot("spot_night_wheel", 258, -42.6, .14, pi); spot("spot_night_carousel", 282.9, -24.3, .14, 0); spot("spot_night_games", 283.3, -26.6, .14, W_)
spot("spot_night_seafood", 273.0, -46.6, .14, W_); spot("spot_night_grill", 273.0, -50.6, .14, W_); spot("spot_night_clothes", 268.1, -18.2, .14, E_); spot("spot_night_insects", 275.1, Y[3], .14, W_); spot("spot_night_castle", 282.9, -39.4, .14, pi)
for o, x, y in (("zoo_cat2_06", 256.2, -44.4), ("zoo_dog2_08", 259.6, -45.2)):
    if o in bpy.data.objects: bpy.data.objects[o].location = (x, y, Z)
for d in [d for d in bpy.data.meshes if d.users == 0 and not d.name.startswith("decor_")]: bpy.data.meshes.remove(d)
left = [k for k in KIND if re.match(r"(stall|sell|night)_", k) and f"decor_{k}" in bpy.data.meshes and bpy.data.meshes[f"decor_{k}"].users == 0]; print("NIGHT", n_[0] - 1700, c_, used, "not used:", left)
tot = {k: len(KIND[k].polygons) for k in KIND if re.match(r"(stall|sell|night)_", k)}; print("FACES", sum(tot.values()), sorted(tot.items(), key=lambda q: -q[1])[:14], "lights", len(bpy.data.objects["night_lights"].data.polygons), "wheel", len(bpy.data.objects["ride_wheel"].data.polygons))
