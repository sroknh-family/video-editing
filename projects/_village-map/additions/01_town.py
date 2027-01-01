"""The town on the east side of the river: shops, university, hospital, rented rooms, night market,
wedding tent, park, football field, bus station, petrol station and the riverside walk.
Run once with add_to_village.py. x = east, y = north, in metres."""
E, Wt, N = -pi / 2, pi / 2, pi            # a front that faces west, east, north. 0 faces south
for n, c in dict(asphalt="#5d5a66", paint_white="#f3efe4", kerb="#c9c2b6", glass="#9fd4e6", lawn="#5fae4a", shop_white="#f7f1e4", shop_peach="#f3c29b", shop_mint="#a9d8c0", shop_sky="#a8cdea", shop_rose="#eba9b4", shop_lemon="#f6dc8a", shop_grey="#c3c4cc", dark="#3a3444", purple="#8a5cc4", teal="#2fa39a", rubber="#2b2731", gold_cloth="#f2bb45", pink_cloth="#f597b8", brick="#c2694a", tower_a="#8fa9c9", tower_b="#b7a7c9").items(): mat(n, c)
mat("tile_grey", "#cfc9c0", B_tiles("#cfc9c0"), 2.4); mat("tile_red", "#c9785a", B_tiles("#c9785a"), 2.0)
MATS["pink_cloth"].use_backface_culling = MATS["gold_cloth"].use_backface_culling = False

# ---------- ground ----------
old = get("hills"); bpy.data.objects.remove(old); g = M()
for x in range(150, 430, 20):
    for y in range(-150, 150, 20): g.add([(x, y, 0), (x + 20, y, 0), (x + 20, y + 20, 0), (x, y + 20, 0)], [(0, 1, 2, 3)], "grass")
g.obj("ground_town", "Ground"); g = M(); g.add([(-900, -900, -2.4), (1100, -900, -2.4), (1100, 900, -2.4), (-900, 900, -2.4)], [(0, 1, 2, 3)], "hill"); g.obj("ground_far", "Ground")
h = M(); ring = [(x, s * 168) for x in range(-170, 441, 27) for s in (-1, 1)] + [(x, y) for y in range(-150, 151, 27) for x in (-172, 446)]
for x, y in ring: h.ball((x + R.uniform(-6, 6), y + R.uniform(-4, 8) * (1 if y > 0 else -1), -5), (R.uniform(22, 34), R.uniform(22, 32), R.uniform(12, 25)), R.choice(["hill", "hill_far"]), 14, 8)
h.obj("hills", "Ground")
for o in [o for o in bpy.data.objects if o.name.startswith(("tree_", "palm_", "banana_", "bush_")) and ((52 < o.location.x < 84 and o.location.y < -52) or o.location.x > 91)]: bpy.data.objects.remove(o)

def street(name, a, b, w=9, line=True):
    """A straight paved street with kerbs and a dashed line."""
    hor = a[1] == b[1]; L = math.dist(a, b); cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; z = .05 if hor else .06; m = M()
    q = lambda l, v: (l, v) if hor else (v, l)
    def slab(u0, u1, v0, v1, zz, mm): m.add([(*q(u0, v0), zz), (*q(u1, v0), zz), (*q(u1, v1), zz), (*q(u0, v1), zz)], [(0, 1, 2, 3) if hor else (3, 2, 1, 0)], mm)
    slab(-L / 2, L / 2, -w / 2, w / 2, 0, "asphalt")
    if line: [slab(-L / 2 + 2 + i * 5, -L / 2 + 4.4 + i * 5, -.08, .08, .012, "paint_white") for i in range(int((L - 3) / 5))]
    m.obj(name, "Roads", (cx, cy, z))
def pavement(name, x0, y0, x1, y1, m="tile_grey"): p = M(); p.box(((x0 + x1) / 2, (y0 + y1) / 2, .07), (x1 - x0, y1 - y0, .14), m); p.box(((x0 + x1) / 2, (y0 + y1) / 2, .05), (x1 - x0 + .3, y1 - y0 + .3, .12), "kerb"); p.obj(name, "Roads")
def zebra(name, x, y, hor): z = M(); [z.add([(a - .25, -2, 0), (a + .25, -2, 0), (a + .25, 2, 0), (a - .25, 2, 0)], [(0, 1, 2, 3)], "paint_white") for a in [-3.6 + i * .9 for i in range(9)]]; z.obj(name, "Roads", (x, y, .085), 0 if hor else pi / 2)
street("street_main", (106, 0), (300, 0), 10); street("street_west", (160, -112), (160, 112), 8); street("street_east", (232, -112), (232, 112), 8); street("street_south", (84, -104), (236, -104), 8); street("street_north", (110, 104), (300, 104), 8)
# blocks between the streets, paved round the edge
for n, x0, x1, y0, y1 in [("nw", 112, 155, 6, 99), ("n", 165, 227, 6, 99), ("ne", 237, 292, 6, 99), ("sw", 112, 155, -99, -6), ("s", 165, 227, -99, -6), ("se", 237, 292, -99, -6)]:
    for i, (a, b, c, d) in enumerate([(x0, y0, x1, y0 + 4), (x0, y1 - 4, x1, y1), (x0, y0 + 4, x0 + 4, y1 - 4), (x1 - 4, y0 + 4, x1, y1 - 4)]): pavement(f"pave_{n}_{i + 1}", a, b, c, d)
for i, (x, y, hv) in enumerate([(160, 8, False), (160, -8, False), (153, 0, True), (167, 0, True), (232, 8, False), (232, -8, False), (225, 0, True), (239, 0, True), (196, 0, True)]): zebra(f"zebra_{i + 1}", x, y, not hv)

# ---------- shop houses ----------
WARES = ["red", "orange", "leaf_light", "blue", "pink", "teal", "skin_banana", "purple"]
def shop_goods(m, kind, w, y0, z):
    """Things inside an open shop. y0 is the front edge, the shop goes back (+y) 4.5 m."""
    if kind in ("mart", "phone", "pharmacy", "clothes", "books"):
        for lv in range(4):
            m.box((0, y0 + 4.1, z + .45 + lv * .55), (w - .7, .4, .06), "wood_pale")
            for i in range(int((w - 1) / .34)):
                x = -w / 2 + .6 + i * .34; c = {"pharmacy": ["white", "teal", "blue"], "phone": ["dark", "blue", "white"]}.get(kind, WARES)[(i * 3 + lv * 5) % (3 if kind in ("pharmacy", "phone") else 8)]
                m.box((x, y0 + 4.05, z + .62 + lv * .55), (.24, .26, [.3, .24, .36][(i + lv) % 3]), c)
        m.box((.5, y0 + 1.5, z + .5), (w - 2.2, .6, 1.0), "glass" if kind == "phone" else "wood_pale"); m.box((.5, y0 + 1.5, z + 1.03), (w - 2.1, .7, .06), "white")
        for i in range(6): m.box((-.9 + i * .5, y0 + 1.45, z + 1.1), (.2, .3, .05 if kind == "phone" else .16), WARES[i])
        if kind == "clothes":
            for i in range(6): m.box((-w / 2 + .4, y0 + .7 + i * .45, z + 1.5), (.12, .36, .8), WARES[i]); 
            m.cyl((-w / 2 + .4, y0 + .4, z + 2), (-w / 2 + .4, y0 + 3.4, z + 2), .03, .03, "metal", 6)
    elif kind in ("noodle", "coffee", "tea"):
        m.box((-w / 2 + 1.2, y0 + .6, z + .5), (1.7, .7, 1.0), "metal"); [m.cyl((-w / 2 + .8 + i * .8, y0 + .6, z + 1), (-w / 2 + .8 + i * .8, y0 + .6, z + 1.45), .28, .3, "metal", 12) for i in range(2)]
        for i in range(2):
            x, y = .3 + (i % 2) * 1.2 * (w / 5), y0 + 1.6 + i * 1.5; m.box((x, y, z + .7), (1.0, .7, .05), "metal"); [m.cyl((x + a, y, z), (x + a, y, z + .7), .03, .03, "metal", 6) for a in (-.4, .4)]; [m.box((x + a, y, z + .42), (.32, .32, .06), "red" if i else "blue") for a in (-.8, .8)]
    elif kind == "barber":
        for i in range(2): x = -1 + i * 2; m.box((x, y0 + 3.2, z + .55), (.7, .7, .16), "red"); m.box((x, y0 + 3.5, z + 1.0), (.7, .12, .8), "red"); m.cyl((x, y0 + 3.2, z), (x, y0 + 3.2, z + .5), .12, .1, "metal", 8); m.box((x, y0 + 4.3, z + 1.7), (1.1, .06, 1.2), "glass")
        [m.cyl((w / 2 - .25, y0 - .1, z + 1.3 + i * .15), (w / 2 - .25, y0 - .1, z + 1.45 + i * .15), .11, .11, ["red", "white", "blue"][i % 3], 10) for i in range(6)]
    elif kind == "repair":
        for i in range(3): m.cyl((-1.5 + i * .5, y0 + 1, z + .3), (-1.5 + i * .5, y0 + 1.16, z + .3), .3, .3, "rubber", 14)
        m.box((1, y0 + 3.6, z + 1.2), (2.4, .1, 1.6), "wood_pale"); [m.box((.1 + i * .3, y0 + 3.5, z + 1.2 + .3 * (i % 2)), (.07, .05, .45), "metal") for i in range(7)]; m.box((1.3, y0 + 2.6, z + .4), (1.2, .6, .8), "red")
def shophouse(name, x, y, rz, wall, floors=3, kind="mart", w=5.4, cloth="cloth_red"):
    """Phnom Penh shop house: open shop below, balconies above. Front faces its own -y side."""
    m = M(); d = 11; H = 3.5; f = -d / 2; z = .15; m.box((0, 0, .08), (w, d, .16), "concrete")
    for s in (-1, 1): m.box((s * (w / 2 - .1), 0, H / 2), (.2, d, H), wall)
    m.box((0, d / 2 - .1, H / 2), (w, .2, H), wall); m.box((0, f + 4.6, H / 2), (w, .15, H), "shop_white"); m.box((0, 0, H), (w, d, .24), "concrete")
    shop_goods(m, kind, w, f, z); m.box((0, f + .2, H - .35), (w - .4, .3, .5), "metal")
    n = 7
    for i in range(n): a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; m.add([(a, f - 1.5, H - .75), (b, f - 1.5, H - .75), (b, f, H - .25), (a, f, H - .25)], [(0, 1, 2, 3), (3, 2, 1, 0)], cloth if i % 2 else "cloth_white")
    for k in range(1, floors):
        b = H * k + .12; m.box((0, .6, b + H / 2), (w, d - 1.2, H - .1), wall); m.box((0, f + .6, b - .02), (w + .1, 1.4, .18), "white")
        for j in range(int(w / .3)): m.box((-w / 2 + .2 + j * .3, f + .02, b + .48), (.06, .06, .85), "white")
        m.box((0, f + .02, b + .93), (w, .1, .09), "wood_dark" if k % 2 else "white")
        m.box((-w * .2, f + 1.17, b + 1.15), (1.0, .1, 2.1), "wood_blue" if k % 2 else "wood_teal"); m.box((w * .2, f + 1.17, b + 1.45), (1.5, .1, 1.3), "white"); m.box((w * .2, f + 1.12, b + 1.45), (1.3, .1, 1.1), "window"); m.box((w * .2, f + 1.07, b + 1.45), (.06, .06, 1.1), "white")
        if (k + len(name)) % 2: m.box((w * .4, f + 1.0, b + 2.6), (.75, .4, .5), "white"); m.cyl((w * .4, f + .79, b + 2.6), (w * .4, f + .8, b + 2.6), .18, .18, "dark", 10)
        else: [m.ball((-w / 2 + .5 + i * .5, f + .3, b + .28), (.2, .2, .28), "leaf_b" if i % 2 else "leaf_a", 7, 5) for i in range(3)]
        for s in (-1, 1): m.box((s * (w / 2 - .05), f + .62, b + H / 2), (.14, .9, H - .1), wall); m.box((s * w / 2, 1, b + 1.5), (.06, 1.2, 1.1), "window")
    t = H * floors; m.box((0, .5, t + .1), (w + .2, d - .8, .2), "white"); m.box((0, f + 1.1, t + .55), (w, .16, .8), wall); m.box((0, f + 1.08, t + 1.0), (w + .2, .3, .14), "white"); m.cyl((w * .2, 2, t + .2), (w * .2, 2, t + 1.9), .6, .6, "metal", 14)
    m.obj(name, "Town", (x, y, 0), rz); q = Euler((0, 0, rz)).to_matrix(); P = lambda a, b: (x + (q @ Vector((a, b, 0))).x, y + (q @ Vector((a, b, 0))).y)
    sign("sign_" + name, "Town", w - .5, .95, (*P(0, f - .05), H + .62), rz, "blue"); spot("spot_" + name, *P(0, f - 3.2), .14, rz); lamp(*P(0, f + 1.8), H - .6)
def row(prefix, x, y, rz, kinds, step=5.5):
    walls = ["shop_lemon", "shop_mint", "shop_peach", "shop_sky", "shop_white", "shop_rose", "shop_grey"]; cl = ["cloth_red", "cloth_blue", "leaf", "gold_cloth"]
    dx, dy = math.cos(rz), math.sin(rz)
    for i, (k, n) in enumerate(kinds): shophouse(f"{prefix}_{k}" + (f"_{n}" if n > 1 else ""), x + dx * step * i, y + dy * step * i, rz, walls[(i * 3 + len(prefix)) % 7], [3, 4, 3, 2, 4][(i + n) % 5], k, step - .05, cl[(i + n) % 4])
row("shop", 119.5, 16, 0, [("mart", 1), ("phone", 1), ("barber", 1), ("noodle", 1), ("clothes", 1), ("pharmacy", 1)])
row("shop", 150.5, -16, N, [("tea", 1), ("books", 1), ("repair", 1), ("mart", 2)])
row("shop", 243, 16, 0, [("noodle", 2), ("phone", 2), ("clothes", 2), ("coffee", 1), ("mart", 3), ("barber", 2), ("repair", 2), ("pharmacy", 2)])

# ---------- big buildings ----------
def cafe():
    m = M(); w, d, H = 13, 9, 4; m.box((0, 0, .1), (w + 3, d + 8, .2), "tile_red"); m.box((0, d / 2, H / 2), (w, .2, H), "brick"); [m.box((s * w / 2, 1.5, H / 2), (.2, d - 3, H), "brick") for s in (-1, 1)]
    for i in range(6): x = -w / 2 + i * w / 5; m.box((x, -d / 2, H / 2), (.14, .14, H), "dark")
    for i in (0, 1, 3, 4): m.box((-w / 2 + (i + .5) * w / 5, -d / 2, .5), (w / 5 - .14, .08, .7), "dark"); m.box((-w / 2 + (i + .5) * w / 5, -d / 2, 3.1), (w / 5 - .14, .05, .08), "dark")
    m.box((0, 0, H + .15), (w + 1.6, d + 1.6, .35), "dark"); m.box((0, -d / 2 - .7, H + .55), (w + 1.6, .2, .9), "wood_dark")
    m.box((0, d / 2 - 1.8, .65), (7, .8, 1.1), "wood_pale"); m.box((0, d / 2 - 1.8, 1.24), (7.2, 1, .08), "white"); m.box((-2, d / 2 - 1.8, 1.55), (.9, .6, .55), "metal"); [m.cyl((.6 + i * .3, d / 2 - 1.9, 1.28), (.6 + i * .3, d / 2 - 1.9, 1.55), .08, .1, "white", 9) for i in range(6)]
    for i in range(3): m.box((-3.2 + i * 3.2, d / 2 - .15, 2.7), (2.7, .08, 1.3), "dark"); [m.box((-3.2 + i * 3.2, d / 2 - .21, 3.0 - j * .25), (1.8 - .3 * (j % 2), .04, .06), "white") for j in range(4)]
    for i, x in enumerate((-4.4, 4.4)): m.cyl((x, -.8, .2), (x, -.8, .9), .05, .05, "dark", 6); m.cyl((x, -.8, .9), (x, -.8, .96), .6, .6, "wood_pale", 16); [m.box((x + a, -.8, .5), (.5, .5, .12), "teal") for a in (-1, 1)]; [m.box((x + a * 1.25, -.8, .85), (.08, .5, .7), "teal") for a in (-1, 1)]
    for x in (-5, 0, 5): u = -d / 2 - 2.6; [m.cyl((x, u, 0), (x, u, 2.7), .05, .05, "white", 6)]; [m.add([(x, u, 3.0), (x + 1.5 * math.cos(k * pi / 4), u + 1.5 * math.sin(k * pi / 4), 2.5), (x + 1.5 * math.cos((k + 1) * pi / 4), u + 1.5 * math.sin((k + 1) * pi / 4), 2.5)], [(0, 1, 2), (2, 1, 0)], "cloth_white" if k % 2 else "leaf") for k in range(8)]; m.cyl((x, u, .9), (x, u, .95), .5, .5, "wood_pale", 14)
    m.obj("cafe_town", "Town", (121, -17, 0), N); sign("sign_cafe_town", "Town", 5, .8, (121, -11.65, 4.55), N, "red"); spot("spot_cafe_town", 121, -9.2, .2, N); spot("spot_cafe_terrace", 118.6, -10, .2, N)
    for i, x in enumerate((116, 121, 126)): [B_chair(f"cafe_chair_{i * 2 + j + 1}", x + a, -9.9, "teal") for j, a in enumerate((-.95, .95))]
    lamp(121, -16, 3.3); lamp(117, -14, 3.3); lamp(125, -14, 3.3)
def B_chair(name, x, y, c, z=.2): m = M(); m.box((0, 0, .44), (.42, .42, .06), c); m.box((0, .2, .75), (.42, .05, .5), c); [m.cyl((a, b, 0), (a, b, .43), .025, .025, "dark", 5) for a in (-.17, .17) for b in (-.17, .17)]; m.obj(name, "Movable", (x, y, z))
cafe()
def university():
    m = M(); W, D, F = 46, 13, 3; m.box((0, 0, .3), (W + 3, D + 5, .6), "concrete"); H = 3.9
    m.box((0, 1, .6 + F * H / 2), (W, D - 2, F * H), "shop_lemon")
    for k in range(F):
        b = .6 + k * H; m.box((0, -D / 2 - .2, b + H - .12), (W + .6, 3, .24), "white")
        for i in range(14):
            x = -W / 2 + 1.7 + i * (W - 3.4) / 13
            if abs(x) < 4: continue
            m.box((x, -D / 2 + .44, b + 1.9), (1.7, .12, 1.7), "white"); m.box((x, -D / 2 + .38, b + 1.9), (1.45, .1, 1.45), "window"); m.box((x, -D / 2 + .32, b + 1.9), (.07, .05, 1.45), "blue")
        for i in range(13):
            x = -W / 2 + i * W / 12
            if abs(x) > 4.2: m.cyl((x, -D / 2 - 1.4, b), (x, -D / 2 - 1.4, b + H - .2), .2, .2, "white", 10)
        if k: [m.box((s * (W / 4 + 2), -D / 2 - 1.5, b + .5), (W / 2 - 4.4, .1, .9), "white") for s in (-1, 1)]
    m.box((0, -D / 2 - .6, .6 + F * H / 2), (8.6, 4.4, F * H), "shop_white")
    for x in (-3.8, -1.9, 1.9, 3.8): m.cyl((x, -D / 2 - 4.2, .6), (x, -D / 2 - 4.2, .6 + 2 * H), .34, .3, "cream", 14); m.cyl((x, -D / 2 - 4.2, 2 * H + .1), (x, -D / 2 - 4.2, 2 * H + .6), .3, .5, "gold", 14)
    m.box((0, -D / 2 - 3.6, .9 + 2 * H), (9.4, 3.2, .6), "red"); m.box((0, -D / 2 - 2.86, 2.2), (3, .1, 3.2), "wood_dark"); m.box((0, -D / 2 - 2.9, 2.2), (.08, .1, 3.2), "gold"); m.box((0, -D / 2 - 2.86, .6 + H + 2), (5, .1, 2), "window")
    for i in range(4): m.box((0, -D / 2 - 5.2 - i * .45, .48 - i * .14), (9.4 + i * .3, .5, .2 + .02), "concrete")
    m.roof(12, 9, 4, .6 + F * H, "roof_gold", "leaf_gold", .42, .16, y=-D / 2 + .5, trim="roof_green"); [horn(m, (0, -D / 2 + .5 + e * 4.4, .6 + F * H + 3.9), e, 1.7) for e in (-1, 1)]
    m.T = Matrix.Translation((0, 1, 0)) @ Matrix.Rotation(pi / 2, 4, "Z"); m.roof(D + 1, W + 2, 3.2, .6 + F * H, "roof_tile", "shop_lemon", .45, trim="white"); m.T = Matrix()
    m.cyl((0, -D / 2 + .5, .6 + F * H + 4), (0, -D / 2 + .5, .6 + F * H + 8.5), .5, .03, "gold", 12)
    m.obj("university", "Town", (196, 62, 0)); sign("sign_university", "Town", 8, 1.1, (196, 62 - 6.5 - 5.25, .6 + 2 * 3.9 + .45), 0, "blue")
    yard("yard_university", 196, 32, 56, 42, "tile_red", .05); g = M()
    for s in (-1, 1): g.box((s * 5, 0, 1.9), (1.1, 1.1, 3.8), "shop_lemon"); g.box((s * 5, 0, 3.9), (1.4, 1.4, .25), "gold"); g.box((s * 16, 0, .75), (20, .3, 1.3), "cream"); [g.cyl((s * (7 + i * 1.5), 0, 1.3), (s * (7 + i * 1.5), 0, 2.1), .05, .05, "dark", 6) for i in range(13)]
    g.box((0, 0, 4.5), (12.5, .8, 1.3), "red"); g.obj("university_gate", "Town", (196, 11.5, 0)); sign("sign_university_gate", "Town", 9.5, 1.0, (196, 11.03, 4.5), 0, "blue")
    spot("spot_university_gate", 196, 8.2, .14); spot("spot_university_yard", 196, 34, .1); spot("spot_university_steps", 196, 46, .1)
    for i, (x, y) in enumerate([(182, 24), (210, 24), (176, 38), (216, 38)]): b = M(); b.box((0, 0, .46), (2.6, .7, .1), "wood_pale"); [b.box((a, 0, .22), (.16, .6, .44), "stone") for a in (-1, 1)]; b.obj(f"uni_bench_{i + 1}", "Props", (x, y, 0))
    [lamp(x, 44.5, 4.6) for x in (188, 204)]
def block(name, x, y, rz, w, d, floors, wall, trim="white", win="window", H=3.6, coll="Town"):
    m = M(); m.box((0, 0, .2), (w + 2, d + 2, .4), "concrete"); m.box((0, 0, .4 + floors * H / 2), (w, d, floors * H), wall)
    for k in range(floors):
        b = .4 + k * H; m.box((0, 0, b + H), (w + .5, d + .5, .2), trim); n = max(2, int(w / 2.6)); r = max(2, int(d / 2.8))
        for i in range(n):
            px = -w / 2 + (i + .5) * w / n
            for s in (-1, 1):
                if k == 0 and s < 0 and abs(px) < 2.4: continue
                m.box((px, s * (d / 2 + .03), b + 1.9), (1.7, .1, 1.7), trim); m.box((px, s * (d / 2 + .07), b + 1.9), (1.45, .1, 1.45), win)
        for i in range(r): [m.box((s * (w / 2 + .05), -d / 2 + (i + .5) * d / r, b + 1.9), (.1, 1.45, 1.45), win) for s in (-1, 1)]
    t = .4 + floors * H; m.box((0, 0, t + .5), (w + .3, .2, .1), trim); [m.box((0, s * d / 2, t + .5), (w + .4, .2, .9), wall) for s in (-1, 1)]; [m.box((s * w / 2, 0, t + .5), (.2, d, .9), wall) for s in (-1, 1)]; return m
def hospital():
    m = block("hospital", 0, 0, 0, 34, 14, 4, "white", "shop_sky"); f = -7; m.box((0, f - 2.6, 3.9), (10, 5.4, .35), "teal"); [m.cyl((x, f - 4.8, 0), (x, f - 4.8, 3.8), .16, .16, "white", 10) for x in (-4.4, 4.4)]
    m.box((0, f - .1, 1.9), (4.2, .2, 3), "glass"); [m.box((x, f - .22, 1.9), (.1, .1, 3), "metal") for x in (-2.1, 0, 2.1)]; z = 16.3; m.box((0, f, z), (4, .5, 4), "white"); m.box((0, f - .3, z), (2.9, .12, .9), "teal"); m.box((0, f - .3, z), (.9, .12, 2.9), "teal")
    m.obj("hospital", "Town", (264, 72, 0)); sign("sign_hospital", "Town", 7.5, 1.0, (264, 72 - 12.45, 4.5), 0, "blue"); yard("yard_hospital", 264, 50, 44, 26, "tile_grey", .05); spot("spot_hospital", 264, 56.4, .1)
    [lamp(x, 61, 3.4) for x in (261, 267)]
    for i, x in enumerate((255, 273)): b = M(); b.box((0, 0, .46), (2.6, .6, .08), "wood_pale"); b.box((0, .3, .85), (2.6, .07, .5), "wood_pale"); [b.box((a, 0, .22), (.1, .5, .44), "dark") for a in (-1, 1)]; b.obj(f"hospital_bench_{i + 1}", "Props", (x, 57.5, 0))
def rooms_for_rent():
    """Two floors of rented rooms with an outside corridor, for stories about looking for a room."""
    m = M(); n, rw, d, H = 7, 4.2, 6, 3.3; W = n * rw; f = -d / 2; m.box((0, -.6, .1), (W + 1, d + 3, .2), "concrete"); m.box((0, -.9, H + .2), (W + .4, d + 1.9, .2), "concrete")
    for k in (0, 1):
        b = .2 + k * (H + .1); m.box((0, 0, b + H / 2), (W, d, H), "shop_mint" if k else "shop_lemon")
        for i in range(n):
            x = -W / 2 + (i + .5) * rw; m.box((x - .8, f - .05, b + 1.1), (1.1, .12, 2.2), "white"); m.box((x - .8, f - .1, b + 1.08), (.92, .1, 2.05), "wood_blue" if (i + k) % 2 else "wood_teal"); m.ball((x - .45, f - .18, b + 1.05), (.05, .05, .05), "gold", 6, 5)
            m.box((x + .85, f - .05, b + 1.6), (1.3, .12, 1.1), "white"); m.box((x + .85, f - .1, b + 1.6), (1.1, .1, .9), "window"); [m.box((x + .5 + q * .23, f - .16, b + 1.6), (.03, .03, .9), "dark") for q in range(4)]
            if k: m.box((x + .9, f - .25, b + .22), (.5, .3, .3), "clay"); [m.ball((x + .75 + q * .15, f - .25, b + .5), (.16, .16, .22), "leaf_a", 7, 5) for q in range(3)]
        for i in range(n + 1): m.box((-W / 2 + i * rw, f - 1.7, b + H / 2), (.16, .16, H), "white")
    b = H + .3
    for i in range(int(W / .35)): m.box((-W / 2 + .2 + i * .35, f - 1.75, b + .5), (.05, .05, .9), "white")
    m.box((0, f - 1.75, b + .98), (W, .1, .08), "wood_dark")
    for i in range(12): m.box((W / 2 + 1.1, f - 1.3 - 3.6 + i * .32, (i + 1) * (H + .2) / 12.4), (1.5, .36, .1), "concrete")
    m.box((0, -.6, 2 * H + .55), (W + 1.4, d + 3.4, .25), "tin_red")
    for i, c in enumerate(["cloth_red", "cloth_white", "cloth_blue", "pink_cloth", "gold_cloth"]): x = -6 + i * 1.1; m.add([(x, f - 1.9, b + .95), (x + .8, f - 1.9, b + .95), (x + .8, f - 1.92, b - .15), (x, f - 1.92, b - .15)], [(0, 1, 2, 3), (3, 2, 1, 0)], c)
    m.obj("rooms_for_rent", "Town", (134, 50, 0)); sign("sign_rooms", "Town", 5.4, .9, (134, 50 - 4.95, 3.55), 0, "red"); yard("yard_rooms", 134, 38, 34, 16, "tile_grey", .05); spot("spot_rooms_for_rent", 134, 42.2, .1); spot("spot_rooms_corridor", 130, 50 - 3.9, 3.7)
    [lamp(x, 46.4, 2.9) for x in (126, 134, 142)]
university(); hospital(); rooms_for_rent()
for i, (x, y, w, d, f, c) in enumerate([(134, 82, 26, 12, 6, "shop_peach"), (190, 88, 24, 9, 4, "shop_grey"), (134, -84, 24, 12, 5, "shop_sky"), (284, -60, 10, 18, 5, "shop_rose")]): block("", 0, 0, 0, w, d, f, c).obj(f"apartment_{i + 1}", "Town", (x, y, 0))
# tall towers far away, so the town looks like a city
for i, (x, y, w, f, c) in enumerate([(322, 46, 18, 17, "tower_a"), (348, 14, 20, 24, "tower_b"), (330, -30, 16, 14, "tower_a"), (366, 52, 22, 20, "tower_a"), (372, -22, 20, 28, "tower_b"), (344, -72, 18, 16, "tower_a"), (392, 20, 24, 32, "tower_a"), (320, 88, 18, 12, "tower_b"), (386, -70, 20, 19, "tower_b")]):
    m = M(); H = 3.4 * f; m.box((0, 0, H / 2), (w, w * .8, H), c); [m.box((0, 0, 1.9 + k * 3.4), (w + .15, w * .8 + .15, 1.5), "window") for k in range(f)]; m.box((0, 0, H + 1), (w * .5, w * .4, 2), c); m.cyl((0, 0, H), (0, 0, H + 9), .2, .05, "metal", 6); m.obj(f"tower_{i + 1}", "Town", (x, y, 0), .2 * i)

# ---------- night market, wedding, park, sport, transport ----------
def night_market():
    pavement("night_market_floor", 241.5, -46, 275, -13, "tile_red"); ks = ["noodle", "fruit", "drinks", "cakes", "clothes", "fish"]; cl = [("cloth_red", "blue"), ("gold_cloth", "yellow"), ("leaf", "teal"), ("pink_cloth", "green"), ("cloth_blue", "pale")]
    for i in range(6): stall(f"night_stall_{i + 1}", 246 + i * 5, -16, 0, ks[i], cl[i % 5], "Town"); stall(f"night_stall_{i + 7}", 246 + i * 5, -43, N, ks[(i + 3) % 6], cl[(i + 2) % 5], "Town")
    for i, (x, y) in enumerate([(248, -27), (254, -32), (260, -27), (266, -32), (272, -27)]): table(f"night_table_{i + 1}", x, y, "Town")
    s = M()
    for i in range(6):
        x = 244 + i * 6; [s.cyl((x, y, .1), (x, y, 5.2), .07, .06, "wood_dark", 7) for y in (-19.5, -39.5)]; s.tube([(x, -19.5, 5.1), (x, -29.5, 4.3), (x, -39.5, 5.1)], .02, "black", 1, 4); [s.ball((x, -19.5 - 20 * t, 4.95 - 3.1 * t * (1 - t)), (.1, .1, .13), "lamp", 7, 5) for t in [q / 10 for q in range(1, 10)]]
    s.obj("night_lights", "Town"); [spot(f"lamp_{900 + i}", 250 + (i % 3) * 9, -25 - 9 * (i // 3), 4.2, coll="Lamps") for i in range(6)]
    a = M(); [a.box((s * 3.6, 0, 2.3), (.4, .4, 4.6), "red") for s in (-1, 1)]; a.box((0, 0, 4.7), (8.4, .4, .4), "gold"); a.obj("night_market_arch", "Town", (258, -11.6, 0)); sign("sign_night_market", "Town", 6.6, 1.1, (258, -11.35, 4.0), N, "red")
    spot("spot_night_market", 257, -28.6, .14); spot("spot_night_market_gate", 258, -8.6, .14)
def wedding():
    m = M(); L, W = 22, 10; yard("yard_wedding", 134, -46, 30, 30, "yard", .05)
    for i in range(6): y = -L / 2 + i * L / 5; [m.cyl((s * W / 2, y, 0), (s * W / 2, y, 3.2), .09, .09, "gold", 8) for s in (-1, 1)]
    for i in range(20):
        a, b = -L / 2 + L * i / 20, -L / 2 + L * (i + 1) / 20; c = ["pink_cloth", "cloth_white", "gold_cloth", "cloth_white"][i % 4]
        for s in (-1, 1): m.add([(0, a, 5), (0, b, 5), (s * W / 2, b, 3.2), (s * W / 2, a, 3.2)], [(0, 1, 2, 3), (3, 2, 1, 0)], c); m.add([(s * W / 2, a, 3.2), (s * W / 2, b, 3.2), (s * W / 2, (a + b) / 2, 2.75)], [(0, 1, 2), (2, 1, 0)], c)
    for s in (-1, 1): m.box((s * 2.2, -L / 2 - 2.5, 1.9), (.5, .5, 3.8), "gold"); [m.ball((s * 2.2, -L / 2 - 2.8, .6 + k * .5), (.34, .34, .3), ["pink", "white", "red"][k % 3], 8, 6) for k in range(7)]
    m.tube([(-2.2, -L / 2 - 2.5, 3.7), (-1.2, -L / 2 - 2.5, 4.5), (0, -L / 2 - 2.5, 4.8), (1.2, -L / 2 - 2.5, 4.5), (2.2, -L / 2 - 2.5, 3.7)], .28, "gold"); [m.ball((2.2 * math.cos(k * pi / 10), -L / 2 - 2.8, 3.7 + 1.1 * math.sin(k * pi / 10)), (.3, .25, .3), ["pink", "white", "red"][k % 3], 8, 6) for k in range(11)]
    m.box((0, L / 2 - 1.2, .25), (7, 2.4, .5), "red"); m.box((0, L / 2 - .1, 1.9), (7, .15, 3), "gold_cloth"); [m.ball((-3 + k, L / 2 - .3, 3.2), (.3, .2, .3), "pink" if k % 2 else "white", 8, 6) for k in range(7)]
    for i in range(6):
        x, y = (-2.6, 2.6)[i % 2], -7 + 5 * (i // 2); m.cyl((x, y, .1), (x, y, .76), .9, .95, "red", 18); m.cyl((x, y, .76), (x, y, .8), 1.0, 1.0, "gold_cloth", 18); [m.cyl((x + .5 * math.cos(k * 2), y + .5 * math.sin(k * 2), .8), (x + .5 * math.cos(k * 2), y + .5 * math.sin(k * 2), .95), .1, .14, ["white", "orange", "leaf_light"][k % 3], 8) for k in range(3)]
        for k in range(6): a = k * pi / 3; m.box((x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), .44), (.36, .36, .06), "red"); m.cyl((x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), 0), (x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), .42), .05, .08, "red", 6)
    m.obj("wedding_tent", "Town", (134, -46, 0)); sign("sign_wedding", "Town", 3.6, .7, (134, -59.9, 3.55), 0, "red"); spot("spot_wedding_gate", 134, -63.2, .1); spot("spot_wedding_tent", 134, -49.5, .1); spot("spot_wedding_stage", 134, -36.4, .5); [lamp(134, y, 4.3) for y in (-54, -46, -38)]
def park():
    yard("yard_park", 196, -32, 24, 22, "tile_red", .05); f = M(); f.cyl((0, 0, 0), (0, 0, .6), 4, 4, "stone", 28); f.cyl((0, 0, .6), (0, 0, .62), 3.6, 3.6, "water", 28); f.cyl((0, 0, .5), (0, 0, 1.6), .5, .35, "stone", 14); f.cyl((0, 0, 1.6), (0, 0, 1.85), .4, 1.6, "stone", 20); f.cyl((0, 0, 1.86), (0, 0, 1.87), 1.4, 1.4, "water", 20); f.cyl((0, 0, 1.8), (0, 0, 2.7), .25, .18, "stone", 10); f.cyl((0, 0, 2.7), (0, 0, 2.85), .2, .8, "stone", 16); f.ball((0, 0, 3.05), (.22, .22, .3), "gold", 10, 7); f.obj("fountain", "Town", (196, -32, 0))
    for i in range(4): a = pi / 4 + i * pi / 2; b = M(); b.box((0, 0, .46), (2.4, .6, .08), "wood_pale"); b.box((0, .3, .85), (2.4, .07, .5), "wood_pale"); [b.box((q, 0, .22), (.1, .5, .44), "dark") for q in (-1, 1)]; b.obj(f"park_bench_{i + 1}", "Props", (196 + 8 * math.cos(a), -32 + 8 * math.sin(a), 0), a - pi / 2)
    p = M(); [p.cyl((a, b, 0), (a, b, 2.6), .07, .07, "blue", 7) for a in (-.7, .7) for b in (-.7, .7)]; p.box((0, 0, 1.5), (1.5, 1.5, .12), "red"); p.add([(-.5, -.7, 1.55), (.5, -.7, 1.55), (.5, -3.4, .2), (-.5, -3.4, .2)], [(0, 1, 2, 3), (3, 2, 1, 0)], "skin_banana"); p.roof(2, 2, .8, 2.6, "red", "red", th=.06); [p.box((0, .75 + .1 * k, .3 * k + .1), (1, .1, .08), "metal") for k in range(5)]
    p.cyl((3, 0, 0), (3, 0, 2.6), .07, .07, "green", 7); p.cyl((6.4, 0, 0), (6.4, 0, 2.6), .07, .07, "green", 7); p.cyl((3, 0, 2.6), (6.4, 0, 2.6), .07, .07, "green", 7)
    for x in (3.9, 5.4): [p.cyl((x + a, 0, 2.6), (x + a, 0, .6), .02, .02, "dark", 5) for a in (-.25, .25)]; p.box((x, 0, .58), (.6, .3, .06), "orange")
    p.obj("playground", "Town", (176, -22, 0)); spot("spot_park", 196, -24.4, .1); spot("spot_playground", 178.5, -27, .05)
def football():
    m = M(); m.add([(-22, -13, .07), (22, -13, .07), (22, 13, .07), (-22, 13, .07)], [(0, 1, 2, 3)], "lawn"); l = lambda a, b, c, d: m.add([(a, b, .085), (c, b, .085), (c, d, .085), (a, d, .085)], [(0, 1, 2, 3)], "paint_white")
    for a, b, c, d in [(-20, -11.1, 20, -11), (-20, 11, 20, 11.1), (-20.1, -11, -20, 11), (20, -11, 20.1, 11), (-.06, -11, .06, 11), (-15, -5, -14.9, 5), (14.9, -5, 15, 5), (-20, -5.1, -15, -5), (-20, 5, -15, 5.1), (15, -5.1, 20, -5), (15, 5, 20, 5.1)]: l(a, b, c, d)
    for k in range(28): a, b = k * pi / 14, (k + .6) * pi / 14; m.add([(3 * math.cos(a), 3 * math.sin(a), .085), (3.14 * math.cos(a), 3.14 * math.sin(a), .085), (3.14 * math.cos(b), 3.14 * math.sin(b), .085), (3 * math.cos(b), 3 * math.sin(b), .085)], [(0, 1, 2, 3)], "paint_white")
    for s in (-1, 1): [m.cyl((s * 20, y, 0), (s * 20, y, 2.2), .07, .07, "white", 8) for y in (-2.6, 2.6)]; m.cyl((s * 20, -2.6, 2.2), (s * 20, 2.6, 2.2), .07, .07, "white", 8); [m.cyl((s * 20, -2.6 + i * .65, 2.2), (s * 21.4, -2.6 + i * .65, 0), .015, .015, "white", 4) for i in range(9)]
    [m.box((0, 14.5 + i * .8, .25 + i * .4), (24, .8, .5 + i * .8), ["blue", "white", "blue"][i]) for i in range(3)]; m.obj("football_field", "Town", (196, -74, 0)); spot("spot_football", 196, -74, .1)
    b = M(); b.ball((0, 0, 0), (.17, .17, .17), "white", 12, 8); [b.ball((.14 * math.cos(k * 2.4), .14 * math.sin(k * 2.4), .1 * math.cos(k * 1.7)), (.05, .05, .05), "black", 6, 5) for k in range(7)]; b.obj("football", "Movable", (196.6, -75, .24))
def transport():
    yard("yard_bus", 259, -76, 34, 32, "asphalt", .05); m = M(); [m.cyl((x, y, 0), (x, y, 3.7), .13, .13, "white", 9) for x in (-9, -3, 3, 9) for y in (-2, 2)]; m.box((0, 0, 3.85), (21, 6, .25), "tin_blue"); m.box((0, -3, 3.95), (21, .15, .6), "blue"); [m.box((x, 1, .46), (4, .6, .08), "orange") for x in (-6, 0, 6)]; [m.box((x + a, 1, .22), (.1, .5, .44), "dark") for x in (-6, 0, 6) for a in (-1.7, 1.7)]; m.box((0, 0, .1), (21, 6, .2), "tile_grey"); m.obj("bus_station", "Town", (259, -66, 0)); sign("sign_bus", "Town", 7, .9, (259, -69.2, 4.55), 0, "blue"); spot("spot_bus_station", 259, -70.6, .1); [lamp(x, -66, 3.4) for x in (253, 265)]
    m = M(); m.box((0, 0, 4.4), (12, 8, .5), "white"); m.box((0, -4, 4.4), (12.1, .1, .5), "red"); [m.box((x, 0, 2.1), (.5, .5, 4.2), "white") for x in (-3.5, 3.5)]; [(m.box((x, 0, .1), (1.6, 4, .2), "concrete"), m.box((x, -1.1, .95), (.8, .6, 1.6), "red"), m.box((x, -1.42, 1.3), (.6, .05, .5), "dark")) for x in (-3.5, 3.5)]; m.box((0, 8, 1.7), (11, 5, 3.4), "shop_white"); m.box((0, 5.45, 1.6), (8, .1, 2.2), "glass"); m.obj("petrol_station", "Town", (176, -88, 0), N); sign("sign_petrol", "Town", 4, .8, (176, -84.0, 5.1), N, "red"); yard("yard_petrol", 177, -90, 22, 15, "concrete", .05); spot("spot_petrol_station", 176, -82.6, .1, N)
def wheels(m, pts, r=.33, w=.2): [(m.cyl((x, y - w / 2, r), (x, y + w / 2, r), r, r, "rubber", 14), m.cyl((x, y - w / 2 - .01, r), (x, y + w / 2 + .01, r), r * .55, r * .55, "metal", 10)) for x, y in pts]
def vehicles():
    t = M(); wheels(t, [(-.9, -.62), (-.9, .62), (1.75, 0)]); t.box((-.5, 0, .55), (1.9, 1.35, .12), "dark"); t.box((-1.25, 0, .95), (.5, 1.25, .5), "red"); t.box((-1.45, 0, 1.35), (.12, 1.25, .7), "red"); t.box((.2, 0, .9), (.35, 1.1, .35), "red"); [t.box((-.45, s * .68, .8), (1.9, .06, .4), "gold_cloth") for s in (-1, 1)]; [t.cyl((x, s * .62, .6), (x, s * .62, 2.1), .035, .035, "metal", 6) for x in (-1.4, .42) for s in (-1, 1)]; t.box((-.5, 0, 2.15), (2.3, 1.55, .1), "green"); t.box((-.5, 0, 2.05), (2.36, 1.6, .1), "gold_cloth")
    t.box((1.05, 0, .62), (1.3, .3, .2), "blue"); t.box((.95, 0, .84), (.7, .26, .12), "black"); t.ball((1.55, 0, .75), (.2, .2, .32), "blue", 9, 7); t.cyl((1.75, 0, .35), (1.55, 0, 1.15), .04, .04, "metal", 6); t.cyl((1.53, -.36, 1.18), (1.53, .36, 1.18), .03, .03, "black", 6); t.ball((1.68, 0, 1.0), (.1, .1, .1), "window", 8, 6)
    d = t.obj("tuktuk_01", "Movable", (146, 4.2, .05), pi).data; [place(d, f"tuktuk_{i + 2:02d}", "Movable", (x, y, .05), r) for i, (x, y, r) in enumerate([(214, 3.6, pi), (252, -3.6, 0), (20, -.9, 0)])]
    def car(c):
        m = M(); wheels(m, [(-1.25, -.75), (-1.25, .75), (1.25, -.75), (1.25, .75)], .34); m.box((0, 0, .62), (4.1, 1.7, .5), c); m.ball((1.75, 0, .66), (.45, .84, .27), c, 12, 8); m.ball((-1.75, 0, .7), (.45, .84, .3), c, 12, 8)
        m.add([(-1.5, -.78, .85), (1.1, -.78, .85), (1.1, .78, .85), (-1.5, .78, .85), (-1.15, -.66, 1.42), (.45, -.66, 1.42), (.45, .66, 1.42), (-1.15, .66, 1.42)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "glass"); m.box((-.35, 0, 1.45), (1.7, 1.36, .09), c); [m.ball((2.1, s * .55, .68), (.07, .16, .1), "window", 7, 5) for s in (-1, 1)]; [m.ball((-2.12, s * .55, .72), (.07, .16, .1), "red", 7, 5) for s in (-1, 1)]; return m
    for i, (c, x, y, r) in enumerate([("blue", 126, 2.6, pi), ("white", 181, -2.6, 0), ("skin_banana", 208, -2.6, 0), ("red", 262, 2.6, pi), ("teal", 159, 40, pi / 2), ("shop_grey", 231, -48, -pi / 2)]): car(c).obj(f"car_{i + 1:02d}", "Movable", (x, y, .05), r)
    b = M(); wheels(b, [(x, y) for x in (-3, 2.9) for y in (-1.1, 1.1)], .48, .3); b.box((0, 0, 1.75), (9.6, 2.5, 2.5), "orange"); b.box((0, 0, .75), (9.7, 2.55, .5), "white"); b.box((-.2, 0, 2.2), (8.6, 2.56, .95), "glass"); [b.box((-4.3 + k * 1.45, 0, 2.2), (.12, 2.6, .95), "orange") for k in range(7)]; b.box((4.82, 0, 2.0), (.06, 2.2, 1.3), "glass"); b.box((0, 0, 3.05), (9.3, 2.3, .15), "white"); [b.ball((4.85, s * .9, .85), (.06, .18, .14), "window", 7, 5) for s in (-1, 1)]
    d = b.obj("bus_01", "Movable", (253, -80, .05), pi / 2).data; place(d, "bus_02", "Movable", (264, -80, .05), pi / 2)
    c = M(); [c.tube([(x + .33 * math.cos(a), 0, .34 + .33 * math.sin(a)) for a in (i * 2 * pi / 12 for i in range(13))], .03, "rubber") for x in (-.52, .52)]; [c.cyl(a, e, .025, .025, "teal", 6) for a, e in [((-.52, 0, .34), (-.15, 0, .78)), ((-.15, 0, .78), (.38, 0, .78)), ((.52, 0, .34), (.36, 0, .95)), ((-.52, 0, .34), (-.02, 0, .32)), ((-.02, 0, .32), (.38, 0, .78)), ((-.02, 0, .32), (-.18, 0, .9))]]; c.box((-.2, 0, .93), (.28, .14, .06), "black"); c.cyl((.34, -.27, 1.0), (.34, .27, 1.0), .02, .02, "black", 6); c.box((.62, 0, .75), (.28, .34, .22), "straw")
    d = c.obj("bicycle_01", "Movable", (188, 14.2, .05), .3).data; [place(d, f"bicycle_{i + 2:02d}", "Movable", (x, y, .05), .3) for i, (x, y) in enumerate([(188.8, 14.5), (189.6, 14.8), (126, 42)])]
    bike = get("motorbike_01").data; [place(bike, f"motorbike_{i + 5:02d}", "Movable", (x, y, .14), r) for i, (x, y, r) in enumerate([(122, 7.6, 1.4), (123, 7.6, 1.45), (131, 7.7, 1.5), (141, 7.6, 1.4), (142, 7.6, 1.5), (139, 41.5, 1.2), (140, 41.5, 1.25), (146, -7.6, 1.6), (246, 7.6, 1.5), (255, 7.6, 1.4), (203, 14.5, 1.4), (204, 14.5, 1.4)])]
def riverwalk():
    pavement("riverside_walk", 70.5, -116, 79, -56, "tile_red"); m = M()
    for i in range(21): y = -116 + i * 3; m.box((70.8, y, .7), (.3, .3, 1.2), "cream"); m.ball((70.8, y, 1.4), (.17, .17, .22), "gold", 8, 6)
    for z in (.5, 1.0): m.box((70.8, -86, z), (.1, 60, .1), "cream")
    m.obj("riverside_rail", "Town"); d = M(); d.cyl((0, 0, 0), (0, 0, 3.6), .08, .06, "dark", 8); d.ball((0, 0, 3.8), (.24, .24, .26), "lamp", 10, 7); d.cyl((0, 0, 0), (0, 0, .35), .2, .12, "dark", 8); me = d.obj("walk_lamp_1", "Town", (77.6, -110, .1)).data
    for i in range(5): y = -110 + i * 11; (place(me, f"walk_lamp_{i + 1}", "Town", (77.6, y, .1)) if i else None); spot(f"lamp_{920 + i}", 77.6, y, 3.8, coll="Lamps"); b = M(); b.box((0, 0, .46), (.6, 2.2, .08), "wood_pale"); b.box((.3, 0, .85), (.07, 2.2, .5), "wood_pale"); [b.box((0, q, .22), (.5, .1, .44), "dark") for q in (-.9, .9)]; b.obj(f"walk_bench_{i + 1}", "Props", (76.6, y + 5, .1))
    spot("spot_riverside", 73.6, -82.5, .14, Wt)
night_market(); wedding(); park(); football(); transport(); vehicles(); riverwalk()

# ---------- street lamps, trees ----------
L = M(); L.cyl((0, 0, 0), (0, 0, 6), .1, .07, "dark", 8); L.tube([(0, 0, 5.9), (0, -.6, 6.5), (0, -1.9, 6.6)], .06, "dark"); L.ball((0, -2, 6.5), (.25, .4, .12), "lamp", 10, 6); me = None
for i, (x, y, r) in enumerate([(x, 6.6, 0) for x in (116, 138, 172, 220, 248, 276)] + [(x, -6.6, N) for x in (127, 150, 184, 212, 243, 268, 288)] + [(155, y, E) for y in (30, 60, -30, -60)] + [(165, y, Wt) for y in (30, 70, -45, -75)] + [(227, y, E) for y in (30, 60, -40, -70)] + [(237, y, Wt) for y in (35, 65, -58, -90)]):
    if me is None: me = L.obj("street_lamp_01", "Town", (x, y, .1), r).data
    else: place(me, f"street_lamp_{i + 1:02d}", "Town", (x, y, .1), r)
    spot(f"lamp_{940 + i}", x + 2 * math.sin(r), y - 2 * math.cos(r), 6.3, coll="Lamps")
T = {k: get(n).data for k, n in dict(palm="palm_sugar_01", coco="palm_coconut_01", tree="tree_01", bush="bush_01").items()}
for i, (k, x, y, s) in enumerate([("tree", 90, 20, 1.3), ("tree", 98, -24, 1.4), ("tree", 88, 46, 1.5), ("tree", 100, 60, 1.6), ("coco", 84, -62, 1), ("coco", 84, -74, 1.05), ("coco", 84, -88, 1), ("coco", 84, -99, 1.1), ("tree", 96, -60, 1.5), ("tree", 100, -84, 1.4), ("tree", 177, 20, 1.3), ("tree", 215, 20, 1.3), ("tree", 172, 46, 1.4), ("tree", 221, 46, 1.4), ("palm", 184, 42, .95), ("palm", 208, 42, .95), ("tree", 180, -38, 1.3), ("tree", 213, -40, 1.4), ("tree", 210, -20, 1.3), ("tree", 183, -14, 1.2), ("tree", 217, -52, 1.3), ("tree", 174, -54, 1.3), ("tree", 246, 46, 1.3), ("tree", 283, 46, 1.3), ("coco", 118, -36, 1), ("coco", 150, -34, 1), ("coco", 119, -60, 1), ("coco", 149, -62, 1.05), ("tree", 120, 32, 1.1), ("tree", 150, 34, 1.2), ("tree", 285, -94, 1.4), ("tree", 302, 30, 1.6), ("tree", 304, -20, 1.6), ("tree", 306, 74, 1.7), ("tree", 300, -50, 1.5), ("tree", 110, 112, 1.6), ("tree", 180, 114, 1.7), ("tree", 250, 114, 1.6), ("tree", 120, -116, 1.6), ("tree", 210, -116, 1.6), ("tree", 270, -116, 1.6), ("palm", 104, 30, 1), ("palm", 102, -40, 1)] + [("bush", 168 + 4.6 * q, 13.6, 1) for q in range(12) if q not in (5, 6, 7)] + [("bush", 196 + 6.5 * math.cos(q * .785), -32 + 6.5 * math.sin(q * .785), .9) for q in (0, 2, 4, 6)]):
    place(T[k], f"town_{k}_{i + 1:02d}", "Trees", (x, y, 0), R.uniform(0, 6.2), s)
