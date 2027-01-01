"""THE NIGHT MARKET, PART 2. Every stall gets its own place name, and the market grows east to the river (x 288 to 309) on the empty grass:
ghost house, game hall, fortune teller, photo wall, massage, a deck over the water, a pier with lotus lamps, carts, a back alley, a roof terrace
above the coffee shop that looks over everything, and five rooms. Run once, after 17_night_market.py."""
import re
exec(open(PARTS).read()); R2.seed(1818); save_list(); n_ = [1900]; Z = .13; E_, W_ = pi / 2, -pi / 2
def part(k, x, y, rz=0, z=Z, s=1): n_[0] += 1; return place(KIND[k], f"decor_{k}_{n_[0]}", "Decor", (x, y, z), rz, s)
c_ = {k: sum(o.name.startswith(f"crowd_{k}_") for o in bpy.data.objects) for k in ("sell", "eat", "look")}
def crowd(k, x, y, rz, z=Z): c_[k] += 1; spot(f"crowd_{k}_{c_[k]:02d}", x, y, z, rz)
def light(x, y, z): n_[0] += 1; spot(f"lamp_{n_[0]}", x, y, z, coll="Lamps")
def board(nm, x, y, z, rz, w=2.6, h=.5): sign(nm, "Town", w, h, (x, y, z), rz, "red")
def string(m, a, b, sag=.5, cs=("neon_milk", "neon_amber", "neon_milk", "neon_gold")):
    a, b = Vector(a), Vector(b); n = max(4, int((b - a).length / .55)); P = [a.lerp(b, k / n) - Vector((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]; [m.cyl(P[k], P[k + 1], .012, .012, "black", 3) for k in range(n)]; [m.ball(P[k] - Vector((0, 0, .07)), (.055, .055, .07), cs[k % len(cs)], 6, 4) for k in range(1, n)]
# ---------- every stall is a place ----------
for g in "fruit sugarcane milktea icecream krama toys flowers shakes sweets bread fried phones noodles shoes bags corn rings".split():
    o = bpy.data.objects[f"sign_nm_{g}_1"]; rz = o.matrix_world.to_euler().z; p = o.matrix_world.translation; f = Vector((math.sin(rz), -math.cos(rz), 0)); q = p + f * 1.05; spot(f"spot_night_{g}", q.x, q.y, .14, rz)
spot("spot_night_coffee", 246.0, -38.4, .14, E_); spot("spot_night_parking", 245.2, -19.2, .14, E_)
# ---------- riverside ground ----------
m = M(); m.box((293.4, -33.5, .05), (11.2, 45, .14), "wood_pale"); [m.box((293.4, -11.3 - k * 1.5, .121), (11.2, .04, .006), "wood_dark") for k in range(30)]; m.obj("night_river_floor", "Town")
m = M(); DX0, DX1, DY0, DY1, DZ = 298.6, 308.6, -25.6, -16.4, 1.0      # the deck over the water
m.box(((DX0 + DX1) / 2, (DY0 + DY1) / 2, DZ - .07), (DX1 - DX0, DY1 - DY0, .14), "wood_pale"); [m.box((DX0 + .5 + k, (DY0 + DY1) / 2, DZ + .003), (.03, DY1 - DY0, .006), "wood_dark") for k in range(10)]; [m.cyl((x, y, -1.5), (x, y, DZ), .12, .12, "wood_dark", 8) for x in (300.5, 304.5, 308.4) for y in (DY0 + .2, -21, DY1 - .2)]
for k in range(4): m.box((298.45 - .36 * k - .1, -21, (DZ - .2 * (k + 1)) / 2 + .05), (.38, 5.2, DZ - .2 * (k + 1)), "wood")
m.box((303.5, -54.2, .93), (9.8, 2.6, .14), "wood_pale"); [m.cyl((x, y, -1.5), (x, y, .9), .1, .1, "wood_dark", 8) for x in (300.5, 304.2, 308) for y in (-55.3, -53.1)]; [m.box((298.35 - .36 * k, -54.2, (.8 - .2 * k) / 2), (.38, 2.4, .8 - .2 * k), "wood") for k in range(4)]; m.obj("night_river_deck", "Town")
def rail(m, a, b, z):
    a, b = Vector((*a, z)), Vector((*b, z)); n = max(1, round((b - a).length / 1.2)); [m.cyl(a.lerp(b, k / n), a.lerp(b, k / n) + Vector((0, 0, .85)), .045, .045, "petal_red", 7) for k in range(n + 1)]; [m.ball(a.lerp(b, k / n) + Vector((0, 0, .93)), (.075, .075, .09), ("neon_gold", "neon_milk")[k % 2], 7, 5) for k in range(n + 1)]; [m.cyl(a + Vector((0, 0, h)), b + Vector((0, 0, h)), .03, .03, "petal_red", 6) for h in (.45, .8)]
m = M(); rail(m, (DX1, DY0), (DX1, DY1), DZ); rail(m, (300, DY1), (DX1, DY1), DZ); rail(m, (300, DY0), (DX1, DY0), DZ); rail(m, (300, -55.45), (308.3, -55.45), 1.0); rail(m, (300, -52.95), (308.3, -52.95), 1.0); rail(m, (308.3, -55.45), (308.3, -52.95), 1.0)
string(m, (299.8, -22.6, 4.2), (308.5, -22.6, 4.2), .5); string(m, (299.8, -19.4, 4.2), (308.5, -19.4, 4.2), .5)
for y in (DY0, DY1): string(m, (299.8, y, 4.2), (308.5, y, 4.2), .5); [m.cyl((x, y, DZ), (x, y, 4.3), .05, .05, "wood_dark", 6) for x in (299.8, 308.5)]
for x in (299.8, 308.5): string(m, (x, DY0, 4.2), (x, DY1, 4.2), .5)
for i, y in enumerate((-11.5, -17.0, -26.8, -33.7, -40.5, -46.6, -52.6, -55.6)): m.cyl((288.1, y, .1), (288.1, y, 4.6), .05, .05, "wood_dark", 6); m.ball((288.1, y, 4.7), (.13, .13, .15), ("lantern_red", "lantern_gold")[i % 2], 8, 6)
for a, b in ((-11.5, -17.0), (-17.0, -26.8), (-26.8, -33.7), (-33.7, -40.5), (-40.5, -46.6), (-46.6, -55.6)): string(m, (288.1, a, 4.5), (288.1, b, 4.5), .8)
m.obj("night_lights_river", "Town")
for x, y in ((305.2, -23.6), (305.6, -18.3)): part("table_round", x, y, 0, DZ); part("food_hotpot", x, y, 0, DZ + .74); [part("stool_plastic", x + .95 * math.cos(a), y + .95 * math.sin(a), 0, DZ) for a in (.5, 2.0, 3.6, 5.1)]
crowd("eat", 306.3, -23.1, W_, DZ); crowd("eat", 306.6, -18.0, W_, DZ); crowd("look", 307.7, -20.4, E_, DZ); crowd("look", 307.7, -21.3, E_, DZ); part("speaker", 300.4, -17.1, E_, DZ)
part("boat_cruise", 325, -25.5, 0, .22); part("boat_tourist", 314.5, -18.5, .3, .22); part("boat_tourist", 316, -52.5, -.2, .22)
for k in range(46): part("float_lamp", 300.5 + R2.random() * 19, -57 + R2.random() * 30, R2.random() * 6, .23, .8 + .5 * R2.random())
# ---------- fun houses, they look to the west ----------
part("night_tent", 295.9, -13.9, W_, Z, .95); board("sign_nr_fortune", 294.15, -13.9, 2.62, W_, 1.9, .42)
part("night_ghosthouse", 296.0, -30.2, W_); board("sign_nr_ghost", 295.7, -30.2, 3.08, W_, 1.25, .5)
part("night_arcadefront", 295.9, -37.2, W_); board("sign_nr_arcade", 295.8, -37.2, 3.3 + Z, W_, 3.3, .72)
part("night_wings", 296.6, -43.6, W_); part("night_pavilion", 295.6, -49.6, W_); board("sign_nr_massage", 294.8, -49.6, 2.72, W_, 2.6, .46); [part("night_massage", 296.9, -49.6 + d, W_, Z + .14) for d in (-1.75, -.55, .65, 1.85)]
crowd("eat", 296.9, -51.35, W_, Z + .3); crowd("sell", 295.6, -50.7, E_, Z + .14); crowd("look", 293.9, -28.1, E_); crowd("look", 293.6, -38.9, E_); crowd("look", 294.3, -35.7, E_)
part("claw_machine", 295.3, -33.6, W_); part("arcade_machine", 280.4, -22.4, W_); part("flower_stand", 295.9, -41.1, W_); part("flower_stand", 295.9, -46.1, W_)
for x, y, z in ((294, -13.9, 3.2), (294, -30.2, 3.2), (294, -37.2, 3.4), (294.5, -43.6, 3.4), (295.5, -49.6, 2.4), (290, -22, 4), (304, -21, 3.6), (304, -54, 3.0), (279.5, -33, 2.7)): light(x, y, z)
# ---------- carts ----------
for k, x, y, rz in (("cart_candy", 289.3, -20.0, E_), ("cart_eggs", 289.3, -23.6, E_), ("cart_popcorn", 289.2, -40.2, E_), ("cart_coconut", 289.2, -47.2, E_)): part(k, x, y, rz); crowd("sell", x - .75, y, rz); k != "cart_coconut" and crowd("look", x + 1.5, y + .7, W_); light(x + .6, y, 2.1)
part("cart_coconut", 248.0, -14.4, 0); crowd("sell", 248.0, -13.7, 0); part("cart_popcorn", 267.8, -15.0, 0); crowd("sell", 267.8, -14.3, 0)
# ---------- the alley behind the clothes street ----------
for o in list(bpy.data.objects):
    p = o.matrix_world.translation
    if o.name.startswith("decor_") and 278.25 < p.x < 281 and -42.5 < p.y < -27: print("MOVED OUT", o.name, round(p.x, 1), round(p.y, 1)); bpy.data.objects.remove(o)
for k in range(6): part("alley_wall", 280.9, -27.6 - k * 2.62, W_)
for y in (-29.4, -33.5, -37.9): part("alley_things", 280.35, y, W_)
m = M(); [m.cyl((278.3, y, 2.75), (280.8, y + .3, 2.8), .012, .012, "black", 4) for y in (-29.5, -32.4, -35.3, -38.2)]
for y in (-28.2,): m.cyl((278.3, y, 3.05), (280.8, y, 3.05), .01, .01, "rope", 4); [m.box((278.6 + k * .42, y, 2.76), (.34, .02, .5), ("petal_white", "petal_red", "petal_blue", "petal_yellow", "petal_white")[k]) for k in range(5)]
m.box((279.5, -33.5, .121), (.5, 14, .006), "stone"); [m.ball((x, y, .122), (.5, .7, .004), "glass", 14, 4) for x, y in ((279.1, -34.6), (279.9, -31.0))]; m.obj("night_lights_alley", "Town")
m = M(); line_(m, [(280.78, -32.6, 1.9), (280.78, -32.2, 2.3), (280.78, -31.8, 1.9), (280.78, -32.2, 1.5), (280.78, -32.6, 1.9)], "neon_ruby", .03); m.obj("decor_alley_neon_1", "Decor"); m = M(); line_(m, [(280.78, -35.6, 1.7), (280.78, -34.9, 1.7), (280.78, -35.15, 1.95)], "neon_sky", .03); line_(m, [(280.78, -34.9, 1.7), (280.78, -35.15, 1.45)], "neon_sky", .03); m.obj("decor_alley_neon_2", "Decor")
spot("zoo_cat2_60", 279.9, -30.2, Z, 2.0); spot("zoo_cat2_61", 279.0, -38.9, Z, .4)
# ---------- small things in the streets ----------
for x, y, rz in ((255.1, -20.2, E_), (255.1, -28.0, E_), (255.1, -35.8, E_), (260.9, -24.1, W_), (260.9, -31.9, W_), (260.9, -39.7, W_), (267.5, -24.1, E_), (267.5, -35.8, E_), (275.3, -20.2, W_), (275.3, -32.0, W_), (248.7, -24.1, W_), (274.0, -44.7, W_)): part("night_lightbox", x, y, rz)
for x, y, rz in ((261.7, -16.2, 0), (272.0, -44.0, pi), (250.9, -44.9, 0), (289.0, -17.0, E_), (290.0, -34.6, E_)): part("night_arrows", x, y, rz)
for x, y in ((255.4, -24.2), (260.6, -35.7), (267.9, -28.0), (274.9, -24.2), (248.4, -28.0), (248.3, -35.8)): part("stool_plastic", x, y); part("stool_plastic", x, y + .5)
for x, y in ((252.0, -24.1), (264.3, -31.9), (252.0, -35.7), (264.2, -20.2), (278.9, -22.0)): part("crates", x, y)
for x, y in ((291.9, -12.2), (291.0, -26.4), (290.2, -44.0), (290.4, -51.8), (297.6, -25.9)): part(PK(["pot1", "pot2", "planter", "lamp_lotus"]), x, y)
rope((246.25, -52.6, 5.3), (252.0, -57.4, 4.4), "flags", .5); rope((288.1, -16.2, 4.4), (295.4, -18.0, 3.8), "flags", .5); rope((288.1, -24.6, 4.4), (295.4, -26.6, 3.8), "lanterns", .5)
# ---------- roof terrace above the coffee shop: the best view of the market ----------
RX, RZ_ = 259.5, 8.2; m = M(); m.box((RX, 15.6, RZ_ - .08), (5.5, 10.6, .16), "wood_pale"); [m.box((RX, 10.6 + k * .6, RZ_ + .003), (5.5, .03, .006), "wood_dark") for k in range(17)]; [m.cyl((RX + a, y, 4.4), (RX + a, y, RZ_ - .1), .09, .09, "wood_dark", 7) for a in (-2.5, 2.5) for y in (10.9, 15.5, 20.5)]; m.obj("night_roof", "Town")
m = M(); rail(m, (RX - 2.7, 10.45), (RX + 2.7, 10.45), RZ_); rail(m, (RX - 2.7, 10.45), (RX - 2.7, 20.7), RZ_); rail(m, (RX + 2.7, 10.45), (RX + 2.7, 20.7), RZ_)
for y in (10.6, 14.5, 18.4): string(m, (RX - 2.6, y, RZ_ + 3.1), (RX + 2.6, y, RZ_ + 3.1), .35); [m.cyl((RX + a, y, RZ_), (RX + a, y, RZ_ + 3.2), .04, .04, "wood_dark", 6) for a in (-2.6, 2.6)]
m.obj("night_lights_roof", "Town"); part("cafe_table", RX + 1.75, 11.9, 0, RZ_); part("food_drinks", RX + 1.75, 11.9, 0, RZ_ + .74); part("stool_plastic", RX + 1.1, 11.5, 0, RZ_); part("pot1", RX - 2.2, 11.2, 0, RZ_); part("pot2", RX + 2.2, 14.8, 0, RZ_); part("sofa", RX - 2.0, 14.6, E_, RZ_); light(RX, 13, RZ_ + 2.8)
# ---------- places ----------
for n, x, y, z, rz in (("river", 302.6, -21.0, DZ, W_), ("pier", 303.2, -54.2, 1.0, W_), ("ghost", 294.2, -30.2, .14, W_), ("arcade", 294.2, -37.2, .14, W_), ("fortune", 293.2, -13.9, .14, W_), ("photo", 295.9, -43.6, .14, W_), ("massage", 294.0, -49.6, .14, W_), ("candy", 291.0, -21.1, .14, E_), ("eggs", 291.0, -24.7, .14, E_), ("alley", 279.5, -33.2, .14, 0), ("roof", RX, 12.2, RZ_, pi)): spot(f"spot_night_{n}", x, y, z, rz)
# ---------- rooms ----------
Y = 400
def mat_(n, c): n in MATS or mat(n, c)
for n, c in dict(night_wall="#3a2a5c", night_wall2="#241a3a", night_sky2="#1a2352", night_floor="#4a3560").items(): mat_(n, c)
def shell2(name, x, w, d, wall, floor, H=4.8):
    f = M(); f.box((0, -3.5, -.1), (w + 5, d + 7.4, .2), floor); f.obj(f"room_floor_{name}", "Rooms", (x, Y, 0)); m = M(); m.box((0, d / 2 + .1, H / 2), (w + .4, .2, H), wall); [m.box((s * (w / 2 + .1), 0, H / 2), (.2, d, H), wall) for s in (-1, 1)]; spot(f"spot_room_{name}", x, Y - .3, 0); c = M(); c.box((0, 0, H + .1), (w + .4, d + .4, .2), wall); c.obj(f"ceiling_{name}", "Rooms", (x, Y, 0)); light(x, Y - .4, H - .4); return m
def rp(k, x, y, z=0, rz=0, s=1): part(k, x, Y + y, rz, z, s)
# inside a cabin of the big wheel: the whole city of lights behind the glass
X = 480; f = M(); f.box((0, 0, -.1), (3.6, 2.6, .2), "petal_red"); f.box((0, -4, -.6), (30, 26, .2), "night_sky2"); f.obj("room_floor_cabin", "Rooms", (X, Y, 0)); m = M(); w, d, H = 3.4, 2.4, 2.7
m.box((0, d / 2, .45), (w, .12, .9), "petal_red"); m.box((0, d / 2, 2.55), (w, .12, .3), "petal_red"); [m.cyl((a, d / 2, .9), (a, d / 2, 2.45), .05, .05, "petal_white", 8) for a in (-1.65, -.56, .56, 1.65)]; m.box((0, d / 2 - .1, .93), (w, .2, .06), "gold"); [m.box((s * w / 2, 0, .45), (.12, d, .9), "petal_red") for s in (-1, 1)]; [m.box((s * w / 2, 0, 2.55), (.12, d, .3), "petal_red") for s in (-1, 1)]; [m.cyl((s * w / 2, -d / 2, 0), (s * w / 2, -d / 2, 2.7), .07, .07, "gold", 8) for s in (-1, 1)]
m.box((0, d / 2 - .38, .4), (w - .2, .5, .14), "petal_yellow"); glows(m, line(14, (-1.6, d / 2 - .09, 2.43), (1.6, d / 2 - .09, 2.43)), ["neon_gold", "neon_rose"], .05); m.box((0, 9, 2.5), (26, .1, 14), "night_sky2"); [m.ball((-9 + R2.random() * 18, 8.9, 3.2 + R2.random() * 5), (.03, .02, .03), "neon_milk", 5, 3) for _ in range(60)]; m.ball((2.9, 8.8, 5.0), (.55, .05, .55), "neon_milk", 18, 12)
for k in range(17): bx = -8 + k; h = 1.2 + 1.9 * abs(math.sin(k * 1.9)); m.box((bx, 7 + .8 * (k % 2), h / 2 - 1.2), (.85, .5, h + 1.2), ("night_wall", "night_wall2", "petal_purple")[k % 3]); [m.box((bx - .25 + .25 * a, 6.74 + .8 * (k % 2), -.6 + .36 * b), (.13, .01, .18), ("neon_amber", "neon_gold")[(a + b) % 2]) for a in range(3) for b in range(int((h + .3) / .36)) if R2.random() > .35]
[m.ball((-7 + R2.random() * 14, 5.2 + R2.random(), -.9 + R2.random() * .9), (.06, .05, .06), ("neon_gold", "neon_rose", "neon_sky", "neon_jade")[k % 4], 6, 4) for k in range(70)]; spot("spot_room_cabin", X, Y - .35, 0); m.obj("room_cabin", "Rooms", (X, Y, 0)); light(X, Y - .3, 2.3); c = M(); c.box((0, 0, H + .1), (w + .3, d + .3, .2), "petal_red"); c.obj("ceiling_cabin", "Rooms", (X, Y, 0))
# inside the ghost house
X = 520; m = shell2("ghost", X, 7, 5, "night_wall2", "night_floor"); d = 2.5
for k in range(16): m.box((-3.3 + k * .44, d - .05, 2.4), (.4, .06, 4.8), ("petal_purple", "night_wall")[k % 2], (0, .012 * math.sin(k * 3), 0))
for x, z, t in ((-1.15, 2.75, .12), (1.2, 2.85, -.15)): m.box((x, d - .12, z), (.9, .08, 1.1), "gold", (0, t, 0)); m.box((x, d - .17, z), (.74, .04, .94), "night_wall", (0, t, 0)); m.ball((x, d - .2, z + .05), (.2, .03, .26), "petal_white", 12, 8); [m.ball((x + e * .08, d - .235, z + .1), (.05, .02, .06), "neon_ruby", 7, 5) for e in (-1, 1)]; m.ball((x, d - .235, z - .08), (.06, .02, .08), "black", 7, 5)
for x, y, s in ((-1.75, 1.2, 1.3), (1.8, 1.0, 1.15), (.05, 1.9, 1.7)): m.cyl((x, y, .05), (x, y, .95 * s), .42 * s, .28 * s, "petal_white", 14); m.ball((x, y, .98 * s), (.29 * s, .27 * s, .32 * s), "petal_white", 13, 9); [m.ball((x + e * .1 * s, y - .25 * s, 1.04 * s), (.045, .03, .075), "black", 7, 5) for e in (-1, 1)]; m.ball((x, y - .26 * s, .86 * s), (.06, .03, .09), "black", 7, 5); [m.ball((x + e * .36 * s, y - .12, .68 * s), (.13, .09, .08), "petal_white", 8, 5) for e in (-1, 1)]
for a, b in ((-2.3, 1), (2.3, -1)): [line_(m, [(a, d - .2, 3.1), (a + b * 1.5 * math.cos(q), d - .2, 3.1 - 1.5 * math.sin(q))], "petal_white", .008) for q in (.1, .5, .95, 1.45)]; [line_(m, [(a + b * r * math.cos(q), d - .21, 3.1 - r * math.sin(q)) for q in (.1, .5, .95, 1.45)], "petal_white", .007) for r in (.4, .75, 1.1, 1.4)]
[(m.cyl((x, 1.7, 0), (x, 1.7, h), .05, .06, "petal_white", 8), m.ball((x, 1.7, h + .09), (.04, .04, .08), "flame", 7, 5)) for x, h in ((-1.3, .55), (-1.12, .38), (1.25, .5), (1.45, .32))]; line_(m, [(-3.4, d - .1, .1), (3.4, d - .1, .1)], "neon_jade", .04); [m.ball((-2.6 + k * 1.3, 1.2, 2.7 + .2 * (k % 2)), (.1, .08, .12), "black", 7, 5) or [flat_(m, [(-2.6 + k * 1.3, 1.2, 2.75 + .2 * (k % 2)), (-2.6 + k * 1.3 + e * .3, 1.2, 2.95 + .2 * (k % 2)), (-2.6 + k * 1.3 + e * .55, 1.2, 2.72 + .2 * (k % 2))], "black") for e in (-1, 1)] for k in range(5)]; m.obj("room_ghost", "Rooms", (X, Y, 0))
# inside the fortune teller's tent
X = 560; m = shell2("fortune", X, 6, 4.6, "petal_purple", "petal_red"); d = 2.3; [m.box((-2.85 + k * .38, d - .05, 2.4), (.2, .05, 4.8), "petal_blue") for k in range(16)]; [m.tube([(e * .5, d - .15, 3.1), (e * 1.6, d - .2, 2.5), (e * 2.4, d - .2, 1.5), (e * 2.6, d - .2, .1)], .2, "petal_pink", 1, 8) for e in (-1, 1)]; m.ball((0, d - .2, 2.6), (.42, .05, .42), "petal_yellow", 20, 14); line_(m, [(.55 * math.cos(a), d - .2, 2.6 + .55 * math.sin(a)) for a in [q * pi / 10 for q in range(21)]], "neon_gold", .02); [m.ball((-1.6 + k * .46, d - .22, 2.6 + .75 * math.sin(k * 1.5)), (.045, .03, .045), "neon_milk", 5, 4) for k in range(8) if abs(-1.6 + k * .46) > .55]
m.cyl((0, 1.2, 0), (0, 1.2, .72), .75, .65, "petal_red", 20); m.cyl((0, 1.2, .72), (0, 1.2, .76), .78, .78, "petal_yellow", 20); m.cyl((0, 1.2, .76), (0, 1.2, .86), .13, .18, "gold", 12); m.ball((0, 1.2, 1.08), (.25,) * 3, "neon_sky", 18, 12); [m.box((-.5 + k * .16, .75, .775), (.11, .17, .01), PET[k % 6], (0, 0, .1 * k - .3)) for k in range(7)]; [m.ball((x, y, .12), (.35, .35, .12), c, 12, 6) for x, y, c in ((-1.5, .6, "petal_pink"), (1.5, .6, "petal_blue"), (-1.9, 1.4, "petal_yellow"), (1.9, 1.4, "leaf_light"))]
[(m.cyl((x, .9, 2.4), (x, .9, 3.2), .007, .007, "gold", 3), m.ball((x, .9, 2.3), (.13, .13, .15), c, 9, 6)) for x, c in ((-2.1, "lantern_gold"), (-1.2, "lantern_pink"), (1.2, "lantern_blue"), (2.1, "lantern_gold"))]; m.obj("room_fortune", "Rooms", (X, Y, 0))
# inside the game hall
X = 600; m = shell2("arcade", X, 8.4, 5.2, "night_sky2", "petal_white"); d = 2.6; [m.box((-3.96 + (i % 12) * .72 + .36 * (i // 12 % 2), -2.3 + (i // 12) * .72, .004), (.36, .36, .008), "black") for i in range(84)]
for k in range(6): arcade_(m, -2.9 + k * 1.16, 1.95, 0, ("petal_red", "petal_yellow", "petal_blue", "petal_pink", "leaf_light", "petal_orange")[k], ("neon_sky", "neon_jade", "neon_rose", "neon_gold", "neon_violet", "neon_ruby")[k], 1.05)
line_(m, [(-4.1, d - .08, 2.35), (4.1, d - .08, 2.35)], "neon_rose", .035); line_(m, [(-4.1, d - .08, 3.0), (4.1, d - .08, 3.0)], "neon_sky", .035); [line_(m, [(-3.6 + k * .8, d - .08, 2.5), (-3.3 + k * .8, d - .08, 2.68), (-3.6 + k * .8, d - .08, 2.86)], ("neon_gold", "neon_jade")[k % 2], .03) for k in range(10)]; m.obj("room_arcade", "Rooms", (X, Y, 0)); rp("claw_machine", X - 3.55, .5, 0, .5); rp("claw_machine", X + 3.55, .5, 0, -.5)
# behind the stage: mirrors with lamps, costumes, flowers
X = 640; m = shell2("backstage", X, 7.4, 5, "petal_orange", "wood_pale"); d = 2.5; m.box((0, 2.15, .78), (4.6, .6, .07), "petal_white"); [m.box((a, 2.15, .38), (.07, .5, .76), "petal_white") for a in (-2.2, -.75, .75, 2.2)]
for x in (-1.5, 0, 1.5): m.box((x, d - .07, 1.6), (1.1, .08, 1.3), "gold"); m.box((x, d - .12, 1.6), (.92, .03, 1.12), "metal"); [m.ball((x + a * .5, d - .16, 1.05 + b * .27), (.055,) * 3, "lamp", 7, 5) for a in (-1, 1) for b in range(5)]; [m.ball((x + b * .25, d - .16, 2.2), (.055,) * 3, "lamp", 7, 5) for b in (-1, 0, 1)]; [m.cyl((x - .3 + k * .14, 2.05, .82), (x - .3 + k * .14, 2.05, .95 + .04 * (k % 2)), .035, .03, PET[k], 7) for k in range(5)]
for e in (-1, 1): m.cyl((e * 2.5, 1.3, 1.95), (e * 3.5, 1.3, 1.95), .02, .02, "metal", 6); [m.cyl((e * a, 1.3, 0), (e * a, 1.3, 1.95), .02, .02, "metal", 6) for a in (2.5, 3.5)]; [(m.box((e * (2.62 + k * .15), 1.3, 1.4), (.07, .42, .95), ("petal_red", "petal_yellow", "petal_pink", "petal_purple", "petal_blue", "leaf_light")[k]), m.ball((e * (2.62 + k * .15), 1.08, 1.55), (.03,) * 3, "gold", 5, 4)) for k in range(6)]
[m.tube([(e * 2.0, d - .25, 4.7), (e * 1.9, d - .3, 3.4), (e * 2.15, d - .25, 2.2), (e * 2.1, d - .25, .1)], .26, "petal_red", 1, 9) for e in (-1, 1)]; [m.ball((e * 2.1, d - .45, 2.2), (.2, .15, .08), "gold", 9, 6) for e in (-1, 1)]; [flat_(m, [(-1.9 + k * .63, d - .2, 4.7), (-1.27 + k * .63, d - .2, 4.7), (-1.58 + k * .63, d - .22, 4.1)], ("petal_red", "petal_yellow")[k % 2]) for k in range(6)]
for k, (x, c) in enumerate(((-.95, "petal_yellow"), (0, "petal_white"), (.95, "petal_pink"))): m.ball((x, d - .1, 3.15), (.27, .1, .34), c, 14, 9); [m.ball((x + e * .1, d - .2, 3.22), (.045, .02, .03), "black", 6, 4) for e in (-1, 1)]; m.ball((x, d - .2, 3.0), (.08, .02, .035), "petal_red", 7, 4); m.cyl((x, d - .1, 3.42), (x, d - .1, 3.85), .2, .02, "gold", 8); [m.ball((x + e * .28, d - .12, 3.2), (.05, .05, .09), "gold", 6, 5) for e in (-1, 1)]
m.obj("room_backstage", "Rooms", (X, Y, 0)); rp("bouquet", X - .75, 2.1, .82); rp("bouquet", X + .8, 2.1, .82); rp("mic_stand", X - 2.1, .9); rp("crates", X + 2.3, .5); [rp("stool_plastic", X + a, 1.55) for a in (-1.5, 0, 1.5)]
for d_ in [d_ for d_ in bpy.data.meshes if d_.users == 0 and not d_.name.startswith("decor_")]: bpy.data.meshes.remove(d_)
NEW = "night_ghosthouse night_arcadefront arcade_machine claw_machine night_tent night_wings night_massage night_pavilion cart_candy cart_eggs cart_coconut cart_popcorn alley_wall alley_things float_lamp night_lightbox night_arrows".split(); print("NIGHT2", n_[0] - 1900, c_, [(k, len(KIND[k].polygons)) for k in NEW], "never used", [k for k in NEW if KIND[k].users == 0])
