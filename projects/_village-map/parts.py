"""THE PARTS LIBRARY. Every reusable decoration, once, with a name. Use it in any file in additions/:

    exec(open(PARTS).read())                     # at the top of the file
    put("pot1", x, y)                            # on the ground, only if the place is free
    hang("clock", x, y, z, rz)                   # anywhere, no check
    rope((x, y, z), (x, y, z), "flags")          # flags, lanterns or lights between two points
    mast(x, y, 4.6)                              # a pole for a rope

A story can use the same parts without touching the map: "props": [{"part": "pot1", "at": [1.5, -1]}].
New part: write @kind("name") and a function that builds it round (0, 0, 0), front facing south (-y)."""
import random, re
R2 = random.Random(28); U = R2.uniform; PK = R2.choice; E, Wt, N = -pi / 2, pi / 2, pi
for n, c in dict(petal_pink="#ff8fb8", petal_white="#fffaf0", petal_yellow="#ffd23f", petal_red="#f0413c", petal_purple="#a06be0", petal_orange="#ff9430", petal_blue="#5aa7f0", stem="#4b9a3f").items():
    if n not in MATS: mat(n, c, two=True)
for n, c in dict(lantern_red="#ff5138", lantern_gold="#ffc23c", lantern_pink="#ff8ab0", lantern_green="#7fd06a", lantern_blue="#6fb8f5").items():
    if n not in MATS: mat(n, c, glow=1)
for n, c in dict(fur_brown="#b9793f", fur_cream="#f0d6a8", fur_grey="#8c8794", pot_blue="#3f78c8", pot_white="#f6f1e6", pot_green="#4f9a78", soil="#5a3b2e", rope="#c8a878", bamboo="#d8b765").items():
    if n not in MATS: mat(n, c)
PET = ["petal_pink", "petal_white", "petal_yellow", "petal_red", "petal_purple", "petal_orange"]; LAN = ["lantern_red", "lantern_gold", "lantern_pink", "lantern_green", "lantern_blue"]
LEAF = ["leaf", "leaf_dark", "leaf_light"]

# ---------- where things may stand ----------
bpy.context.view_layer.update(); DEPS = bpy.context.evaluated_depsgraph_get(); SP = [o.matrix_world.translation.copy() for o in bpy.data.objects if o.name.startswith("spot_")]; USED = []
def top(x, y, z0=.9):
    ok, p, nrm, _, o, _ = bpy.context.scene.ray_cast(DEPS, Vector((x, y, z0)), Vector((0, 0, -1)), distance=3); return (p.z, o.name) if ok and nrm.z > .7 else (None, "")
def free(x, y, r=.5, clear=1.7):
    if any((p.x - x) ** 2 + (p.y - y) ** 2 < clear ** 2 for p in SP if p.z < 1.5) or any((a - x) ** 2 + (b - y) ** 2 < (r + c) ** 2 for a, b, c in USED): return False
    for k in range(6):
        a = k * pi / 3
        if bpy.context.scene.ray_cast(DEPS, Vector((x, y, .55)), Vector((math.cos(a), math.sin(a), 0)), distance=r + .1)[0]: return False
    return True
COUNT = {}
for o in bpy.data.objects:
    w = re.match(r"decor_(.+)_(\d+)$", o.name)
    if w: COUNT[w[1]] = max(COUNT.get(w[1], 0), int(w[2]))
def put(kind, x, y, rz=0, k=1, r=.45, z=None, force=False, clear=1.7):
    """Stands one thing on the ground, if the place is free."""
    if not force and not free(x, y, r, clear): return False
    if z is None:
        z, on = top(x, y)
        if z is None or "water" in on or "paddy" in on: return False
    COUNT[kind] = COUNT.get(kind, 0) + 1; place(KIND[kind], f"decor_{kind}_{COUNT[kind]:03d}", "Decor", (x, y, z), rz, k); USED.append((x, y, r)); return True
KIND = {}
def kind(name):
    def go(f):
        if "decor_" + name in bpy.data.meshes: KIND[name] = bpy.data.meshes["decor_" + name]; return f
        m = M(); f(m); o = m.obj("tmp_" + name, "Decor"); KIND[name] = o.data; o.data.name = "decor_" + name; bpy.data.objects.remove(o); return f
    return go

# ---------- plants ----------
def bloom(m, x, y, z, c, s=.06, mid="petal_yellow"):
    for k in range(5): a = k * 2 * pi / 5; m.ball((x + s * .8 * math.cos(a), y + s * .8 * math.sin(a), z), (s * .62, s * .62, s * .4), c, 6, 4)
    m.ball((x, y, z + s * .25), (s * .42, s * .42, s * .36), mid if c != mid else "petal_white", 6, 4)
def petals(m, p, c, s):      # a light flower for the ground: five open petals, made of few faces because there are more than 1000 of them
    d = Vector((U(-.5, .5), U(-.5, .5), 1)).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); p = Vector(p)
    for k in range(5): a, b = k * 2 * pi / 5 - .5, k * 2 * pi / 5 + .5; f = lambda q, r, z: p + (u * math.cos(q) + w * math.sin(q)) * r * s + d * z * s; v = [p, f(a, .72, .2), f((a + b) / 2, 1.15, .3), f(b, .72, .2)]; m.add(v, [(0, 1, 2, 3)], c); m.add(v, [(3, 2, 1, 0)], c)
    m.ball(p + d * s * .16, (s * .27, s * .27, s * .22), "petal_yellow" if c != "petal_yellow" else "petal_orange", 5, 3)
def blade(m, x, y, h, lean, c, w=.035): a = U(0, 6.3); dx, dy = math.cos(a), math.sin(a); m.add([(x - dy * w, y + dx * w, 0), (x + dy * w, y - dx * w, 0), (x + dx * lean, y + dy * lean, h)], [(0, 1, 2), (2, 1, 0)], c)
for i in range(3):
    @kind(f"tuft{i}")
    def _(m): [blade(m, U(-.16, .16), U(-.16, .16), U(.16, .34), U(.03, .14), PK(["leaf_light", "leaf", "stem"])) for _ in range(13)]
for i, c in enumerate(PET):
    @kind(f"flowers{i}")
    def _(m):
        for _ in range(8): x, y, h = U(-.28, .28), U(-.28, .28), U(.2, .42); m.cyl((x, y, 0), (x, y, h), .012, .01, "stem", 3); petals(m, (x, y, h), c, U(.085, .115)); blade(m, x, y, h * .7, .1, "leaf_light"); blade(m, x, y, h * .5, .14, "leaf")
def pot(m, x, y, s, c, plant, p):
    m.cyl((x, y, 0), (x, y, .30 * s), .15 * s, .21 * s, c, 12); m.cyl((x, y, .30 * s), (x, y, .36 * s), .24 * s, .24 * s, c, 12); m.cyl((x, y, .355 * s), (x, y, .365 * s), .2 * s, .2 * s, "soil", 10); z = .36 * s
    if plant == "flower":
        for k in range(6): a = k * 1.05; q = .14 * s * (k % 2 + .35); X, Y = x + q * math.cos(a), y + q * math.sin(a); m.ball((X, Y, z + .10 * s), (.12 * s, .12 * s, .11 * s), LEAF[k % 3], 7, 5); bloom(m, X, Y, z + .22 * s, p, .065 * s)
    elif plant == "round": m.ball((x, y, z + .30 * s), (.30 * s, .30 * s, .32 * s), "leaf", 10, 7); [m.ball((x + .2 * s * math.cos(a), y + .2 * s * math.sin(a), z + .42 * s), (.14 * s,) * 3, "leaf_light", 7, 5) for a in (0, 2.1, 4.2)]
    elif plant == "tall":
        for k in range(9): a = k * .7; L = U(.5, .85) * s; m.add([(x - .05 * math.sin(a), y + .05 * math.cos(a), z), (x + .05 * math.sin(a), y - .05 * math.cos(a), z), (x + .28 * s * math.cos(a), y + .28 * s * math.sin(a), z + L)], [(0, 1, 2), (2, 1, 0)], LEAF[k % 3])
    else: [m.cyl((x, y, z), (x + U(-.12, .12), y + U(-.12, .12), z + U(.3, .5) * s), .035, .05, "pot_green", 7) for _ in range(3)]
for i, (c, pl, p) in enumerate([("clay", "flower", "petal_pink"), ("pot_blue", "flower", "petal_yellow"), ("pot_white", "flower", "petal_red"), ("clay", "round", ""), ("pot_white", "tall", ""), ("pot_green", "flower", "petal_white"), ("clay", "tall", ""), ("pot_blue", "round", "")]):
    @kind(f"pot{i}")
    def _(m): pot(m, 0, 0, 1.25, c, pl, p)
POTS = [f"pot{i}" for i in range(8)]
@kind("planter")
def _(m):
    m.box((0, 0, .2), (1.5, .42, .4), "wood_dark"); m.box((0, 0, .4), (1.4, .34, .03), "soil")
    for k in range(7): x = -.58 + k * .195; m.ball((x, 0, .48), (.14, .15, .13), LEAF[k % 3], 7, 5); bloom(m, x, (-.06, .06)[k % 2], .62, PET[k % 6], .07)
@kind("garden")
def _(m):
    m.box((0, 0, .06), (2.4, 1.5, .12), "soil"); [m.box((0, e * .78, .1), (2.5, .07, .2), "wood_pale") for e in (-1, 1)]
    for i in range(6):
        for j in range(3):
            x, y = -1 + i * .4, -.45 + j * .45
            if j < 2: [m.ball((x + .07 * math.cos(a), y + .07 * math.sin(a), .2), (.12, .12, .1), "leaf_light" if j else "leaf", 7, 5) for a in (0, 2.1, 4.2)]; m.ball((x, y, .25), (.09, .09, .09), "rice" if j else "leaf_light", 7, 5)
            else: m.cyl((x, y, .1), (x, y, 1.0), .02, .02, "bamboo", 5); [m.ball((x + U(-.08, .08), y + U(-.08, .08), .3 + k * .22), (.1, .1, .09), LEAF[k % 3], 6, 4) for k in range(3)]; m.ball((x + .07, y - .07, .55), (.06, .06, .07), "petal_red", 6, 5)
@kind("bananas")
def _(m): m.cyl((0, 0, 0), (0, 0, .12), .3, .36, "straw", 12); [m.tube([(.2 * math.cos(a), .2 * math.sin(a), .14), (.27 * math.cos(a), .27 * math.sin(a), .24), (.16 * math.cos(a), .16 * math.sin(a), .38)], .045, "skin_banana", .6, 6) for a in [k * .6 for k in range(10)]]
@kind("rocks")
def _(m): [m.ball((U(-.4, .4), U(-.3, .3), U(.02, .08)), (U(.1, .28), U(.1, .22), U(.08, .18)), "stone", 7, 5) for _ in range(5)]

# ---------- house things ----------
@kind("jars")
def _(m): jar(m, 0, 0); jar(m, .95, .15); m.cyl((0, 0, .93), (0, 0, .97), .42, .42, "wood_pale", 12); m.cyl((.95, .1, .95), (1.25, -.1, 1.1), .02, .02, "wood_dark", 5); m.ball((.9, .15, .95), (.1, .1, .07), "metal", 8, 5)
@kind("laundry")
def _(m):
    for e in (-1, 1): m.cyl((e * 1.7, 0, 0), (e * 1.7, 0, 1.9), .045, .04, "bamboo", 6); m.cyl((e * 1.7 - .2, 0, 1.8), (e * 1.7 + .2, 0, 1.8), .025, .025, "bamboo", 5)
    m.cyl((-1.7, 0, 1.8), (1.7, 0, 1.8), .014, .014, "rope", 4)
    for i, (w, h, c) in enumerate([(.5, .6, "cloth_white"), (.42, .5, "petal_blue"), (.6, .85, "cloth_red"), (.4, .5, "petal_yellow"), (.5, .7, "petal_pink"), (.36, .45, "cloth_blue")]):
        x = -1.35 + i * .53; m.add([(x - w / 2, 0, 1.79), (x + w / 2, 0, 1.79), (x + w / 2, .05, 1.79 - h), (x - w / 2, .05, 1.79 - h)], [(3, 2, 1, 0), (0, 1, 2, 3)], c)
        if i % 2 == 0: [m.add([(x + e * w / 2, 0, 1.79), (x + e * (w / 2 + .17), 0, 1.66), (x + e * (w / 2 + .1), .02, 1.5), (x + e * w / 2, .02, 1.58)], [(0, 1, 2, 3), (3, 2, 1, 0)], c) for e in (-1, 1)]
@kind("hammock")
def _(m):
    [m.cyl((e * 1.45, 0, 0), (e * 1.25, 0, 1.5), .06, .05, "wood_dark", 7) for e in (-1, 1)]; n = 10; pts = [(-1.2 + 2.4 * i / n, .58 + .78 * (2 * i / n - 1) ** 2) for i in range(n + 1)]; W = [.08 + .36 * (1 - (2 * i / n - 1) ** 2) for i in range(n + 1)]
    for i in range(n): (a, za), (b, zb) = pts[i], pts[i + 1]; q = [(a, -W[i], za + W[i] * .35), (b, -W[i + 1], zb + W[i + 1] * .35), (b, 0, zb), (a, 0, za)]; r = [(x, -y, z) for x, y, z in q]; c = ["petal_blue", "cloth_white"][i % 2]; m.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)], c); m.add(r, [(3, 2, 1, 0), (0, 1, 2, 3)], c)
@kind("teabed")
def _(m):
    m.box((0, 0, .5), (2.1, 1.4, .08), "bamboo"); [m.box((a, b, .24), (.09, .09, .48), "wood_dark") for a in (-.95, .95) for b in (-.6, .6)]; m.box((0, 0, .55), (1.9, 1.2, .02), "cloth_red"); m.box((0, 0, .562), (1.7, 1.0, .01), "petal_yellow")
    m.ball((.1, 0, .68), (.13, .13, .12), "pot_white", 10, 7); m.tube([(.2, 0, .68), (.3, 0, .72), (.33, 0, .8)], .025, "pot_white", .7, 6); [m.cyl((x, y, .57), (x, y, .64), .04, .05, "pot_blue", 8) for x, y in ((-.2, .15), (-.25, -.15), (.1, -.3))]; m.ball((-.75, .3, .66), (.2, .28, .1), "petal_pink", 9, 6)
@kind("firewood")
def _(m): [m.cyl((-.5 + .19 * (k % 6) + .09 * (k // 6 % 2), -.5, .1 + .17 * (k // 6)), (-.5 + .19 * (k % 6) + .09 * (k // 6 % 2), .5, .1 + .17 * (k // 6)), .09, .09, PK(["trunk", "trunk_pale"]), 7) for k in range(17)]
@kind("stove")
def _(m): m.cyl((0, 0, 0), (0, 0, .34), .2, .27, "clay", 12); m.cyl((0, 0, .34), (0, 0, .4), .24, .24, "lantern_red", 10); m.ball((0, 0, .55), (.32, .32, .2), "black", 12, 7); m.cyl((0, 0, .66), (0, 0, .69), .28, .28, "metal", 12); [m.cyl((-.3 + i * .12, -.5, .04), (-.1 + i * .1, -.15, .1), .035, .03, "trunk", 5) for i in range(4)]
@kind("buckets")
def _(m): [(m.cyl((x, y, 0), (x, y, h), r * .8, r, c, 12), m.cyl((x, y, h - .04), (x, y, h - .03), r * .9, r * .9, "window" if i else "glass", 10)) for i, (x, y, r, h, c) in enumerate([(0, 0, .22, .34, "blue"), (.45, .1, .17, .28, "red"), (.15, .42, .32, .18, "petal_orange")])]
@kind("shoes")
def _(m): [(m.box((x + e * .07, y, .03), (.1, .25, .05), c), m.box((x + e * .07, y - .03, .07), (.1, .05, .04), "black")) for x, y, c in ((-.3, 0, "petal_blue"), (0, .04, "petal_pink"), (.3, -.03, "petal_yellow")) for e in (-1, 1)]
@kind("broom")
def _(m): m.cyl((0, 0, .3), (.1, .1, 1.35), .02, .02, "bamboo", 5); m.cyl((0, 0, .34), (-.02, -.05, 0), .04, .17, "straw", 9)
@kind("drying")
def _(m):
    [m.box((a, b, .35), (.05, .05, .7), "bamboo") for a in (-.8, .8) for b in (-.45, .45)]; m.box((0, 0, .71), (1.75, 1.05, .05), "bamboo")
    for i, c in enumerate(("petal_red", "petal_orange", "rice_ripe")): x = -.55 + i * .55; m.cyl((x, 0, .74), (x, 0, .80), .2, .26, "straw", 12); [m.ball((x + U(-.15, .15), U(-.15, .15), .82), (.05, .03, .03), c, 5, 4) for _ in range(12)]
@kind("fence")
def _(m): [m.box((0, 0, z), (2.0, .04, .07), "bamboo") for z in (.3, .62)]; [(m.box((-.88 + i * .25, 0, .42), (.11, .05, .84), "bamboo"), m.ball((-.88 + i * .25, 0, .86), (.065, .04, .06), "bamboo", 6, 4)) for i in range(8)]
@kind("fenceflower")
def _(m): [m.box((0, 0, z), (2.0, .04, .07), "white") for z in (.3, .62)]; [m.box((-.88 + i * .25, 0, .42), (.11, .05, .84), "white") for i in range(8)]; [(m.ball((-.95 + i * .19, -.1, .24 + .2 * (i % 3)), (.15, .1, .13), LEAF[i % 3], 7, 5), bloom(m, -.95 + i * .19, -.2, .3 + .2 * (i % 3), PET[i % 6], .05)) for i in range(11)]
@kind("birdcage")
def _(m): m.cyl((0, 0, 0), (0, 0, 1.5), .04, .04, "bamboo", 6); m.cyl((0, 0, 1.5), (0, 0, 1.54), .2, .2, "wood_dark", 12); [m.tube([(.18 * math.cos(a), .18 * math.sin(a), 1.54), (.19 * math.cos(a), .19 * math.sin(a), 1.78), (0, 0, 1.98)], .01, "bamboo", 1, 4) for a in [k * .785 for k in range(8)]]; m.ball((0, 0, 1.68), (.06, .09, .07), "petal_yellow", 8, 6); m.ball((0, -.07, 1.76), (.045, .045, .045), "petal_yellow", 7, 5)
@kind("sacks")
def _(m): [(m.ball((x, y, z), (.27, .2, .3), "fur_cream", 9, 7), m.cyl((x, y, z + .25), (x, y, z + .36), .07, .12, "fur_cream", 8), m.cyl((x, y, z + .27), (x, y, z + .29), .085, .085, "petal_red", 8)) for x, y, z in ((-.3, 0, .28), (.3, .05, .28), (0, -.3, .26))]
@kind("crates")
def _(m):
    for i, (x, y, z, c) in enumerate([(0, 0, 0, "petal_orange"), (.72, .05, 0, "leaf_light"), (.3, .05, .36, "petal_red")]): m.box((x, y, z + .17), (.64, .44, .32), "wood_pale"); m.box((x, y, z + .3), (.56, .36, .08), "soil"); [m.ball((x - .2 + .133 * (k % 4), y - .1 + .1 * (k // 4), z + .36), (.075, .075, .075), c, 7, 5) for k in range(12)]
@kind("fruitbaskets")
def _(m):
    for i, (x, y, c) in enumerate([(-.5, 0, "petal_red"), (0, .1, "petal_yellow"), (.5, 0, "petal_purple"), (-.25, -.45, "leaf_light"), (.27, -.42, "petal_orange")]): m.cyl((x, y, 0), (x, y, .2), .17, .25, "straw", 12); [m.ball((x + .14 * math.cos(a) * (k % 3 > 0), y + .14 * math.sin(a) * (k % 3 > 0), .24 + .05 * (k % 3 == 0)), (.08, .08, .08), c, 7, 5) for k, a in enumerate([j * .9 for j in range(9)])]
@kind("spirit")
def _(m):
    m.cyl((0, 0, 0), (0, 0, 1.15), .1, .08, "petal_red", 10); m.box((0, 0, .08), (.5, .5, .16), "stone"); m.box((0, 0, 1.2), (.8, .8, .08), "gold"); m.box((0, .08, 1.45), (.5, .45, .42), "petal_yellow"); m.box((0, -.15, 1.42), (.2, .04, .3), "petal_red"); m.roof(.85, .8, .42, 1.64, "roof_tile", "petal_red", trim="gold")
    [m.cyl((x, -.3, 1.24), (x, -.3, 1.34), .05, .06, "gold", 8) for x in (-.25, .25)]; [bloom(m, x, -.3, 1.38, c, .05) for x, c in ((-.25, "petal_pink"), (.25, "petal_white"))]; m.cyl((0, -.33, 1.24), (0, -.33, 1.44), .008, .008, "petal_red", 4)
@kind("signpost")
def _(m): m.cyl((0, 0, 0), (0, 0, 1.9), .06, .05, "wood_dark", 7); [m.box((e * .22, -.07, z), (.8, .05, .24), c) for e, z, c in ((1, 1.66, "wood_pale"), (-1, 1.34, "wood_yellow"), (1, 1.02, "wood_teal"))]; [m.add([(e * .62, -.045, z + .12), (e * .62, -.045, z - .12), (e * .78, -.045, z)], [(0, 1, 2), (2, 1, 0)], c) for e, z, c in ((1, 1.66, "wood_pale"), (-1, 1.34, "wood_yellow"), (1, 1.02, "wood_teal"))]
@kind("lanternpost")
def _(m):
    m.cyl((0, 0, 0), (0, 0, 2.7), .05, .04, "bamboo", 7); m.tube([(0, 0, 2.6), (.3, 0, 2.85), (.6, 0, 2.7)], .03, "bamboo", .7, 6); m.cyl((.58, 0, 2.7), (.58, 0, 2.5), .008, .008, "rope", 4); m.ball((.58, 0, 2.3), (.2, .2, .22), "lantern_red", 12, 8); m.cyl((.58, 0, 2.5), (.58, 0, 2.53), .1, .1, "gold", 10); m.cyl((.58, 0, 2.07), (.58, 0, 2.1), .1, .1, "gold", 10); m.cyl((.58, 0, 2.08), (.58, 0, 1.88), .03, .05, "petal_yellow", 6)
    [bloom(m, .07 * math.cos(a), .07 * math.sin(a), .9 + i * .1, PET[i % 6], .05) for i, a in enumerate([k * 1.3 for k in range(6)])]
@kind("flagpole")
def _(m): m.cyl((0, 0, 0), (0, 0, 3.1), .035, .025, "bamboo", 6); [m.add([(.03, 0, 3.0 - i * .46), (.5 - i * .03, .03, 2.95 - i * .46), (.44 - i * .03, .05, 2.6 - i * .46), (.03, 0, 2.58 - i * .46)], [(0, 1, 2, 3), (3, 2, 1, 0)], c) for i, c in enumerate(("petal_blue", "petal_yellow", "petal_red", "petal_white", "petal_orange"))]
@kind("parasol")
def _(m):
    m.cyl((0, 0, 0), (0, 0, 2.5), .04, .035, "white", 7); m.cyl((0, 0, 0), (0, 0, .12), .3, .28, "stone", 12); n = 10
    for k in range(n): a, b = k * 2 * pi / n, (k + 1) * 2 * pi / n; c = ["petal_red", "petal_yellow", "petal_blue", "petal_white"][k % 2 * 2 + (k // 5) % 2] if 0 else ("petal_red" if k % 2 else "petal_white"); m.add([(0, 0, 2.6), (1.35 * math.cos(a), 1.35 * math.sin(a), 2.05), (1.35 * math.cos(b), 1.35 * math.sin(b), 2.05)], [(0, 1, 2), (2, 1, 0)], c)
@kind("trough")
def _(m): m.box((0, 0, .2), (1.3, .5, .4), "trunk_pale"); m.box((0, 0, .41), (1.15, .36, .03), "straw"); [blade(m, U(-.5, .5), U(-.12, .12), U(.5, .62), .15, "rice_ripe") for _ in range(16)]
@kind("cartwheel")
def _(m): m.tube([(.5 * math.cos(a), 0, .52 + .5 * math.sin(a)) for a in [k * pi / 8 for k in range(17)]], .05, "trunk", 1, 6); [m.cyl((0, 0, .52), (.48 * math.cos(a), 0, .52 + .48 * math.sin(a)), .025, .025, "trunk_pale", 5) for a in [k * pi / 4 for k in range(8)]]; m.ball((0, 0, .52), (.1, .08, .1), "trunk", 8, 6)

# ---------- town things ----------
@kind("aboard")
def _(m): [m.box((0, e * .17, .5), (.62, .04, 1.0), "wood_dark", (e * .16, 0, 0)) for e in (-1, 1)]; m.box((0, -.20, .52), (.5, .03, .82), "board", (-.16, 0, 0)); [m.box((U(-.03, .03), -.235 + .025 * i, .74 - i * .15), (.34 - .06 * (i % 2), .012, .03), "petal_white") for i in range(4)]
@kind("bin")
def _(m): m.cyl((0, 0, 0), (0, 0, .8), .22, .26, "pot_green", 12); m.ball((0, 0, .82), (.27, .27, .12), "green", 12, 6); m.box((0, -.25, .72), (.22, .05, .1), "black")
@kind("cone")
def _(m): m.box((0, 0, .02), (.36, .36, .04), "petal_orange"); m.cyl((0, 0, .04), (0, 0, .62), .14, .03, "petal_orange", 12); m.cyl((0, 0, .28), (0, 0, .4), .095, .073, "petal_white", 12)
@kind("vending")
def _(m): m.box((0, 0, .95), (.95, .7, 1.9), "petal_red"); m.box((-.1, -.36, 1.15), (.64, .03, 1.2), "glass"); [m.cyl((-.34 + .16 * (k % 4), -.38, .68 + .29 * (k // 4)), (-.34 + .16 * (k % 4), -.38, .86 + .29 * (k // 4)), .045, .045, ["petal_yellow", "petal_blue", "leaf_light", "petal_orange"][(k + k // 4) % 4], 8) for k in range(16)]; m.box((.35, -.37, 1.1), (.14, .03, .4), "screen"); m.box((-.1, -.36, .3), (.6, .03, .22), "black")
@kind("newsrack")
def _(m): m.box((0, .1, .6), (1.1, .1, 1.2), "wood_pale"); [m.box((-.35 + .35 * (k % 3), 0, .3 + .36 * (k // 3)), (.29, .05, .3), PET[k % 6], (-.2, 0, 0)) for k in range(9)]
@kind("icebox")
def _(m): m.box((0, 0, .3), (.95, .55, .6), "petal_orange"); m.box((0, 0, .64), (1.0, .6, .09), "petal_white"); [m.cyl((-.3 + i * .2, 0, .68), (-.3 + i * .2, 0, .93), .05, .05, PET[i], 8) for i in range(4)]
@kind("coffeetable")
def _(m): m.cyl((0, 0, .70), (0, 0, .74), .4, .4, "wood_pale", 16); m.cyl((0, 0, 0), (0, 0, .7), .04, .04, "black", 6); m.cyl((0, 0, 0), (0, 0, .03), .25, .25, "black", 12); [m.cyl((x, y, .74), (x, y, .9), .04, .055, c, 8) for x, y, c in ((-.15, .05, "trunk"), (.15, -.05, "leaf_light"))]; m.cyl((0, .2, .74), (0, .2, .86), .05, .06, "pot_white", 8); bloom(m, 0, .2, .95, "petal_pink", .06); [(m.box((e * .7, 0, .42), (.4, .4, .05), "wood_dark"), [m.box((e * .7 + a, b, .2), (.04, .04, .4), "wood_dark") for a in (-.16, .16) for b in (-.16, .16)]) for e in (-1, 1)]

# ---------- strings of flags and lanterns between two points ----------
nS = [max([int(w[1]) for w in (re.match(r"decor_(?:flags|lanterns|lights|mast)_(\d+)$", o.name) for o in bpy.data.objects) if w] or [0])]
def rope(a, b, what="flags", sag=.5, step=None):
    nS[0] += 1; m = M(); a, b = Vector(a), Vector(b); L = (b - a).length; f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); n = 10; d = (b - a).normalized()
    for i in range(n): m.cyl(f(i / n), f((i + 1) / n), .012, .012, "rope", 4)
    step = step or (.42 if what == "flags" else 1.25); k = int(L / step)
    for i in range(1, k):
        p = f(i / k)
        if what == "flags": w = d * .16; m.add([p - w, p + w, p - Vector((0, 0, .38))], [(0, 1, 2), (2, 1, 0)], PET[i % 6] if i % 6 != 4 else "petal_blue")
        elif what == "lanterns": c = LAN[i % 5]; m.ball(p - Vector((0, 0, .27)), (.16, .16, .18), c, 10, 7); [m.cyl(p - Vector((0, 0, z)), p - Vector((0, 0, z + .03)), .08, .08, "gold", 8) for z in (.08, .43)]; m.cyl(p - Vector((0, 0, .46)), p - Vector((0, 0, .62)), .015, .035, "petal_yellow", 5)
        else: m.ball(p - Vector((0, 0, .07)), (.045, .045, .06), "lantern_gold", 6, 5)
    m.obj(f"decor_{what}_{nS[0]:03d}", "Decor"); return f
def mast(x, y, h): m = M(); m.cyl((0, 0, 0), (0, 0, h), .07, .05, "bamboo", 7); m.cyl((0, 0, .25), (0, 0, .35), .1, .1, "petal_red", 8); m.cyl((0, 0, h - .4), (0, 0, h - .3), .08, .08, "petal_red", 8); m.ball((0, 0, h), (.09, .09, .11), "gold", 8, 6); nS[0] += 1; m.obj(f"decor_mast_{nS[0]:03d}", "Decor", (x, y, 0))


def hang(kind, x, y, z, rz=0, k=1): COUNT[kind] = COUNT.get(kind, 0) + 1; return place(KIND[kind], f"decor_{kind}_{COUNT[kind]:03d}", "Decor", (x, y, z), rz, k)

# ---------- inside a room ----------
def flat_(m, pts, c): n = len(pts); m.add(pts, [tuple(range(n)), tuple(reversed(range(n)))], c)
for i, (a, b, c) in enumerate([("petal_red", "petal_yellow", "petal_white"), ("petal_blue", "petal_white", "petal_yellow"), ("petal_purple", "petal_pink", "petal_white"), ("pot_green", "fur_cream", "petal_orange")]):
    @kind(f"rug{i}")
    def _(m):
        m.box((0, 0, .008), (3.0, 1.7, .016), a); m.box((0, 0, .011), (2.75, 1.45, .016), b); m.box((0, 0, .014), (2.5, 1.2, .016), a); [flat_(m, [(x - .2, 0, .0235), (x, -.3, .0235), (x + .2, 0, .0235), (x, .3, .0235)], c) for x in (-.9, -.45, 0, .45, .9)]; [m.box((e * 1.56, -.78 + k * .13, .008), (.12, .03, .01), c) for e in (-1, 1) for k in range(13)]
for i, c in enumerate(("petal_pink", "petal_yellow", "petal_blue", "petal_white")):
    @kind(f"curtain{i}")
    def _(m):
        m.cyl((-1, 0, 0), (1, 0, 0), .025, .025, "wood_dark", 7); [m.ball((e * 1.02, 0, 0), (.05, .05, .05), "gold", 8, 6) for e in (-1, 1)]
        for e in (-1, 1):
            for k in range(5): x0, x1 = e * (.98 - k * .10), e * (.98 - (k + 1) * .10); d0, d1 = (-.03, -.09) if k % 2 else (-.09, -.03); w = .62; flat_(m, [(x0, d0, -.02), (x1, d1, -.02), (e * .98 - (e * .98 - x1) * w, d1, -.95), (e * .98 - (e * .98 - x0) * w, d0, -.95)], c); flat_(m, [(e * .98 - (e * .98 - x0) * w, d0, -.95), (e * .98 - (e * .98 - x1) * w, d1, -.95), (x1, d1, -1.55), (x0, d0, -1.55)], c)
            m.box((e * .83, -.06, -.95), (.34, .12, .06), "gold")
@kind("clock")
def _(m): m.cyl((0, 0, 0), (0, -.05, 0), .24, .24, "petal_red", 24); m.cyl((0, -.05, 0), (0, -.06, 0), .2, .2, "petal_white", 24); m.box((.05, -.065, .05), (.13, .01, .025), "black", (0, -.8, 0)); m.box((-.02, -.065, .07), (.02, .01, .16), "black"); [m.ball((.165 * math.cos(k * pi / 6), -.062, .165 * math.sin(k * pi / 6)), (.012, .006, .012), "black", 5, 4) for k in range(12)]
@kind("calendar")
def _(m): m.box((0, 0, 0), (.46, .03, .62), "petal_white"); m.box((0, -.018, .2), (.42, .01, .18), "petal_red"); [m.box((-.15 + .1 * (k % 4), -.018, .05 - .09 * (k // 4)), (.06, .01, .05), "petal_orange" if k % 7 == 5 else "fur_grey") for k in range(16)]
@kind("shelf")
def _(m):
    for z in (0, .5): m.box((0, -.12, z), (1.3, .26, .04), "wood_pale"); [m.box((e * .5, -.06, z - .07), (.03, .12, .12), "wood_dark") for e in (-1, 1)]
    [m.box((-.55 + k * .085, -.12, .16 + .02 * (k % 3)), (.065, .18, .28 + .04 * (k % 3)), PET[k % 6]) for k in range(8)]; m.ball((.3, -.12, .12), (.1, .09, .1), "pot_blue", 9, 6); [m.ball((.3 + .07 * math.cos(a), -.12 + .05 * math.sin(a), .27), (.06, .06, .1), "leaf_light", 6, 5) for a in (0, 2, 4)]; m.box((-.4, -.12, .66), (.24, .04, .28), "gold"); m.box((-.4, -.145, .66), (.19, .01, .23), "petal_blue"); m.ball((0, -.12, .61), (.09, .08, .09), "petal_pink", 9, 6); m.cyl((.38, -.12, .52), (.38, -.12, .72), .06, .04, "petal_yellow", 9); m.ball((.38, -.12, .76), (.05, .05, .05), "gold", 7, 5)
@kind("fairylights")
def _(m): [(m.cyl((-1.5 + k * .25, 0, -.18 * abs(math.sin(k * pi / 4))), (-1.5 + (k + 1) * .25, 0, -.18 * abs(math.sin((k + 1) * pi / 4))), .008, .008, "rope", 4), m.ball((-1.5 + k * .25, -.02, -.05 - .18 * abs(math.sin(k * pi / 4))), (.035, .035, .05), "lantern_gold", 6, 5)) for k in range(12)]
@kind("walllantern")
def _(m): m.tube([(0, 0, 0), (0, -.2, .08), (0, -.3, 0)], .018, "gold", 1, 5); m.ball((0, -.3, -.2), (.13, .13, .16), "lantern_gold", 12, 8); m.cyl((0, -.3, -.06), (0, -.3, -.03), .07, .07, "gold", 9); m.cyl((0, -.3, -.37), (0, -.3, -.34), .07, .07, "gold", 9)
@kind("cushions")
def _(m): [m.ball((x, y, z), (.27, .27, .1), c, 12, 7) for x, y, z, c in ((0, 0, .1, "petal_orange"), (.55, .1, .1, "petal_blue"), (.05, .02, .27, "petal_yellow"))]
@kind("hangplant")
def _(m): [m.cyl((.1 * math.cos(a), .1 * math.sin(a), 0), (0, 0, .5), .006, .006, "rope", 4) for a in (0, 2.1, 4.2)]; m.cyl((0, 0, -.12), (0, 0, .04), .09, .14, "pot_white", 11); [m.tube([(0, 0, .05), (.18 * math.cos(a), .18 * math.sin(a), .04), (.24 * math.cos(a), .24 * math.sin(a), -.2 - .1 * (k % 3))], .03, LEAF[k % 3], .5, 5) for k, a in enumerate([j * .8 for j in range(8)])]
@kind("floorlamp")
def _(m): m.cyl((0, 0, 0), (0, 0, .04), .18, .18, "black", 14); m.cyl((0, 0, 0), (0, 0, 1.5), .02, .02, "black", 6); m.cyl((0, 0, 1.4), (0, 0, 1.75), .24, .15, "lantern_gold", 16)
@kind("krama_wall")
def _(m): flat_(m, [(-.7, 0, .2), (.7, 0, .2), (.66, 0, -.2), (-.66, 0, -.2)], "petal_white"); [flat_(m, [(-.66 + k * .16, -.008, .2), (-.58 + k * .16, -.008, .2), (-.57 + k * .156, -.008, -.2), (-.64 + k * .156, -.008, -.2)], "petal_red") for k in range(9)]; [flat_(m, [(-.69, -.012, z + .03), (.69, -.012, z + .03), (.69, -.012, z - .03), (-.69, -.012, z - .03)], "petal_red") for z in (-.12, 0, .12)]
@kind("toys")
def _(m): m.ball((0, 0, .14), (.14, .14, .14), "petal_red", 12, 8); m.ball((.4, .1, .18), (.13, .11, .15), "fur_brown", 9, 7); m.ball((.4, .06, .4), (.11, .1, .1), "fur_brown", 9, 7); [m.ball((.4 + e * .09, .08, .49), (.04, .03, .04), "fur_brown", 6, 5) for e in (-1, 1)]; [m.box((-.4 + x, y, z), (.14, .14, .14), c) for x, y, z, c in ((0, 0, .07, "petal_blue"), (.17, .05, .07, "petal_yellow"), (.08, .02, .21, "pot_green"))]
for i, (a, b) in enumerate([("petal_yellow", "petal_red"), ("petal_blue", "petal_white"), ("petal_pink", "petal_purple"), ("pot_green", "petal_yellow")]):
    @kind(f"poster{i}")
    def _(m): m.box((0, 0, 0), (.62, .02, .86), "petal_white"); m.box((0, -.012, 0), (.56, .01, .8), a); m.cyl((0, -.016, .1), (0, -.02, .1), .2, .2, b, 20); [m.box((0, -.018, -.2 - k * .08), (.4 - .1 * k, .01, .035), b) for k in range(3)]

# ---------- on a balcony or a wall outside ----------
@kind("balconyplants")
def _(m): m.box((0, 0, .1), (1.5, .2, .2), "pot_white"); [(m.ball((-.6 + k * .2, 0, .24), (.13, .12, .13), LEAF[k % 3], 7, 5), bloom(m, -.6 + k * .2, -.09, .3 + .05 * (k % 2), PET[k % 6], .055)) for k in range(7)]; [m.tube([(-.6 + k * .3, -.1, .2), (-.58 + k * .3, -.16, 0), (-.6 + k * .3, -.14, -.3 - .1 * (k % 2))], .035, LEAF[k % 3], .5, 5) for k in range(5)]
@kind("balconylaundry")
def _(m): m.cyl((-1, 0, 0), (1, 0, 0), .012, .012, "rope", 4); [flat_(m, [(x - w / 2, 0, 0), (x + w / 2, 0, 0), (x + w / 2, -.03, -h), (x - w / 2, -.03, -h)], c) for x, w, h, c in ((-.75, .36, .5, "petal_blue"), (-.3, .42, .62, "petal_white"), (.15, .3, .42, "petal_red"), (.6, .46, .66, "petal_yellow"))]
@kind("starlamp")
def _(m):
    for k in range(10): a, b = pi / 2 + k * pi / 5, pi / 2 + (k + 1) * pi / 5; p, q = (.34, .14)[k % 2], (.14, .34)[k % 2]; [m.add([(0, e * .1, 0), (p * math.cos(a), 0, p * math.sin(a)), (q * math.cos(b), 0, q * math.sin(b))], [(0, 1, 2), (2, 1, 0)], "lantern_red" if k % 2 else "lantern_gold") for e in (-1, 1)]

# ---------- on the river ----------
def hull(m, L, W, c, trim):
    n = 14; f = lambda t: (W * (1 - abs(t) ** 2.6) ** .7 + .03, .34 + .55 * abs(t) ** 3.2)
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; (wa, za), (wb, zb) = f(a), f(b); A, B = a * L / 2, b * L / 2
        for e in (-1, 1): flat_(m, [(A, e * wa, za), (B, e * wb, zb), (B, e * wb * .45, zb - .42), (A, e * wa * .45, za - .42)], c); flat_(m, [(A, e * (wa + .02), za + .05), (B, e * (wb + .02), zb + .05), (B, e * (wb + .02), zb - .07), (A, e * (wa + .02), za - .07)], trim)
        flat_(m, [(A, -wa * .8, za - .2), (B, -wb * .8, zb - .2), (B, wb * .8, zb - .2), (A, wa * .8, za - .2)], "wood_pale")
@kind("festivalboat")
def _(m):
    hull(m, 6.4, .62, "petal_red", "gold"); [m.box((x, 0, .36), (.22, 1.0, .05), "wood_dark") for x in (-1.6, 0, 1.6)]
    for e in (-1, 1): m.cyl((e * 2.9, 0, .8), (e * 2.9, 0, 2.3), .03, .03, "gold", 6); m.ball((e * 2.9, 0, 2.1), (.2, .2, .22), "lantern_red", 11, 8)
    for k in range(9): t = k / 8; x, z = -2.9 + 5.8 * t, 2.3 - 1.6 * t * (1 - t); m.ball((x, 0, z - .12), (.07, .07, .09), LAN[k % 5], 7, 5); k < 8 and m.cyl((x, 0, z), (x + .725, 0, 2.3 - 1.6 * (t + .125) * (.875 - t)), .01, .01, "rope", 4)
@kind("roofboat")
def _(m):
    hull(m, 5.4, .85, "wood_teal", "petal_yellow"); [m.cyl((x, e * .62, .3), (x, e * .62, 1.55), .03, .03, "bamboo", 6) for x in (-1.2, 1.2) for e in (-1, 1)]; n = 8
    for i in range(n): a, b = pi * i / n, pi * (i + 1) / n; flat_(m, [(-1.5, .8 * math.cos(a), 1.5 + .5 * math.sin(a)), (1.5, .8 * math.cos(a), 1.5 + .5 * math.sin(a)), (1.5, .8 * math.cos(b), 1.5 + .5 * math.sin(b)), (-1.5, .8 * math.cos(b), 1.5 + .5 * math.sin(b))], "straw" if i % 2 else "bamboo")
    [m.ball((e * 1.5, 0, 1.45), (.14, .14, .16), "lantern_gold", 10, 7) for e in (-1, 1)]; [m.cyl((x, .3, .4), (x, .3, .6), .16, .2, "straw", 10) for x in (-.4, .2)]; [m.ball((x, .3, .64), (.15, .15, .08), c, 8, 5) for x, c in ((-.4, "petal_orange"), (.2, "petal_pink"))]
@kind("fishnet")
def _(m): [m.cyl((e * .9, 0, -1.2), (e * .9, 0, 1.5), .05, .04, "bamboo", 6) for e in (-1, 1)]; [m.cyl((-.9 + k * .2, 0, 1.4), (-.9 + k * .2, 0, .3), .006, .006, "petal_white", 3) for k in range(10)]; [m.cyl((-.9, 0, .3 + k * .18), (.9, 0, .3 + k * .18), .006, .006, "petal_white", 3) for k in range(7)]

def save_list():
    """Writes the names, so tools/story.py knows what a story may use."""
    import json, os
    json.dump(sorted(KIND), open(os.path.join(os.path.dirname(bpy.data.filepath), "parts.json"), "w"), indent=0)

# ========== THE BUILDING SET: furniture, lights, flowers, boats, party, food, walls ==========
# Every part stands on the ground at (0, 0, 0). Its main colour is a "tint_" material, so a story can change it: "color": "pink".
TN = dict(red="#e8453c", blue="#3f86d8", green="#4fa864", yellow="#ffc83a", pink="#ff8fb8", white="#fbf7ee", orange="#ff8f3c", purple="#9a6fe0", brown="#a8693c", cream="#f3e3c3", black="#3a3540", teal="#35a5a0", gold="#f0b93a", grey="#a9a6b0")
for n, c in TN.items():
    if "tint_" + n not in MATS: mat("tint_" + n, c, two=True)
for n, c, g in (("flame", "#ffb02e", 1), ("flame_core", "#fff2b0", 1), ("lantern_white", "#fff1cf", 1)):
    if n not in MATS: mat(n, c, glow=g)
def ring(n, r, a0=0): return [(r * math.cos(a0 + k * 2 * pi / n), r * math.sin(a0 + k * 2 * pi / n)) for k in range(n)]
def legs(m, x, y, z, c, r=.03, r2=None): [m.cyl((a, b, 0), (a * .94, b * .94, z), r2 or r, r, c, 7) for a in (-x, x) for b in (-y, y)]
def flame(m, x, y, z, s=1): m.ball((x, y, z + .05 * s), (.03 * s, .03 * s, .07 * s), "flame", 8, 6); m.ball((x, y, z + .035 * s), (.016 * s, .016 * s, .04 * s), "flame_core", 6, 5)
def rose(m, x, y, z, c, s=.07): m.ball((x, y, z), (s, s, s * .8), c, 8, 6); m.ball((x, y, z + s * .5), (s * .6, s * .6, s * .5), c, 7, 5); m.ball((x, y, z - s * .5), (s * 1.1, s * 1.1, s * .3), "leaf", 7, 4)
def cloud(m, P, c, s=.08, leaf=.5):      # flowers and leaves close together on the points P
    for x, y, z in P: rose(m, x, y, z, c if R2.random() > .35 else "petal_white", s * U(.8, 1.2)); R2.random() < leaf and m.ball((x + U(-s, s), y + U(-s, s), z - s * .4), (s * 1.1, s * .9, s * .6), PK(LEAF), 6, 4)
# ---------- chairs ----------
@kind("chair_plastic")
def _(m): c = "tint_red"; m.box((0, 0, .42), (.44, .42, .04), c); legs(m, .2, .19, .42, c, .025); [m.box((x, .2, .66), (.05, .035, .46), c) for x in (-.19, 0, .19)]; m.box((0, .2, .88), (.44, .04, .09), c); [m.box((s * .22, 0, .62), (.04, .4, .035), c) for s in (-1, 1)]; [m.cyl((s * .22, -.17, .42), (s * .22, -.17, .62), .018, .018, c, 6) for s in (-1, 1)]
@kind("stool_plastic")
def _(m): c = "tint_blue"; m.cyl((0, 0, .3), (0, 0, .34), .17, .16, c, 14); legs(m, .15, .15, .31, c, .024); [m.box((0, s * .135, .12), (.27, .02, .03), c) for s in (-1, 1)]
@kind("chair_wood")
def _(m): c = "tint_brown"; m.box((0, 0, .43), (.44, .42, .05), c); legs(m, .19, .18, .43, c, .026); [m.box((s * .19, .19, .68), (.045, .04, .5), c) for s in (-1, 1)]; [m.box((0, .19, z), (.38, .03, .07), c) for z in (.62, .76, .9)]
@kind("chair_folding")
def _(m): m.box((0, 0, .43), (.42, .4, .03), "tint_green"); m.box((0, .2, .78), (.42, .03, .22), "tint_green"); [m.cyl((s * .2, -.2, 0), (s * .2, .22, .92), .016, .016, "metal", 6) for s in (-1, 1)]; [m.cyl((s * .18, .22, 0), (s * .18, -.16, .43), .016, .016, "metal", 6) for s in (-1, 1)]
@kind("armchair")
def _(m): c = "tint_orange"; m.box((0, 0, .24), (.8, .74, .26), c); m.ball((0, -.03, .41), (.34, .33, .1), c, 12, 8); m.box((0, .33, .62), (.8, .16, .7), c); m.ball((0, .33, .96), (.4, .09, .09), c, 12, 6); [m.box((s * .37, -.02, .46), (.14, .72, .34), c) for s in (-1, 1)]; [m.ball((s * .37, -.02, .63), (.09, .37, .06), c, 8, 8) for s in (-1, 1)]; legs(m, .32, .3, .12, "wood_dark", .03)
@kind("sofa")
def _(m): c = "tint_teal"; m.box((0, 0, .25), (1.9, .78, .26), c); [m.ball((x, -.03, .42), (.42, .35, .11), c, 12, 8) for x in (-.43, .43)]; m.box((0, .34, .64), (1.9, .17, .68), c); m.ball((0, .34, .97), (.95, .1, .09), c, 14, 6); [m.box((s * .9, -.02, .46), (.15, .76, .36), c) for s in (-1, 1)]; [m.ball((s * .9, -.02, .64), (.09, .39, .06), c, 8, 8) for s in (-1, 1)]; legs(m, .85, .32, .13, "wood_dark", .035); m.box((.62, .1, .6), (.34, .12, .34), "petal_yellow", (-.3, .25, 0)); m.box((-.6, .1, .6), (.34, .12, .34), "petal_white", (-.3, -.2, 0))
@kind("chair_office")
def _(m): [m.cyl((0, 0, .09), (.27 * math.cos(a), .27 * math.sin(a), .05), .025, .02, "tint_black", 6) for a in [k * 1.257 for k in range(5)]]; [m.ball((x, y, .035), (.035, .035, .035), "black", 7, 5) for x, y in ring(5, .27)]; m.cyl((0, 0, .08), (0, 0, .42), .03, .03, "metal", 8); m.box((0, 0, .46), (.5, .48, .09), "tint_blue"); m.box((0, .25, .84), (.46, .07, .58), "tint_blue"); [m.box((s * .27, 0, .66), (.05, .3, .035), "black") for s in (-1, 1)]
@kind("stool_bar")
def _(m): m.cyl((0, 0, 0), (0, 0, .03), .2, .2, "metal", 14); m.cyl((0, 0, .03), (0, 0, .7), .025, .025, "metal", 8); m.cyl((0, 0, .7), (0, 0, .78), .17, .18, "tint_red", 14)
@kind("bench_wood")
def _(m): c = "tint_brown"; [m.box((0, y, .43), (1.5, .11, .04), c) for y in (-.13, 0, .13)]; [m.box((0, .2, z), (1.5, .03, .1), c) for z in (.62, .78)]; [(m.box((x, 0, .2), (.06, .34, .42), "black"), m.box((x, .2, .62), (.06, .05, .46), "black")) for x in (-.62, .62)]
@kind("bench_stone")
def _(m): m.box((0, 0, .42), (1.4, .42, .09), "tint_grey"); [m.box((x, 0, .19), (.16, .34, .38), "tint_grey") for x in (-.5, .5)]
@kind("throne")
def _(m): c = "tint_red"; m.box((0, .05, .1), (1.2, 1.0, .2), "gold"); m.box((0, .1, .42), (.86, .7, .44), "gold"); m.box((0, .06, .67), (.72, .62, .09), c); m.box((0, .4, 1.2), (.86, .12, 1.1), "gold"); m.box((0, .33, 1.16), (.66, .05, .9), c); [m.cyl((s * .43, .4, .6), (s * .43, .4, 1.9), .06, .05, "gold", 10) for s in (-1, 1)]; [m.ball((s * .43, .4, 1.96), (.08, .08, .1), "gold", 10, 7) for s in (-1, 1)]; m.ball((0, .4, 1.8), (.24, .06, .22), "gold", 12, 8); [m.box((s * .42, .05, .88), (.1, .6, .08), "gold") for s in (-1, 1)]
# ---------- tables and furniture ----------
@kind("table_round")
def _(m): m.cyl((0, 0, .68), (0, 0, .73), .5, .52, "tint_white", 24); m.cyl((0, 0, .04), (0, 0, .68), .05, .05, "metal", 9); m.cyl((0, 0, 0), (0, 0, .05), .28, .22, "metal", 16)
@kind("table_wood")
def _(m): m.box((0, 0, .71), (1.3, .75, .06), "tint_brown"); legs(m, .57, .3, .69, "tint_brown", .04); [m.box((0, s * .3, .63), (1.1, .03, .09), "tint_brown") for s in (-1, 1)]
@kind("table_folding")
def _(m): m.box((0, 0, .7), (1.2, .7, .035), "tint_red"); [m.cyl((x, s * .28, 0), (x, -s * .28, .69), .018, .018, "metal", 6) for x in (-.5, .5) for s in (-1, 1)]
@kind("table_cloth")
def _(m):
    m.cyl((0, 0, .03), (0, 0, .72), .66, .6, "tint_pink", 28); m.cyl((0, 0, .72), (0, 0, .745), .6, .6, "tint_pink", 28); m.cyl((0, 0, .746), (0, 0, .756), .44, .44, "petal_white", 24)
@kind("table_long")
def _(m): m.box((0, 0, .72), (2.5, .75, .05), "tint_white"); m.box((0, -.37, .44), (2.5, .02, .56), "tint_white"); m.box((0, -.385, .68), (2.5, .02, .05), "gold"); legs(m, 1.15, .3, .7, "wood_dark", .035)
@kind("table_low")
def _(m): m.cyl((0, 0, .27), (0, 0, .32), .46, .46, "tint_brown", 22); legs(m, .28, .28, .28, "tint_brown", .03)
@kind("table_stone")
def _(m): m.cyl((0, 0, .66), (0, 0, .74), .58, .58, "tint_grey", 20); m.cyl((0, 0, 0), (0, 0, .66), .24, .17, "tint_grey", 12)
@kind("desk")
def _(m): m.box((0, 0, .73), (1.3, .65, .05), "tint_brown"); m.box((.45, 0, .37), (.36, .58, .68), "tint_brown"); [m.box((.45, -.3, z), (.3, .02, .17), "tint_cream") for z in (.18, .39, .6)]; [m.ball((.45, -.325, z), (.025, .02, .025), "metal", 6, 5) for z in (.18, .39, .6)]; [m.box((-.6, y, .36), (.05, .05, .72), "tint_brown") for y in (-.28, .28)]
@kind("bed")
def _(m): m.box((0, 0, .2), (1.4, 2.0, .2), "wood_dark"); legs(m, .62, .92, .16, "wood_dark", .05); m.box((0, -.05, .38), (1.34, 1.9, .2), "tint_white"); m.box((0, -.35, .46), (1.42, 1.3, .12), "tint_blue"); [m.ball((x, .7, .53), (.28, .17, .09), "petal_white", 10, 7) for x in (-.33, .33)]; m.box((0, 1.0, .6), (1.46, .08, .85), "wood_dark")
@kind("cabinet")
def _(m): m.box((0, 0, .46), (1.2, .45, .84), "tint_brown"); m.box((0, 0, .9), (1.28, .5, .05), "wood_dark"); [(m.box((x, -.23, .46), (.54, .02, .72), "tint_cream"), m.ball((x * .25, -.25, .5), (.025, .02, .025), "gold", 6, 5)) for x in (-.29, .29)]
@kind("wardrobe")
def _(m): m.box((0, 0, .98), (1.15, .55, 1.9), "tint_brown"); m.box((0, 0, 1.96), (1.23, .61, .07), "wood_dark"); [m.box((x, -.28, 1.0), (.5, .02, 1.7), "tint_cream") for x in (-.27, .27)]; [m.cyl((x, -.31, .9), (x, -.31, 1.15), .015, .015, "gold", 6) for x in (-.05, .05)]; m.box((.27, -.295, 1.25), (.34, .01, .9), "glass")
@kind("bookcase")
def _(m):
    m.box((0, .15, .9), (1.1, .03, 1.8), "tint_brown"); [m.box((s * .54, 0, .9), (.04, .32, 1.8), "tint_brown") for s in (-1, 1)]
    for k in range(5):
        z = .02 + k * .44; m.box((0, 0, z), (1.1, .32, .04), "tint_brown"); x = -.48
        while k < 4 and x < .42: w = U(.04, .08); h = U(.22, .34); m.box((x + w / 2, 0, z + .02 + h / 2), (w * .9, .22, h), PK(PET)); x += w if R2.random() > .1 else w + .12
@kind("tv")
def _(m): m.box((0, 0, .2), (1.4, .4, .4), "tint_brown"); m.box((0, 0, .44), (.4, .2, .05), "black"); m.box((0, 0, .5), (.06, .05, .12), "black"); m.box((0, 0, .88), (1.15, .06, .7), "black"); m.box((0, -.035, .88), (1.05, .01, .6), "screen")
@kind("fridge")
def _(m): m.box((0, 0, .82), (.65, .6, 1.6), "tint_white"); m.box((0, -.305, 1.15), (.66, .01, .015), "black"); [m.cyl((-.25, -.33, a), (-.25, -.33, b), .016, .016, "metal", 6) for a, b in ((.7, 1.05), (1.24, 1.48))]; m.box((.1, -.31, 1.35), (.12, .01, .14), "petal_yellow"); m.box((.16, -.31, .9), (.1, .01, .1), "petal_pink")
@kind("fan_stand")
def _(m): m.cyl((0, 0, 0), (0, 0, .05), .22, .18, "tint_blue", 16); m.cyl((0, 0, .05), (0, 0, 1.05), .022, .022, "metal", 8); m.cyl((0, .06, 1.12), (0, -.04, 1.12), .09, .07, "tint_blue", 12); [m.ball((.12 * math.cos(a), -.07, 1.12 + .12 * math.sin(a)), (.1, .012, .1), "tint_blue", 8, 5) for a in (.5, 2.6, 4.7)]; [m.tube([(r * math.cos(k * pi / 10), -.08, 1.12 + r * math.sin(k * pi / 10)) for k in range(21)], .006, "metal", 1, 4) for r in (.12, .19, .26)]
@kind("mirror")
def _(m): m.box((0, .06, .85), (.62, .05, 1.6), "tint_gold", (-.07, 0, 0)); m.box((0, .025, .85), (.5, .02, 1.46), "glass", (-.07, 0, 0)); m.box((0, .2, .5), (.05, .04, 1.05), "wood_dark", (.25, 0, 0))
@kind("picture")
def _(m): m.box((0, .02, 0), (.75, .04, .58), "tint_gold"); m.box((0, -.005, 0), (.62, .02, .45), "petal_blue"); m.ball((.14, -.018, .08), (.07, .01, .07), "petal_yellow", 8, 6); m.ball((-.1, -.018, -.16), (.25, .012, .13), "leaf", 10, 6); m.ball((.2, -.018, -.18), (.18, .012, .09), "leaf_light", 10, 6)
@kind("counter")
def _(m): m.box((0, 0, .48), (1.9, .55, .96), "tint_brown"); m.box((0, -.05, .99), (2.05, .7, .06), "tint_cream"); [m.box((x, -.285, .48), (.5, .02, .7), "tint_cream") for x in (-.6, 0, .6)]
@kind("display")
def _(m): m.box((0, 0, .28), (1.5, .55, .56), "tint_white"); [m.box((0, 0, z), (1.46, .5, .025), "glass") for z in (.58, .86, 1.15)]; [m.cyl((x, y, .56), (x, y, 1.16), .015, .015, "metal", 5) for x in (-.72, .72) for y in (-.25, .25)]; [m.ball((-.55 + k * .22, 0, .66), (.08, .08, .07), PET[k % 6], 8, 6) for k in range(6)]; [m.cyl((-.5 + k * .25, 0, .875), (-.5 + k * .25, 0, .97), .07, .06, PET[(k + 2) % 6], 9) for k in range(5)]
@kind("rug_round")
def _(m): [m.cyl((0, 0, 0), (0, 0, .012 + k * .003), r, r, c, 32) for k, (r, c) in enumerate(((1.1, "tint_red"), (.9, "petal_white"), (.78, "tint_red"), (.36, "petal_yellow")))]
@kind("mat_reed")
def _(m): m.box((0, 0, .01), (2.0, 1.4, .02), "tint_cream"); [m.box((0, y, .021), (2.0, .05, .006), "tint_red") for y in (-.6, -.5, .5, .6)]; [m.box((x, 0, .022), (.05, 1.4, .006), "tint_green") for x in (-.9, .9)]
# ---------- lights ----------
@kind("lantern_round")
def _(m): m.ball((0, 0, -.36), (.24, .24, .2), "lantern_red", 14, 9); [m.cyl((0, 0, z), (0, 0, z + .04), .1, .1, "gold", 10) for z in (-.19, -.57)]; m.cyl((0, 0, -.16), (0, 0, 0), .008, .008, "gold", 4); m.cyl((0, 0, -.8), (0, 0, -.57), .035, .015, "petal_yellow", 7)
@kind("lantern_long")
def _(m): m.cyl((0, 0, -.72), (0, 0, -.2), .15, .15, "lantern_gold", 14); [m.cyl((0, 0, z), (0, 0, z + .035), .16, .16, "wood_dark", 14) for z in (-.74, -.2)]; m.cyl((0, 0, -.17), (0, 0, 0), .008, .008, "black", 4)
@kind("lantern_paper")
def _(m): m.box((0, 0, .2), (.26, .26, .34), "lantern_white"); [m.box((x, y, .2), (.025, .025, .4), "tint_brown") for x in (-.13, .13) for y in (-.13, .13)]; [m.box((0, 0, z), (.3, .3, .025), "tint_brown") for z in (.02, .38)]
@kind("lantern_lotus")
def _(m): m.cyl((0, 0, 0), (0, 0, .03), .2, .22, "leaf", 14); [m.ball((r * math.cos(a), r * math.sin(a), z), (.1, .1, .07), "lantern_pink", 7, 5) for r, z, n, o in ((.16, .06, 8, 0), (.09, .11, 6, .4)) for a in [o + k * 2 * pi / n for k in range(n)]]; flame(m, 0, 0, .14, .9)
@kind("lantern_star")
def _(m):
    P = [(r * math.sin(k * pi / 5), 0, -.42 + r * math.cos(k * pi / 5)) for k in range(10) for r in [(.36, .15)[k % 2]]]
    for s in (-1, 1): [m.add([P[k], P[(k + 1) % 10], (0, s * .1, -.42)], [(0, 1, 2), (2, 1, 0)], "lantern_gold") for k in range(10)]
    m.cyl((0, 0, -.07), (0, 0, 0), .008, .008, "black", 4); [m.cyl((x, 0, -.95), (x, 0, -.68), .006, .006, "petal_red", 4) for x in (-.16, 0, .16)]
@kind("lamp_table")
def _(m): m.cyl((0, 0, 0), (0, 0, .03), .1, .09, "gold", 12); m.cyl((0, 0, .03), (0, 0, .26), .05, .025, "tint_teal", 10); m.cyl((0, 0, .24), (0, 0, .44), .17, .1, "lantern_white", 16)
@kind("lamp_oil")
def _(m): m.cyl((0, 0, 0), (0, 0, .09), .08, .07, "gold", 10); m.ball((0, 0, .17), (.07, .07, .1), "glass", 10, 7); flame(m, 0, 0, .1, .8); m.tube([(-.08, 0, .1), (-.1, 0, .28), (0, 0, .36), (.1, 0, .28), (.08, 0, .1)], .007, "metal", 1, 5)
@kind("candles")
def _(m): m.cyl((0, 0, 0), (0, 0, .015), .17, .17, "gold", 14); [(m.cyl((x, y, .015), (x, y, h), .028, .028, "petal_white", 9), flame(m, x, y, h, .75)) for x, y, h in ((0, .05, .24), (-.08, -.03, .17), (.08, -.04, .13))]
@kind("torch")
def _(m): m.cyl((0, 0, 0), (0, 0, 1.55), .035, .045, "bamboo", 8); m.cyl((0, 0, 1.5), (0, 0, 1.66), .05, .09, "wood_dark", 9); flame(m, 0, 0, 1.66, 3)
@kind("lamp_post")
def _(m): m.cyl((0, 0, 0), (0, 0, .3), .13, .08, "tint_black", 10); m.cyl((0, 0, .3), (0, 0, 2.6), .04, .035, "tint_black", 9); m.box((0, 0, 2.62), (.5, .05, .05), "tint_black"); [(m.ball((x, 0, 2.47), (.12, .12, .13), "lantern_white", 12, 8), m.cyl((x, 0, 2.58), (x, 0, 2.62), .07, .03, "tint_black", 8)) for x in (-.25, .25)]
@kind("bulb_string")
def _(m):
    for s in (-1, 1): m.cyl((s * 1.6, 0, 0), (s * 1.6, 0, 2.5), .035, .03, "bamboo", 7); m.cyl((s * 1.6, 0, 0), (s * 1.6, 0, .1), .15, .12, "stone", 10)
    P = [(-1.6 + .2 * k, 0, 2.46 - .38 * (1 - ((k - 8) / 8) ** 2)) for k in range(17)]; m.tube(P, .009, "black", 1, 4); [(m.cyl((x, y, z - .05), (x, y, z), .018, .018, "black", 6), m.ball((x, y, z - .1), (.055, .055, .065), ["lantern_gold", "lantern_white"][k % 2], 9, 6)) for k, (x, y, z) in enumerate(P) if 0 < k < 16]
@kind("neon_heart")
def _(m): m.tube([(.42 * math.sin(a) ** 3, 0, .62 + .026 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [k * pi / 20 for k in range(41)]], .028, "lantern_pink", 1, 7); m.cyl((0, .03, 0), (0, .03, .25), .02, .02, "black", 6); m.box((0, .03, .015), (.5, .25, .03), "black")
# ---------- flowers ----------
def vase(m, c, pet, n=9, h=.3):
    m.cyl((0, 0, 0), (0, 0, h * .55), .07, .12, c, 14); m.cyl((0, 0, h * .55), (0, 0, h * .9), .12, .055, c, 14); m.cyl((0, 0, h * .9), (0, 0, h), .055, .075, c, 14)
    for k in range(n): a = k * 2.4; r = .04 + .17 * (k / n) ** .5; z = h + .34 - r * .7; m.cyl((0, 0, h * .9), (r * math.cos(a), r * math.sin(a), z), .008, .008, "stem", 4); rose(m, r * math.cos(a), r * math.sin(a), z, pet, .065)
for n, c, p in (("vase_roses", "pot_white", "tint_red"), ("vase_sunny", "pot_blue", "tint_yellow"), ("vase_pink", "pot_green", "tint_pink")):
    @kind(n)
    def _(m): vase(m, c, p)
@kind("bouquet")
def _(m): m.cyl((0, 0, 0), (0, 0, .3), .03, .19, "tint_pink", 12); cloud(m, [(r * math.cos(a), r * math.sin(a), .36 - r * .35) for r, n in ((0, 1), (.1, 5), (.19, 9)) for a in [k * 2 * pi / n for k in range(n)]], "petal_red", .065)
@kind("flower_basket")
def _(m): m.cyl((0, 0, 0), (0, 0, .24), .2, .28, "bamboo", 14); m.tube([(-.27, 0, .22), (-.2, 0, .55), (0, 0, .68), (.2, 0, .55), (.27, 0, .22)], .018, "bamboo", 1, 6); cloud(m, [(U(-.22, .22), U(-.22, .22), .3 + U(0, .09)) for _ in range(17)], "tint_pink", .07)
@kind("flower_arch")
def _(m):
    P = [(-1.25, 0, 0), (-1.25, 0, .6), (-1.25, 0, 1.2), (-1.22, 0, 1.7)] + [(-1.2 * math.cos(a), 0, 1.75 + .85 * math.sin(a)) for a in [k * pi / 12 for k in range(1, 12)]] + [(1.22, 0, 1.7), (1.25, 0, 1.2), (1.25, 0, .6), (1.25, 0, 0)]; m.tube(P, .05, "wood_pale", 1, 7); [m.box((x, 0, .04), (.45, .5, .08), "stone") for x in (-1.25, 1.25)]
    Q = []
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); [Q.append(tuple(a[i] + (b[i] - a[i]) * u / 4 + U(-.1, .1) * (1 if i != 1 else 1.1) for i in range(3))) for u in range(4) for _ in range(2 if L > .3 else 1)]
    cloud(m, [q for q in Q if q[2] > .1], "tint_pink", .095, .8)
@kind("flower_stand")
def _(m): [m.cyl((x * .3, y * .3, 0), (x * .05, y * .05, .95), .02, .02, "gold", 6) for x, y in ring(3, 1)]; cloud(m, [(r * math.cos(a), r * math.sin(a), 1.25 - r * .7 + U(-.03, .03)) for r, n in ((0, 1), (.13, 6), (.26, 11), (.36, 14)) for a in [k * 2 * pi / n for k in range(n)]], "tint_red", .09, .6)
@kind("flower_wall")
def _(m): m.box((0, .06, 1.05), (2.6, .06, 2.1), "leaf_dark"); [m.box((x, .3, .04), (.1, .6, .08), "wood_dark") for x in (-1.1, 1.1)]; cloud(m, [(-1.22 + i * .2 + U(-.05, .05), 0, .1 + j * .2 + U(-.05, .05)) for i in range(13) for j in range(11)], "tint_pink", .1, .5)
@kind("flower_bed")
def _(m): m.ball((0, 0, .02), (1.0, .55, .1), "soil", 14, 6); [(m.cyl((x, y, .05), (x, y, h), .01, .01, "stem", 4), bloom(m, x, y, h, ["tint_yellow", "petal_white", "tint_yellow"][k % 3], .08)) for k in range(26) for a, r in [(k * 2.4, (k / 26) ** .5)] for x, y, h in [(.85 * r * math.cos(a), .42 * r * math.sin(a), U(.22, .36))]]
@kind("garland")
def _(m): P = [(-1 + k * .1, 0, -.4 * (1 - (k / 10 - 1) ** 2)) for k in range(21)]; m.tube(P, .015, "stem", 1, 5); [rose(m, x, y, z, ["tint_yellow", "petal_white"][k % 2], .055) for k, (x, y, z) in enumerate(P)]; [(m.cyl((x, 0, -.3), (x, 0, 0), .008, .008, "stem", 4), rose(m, x, 0, -.3, "petal_red", .06)) for x in (-1, 1)]
@kind("bonsai")
def _(m): m.box((0, 0, .06), (.42, .28, .12), "tint_blue"); m.tube([(0, 0, .12), (.06, 0, .24), (-.05, 0, .36), (.05, 0, .48)], .035, "trunk", .5, 7); [m.ball(p, (.16, .14, .07), "leaf", 9, 6) for p in ((.07, 0, .52), (-.14, .02, .38), (.17, -.02, .33))]
# ---------- boats ----------
def hull(m, L, W, H, c, inner="wood_pale", prow=.5, n=14, thick=.05):
    def sec(t, k): w = W / 2 * max(.04, (1 - abs(2 * t - 1) ** 2.6)) * k; z = H + prow * abs(2 * t - 1) ** 3; return w, z
    for k, mt, zf in ((1, c, 0), (.86, inner, .07)):
        R_ = []
        for i in range(n + 1):
            t = i / n; w, z = sec(t, k); y = (t - .5) * L; R_.append([(-w, y, z), (-w * .8, y, z * .45 + zf), (0, y, zf + .5 * prow * abs(2 * t - 1) ** 3), (w * .8, y, z * .45 + zf), (w, y, z)])
        for a, b in zip(R_, R_[1:]): [m.add([a[j], a[j + 1], b[j + 1], b[j]], [(0, 1, 2, 3), (3, 2, 1, 0)], mt) for j in range(4)]
    for s in (-1, 1): m.tube([(s * sec(i / n, .93)[0], (i / n - .5) * L, sec(i / n, 1)[1]) for i in range(n + 1)], thick, c, 1, 6)
@kind("boat_row")
def _(m): hull(m, 3.0, 1.1, .42, "tint_brown"); [m.box((0, y, .32), (.95, .24, .04), "wood_pale") for y in (-.6, .5)]; [(m.cyl((s * .5, 0, .46), (s * 1.25, -.3, .12), .022, .022, "wood_pale", 6), m.box((s * 1.34, -.34, .09), (.3, .14, .03), "wood_pale")) for s in (-1, 1)]
@kind("boat_long")
def _(m): hull(m, 7.0, .95, .38, "tint_red", prow=.9, n=20); [m.box((0, -2.2 + k * .75, .3), (.75, .2, .035), "petal_yellow") for k in range(7)]; [m.ball((s * .4, -2 + k * .8, .4), (.05, .12, .06), "gold", 7, 5) for k in range(6) for s in (-1, 1)]; m.ball((0, -3.55, 1.5), (.14, .24, .15), "gold", 9, 7); m.cyl((0, -3.45, 1.0), (0, -3.55, 1.5), .1, .09, "gold", 8); m.cyl((0, -3.5, 1.6), (0, -3.42, 1.95), .05, .005, "gold", 7); m.tube([(0, 3.4, 1.1), (0, 3.6, 1.5), (0, 3.45, 1.85)], .06, "gold", .2, 6)
@kind("boat_fishing")
def _(m): hull(m, 4.0, 1.35, .5, "tint_blue", prow=.6); m.box((0, .5, .42), (1.0, 1.3, .04), "wood_pale"); [m.cyl((x, y, .4), (x, y, 1.55), .03, .03, "wood_dark", 6) for x in (-.5, .5) for y in (-.1, 1.1)]; m.box((0, .5, 1.58), (1.3, 1.6, .06), "tint_white"); m.cyl((0, -1.1, .3), (0, -1.1, 1.9), .03, .02, "wood_dark", 6); m.ball((0, -1.1, 1.95), (.07, .07, .08), "lantern_white", 8, 6); m.cyl((.25, -.6, .2), (.25, -.6, .42), .18, .22, "bamboo", 12); [m.ball((.25 + U(-.1, .1), -.6 + U(-.1, .1), .44), (.1, .04, .035), "metal", 7, 5) for _ in range(5)]
@kind("boat_tourist")
def _(m): hull(m, 5.2, 1.7, .55, "tint_teal", prow=.55, n=16); m.box((0, .2, .3), (1.35, 3.6, .04), "wood_pale"); [m.cyl((x, y, .5), (x, y, 1.9), .03, .03, "petal_white", 6) for x in (-.68, .68) for y in (-1.4, .1, 1.6)]; m.box((0, .1, 1.95), (1.75, 3.7, .08), "tint_yellow"); [m.box((0, y, .58), (1.2, .34, .05), "tint_red") for y in (-1.0, -.2, .6, 1.4)]; [m.box((0, y + .16, .76), (1.2, .04, .34), "tint_red") for y in (-1.0, -.2, .6, 1.4)]; [m.ball((x, -1.72 + .5 * k, 1.86), (.05, .05, .06), LAN[(k + (x > 0)) % 5], 7, 5) for k in range(8) for x in (-.86, .86)]
@kind("boat_swan")
def _(m): m.ball((0, .1, .28), (.72, 1.15, .36), "tint_white", 16, 9); m.ball((0, .05, .5), (.5, .7, .16), "tint_blue", 12, 7); m.tube([(0, -.95, .45), (0, -1.25, .9), (0, -1.1, 1.4), (0, -1.28, 1.7)], .14, "tint_white", .8, 10); m.ball((0, -1.35, 1.75), (.17, .23, .17), "tint_white", 12, 8); m.cyl((0, -1.52, 1.72), (0, -1.78, 1.66), .07, .015, "petal_orange", 8); [m.ball((s * .13, -1.45, 1.8), (.025, .025, .035), "black", 6, 5) for s in (-1, 1)]; [m.ball((s * .62, .35, .55), (.14, .65, .3), "tint_white", 10, 8) for s in (-1, 1)]; [m.box((x, .35, .68), (.42, .1, .4), "petal_pink") for x in (-.24, .24)]
@kind("raft")
def _(m): [m.cyl((-.7 + k * .175, -1.3, .09), (-.7 + k * .175, 1.3, .09), .088, .088, "bamboo", 9) for k in range(9)]; [m.cyl((-.8, y, .19), (.8, y, .19), .035, .035, "wood_dark", 6) for y in (-.95, 0, .95)]; m.cyl((0, .8, .15), (0, .8, 1.5), .03, .025, "bamboo", 6); m.add([(0, .8, 1.5), (0, .8, 1.05), (.6, .82, 1.27)], [(0, 1, 2), (2, 1, 0)], "tint_red")
@kind("kayak")
def _(m): m.ball((0, 0, .15), (.34, 1.5, .17), "tint_orange", 14, 9); m.ball((0, 0, .29), (.2, .4, .05), "black", 12, 6); m.cyl((-.8, -.1, .5), (.8, .1, .36), .018, .018, "black", 6); [m.ball((s * .88, s * .1, .43 - s * .075), (.15, .07, .03), "petal_yellow", 8, 5) for s in (-1, 1)]
@kind("buoy")
def _(m): m.tube([(.3 * math.cos(a), .3 * math.sin(a), .09) for a in [k * pi / 10 for k in range(21)]], .09, "tint_red", 1, 9); [m.ball((x, y, .09), (.11, .11, .1), "petal_white", 8, 6) for x, y in ring(4, .3)]
# ---------- party and stage ----------
@kind("balloons")
def _(m): m.cyl((0, 0, 0), (0, 0, .12), .1, .09, "gold", 10); [(m.cyl((0, 0, .1), (x, y, z - .2), .004, .004, "petal_white", 3), m.ball((x, y, z), (.17, .17, .21), c, 12, 9), m.cyl((x, y, z - .24), (x, y, z - .2), .03, .012, c, 6)) for x, y, z, c in ((0, 0, 1.75, "tint_red"), (-.24, .05, 1.55, "petal_yellow"), (.25, -.04, 1.52, "petal_blue"), (-.1, -.14, 1.33, "petal_pink"), (.13, .12, 1.95, "petal_white"))]
@kind("balloon_arch")
def _(m): [m.ball((-1.35 * math.cos(a) + U(-.09, .09), U(-.1, .1), .12 + 2.25 * math.sin(a) + U(-.06, .06)), (q, q, q * 1.1), PK(["tint_pink", "petal_white", "tint_pink", "petal_yellow"]), 10, 7) for a in [k * pi / 34 for k in range(35)] for q in [U(.13, .22)]]; m.tube([(-1.35 * math.cos(a), .05, .1 + 2.25 * math.sin(a)) for a in [k * pi / 16 for k in range(17)]], .025, "metal", 1, 6); [m.cyl((x, .05, 0), (x, .05, .07), .28, .24, "metal", 14) for x in (-1.35, 1.35)]
for n, c, r in (("gift", "tint_red", "petal_yellow"), ("gift_tall", "tint_blue", "petal_white")):
    @kind(n)
    def _(m): h = .55 if "tall" in n else .32; m.box((0, 0, h / 2), (.42, .42, h), c); m.box((0, 0, h + .03), (.46, .46, .07), c); m.box((0, 0, h / 2 + .03), (.07, .47, h + .08), r); m.box((0, 0, h / 2 + .03), (.47, .07, h + .08), r); [m.ball((s * .09, 0, h + .12), (.09, .04, .06), r, 8, 6) for s in (-1, 1)]
@kind("cake_big")
def _(m): z = .04; m.cyl((0, 0, 0), (0, 0, z), .42, .42, "gold", 22); [(m.cyl((0, 0, a), (0, 0, a + .22), r, r, c, 22), [m.ball((x, y, a + .22), (.04, .04, .035), "petal_white", 6, 5) for x, y in ring(int(r * 40), r * .93)]) for a, r, c in ((.04, .36, "tint_pink"), (.26, .26, "petal_white"), (.48, .16, "tint_pink"))]; [(m.cyl((x, y, .7), (x, y, .82), .012, .012, "petal_blue", 5), flame(m, x, y, .82, .5)) for x, y in ring(5, .09)]; [rose(m, x, y, .28, "petal_red", .04) for x, y in ring(6, .31)]
@kind("speaker")
def _(m): m.box((0, 0, .6), (.55, .45, 1.2), "tint_black"); [(m.cyl((0, -.225, z), (0, -.24, z), r, r, "metal", 16), m.cyl((0, -.24, z), (0, -.25, z), r * .8, r * .5, "black", 16)) for z, r in ((.36, .2), (.82, .15), (1.06, .06))]
@kind("mic_stand")
def _(m): m.cyl((0, 0, 0), (0, 0, .03), .18, .16, "black", 14); m.cyl((0, 0, .03), (0, 0, 1.2), .014, .014, "metal", 6); m.cyl((0, .03, 1.18), (0, -.12, 1.27), .016, .024, "black", 7); m.ball((0, -.15, 1.29), (.042, .042, .042), "metal", 9, 7)
@kind("stage_floor")
def _(m): m.box((0, 0, .17), (4.0, 2.2, .34), "tint_red"); m.box((0, 0, .35), (4.06, 2.26, .04), "wood_pale"); [m.box((0, -1.25 - k * .24, .08 * (2 - k) + .0), (1.0, .26, .16 * (2 - k)), "wood_dark") for k in range(2)]; [m.ball((-1.8 + k * .4, -1.13, .27), (.04, .03, .04), "lantern_gold", 7, 5) for k in range(10)]
@kind("backdrop")
def _(m): [m.cyl((x, 0, 0), (x, 0, 2.5), .04, .04, "gold", 8) for x in (-1.6, 1.6)]; [m.box((x, .25, .03), (.1, .8, .06), "gold") for x in (-1.6, 1.6)]; m.cyl((-1.65, 0, 2.48), (1.65, 0, 2.48), .03, .03, "gold", 8); n = 32; [m.add([(-1.55 + 3.1 * k / n, .05 * (k % 2), .05), (-1.55 + 3.1 * (k + 1) / n, .05 * ((k + 1) % 2), .05), (-1.55 + 3.1 * (k + 1) / n, .05 * ((k + 1) % 2), 2.46), (-1.55 + 3.1 * k / n, .05 * (k % 2), 2.46)], [(0, 1, 2, 3), (3, 2, 1, 0)], "tint_pink") for k in range(n)]
@kind("canopy")
def _(m): [m.cyl((x, y, 0), (x, y, 2.3), .04, .04, "metal", 8) for x in (-1.5, 1.5) for y in (-1.5, 1.5)]; q = [(-1.65, -1.65, 2.25), (1.65, -1.65, 2.25), (1.65, 1.65, 2.25), (-1.65, 1.65, 2.25)]; [m.add([q[k], q[(k + 1) % 4], (0, 0, 3.15)], [(0, 1, 2), (2, 1, 0)], ["tint_red", "petal_white"][k % 2]) for k in range(4)]; [m.add([q[k], q[(k + 1) % 4], tuple(Vector(q[(k + 1) % 4]) - Vector((0, 0, .28))), tuple(Vector(q[k]) - Vector((0, 0, .28)))], [(0, 1, 2, 3), (3, 2, 1, 0)], "tint_red") for k in range(4)]
@kind("umbrella")
def _(m): m.cyl((0, 0, 0), (0, 0, .09), .24, .2, "stone", 14); m.cyl((0, 0, .09), (0, 0, 2.3), .025, .025, "wood_pale", 8); n = 10; P = ring(n, 1.25); [m.add([(*P[k], 1.9), (*P[(k + 1) % n], 1.9), (0, 0, 2.38)], [(0, 1, 2), (2, 1, 0)], ["tint_blue", "petal_white"][k % 2]) for k in range(n)]; m.ball((0, 0, 2.4), (.05, .05, .06), "gold", 7, 5)
# ---------- food for a table ----------
@kind("food_fruit")
def _(m): m.cyl((0, 0, 0), (0, 0, .05), .1, .24, "pot_white", 16); [m.ball((.13 * math.cos(a), .13 * math.sin(a), .1), (.07, .07, .07), c, 9, 7) for a, c in ((0, "petal_red"), (1.25, "petal_orange"), (2.5, "leaf_light"), (3.8, "petal_red"), (5, "petal_orange"))]; m.ball((0, 0, .17), (.07, .07, .07), "petal_yellow", 9, 7); [m.tube([(-.08, .02 * k, .2), (0, .03 * k, .25), (.12, .03 * k, .2)], .025, "skin_banana", .6, 6) for k in (-1, 1)]
@kind("food_noodles")
def _(m): m.cyl((0, 0, 0), (0, 0, .09), .07, .15, "tint_blue", 16); m.cyl((0, 0, .075), (0, 0, .085), .135, .135, "petal_orange", 14); [m.tube([(U(-.1, .1), U(-.1, .1), .09), (U(-.1, .1), U(-.1, .1), .115), (U(-.1, .1), U(-.1, .1), .09)], .01, "petal_yellow", 1, 4) for _ in range(12)]; m.ball((.04, .03, .1), (.05, .04, .025), "petal_white", 8, 5); m.ball((.04, .03, .12), (.022, .022, .014), "petal_orange", 7, 4); [m.cyl((-.16, y, .1), (.2, y + .03, .13), .006, .006, "wood_dark", 4) for y in (-.06, -.03)]
@kind("food_rice")
def _(m): m.cyl((0, 0, 0), (0, 0, .025), .15, .19, "pot_white", 16); m.ball((-.03, .02, .04), (.1, .1, .07), "petal_white", 10, 7); m.ball((.09, -.05, .05), (.07, .04, .03), "petal_orange", 8, 5); [m.ball((-.06 + k * .05, -.11, .04), (.03, .03, .012), c, 7, 4) for k, c in enumerate(("leaf_light", "petal_red", "leaf_light"))]
@kind("food_teaset")
def _(m): m.box((0, 0, .012), (.52, .34, .024), "wood_dark"); m.ball((.1, .02, .12), (.1, .1, .09), "tint_white", 11, 8); m.ball((.1, .02, .21), (.03, .03, .025), "gold", 7, 5); m.tube([(.18, .02, .1), (.25, .02, .14), (.27, .02, .19)], .016, "tint_white", .7, 6); [m.cyl((x, y, .024), (x, y, .075), .026, .038, "tint_white", 9) for x, y in ((-.1, -.08), (-.18, .03), (-.07, .1))]
@kind("food_drinks")
def _(m): m.cyl((0, 0, 0), (0, 0, .018), .24, .24, "metal", 18); [(m.cyl((x, y, .018), (x, y, .2), .038, .05, c, 10), m.cyl((x, y, .2), (x, y, .215), .052, .052, "petal_white", 10), m.cyl((x, y, .2), (x + .02, y, .3), .007, .007, "petal_red", 5)) for (x, y), c in zip(ring(4, .13), ("petal_orange", "leaf_light", "petal_pink", "wood_pale"))]
@kind("food_cakes")
def _(m): m.cyl((0, 0, 0), (0, 0, .03), .12, .22, "pot_white", 16); [m.cyl((x, y, .03), (x, y, .08), .045, .04, PET[k % 6], 8) for k, (x, y) in enumerate(ring(6, .13))]; m.cyl((0, 0, .03), (0, 0, .1), .05, .045, "leaf_light", 8)
@kind("food_hotpot")
def _(m): m.cyl((0, 0, 0), (0, 0, .1), .15, .17, "black", 14); [m.ball((x, y, .045), (.03, .03, .03), "flame", 6, 4) for x, y in ring(6, .15)]; m.cyl((0, 0, .1), (0, 0, .24), .17, .23, "metal", 18); m.cyl((0, 0, .22), (0, 0, .235), .21, .21, "petal_orange", 16); [m.ball((U(-.14, .14), U(-.14, .14), .24), (.04, .04, .025), PK(["leaf_light", "petal_white", "petal_red", "petal_yellow"]), 7, 5) for _ in range(14)]
@kind("food_fish")
def _(m): m.ball((0, 0, .015), (.3, .16, .02), "pot_white", 16, 5); m.ball((0, 0, .06), (.2, .07, .045), "petal_orange", 12, 7); m.add([(.18, 0, .06), (.3, .08, .08), (.3, -.08, .06)], [(0, 1, 2), (2, 1, 0)], "petal_orange"); m.ball((-.15, -.045, .08), (.014, .01, .014), "black", 6, 4); [m.ball((-.1 + k * .09, .11, .04), (.035, .03, .015), c, 7, 4) for k, c in enumerate(("petal_yellow", "leaf_light", "petal_yellow"))]
# ---------- walls and building pieces (2 m wide, they fit side by side) ----------
@kind("wall")
def _(m): m.box((0, 0, 1.25), (2, .12, 2.5), "tint_cream"); m.box((0, -.07, .1), (2, .03, .2), "wood_dark"); m.box((0, -.07, 2.44), (2, .03, .12), "wood_dark")
@kind("wall_window")
def _(m): [m.box((s * .78, 0, 1.25), (.44, .12, 2.5), "tint_cream") for s in (-1, 1)]; m.box((0, 0, .45), (1.12, .12, .9), "tint_cream"); m.box((0, 0, 2.27), (1.12, .12, .46), "tint_cream"); [m.box((s * .56, -.03, 1.47), (.08, .16, 1.22), "petal_white") for s in (-1, 1)]; [m.box((0, -.03, z), (1.2, .16, .08), "petal_white") for z in (.88, 2.06)]; m.box((0, 0, 1.47), (.05, .06, 1.15), "petal_white"); m.box((0, .01, 1.47), (1.06, .02, 1.12), "window"); m.box((0, -.07, .1), (2, .03, .2), "wood_dark"); m.box((0, -.07, 2.44), (2, .03, .12), "wood_dark")
@kind("wall_door")
def _(m): [m.box((s * .76, 0, 1.25), (.48, .12, 2.5), "tint_cream") for s in (-1, 1)]; m.box((0, 0, 2.3), (1.04, .12, .4), "tint_cream"); m.box((0, 0, 1.05), (.98, .07, 2.1), "tint_brown"); [m.box((0, -.045, z), (.66, .03, .7), "wood_dark") for z in (.55, 1.5)]; m.ball((.38, -.07, 1.0), (.04, .04, .04), "gold", 8, 6); [m.box((s * .52, -.03, 1.07), (.07, .16, 2.14), "petal_white") for s in (-1, 1)]; m.box((0, -.03, 2.14), (1.12, .16, .08), "petal_white"); m.box((0, -.07, 2.44), (2, .03, .12), "wood_dark")
@kind("wall_low")
def _(m): m.box((0, 0, .45), (2, .16, .9), "tint_cream"); m.box((0, 0, .93), (2.02, .24, .07), "wood_dark")
@kind("roof_flat")
def _(m): m.box((0, 0, .08), (4.5, 3.6, .16), "tint_orange"); m.box((0, -1.8, .2), (4.5, .1, .3), "tint_orange")
@kind("roof_tiles")
def _(m):
    for s in (-1, 1):
        for k in range(6): a, b = k / 6, (k + 1) / 6; z = lambda u: 1.25 * (1 - u) + .06; m.add([(-2.4, s * 2.0 * a, z(a)), (2.4, s * 2.0 * a, z(a)), (2.4, s * 2.0 * b, z(b) + .05), (-2.4, s * 2.0 * b, z(b) + .05)], [(0, 1, 2, 3), (3, 2, 1, 0)], "tint_orange"); m.box((0, s * 2.0 * b, z(b) + .03), (4.8, .05, .07), "tint_orange")
        m.add([(s * 2.2, -1.75, 0), (s * 2.2, 1.75, 0), (s * 2.2, 0, 1.15)], [(0, 1, 2), (2, 1, 0)], "tint_cream")
    m.cyl((-2.45, 0, 1.33), (2.45, 0, 1.33), .07, .07, "gold", 8)
@kind("awning")
def _(m): [m.add([(-1 + k * .25, 0, .45), (-.75 + k * .25, 0, .45), (-.75 + k * .25, -.8, 0), (-1 + k * .25, -.8, 0)], [(0, 1, 2, 3), (3, 2, 1, 0)], ["tint_red", "petal_white"][k % 2]) for k in range(8)]; [m.ball((-.875 + k * .25, -.8, -.03), (.125, .02, .09), ["tint_red", "petal_white"][k % 2], 8, 5) for k in range(8)]; [m.cyl((s * .97, 0, .02), (s * .97, -.78, .0), .014, .014, "metal", 5) for s in (-1, 1)]
@kind("pillar")
def _(m): m.box((0, 0, .09), (.46, .46, .18), "tint_white"); m.cyl((0, 0, .18), (0, 0, 2.3), .16, .14, "tint_white", 16); m.box((0, 0, 2.4), (.44, .44, .2), "tint_white")
@kind("steps")
def _(m): [m.box((0, k * .3, .09 + k * .09), (1.5, .32, .18 + k * .18), "tint_grey") for k in range(3)]
@kind("floor_wood")
def _(m): [m.box((-.875 + k * .25, 0, .04), (.24, 2, .08), ["wood_pale", "tint_brown"][k % 2]) for k in range(8)]
@kind("floor_tile")
def _(m): [m.box((-.75 + i * .5, -.75 + j * .5, .02), (.49, .49, .04), ["tint_white", "tint_teal"][(i + j) % 2]) for i in range(4) for j in range(4)]
@kind("board_menu")
def _(m): m.box((0, .03, .55), (.66, .05, .95), "tint_brown", (-.16, 0, 0)); m.box((0, 0, .55), (.56, .03, .82), "tint_black", (-.16, 0, 0)); m.box((0, .24, .5), (.5, .03, .95), "tint_brown", (.16, 0, 0)); [m.box((-.05 + .04 * (k % 2), -.028 + (z - .55) * .16, z), (.3 - .06 * (k % 2), .01, .03), "petal_white", (-.16, 0, 0)) for k, z in enumerate((.8, .68, .56, .44))]
@kind("banner_stand")
def _(m): m.box((0, .02, .03), (.8, .3, .06), "metal"); m.cyl((0, .04, .05), (0, .04, 1.9), .014, .014, "metal", 6); m.box((0, 0, .98), (.74, .015, 1.82), "tint_pink"); m.box((0, -.01, 1.55), (.56, .01, .28), "petal_white"); m.ball((0, -.012, .9), (.22, .01, .22), "petal_yellow", 14, 6)
@kind("gate_wood")
def _(m): [m.cyl((x, 0, 0), (x, 0, 2.3), .1, .09, "tint_brown", 10) for x in (-1.1, 1.1)]; m.box((0, 0, 2.3), (2.8, .2, .14), "tint_brown"); m.box((0, 0, 2.05), (2.4, .1, .1), "tint_brown"); m.add([(-1.5, -.35, 2.37), (1.5, -.35, 2.37), (1.3, 0, 2.7), (-1.3, 0, 2.7)], [(0, 1, 2, 3), (3, 2, 1, 0)], "straw"); m.add([(-1.5, .35, 2.37), (1.5, .35, 2.37), (1.3, 0, 2.7), (-1.3, 0, 2.7)], [(0, 1, 2, 3), (3, 2, 1, 0)], "straw")
@kind("fountain_small")
def _(m): m.cyl((0, 0, 0), (0, 0, .34), .85, .8, "tint_grey", 22); m.cyl((0, 0, .335), (0, 0, .345), .7, .7, "petal_blue", 20); m.cyl((0, 0, .3), (0, 0, .85), .1, .08, "tint_grey", 10); m.cyl((0, 0, .85), (0, 0, .95), .15, .42, "tint_grey", 18); m.cyl((0, 0, .945), (0, 0, .955), .36, .36, "petal_blue", 16); m.ball((0, 0, 1.05), (.08, .08, .13), "glass", 8, 6)
@kind("bike_rack")
def _(m): [m.tube([(x, -.25, 0), (x, -.25, .5), (x, .25, .5), (x, .25, 0)], .022, "tint_blue", 1, 7) for x in (-.6, -.2, .2, .6)]; [m.box((0, y, .02), (1.5, .05, .04), "metal") for y in (-.25, .25)]
BUILDING_SET = [k for k in KIND]

# ---------- THE PHOTO BRIDGE: flower heart, swing in a ring, umbrella sky, flower tunnel, naga, railing ----------
for n, c in dict(petal_lilac="#c9a2f2", petal_rose="#ff6f9f", lacquer="#b3262e", ivory="#fff3dc").items():
    if n not in MATS: mat(n, c, two=n.startswith("petal"))
def star(m, p, d, s, c):
    """A light flower for big bunches: five petals in one flat piece, looking along d."""
    p, d = Vector(p), Vector(d).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); t = U(0, 6)
    P = [p + (u * math.cos(t + k * pi / 5) + w * math.sin(t + k * pi / 5)) * s * (1.15 if k % 2 == 0 else .84) + d * (s * .28 if k % 2 == 0 else 0) for k in range(10)] + [p + d * s * .05]
    m.add(P, [(k, (k + 1) % 10, 10) for k in range(10)], c); m.add(P, [((k + 1) % 10, k, 10) for k in range(10)], c); q = p + d * s * .2; m.cyl(q, q + d * s * .18, s * .34, s * .2, "petal_yellow" if c != "petal_yellow" else "petal_orange", 5)
def cluster(m, x, y, z, s, cols, n=4):
    """A bunch of flowers with leaves around one point."""
    m.ball((x, y, z), (s * .95, s * .95, s * .82), LEAF[int(abs(x * 7 + z * 5)) % 3], 6, 4)
    for i_ in range(n + 4): a, b = i_ * 2.4 + U(-.3, .3), math.asin(max(-.8, min(1, 1 - 1.7 * (i_ + .5) / (n + 4)))); d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); star(m, (x + s * .95 * d[0], y + s * .95 * d[1], z + s * .85 * d[2]), d, s * U(.62, .82), PK(cols))
def strand(m, x, y, z, L, c):
    """Hanging blossom, thick at the top and thin at the end."""
    n = max(3, int(L / .15))
    for i in range(n): r = .105 * (1 - .72 * i / n); m.ball((x + U(-.02, .02), y + U(-.02, .02), z - i * .15), (r, r, .095), c if i % 3 else "petal_white", 5, 3)
@kind("heart_flowers")
def _(m):
    P = [(1.45 * math.sin(t) ** 3, 1.72 + 1.45 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [k * 2 * pi / 40 for k in range(40)]]
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): m.cyl((a, 0, b), (c, 0, d), .06, .06, "ivory", 6)
    for i, (a, b) in enumerate(P): cluster(m, a, 0, b, .17, ["petal_rose", "petal_pink", "petal_white", "petal_red"], 5); m.ball((a * .86, -.02, 1.72 + (b - 1.72) * .86), (.035, .035, .035), "lantern_gold", 5, 3) if i % 2 else None
    for e in (-1, 1): m.cyl((e * .62, 0, 0), (e * .62, 0, 1.0), .05, .05, "ivory", 7); [cluster(m, e * (.45 + .3 * k), -.05, .14 + .06 * (k % 2), .2, ["petal_pink", "petal_white", "petal_rose"], 5) for k in range(4)]
    m.box((0, 0, .04), (3.1, .5, .08), "ivory")
@kind("swing_ring")
def _(m):
    R_, zc = 1.55, 1.72; n = 44
    for k in range(n):
        a, b = k * 2 * pi / n, (k + 1) * 2 * pi / n; m.cyl((R_ * math.cos(a), 0, zc + R_ * math.sin(a)), (R_ * math.cos(b), 0, zc + R_ * math.sin(b)), .065, .065, "gold", 7)
        if 1.9 < a < 5.0: cluster(m, R_ * math.cos(a), 0, zc + R_ * math.sin(a), .17 + .06 * math.sin((a - 1.9) / 3.1 * pi), ["petal_lilac", "petal_purple", "petal_white", "petal_pink"], 5)
        elif k % 2: m.ball((R_ * .93 * math.cos(a), -.05, zc + R_ * .93 * math.sin(a)), (.035, .035, .035), "lantern_gold", 5, 3)
    for e in (-1, 1): top_ = zc + math.sqrt(R_ ** 2 - .52 ** 2); m.cyl((e * .52, 0, top_), (e * .52, 0, .78), .022, .022, "rope", 5); [m.ball((e * .52, 0, z), (.06, .06, .06), ("leaf_light", "petal_white", "petal_lilac")[k % 3], 5, 4) for k, z in enumerate([.95 + .17 * i for i in range(13)])]; m.box((e * .75, 0, .05), (.5, .7, .1), "ivory"); m.cyl((e * 1.0, 0, .05), (e * .98, 0, .55), .07, .07, "gold", 7)
    m.box((0, 0, .76), (1.24, .46, .06), "ivory"); m.box((0, 0, .82), (1.1, .4, .07), "petal_rose"); m.box((0, .2, 1.0), (1.16, .05, .3), "ivory")
for i, (c, d) in enumerate([("petal_rose", "petal_white"), ("petal_yellow", "petal_white"), ("petal_blue", "petal_white"), ("petal_orange", "petal_yellow"), ("petal_lilac", "petal_white"), ("leaf_light", "petal_white")]):
    @kind(f"sky_umbrella{i}")
    def _(m):      # hangs in the air, open, its point up. The cord goes to the line above
        n = 8; ring = lambda r, z: [(r * math.cos(k * 2 * pi / n), r * math.sin(k * 2 * pi / n), z) for k in range(n)]; A, B_, tip = ring(.36, .30), ring(.66, .04), (0, 0, .42)
        for k in range(n): q = (k + 1) % n; co = c; m.add([tip, A[k], A[q]], [(0, 1, 2), (2, 1, 0)], co); m.add([A[k], B_[k], B_[q], A[q]], [(0, 1, 2, 3), (3, 2, 1, 0)], co); m.cyl(B_[k], B_[q], .016, .016, d, 4)
        m.cyl((0, 0, .40), (0, 0, .62), .015, .012, "ivory", 5); m.cyl((0, 0, -.30), (0, 0, .4), .014, .014, "wood_pale", 5); m.tube([(0, 0, -.28), (0, 0, -.38), (.05, 0, -.43), (.1, 0, -.38)], .018, "wood_dark", 1, 5)
for i, cs in enumerate([("petal_lilac", "petal_purple", "petal_white"), ("petal_pink", "petal_rose", "petal_white")]):
    @kind(f"flower_tunnel{i}")
    def _(m):      # one arch, 1.6 m deep, 4.7 m wide. Stand several behind each other (y) for a tunnel
        arc = lambda t, r=0: ((2.3 - r) * math.cos(t), .95 + (2.25 - r) * math.sin(t)); P = [arc(k * pi / 14) for k in range(15)]
        for y in (-.78, 0): [m.cyl((a, y, b), (c, y, d), .05, .05, "ivory", 6) for (a, b), (c, d) in zip(P, P[1:])]; [m.cyl((e * 2.3, y, 0), (e * 2.3, y, .96), .055, .055, "ivory", 6) for e in (-1, 1)]
        for k in range(1, 14): a, b = P[k]; m.cyl((a, -.8, b), (a, .8, b), .02, .02, "ivory", 4)
        for k in range(15):
            for y in (-.62, -.2, .2, .62):
                if R2.random() < .16: continue
                a, b = arc(k * pi / 14 + U(-.06, .06), -.05); m.ball((a, y, b), (.24, .24, .17), LEAF[R2.randrange(3)], 6, 4); [m.ball((a + U(-.16, .16), y + U(-.16, .16), b + U(.02, .18)), (.11, .11, .1), PK(cs), 5, 4) for _ in range(3)]
                if 1 < k < 13 and R2.random() < .8: strand(m, a * .96, y, b - .1, U(.3, .5) + .32 * abs(math.cos(k * pi / 14)), PK(cs[:2]))
        m.cyl((0, 0, 3.1), (0, 0, 2.86), .012, .012, "rope", 4); m.ball((0, 0, 2.7), (.16, .16, .19), "lantern_gold" if i else "lantern_pink", 9, 6); m.cyl((0, 0, 2.5), (0, 0, 2.38), .02, .05, "gold", 6)
@kind("rail_bridge")
def _(m):      # 2 m of white and red railing with lotus tops
    for x in (-1, 0): m.box((x, 0, .55), (.16, .16, 1.1), "ivory"); m.box((x, 0, 1.12), (.22, .22, .06), "gold"); m.ball((x, 0, 1.24), (.1, .1, .11), "petal_pink" if x else "gold", 8, 5); m.cyl((x, 0, 1.3), (x, 0, 1.44), .05, .004, "petal_rose" if x else "gold", 6)
    m.box((0, 0, 1.0), (2.0, .11, .09), "lacquer"); m.box((0, 0, .2), (2.0, .09, .07), "lacquer"); m.box((0, 0, .8), (2.0, .05, .05), "gold")
    for k in range(10):
        x = -.82 + k * .18 + (.02 if k > 4 else 0)
        if abs(x) > .09: m.cyl((x, 0, .22), (x, 0, .8), .032, .032, "ivory", 6)
for i, cs in enumerate([("petal_pink", "petal_rose", "petal_white"), ("petal_yellow", "petal_orange", "petal_white"), ("petal_lilac", "petal_purple", "petal_white")]):
    @kind(f"rail_flowers{i}")
    def _(m):      # a flower box that hangs on the outside (-y) of a railing
        m.box((0, -.2, .62), (1.5, .28, .24), "wood_dark"); [m.box((x, -.06, .8), (.05, .2, .05), "gold") for x in (-.55, .55)]
        for k in range(7): cluster(m, -.63 + k * .21, -.2 + U(-.04, .04), .8 + U(0, .07), .14, cs, 4)
        for k in range(6): x = -.62 + k * .25; L = U(.25, .6); [m.ball((x + U(-.03, .03), -.37 - .01 * j, .68 - j * .12), (.085, .06, .075), (cs[0], "leaf_light", cs[2])[j % 3], 5, 3) for j in range(int(L / .12) + 1)]
@kind("lamp_lotus")
def _(m):      # a lamp post with an open lotus on top
    m.cyl((0, 0, 0), (0, 0, .2), .17, .12, "gold", 8); m.cyl((0, 0, .2), (0, 0, 2.3), .05, .04, "ivory", 8); m.ball((0, 0, 1.2), (.08, .08, .08), "gold", 7, 5); m.ball((0, 0, 2.5), (.12, .12, .15), "lantern_gold", 8, 6)
    for r, t, z in ((.2, .5, 2.36), (.13, .2, 2.4)):
        for k in range(8): a = k * pi / 4 + t; c, s_ = math.cos(a), math.sin(a); m.add([(.05 * c - .07 * s_, .05 * s_ + .07 * c, z), (.05 * c + .07 * s_, .05 * s_ - .07 * c, z), (r * c * 1.2 + .055 * s_, r * s_ * 1.2 - .055 * c, z + .14), (r * c * 1.45, r * s_ * 1.45, z + .3), (r * c * 1.2 - .055 * s_, r * s_ * 1.2 + .055 * c, z + .14)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], "petal_pink" if r > .15 else "petal_rose")

# ================= VEHICLES =================
# Front looks east (+x). The main paint is a "coat_" material, so a story can change it: "color": "pink".
# Wheels use the material "spoke": everything in it turns when the thing drives.
for n, c in dict(blue="#2f62b8", green="#2f7a57", red="#cf2f2c", black="#2b2833", white="#f4f1ea", silver="#b9c0c8", yellow="#f2b92e", teal="#2c9a98", orange="#ee7a2a", wine="#8c2438", navy="#243a66", mint="#8fd2bb").items():
    if "coat_" + n not in MATS: mat("coat_" + n, c, two=True, rough=.3)
for n, c in dict(chrome="#cfd6dd", spoke="#c3cad2", tyre="#26232b", seat_black="#2c2931", seat_brown="#8a5636", engine="#8b9098", plate="#f3f4f6", glass_dark="#4d6a80").items():
    if n not in MATS: mat(n, c, two=n in ("seat_black", "glass_dark"), rough=.35)
def sgn(a, p): return math.copysign(abs(a) ** p, a)
def torus(m, c, R_, r, mt, n=28, k=7, a0=0, a1=2 * pi, sq=1):      # a ring that stands like a wheel (axle along y)
    full = a1 - a0 > 6.28; N_ = n if full else n + 1; vs = []
    for i in range(N_):
        a = a0 + (a1 - a0) * i / n
        for j in range(k): b = j * 2 * pi / k; q = R_ + r * math.cos(b) * sq; vs.append((c[0] + q * math.cos(a), c[1] + r * math.sin(b), c[2] + q * math.sin(a)))
    m.add(vs, [(i * k + j, i * k + (j + 1) % k, (i + 1) % N_ * k + (j + 1) % k, (i + 1) % N_ * k + j) for i in range(n) for j in range(k)], mt, True)
def loft(m, rings, mt, smooth=True, cap=True):      # skin over a row of closed outlines
    n = len(rings[0]); vs = [Vector(p) for r in rings for p in r]; mid = sum(vs, Vector()) / len(vs); fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    i = (len(rings) - 1) // 2; f = fs[i * n]; ctr = (sum((Vector(p) for p in rings[i]), Vector()) + sum((Vector(p) for p in rings[i + 1]), Vector())) / (2 * n); nr = (vs[f[1]] - vs[f[0]]).cross(vs[f[3]] - vs[f[0]]); out = nr.dot((vs[f[0]] + vs[f[2]]) / 2 - ctr) > 0
    m.add(vs, fs if out else [tuple(reversed(f)) for f in fs], mt, smooth)
    if cap:
        for r, e in ((rings[0], -1), (rings[-1], 1)):
            a, b, c = (Vector(r[0]), Vector(r[n // 3]), Vector(r[2 * n // 3])); d = (sum((Vector(p) for p in rings[-1]), Vector()) - sum((Vector(p) for p in rings[0]), Vector())) * e; f = tuple(range(n)); m.add(r, [f if (b - a).cross(c - a).dot(d) > 0 else tuple(reversed(f))], mt)
def carhull(x, w, z0, z1, e=5, n=20, y=0): return [(x, y + w * sgn(math.cos(a), 2 / e), (z0 + z1) / 2 + (z1 - z0) / 2 * sgn(math.sin(a), 2 / e)) for a in (i * 2 * pi / n for i in range(n))]
def guard(m, c, R_, w, a0, a1, mt, n=12, drop=.03):      # mudguard
    vs = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for y, d in ((-w / 2, drop), (-w * .3, .006), (0, 0), (w * .3, .006), (w / 2, drop)): vs.append((c[0] + (R_ - d) * math.cos(a), c[1] + y, c[2] + (R_ - d) * math.sin(a)))
    m.add(vs, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(n) for j in range(4)], mt, True)
def pipe(m, pts, r, mt, taper=1, n=6): m.tube(pts, r, mt, taper, n)
def rods(m, pts, r, mt, n=6): [m.cyl(a, b, r, r, mt, n) for a, b in zip(pts, pts[1:])]
def wire_wheel(m, x, z, R_, ty, n=24, hub=.035, w=.05, y=0):
    torus(m, (x, y, z), R_ - ty, ty, "tyre", 30, 7); torus(m, (x, y, z), R_ - ty * 1.95, ty * .45, "spoke", 26, 5); m.cyl((x, y - w, z), (x, y + w, z), hub, hub, "chrome", 10)
    for k in range(n): a = k * 2 * pi / n; b = a + (.42 if k % 2 else -.42); e = w * .8 * (1 if k % 4 < 2 else -1); m.cyl((x + hub * math.cos(b), y + e, z + hub * math.sin(b)), (x + (R_ - ty * 2) * math.cos(a), y, z + (R_ - ty * 2) * math.sin(a)), .0035, .0035, "spoke", 3)
    m.box((x + R_ * .55, y, z), (.05, .012, .02), "orange")
def alloy(m, x, y, z, R_, w, e, n=5):      # car wheel, e = which side is outside
    torus(m, (x, y, z), R_ - w * .42, w * .42, "tyre", 26, 8, sq=.9); m.cyl((x, y - w * .36, z), (x, y + w * .36, z), R_ - w * .5, R_ - w * .5, "tyre", 20); f = y + e * w * .43; m.cyl((x, y, z), (x, f - e * .012, z), R_ * .68, R_ * .68, "engine", 22); torus(m, (x, f, z), R_ * .66, .018, "spoke", 24, 5); m.cyl((x, f, z), (x, f + e * .025, z), R_ * .17, R_ * .13, "spoke", 12)
    for k in range(n):
        for d in (-.13, .13): a = k * 2 * pi / n + .3; m.cyl((x + R_ * .12 * math.cos(a), f + e * .012, z + R_ * .12 * math.sin(a)), (x + R_ * .66 * math.cos(a + d), f, z + R_ * .66 * math.sin(a + d)), .02, .016, "spoke", 4)
def mirror_(m, a, b, r=.06): pipe(m, [a, [(a[i] + b[i]) / 2 + (.02 if i == 2 else 0) for i in range(3)], b], .007, "chrome", 1, 5); m.cyl((b[0] - .012, b[1], b[2] + r * .6), (b[0] + .014, b[1], b[2] + r * .6), r, r * .8, "tyre", 12); m.cyl((b[0] - .016, b[1], b[2] + r * .6), (b[0] - .013, b[1], b[2] + r * .6), r * .86, r * .86, "glass", 12)
def bicycle(m, c, old):
    W_, Z = .53, .345; wire_wheel(m, -W_, Z, .345, .02, 28); wire_wheel(m, W_ + .03, Z, .345, .02, 24); f = W_ + .03
    bb, st, hd, hb = (-.06, 0, .31), (-.2, 0, .80), (.37, 0, .86), (.41, 0, .70)
    if old: rods(m, [bb, st], .017, c, 8); rods(m, [(-.19, 0, .77), hd], .016, c, 8); rods(m, [(-.17, 0, .69), hb], .014, c, 8); rods(m, [bb, hb], .018, c, 8)
    else: rods(m, [bb, (-.22, 0, .84)], .017, c, 8); pipe(m, [hd, (.24, 0, .62), (.1, 0, .43), bb], .02, c, 1, 8); pipe(m, [hb, (.22, 0, .5), (.08, 0, .36), bb], .015, c, 1, 8); st = (-.21, 0, .80)
    m.cyl(hb, (.36, 0, .92), .024, .024, c, 9); [m.cyl(p, q, .029, .029, "chrome", 9) for p, q in (((.413, 0, .69), (.408, 0, .715)), ((.367, 0, .885), (.363, 0, .91)))]
    for e in (-1, 1):
        rods(m, [(-W_, e * .055, Z), (bb[0], e * .03, bb[2])], .010, c); rods(m, [(-W_, e * .055, Z), (st[0] + .01, e * .02, st[2] - .05)], .009, c); pipe(m, [(.415, e * .035, .69), (.455, e * .045, .56), (f, e * .05, Z)], .012, c, .7); m.cyl((-W_, e * .05, Z), (-W_, e * .075, Z), .016, .016, "chrome", 6); m.cyl((f, e * .045, Z), (f, e * .07, Z), .016, .016, "chrome", 6)
        y = e * .07; a = (bb[0] + e * .13, e * .075, bb[2] - e * .105); rods(m, [(bb[0], e * .07, bb[2]), a], .010, "chrome"); m.box((a[0], e * .12, a[2]), (.09, .08, .022), "tyre"); m.box((a[0] + .046, e * .12, a[2]), (.006, .06, .014), "orange")
    guard(m, (-W_, 0, Z), .385, .06, .15, 3.55, c if old else "chrome", 16, .018); guard(m, (f, 0, Z), .385, .06, .55, 2.75, c if old else "chrome", 12, .018); [rods(m, [(-W_, e * .05, Z), (-W_ + .38 * math.cos(3.1), e * .03, Z + .38 * math.sin(3.1))], .004, "chrome", 4) for e in (-1, 1)]; [rods(m, [(f, e * .05, Z), (f + .38 * math.cos(2.6), e * .03, Z + .38 * math.sin(2.6))], .004, "chrome", 4) for e in (-1, 1)]
    # chain, chain wheel, cover
    torus(m, (bb[0], -.045, bb[2]), .085, .007, "chrome", 20, 4); [rods(m, [(bb[0], -.045, bb[2]), (bb[0] + .085 * math.cos(k * 1.257), -.045, bb[2] + .085 * math.sin(k * 1.257))], .006, "chrome", 4) for k in range(5)]; m.cyl((-W_, -.05, Z), (-W_, -.038, Z), .035, .035, "chrome", 10); rods(m, [(-W_, -.045, Z + .035), (bb[0], -.045, bb[2] + .088)], .004, "tyre", 4); rods(m, [(-W_, -.045, Z - .035), (bb[0], -.045, bb[2] - .088)], .004, "tyre", 4)
    if not old: m.add([(-W_ - .02, -.062, Z + .05), (bb[0] + .05, -.062, bb[2] + .12), (bb[0] + .1, -.062, bb[2] + .05), (bb[0] + .05, -.062, bb[2] - .02), (-W_, -.062, Z - .02)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], "chrome")
    # saddle, rack
    m.cyl(st, (st[0] - .025, 0, .905), .012, .012, "chrome", 8); loft(m, [[(x, w * math.cos(k * pi / 5), .925 + dz + h_ * math.sin(k * pi / 5)) for k in range(10)] for x, w, h_, dz in ((-.36, .05, .02, .02), (-.33, .095, .035, .022), (-.25, .10, .04, .012), (-.15, .05, .032, .008), (-.05, .026, .026, .012), (-.03, .012, .014, .012))], "seat_brown" if old else "seat_black"); [torus(m, (-.3, e * .05, .885), .022, .006, "chrome", 9, 4) for e in (-1, 1)]
    for e in (-1, 1): rods(m, [(-.27, e * .05, .735), (-.86, e * .06, .745), (-.87, e * .02, .745)], .007, c if old else "chrome"); rods(m, [(-W_, e * .06, Z), (-.66, e * .06, .745)], .006, c if old else "chrome", 5); rods(m, [(-W_, e * .06, Z), (-.5, e * .06, .745)], .006, c if old else "chrome", 5)
    if old: [m.box((-.58, -.07 + k * .035, .758), (.56, .026, .014), "wood") for k in range(5)]
    else: [rods(m, [(-.3 - k * .11, -.055, .742), (-.3 - k * .11, .055, .742)], .005, "chrome", 4) for k in range(6)]; m.box((-.58, 0, .765), (.44, .15, .035), "seat_black")
    m.box((-.89, 0, .66), (.02, .07, .05), "lantern_red"); m.box((-.9, 0, .58), (.012, .1, .06), "plate") if old else None
    # handlebar, grips, brakes, bell, lamp, stand
    m.cyl((.36, 0, .91), (.35, 0, 1.0), .012, .012, "chrome", 8)
    for e in (-1, 1):
        B = [(.35, 0, 1.0), (.37, e * .1, 1.02), (.33, e * .22, 1.05), (.2, e * .27, 1.045)] if not old else [(.35, 0, 1.0), (.39, e * .1, 1.0), (.36, e * .22, 1.03), (.21, e * .27, 1.02)]; pipe(m, B, .010, "chrome", 1, 7); m.cyl((.27, e * .255, B[3][2] + .002), (.17, e * .276, B[3][2]), .017, .016, "tyre", 8); rods(m, [(.33, e * .225, B[2][2] - .01), (.28, e * .262, B[3][2] - .035), (.19, e * .275, B[3][2] - .03)], .005, "chrome", 4); pipe(m, [(.34, e * .21, 1.04), (.45, e * .1, .99), (.43, e * .03, .8), (.47, e * .03, .7)], .004, "tyre", 1, 4)
    m.ball((.35, .1, 1.045), (.025, .025, .02), "chrome", 8, 5); m.box((-.1, .05, .2), (.02, .012, .01), "chrome"); rods(m, [(-.5, .06, .33), (-.44, .2, .01)], .008, "chrome", 5)
    if old: rods(m, [(.38, 0, .9), (.47, 0, .9)], .008, "chrome", 5); m.cyl((.46, 0, .91), (.55, 0, .91), .035, .055, "chrome", 12); m.ball((.55, 0, .91), (.02, .05, .05), "lamp", 9, 6)
    else:      # basket of wire
        for z, k in ((.76, .8), (.84, .87), (.92, .94), (1.0, 1.0)): P = [(.47, -.15 * k), (.47 + .25 * k, -.15 * k), (.47 + .25 * k, .15 * k), (.47, .15 * k), (.47, -.15 * k)]; rods(m, [(a, b, z) for a, b in P], .007 if z < 1 else .010, "tyre", 4)
        for t in range(6): u = t / 5; rods(m, [(.47 + .2 * u, -.12, .76), (.47 + .25 * u, -.15, 1.0)], .004, "tyre", 3); rods(m, [(.47 + .2 * u, .12, .76), (.47 + .25 * u, .15, 1.0)], .004, "tyre", 3); rods(m, [(.67, -.12 + .24 * u, .76), (.72, -.15 + .3 * u, 1.0)], .004, "tyre", 3); rods(m, [(.47, -.12 + .24 * u, .76), (.47, -.15 + .3 * u, 1.0)], .004, "tyre", 3); rods(m, [(.47 + .2 * u, -.12, .76), (.47 + .2 * u, .12, .76)], .004, "tyre", 3)
        m.cyl((.55, 0, .68), (.6, 0, .68), .028, .035, "chrome", 10); m.ball((.6, 0, .68), (.014, .032, .032), "lamp", 8, 5); rods(m, [(f, .05, Z), (.66, .1, .76)], .005, "chrome", 4); rods(m, [(f, -.05, Z), (.66, -.1, .76)], .005, "chrome", 4)
@kind("bike_city")
def _(m): bicycle(m, "coat_blue", False)
@kind("bike_old")
def _(m): bicycle(m, "coat_green", True)
@kind("bike_pink")
def _(m): bicycle(m, "coat_mint", False)
def motorbike(m, c, c2="coat_white", scooter=False):
    R_ = .30 if not scooter else .265; B_x, F_x = -.64, .66
    for x in (B_x, F_x):
        if scooter: torus(m, (x, 0, R_), R_ - .055, .055, "tyre", 26, 8); m.cyl((x, -.03, R_), (x, .03, R_), .05, .05, "chrome", 10); torus(m, (x, 0, R_), R_ - .11, .016, "spoke", 22, 5); [m.cyl((x + .04 * math.cos(a), e * .02, R_ + .04 * math.sin(a)), (x + (R_ - .11) * math.cos(a + .25), e * .012, R_ + (R_ - .11) * math.sin(a + .25)), .012, .010, "spoke", 4) for a in (k * 2 * pi / 6 for k in range(6)) for e in (-1, 1)]
        else: wire_wheel(m, x, R_, R_, .034, 24, .055, .05)
    torus(m, (F_x, .045, R_), .085, .006, "chrome", 18, 4); m.box((F_x + .02, .06, R_ + .09), (.06, .03, .07), "engine")
    # fork, front mudguard, leg shield
    for e in (-1, 1): m.cyl((F_x, e * .075, R_), (.5, e * .07, .74), .019, .022, "chrome", 8); m.cyl((.57, e * .073, .52), (.49, e * .07, .78), .029, .032, c, 8)
    guard(m, (F_x, 0, R_), R_ + .045, .13, .15, 2.55, c, 12, .045)
    G = []      # the curved shield in front of the legs
    for i, (z, w, x) in enumerate(((.33, .10, .33), (.42, .18, .37), (.55, .235, .42), (.7, .25, .43), (.84, .23, .42), (.95, .15, .41), (1.0, .07, .41))): G += [(x - .11 * (abs(t) ** 1.7), t * w, z) for t in (-1, -.75, -.4, 0, .4, .75, 1)]
    F = [(i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1) for i in range(6) for j in range(6)]; m.add([(x + .012, y, z) for x, y, z in G], F, c, True); m.add([(x - .012, y, z) for x, y, z in G], [tuple(reversed(f)) for f in F], c2, True)
    rods(m, [(G[i * 7][0], G[i * 7][1], G[i * 7][2]) for i in range(7)], .012, "chrome", 5); rods(m, [(G[i * 7 + 6][0], G[i * 7 + 6][1], G[i * 7 + 6][2]) for i in range(7)], .012, "chrome", 5); m.add([(.438, -.05, .68), (.438, .05, .68), (.445, .035, .8), (.445, -.035, .8)], [(0, 1, 2, 3), (3, 2, 1, 0)], "chrome")
    # body to the tail
    if scooter: S_ = [(.3, .14, .27, .36), (.05, .15, .27, .37), (-.08, .16, .27, .45), (-.2, .17, .30, .68), (-.45, .175, .38, .76), (-.75, .14, .5, .8), (-.95, .07, .62, .82), (-1.0, .03, .68, .78)]
    else: S_ = [(.36, .05, .56, .68), (.2, .065, .5, .6), (.02, .085, .44, .58), (-.14, .11, .42, .68), (-.35, .12, .46, .74), (-.62, .11, .56, .78), (-.86, .07, .66, .80), (-.95, .03, .70, .77)]
    loft(m, [carhull(x, w, a, b, 3.4, 16) for x, w, a, b in S_], c); [m.ball((-.5, e * (.165 if scooter else .112), .63), (.2, .012, .035), c2, 10, 4) for e in (-1, 1)]
    for e in (-1, 1): m.ball((-.66, e * .12, .74), (.045, .02, .03), "orange", 7, 5)
    loft(m, [carhull(x, w, a, b, 3, 14) for x, w, a, b in ((.0, .045, .66, .70), (-.06, .095, .66, .745), (-.2, .125, .69, .775), (-.36, .125, .70, .775), (-.42, .13, .71, .80), (-.66, .12, .735, .83), (-.8, .08, .75, .825), (-.83, .03, .77, .81))], "seat_black"); rods(m, [(-.06, .09, .69), (-.4, .128, .73), (-.78, .08, .78)], .007, "chrome", 4); rods(m, [(-.06, -.09, .69), (-.4, -.128, .73), (-.78, -.08, .78)], .007, "chrome", 4)
    # engine with fins, pedals, exhaust, chain case, springs
    if not scooter:
        m.cyl((-.02, -.11, .33), (-.02, .11, .33), .115, .115, "engine", 14); m.box((-.12, 0, .34), (.2, .18, .15), "engine"); m.cyl((.05, 0, .36), (.24, 0, .40), .065, .06, "engine", 10); [m.cyl((.08 + .025 * k, 0, .365 + .005 * k), (.088 + .025 * k, 0, .367 + .005 * k), .085, .085, "chrome", 10) for k in range(6)]; m.cyl((-.02, .11, .33), (-.02, .125, .33), .08, .07, "chrome", 12); m.cyl((-.02, -.125, .33), (-.02, -.11, .33), .09, .1, "chrome", 12); m.ball((.02, .1, .48), (.05, .035, .04), "tyre", 7, 5)
        m.box((-.36, .075, .32), (.5, .03, .085), c2); m.cyl((-.62, .06, .3), (-.62, .09, .3), .06, .06, c2, 10)
    else: m.box((-.45, .11, .29), (.46, .09, .16), "engine"); m.cyl((-.25, .1, .29), (-.25, .165, .29), .1, .09, "chrome", 12); m.cyl((-.6, .1, .28), (-.6, .165, .28), .08, .07, "chrome", 12); m.box((.12, 0, .385), (.34, .27, .02), "tyre"); [m.box((.0 + .06 * k, 0, .4), (.02, .24, .012), "engine") for k in range(5)]
    pipe(m, [(.2, -.06, .36), (.14, -.11, .24), (-.1, -.125, .2), (-.35, -.13, .24)], .018, "chrome", 1, 7); m.cyl((-.34, -.135, .24), (-.92, -.15, .32), .038, .05, "chrome", 12); m.cyl((-.92, -.15, .32), (-.95, -.151, .324), .03, .03, "tyre", 10); m.box((-.55, -.195, .285), (.26, .012, .05), "engine", (0, .13, 0)); m.cyl((-.94, -.15, .322), (-.9, -.15, .318), .052, .052, "chrome", 12)
    for e in (-1, 1): m.cyl((B_x, e * .1, R_ + .02), (-.5, e * .115, .62), .014, .014, "chrome", 6); [m.cyl((B_x + .14 * t, e * (.1 + .015 * t), R_ + .02 + .3 * t), (B_x + .14 * t + .009, e * (.1 + .015 * t), R_ + .038 + .3 * t), .03, .03, c2 if scooter else "chrome", 8) for t in (.25, .35, .45, .55, .65, .75)]; rods(m, [(-.05, e * .1, .27), (-.05, e * .22, .27)], .010, "chrome", 5); m.cyl((-.05, e * .15, .27), (-.05, e * .25, .27), .019, .019, "tyre", 7); rods(m, [(-.38, e * .1, .36), (-.38, e * .2, .36)], .009, "chrome", 5); m.cyl((-.38, e * .14, .36), (-.38, e * .21, .36), .016, .016, "tyre", 7); m.box((-.38, e * .06, R_), (.52, .025, .045), "engine")
    rods(m, [(.08, .12, .27), (.12, .17, .2), (.18, .17, .215)], .009, "chrome", 5); rods(m, [(-.1, .1, .25), (-.2, .22, .01), (-.26, .23, .01)], .011, "tyre", 5)
    guard(m, (B_x, 0, R_), R_ + .06, .14, 1.35, 3.25, "tyre", 9, .03); m.box((-.985, 0, .47), (.014, .17, .12), "plate", (0, -.25, 0)); m.box((-.994, 0, .495), (.014, .14, .02), "coat_blue", (0, -.25, 0)); m.ball((-.965, 0, .69), (.035, .075, .04), "lantern_red", 9, 6); [(m.cyl((-.9, 0, .64), (-.92, e * .13, .64), .007, .007, "chrome", 4), m.ball((-.92, e * .145, .64), (.03, .025, .022), "orange", 7, 5)) for e in (-1, 1)]
    for e in (-1, 1): rods(m, [(-.5, e * .12, .72), (-.72, e * .125, .835), (-.98, e * .09, .855), (-.98, 0, .855)], .010, "chrome", 5)
    [rods(m, [(x, -.11, .853), (x, .11, .853)], .007, "chrome", 4) for x in (-.86, -.92)]
    # handlebar, lamp, dials, mirrors
    m.cyl((.5, 0, .74), (.43, 0, .97), .028, .028, "engine", 8); loft(m, [carhull(x, w, a, b, 2.6, 14) for x, w, a, b in ((.33, .07, .94, 1.0), (.38, .12, .92, 1.03), (.46, .13, .90, 1.04), (.53, .10, .91, 1.03), (.55, .08, .93, 1.01))], c); m.ball((.55, 0, .97), (.022, .078, .05), "lamp", 11, 7); [m.ball((.53, e * .115, .955), (.03, .025, .025), "orange", 7, 5) for e in (-1, 1)]
    m.add([(.34, -.06, 1.008), (.34, .06, 1.008), (.42, .06, 1.045), (.42, -.06, 1.045)], [(0, 1, 2, 3), (3, 2, 1, 0)], "plate"); [m.cyl((.375, y, 1.022), (.372, y, 1.032), .024, .024, "tyre", 10) for y in (-.03, .03)]
    for e in (-1, 1): pipe(m, [(.43, e * .08, .99), (.41, e * .17, 1.02), (.34, e * .3, 1.01)], .011, "chrome", 1, 6); m.cyl((.375, e * .245, 1.015), (.325, e * .345, 1.006), .019, .018, "tyre", 8); rods(m, [(.42, e * .17, 1.01), (.39, e * .3, .995)], .006, "chrome", 4); mirror_(m, (.4, e * .18, 1.02), (.37, e * .27, 1.19), .058); pipe(m, [(.41, e * .16, 1.0), (.5, e * .09, .93), (.52, e * .05, .8)], .006, "tyre", 1, 4)
    rods(m, [(.3, 0, .8), (.25, 0, .79)], .008, "chrome", 5)
@kind("moto_dream")
def _(m): motorbike(m, "coat_wine")
@kind("moto_scooter")
def _(m): motorbike(m, "coat_teal", "coat_black", True)
@kind("moto_basket")
def _(m):      # old village motorbike with a wire basket and a box of ice on the seat
    motorbike(m, "coat_black", "coat_silver")
    for z, k in ((.72, .85), (.82, .93), (.92, 1)): P = [(.6, -.17 * k), (.6 + .24 * k, -.17 * k), (.6 + .24 * k, .17 * k), (.6, .17 * k), (.6, -.17 * k)]; rods(m, [(a, b, z) for a, b in P], .007, "chrome", 4)
    for t in range(6): u = t / 5; rods(m, [(.6 + .2 * u, -.145, .72), (.6 + .24 * u, -.17, .92)], .004, "chrome", 3); rods(m, [(.6 + .2 * u, .145, .72), (.6 + .24 * u, .17, .92)], .004, "chrome", 3); rods(m, [(.8, -.145 + .29 * u, .72), (.84, -.17 + .34 * u, .92)], .004, "chrome", 3); rods(m, [(.6 + .2 * u, -.145, .72), (.6 + .2 * u, .145, .72)], .004, "chrome", 3)
    m.box((-.8, 0, .98), (.36, .42, .24), "orange"); m.box((-.8, 0, 1.11), (.38, .44, .035), "coat_white"); [m.box((-.8, e * .215, .98), (.1, .012, .03), "tyre") for e in (-1, 1)]; rods(m, [(-.8, -.22, .86), (-.8, -.225, 1.13), (-.8, .225, 1.13), (-.8, .22, .86)], .008, "tyre", 4)
def car(m, c, shape="sedan"):
    suv, pick = shape == "suv", shape == "pickup"; up = .1 if suv or pick else 0; R_ = .33 + up * .5; A = 1.32 if not pick else 1.5; T = .96 + up * 1.3; W_ = .86
    L_ = [(-2.14, .55, .50, .82), (-2.1, .74, .40, .93), (-1.95, .82, .31, .985), (-1.5, .855, .25, 1.0), (-.8, .865, .22, .985), (0, .865, .21, .965), (.75, .865, .21, .955), (1.15, .86, .22, .94), (1.6, .845, .25, .89), (1.95, .79, .30, .82), (2.1, .70, .36, .75), (2.15, .50, .44, .66)] if not pick else [(-2.55, .74, .42, .95), (-2.5, .84, .33, .98), (-1.5, .86, .25, .98), (-.5, .865, .22, .975), (.5, .865, .21, .97), (1.2, .86, .22, .97), (1.8, .85, .25, .95), (2.2, .80, .30, .90), (2.36, .70, .38, .82), (2.4, .5, .46, .72)]
    L_ = [(x, w, a + up * 1.2, b + up * 1.3 + (.05 * (x > .6) if suv else 0)) for x, w, a, b in L_]; loft(m, [carhull(x, w, a, b, 5.5, 24) for x, w, a, b in L_], c)
    def wat(x):      # half width of the body at x
        for p, q in zip(L_, L_[1:]):
            if p[0] <= x <= q[0]: return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])
        return L_[0][1]
    for x in (-A, A):
        for e in (-1, 1):
            cz = R_ + .02; r0 = R_ + .07; A0 = -math.asin(min(.9, (cz - .24 - up * 1.1) / r0)); Q = [A0 + (pi - 2 * A0) * k / 18 for k in range(19)]; P = [(x + r0 * math.cos(t), e * (wat(x + r0 * math.cos(t)) + .006), cz + r0 * math.sin(t)) for t in Q]; f = tuple(range(19)); m.add(P, [f, tuple(reversed(f))], "tyre")      # the dark hole above the wheel
            for (u, v, w1), (u2, v2, w2) in zip(P, P[1:]): m.cyl((u, v - e * .012, w1), (u2, v2 - e * .012, w2), .032, .032, "tyre" if suv or pick else c, 6)
            alloy(m, x, e * (wat(x) - .055), R_, R_, .2, e, 5 if not pick else 6)
    # windows, pillars, roof
    zb, zt = T - .03, T + .47 + up * .9; hb, ht = .775, .60
    if pick: B0, B1, T0, T1 = -.62, 1.12, -.5, .5
    elif suv: B0, B1, T0, T1 = -2.0, 1.12, -1.72, .42
    else: B0, B1, T0, T1 = -1.72, 1.12, -.95, .32
    q = [(B0, -hb, zb), (B1, -hb, zb), (B1, hb, zb), (B0, hb, zb), (T0, -ht, zt), (T1, -ht, zt), (T1, ht, zt), (T0, ht, zt)]; m.add(q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "glass_dark")
    for (a, b) in ((0, 4), (1, 5), (2, 6), (3, 7)): m.cyl(Vector(q[a]) * 1.0, q[b], .05, .038, c, 7)
    rf = [(T0 - .07, ht - .1, -.03, .0), (T0, ht + .01, -.04, .035), (T0 + .25, ht + .03, -.04, .055), ((T0 + T1) / 2, ht + .035, -.04, .07), (T1 - .2, ht + .03, -.04, .055), (T1, ht + .01, -.045, .03), (T1 + .08, ht - .06, -.05, -.01)]; loft(m, [carhull(x, w, zt + a, zt + b, 3.2, 18) for x, w, a, b in rf], c)
    side = lambda x, t, e, o=.006: (x, e * (hb + (ht - hb) * t + o), zb + (zt - zb) * t)
    for e in (-1, 1):
        for xb in ((-.28,) if not (suv) else (-.28, -1.25)) if not pick else (.22,): m.cyl(side(xb, 0, e), side(xb + .02, 1, e), .036, .03, "tyre", 5)
        rods(m, [side(B0 + .04, 0, e, .02), side(B1 - .02, 0, e, .02)], .013, "chrome", 5); rods(m, [side(B0 + (T0 - B0) * .96, .96, e, .012), side(B1 + (T1 - B1) * .96, .96, e, .012)], .010, "chrome", 4)
        for x in ((.92, -.28, -1.16) if not pick else (.95, .22, -.6)):      # doors
            y = e * (wat(x) + .001); m.box((x, y, (T + .32 + up) / 2), (.012, .012, T - .42 - up), "tyre")
        for x in ((.02, -1.02) if not pick else (.42, -.42)): m.box((x - .06, e * (wat(x) + .014), T - .16), (.17, .022, .032), "chrome"); m.ball((x - .06, e * (wat(x) + .002), T - .16), (.07, .008, .035), "tyre", 8, 4)
        m.box((0, e * (wat(0) - .005), .27 + up * 1.2), (2.0, .05, .075), "tyre"); rods(m, [(-A + .48, e * (wat(-.8) + .004), T - .30), (A - .48, e * (wat(.8) + .004), T - .30)], .008, c, 4)
        mx = .86; m.cyl((mx, e * .78, zb + .05), (mx + .0, e * .9, zb + .08), .018, .018, "tyre", 5); m.ball((mx - .02, e * .97, zb + .1), (.065, .1, .068), c, 9, 6); m.box((mx - .082, e * .97, zb + .1), (.008, .15, .085), "glass")
        X1 = L_[-1][0]; X0 = L_[0][0]; lz = .66 + up * 1.7
        m.ball((X1 - .16, e * (.60 if not pick else .62), lz + .03), (.16, .17, .075), "chrome", 12, 7); m.ball((X1 - .125, e * .60, lz + .03), (.14, .145, .062), "lamp", 12, 7); m.ball((X1 - .19, e * .745, lz + .025), (.1, .05, .045), "orange", 8, 5); m.ball((X1 - .08, e * .55, .44 + up), (.05, .065, .045), "window", 8, 5)
        if pick: m.box((X0 - .005, e * .76, .86 + up), (.05, .1, .26), "lantern_red"); m.box((X0 - .01, e * .76, .76 + up), (.05, .1, .07), "plate")
        elif suv: m.ball((X0 + .1, e * .70, .92 + up), (.1, .09, .16), "lantern_red", 9, 7); m.ball((X0 + .06, e * .68, .8 + up), (.08, .07, .045), "orange", 8, 5)
        else: m.ball((X0 + .09, e * .62, .84), (.1, .17, .07), "lantern_red", 10, 6); m.ball((X0 + .06, e * .5, .82), (.085, .06, .045), "plate", 8, 5)
        if suv: rods(m, [(T0 + .2, e * .5, zt + .05), (T0 + .28, e * .5, zt + .115), (T1 - .28, e * .5, zt + .115), (T1 - .18, e * .5, zt + .05)], .02, "chrome", 6)
        m.cyl((X0 + .15, e * .45, .33 + up), (X0 - .02, e * .45, .33 + up), .035, .035, "chrome", 10); m.ball((.4, e * .28, zb + .1), (.12, .17, .2), "tyre", 8, 6)
    # nose and tail
    gz = .62 + up * 1.7; m.box((X1 - .03, 0, gz + .03), (.06, .62 if not pick else .74, .15 + up), "tyre"); [m.box((X1 + .005, 0, gz - .03 - up / 2 + k * (.05 + up * .25)), (.03, .6 if not pick else .7, .014), "chrome") for k in range(4)]; m.ball((X1 + .015, 0, gz + .04), (.018, .05, .05), "chrome", 9, 6); m.box((X1 - .02, 0, .42 + up), (.07, .9, .12), "tyre"); rods(m, [(X1 - .1, -.62, .52 + up), (X1 + .015, -.4, .52 + up), (X1 + .015, .4, .52 + up), (X1 - .1, .62, .52 + up)], .016, c, 6)
    m.box((X1 + .03, 0, .46 + up), (.012, .34, .1), "plate"); m.box((X1 + .034, 0, .49 + up), (.012, .3, .02), "coat_blue"); m.box((X0 - .012, 0, .68 + up), (.02, .36, .1), "plate"); m.box((X0 - .016, 0, .71 + up), (.02, .32, .02), "coat_blue"); m.box((X0 + .03, 0, .42 + up), (.09, 1.15, .12), "tyre"); rods(m, [(X0 - .005, -.3, .80 + up), (X0 - .005, .3, .80 + up)], .014, "chrome", 5)
    for y in (-.32, .2): rods(m, [(B1 - .03, y, zb + .03), (B1 - .33, y + .32, zb + .2)], .009, "tyre", 4)
    rods(m, [(T0 + .15, 0, zt + .05), (T0 - .02, 0, zt + .2)], .006, "tyre", 4); m.box(((L_[-4][0] + 1.1) / 2, 0, 0.3), (.1, .1, .02), "tyre")
    if pick:      # the open box behind
        z = T + .0; m.box((-1.6, 0, z + .012), (1.72, 1.42, .02), "tyre"); [m.box((-1.6, e * .79, z + .1), (1.84, .1, .2), c) for e in (-1, 1)]; m.box((-2.47, 0, z + .1), (.1, 1.66, .2), c); m.box((-.72, 0, z + .1), (.08, 1.6, .2), c); [rods(m, [(-2.4, e * .79, z + .215), (-.8, e * .79, z + .215)], .022, "tyre", 6) for e in (-1, 1)]; [m.box((-1.6, -.6 + k * .2, z + .028), (1.7, .05, .014), "engine") for k in range(7)]; rods(m, [(-.76, -.7, z + .2), (-.82, -.62, zt + .03), (-.82, .62, zt + .03), (-.76, .7, z + .2)], .03, "chrome", 7)
@kind("car_sedan")
def _(m): car(m, "coat_silver")
@kind("car_suv")
def _(m): car(m, "coat_black", "suv")
@kind("car_pickup")
def _(m): car(m, "coat_red", "pickup")
def tuktuk(m, c="coat_red", c2="coat_green"):      # Khmer tuk-tuk: a motorbike pulls a small room with two soft benches
    m.at(1.25); motorbike(m, "coat_navy", "coat_silver"); m.at(); X, R_ = -.82, .30
    for e in (-1, 1): wire_wheel(m, X, R_, R_, .04, 20, .05, .05, e * .66); guard(m, (X, e * .66, R_), R_ + .06, .16, .1, 3.04, c, 12, .03); torus(m, (X, e * .745, R_), R_ + .055, .008, "gold", 14, 4, .1, 3.04)
    m.box((X, 0, .44), (1.86, 1.16, .07), "wood"); m.box((X, 0, .385), (1.9, 1.2, .05), "tyre"); rods(m, [(.1, 0, .44), (.55, 0, .6), (.7, 0, .74)], .03, "engine", 7); m.box((.16, 0, .36), (.2, .9, .05), "engine"); m.cyl((X, -.6, R_), (X, .6, R_), .025, .025, "engine", 7)
    for s in (-1, 1):      # two benches that look at each other
        bx = X + s * .66; m.box((bx, 0, .60), (.44, 1.1, .26), c); m.box((bx, 0, .755), (.46, 1.12, .09), "seat_brown"); m.box((bx + s * .22, 0, .98), (.09, 1.12, .44), "seat_brown"); [m.ball((bx + s * .17, -.4 + .27 * j, .88 + .18 * k), (.012, .014, .014), "gold", 5, 4) for j in range(4) for k in range(2)]; m.box((bx + s * .285, 0, .84), (.03, 1.16, .74), c); [m.box((bx + s * .302, y, .84), (.008, .46, .46), c2) for y in (-.29, .29)]; rods(m, [(bx + s * .3, -.56, 1.215), (bx + s * .3, .56, 1.215)], .018, "gold", 6)
        for e in (-1, 1): m.add([(bx - .22, e * .575, .47), (bx + .28, e * .575, .47), (bx + .28, e * .575, .98), (bx - s * .0 + (.05 if s > 0 else -.05) - .02, e * .575, .98), (bx - .22, e * .575, .8)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], c)
    for x in (X - .93, X + .93):
        for e in (-1, 1): m.cyl((x, e * .57, .45), (x, e * .57, 1.98), .022, .022, "chrome", 7); m.ball((x, e * .57, 1.25), (.035, .035, .035), "gold", 7, 5)
    rf = [[(x, .76 * t, 1.99 + .17 * (1 - t * t) + lift - q) for q, ts in ((0, [-1, -.7, -.35, 0, .35, .7, 1]), (.05, [1, .7, .35, 0, -.35, -.7, -1])) for t in ts] for x, lift in ((X - 1.22, .07), (X - 1.0, .02), (X - .5, 0), (X, 0), (X + .5, 0), (X + 1.0, .02), (X + 1.26, .08))]; loft(m, rf, c2, False)
    for e in (-1, 1):
        for k in range(20): x = X - 1.14 + k * .12; m.add([(x - .06, e * .765, 1.985), (x + .06, e * .765, 1.985), (x + .03, e * .77, 1.87), (x, e * .77, 1.84), (x - .03, e * .77, 1.87)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], "cloth_red" if k % 2 else "gold_cloth")
        rods(m, [(X - 1.2, e * .765, 2.0), (X + 1.22, e * .765, 2.0)], .012, "gold", 5)
        for x, d in ((X - .9, 1), (X + .9, -1)): [m.cyl((x + d * (.02 + .045 * j), e * .6, 1.96), (x + d * (.01 + .018 * j), e * .6, 1.42), .026, .02, "cloth_red", 6) for j in range(4)]; m.cyl((x + d * .0, e * .6, 1.43), (x + d * .08, e * .6, 1.43), .04, .04, "gold", 7)
    for x in (X - 1.2, X + 1.24): [m.ball((x, -.6 + .2 * k, 1.97), (.03, .03, .035), ("lantern_gold", "lantern_red")[k % 2], 7, 5) for k in range(7)]
    for e in (-1, 1): m.box((X - 1.0, e * .5, .60), (.03, .12, .07), "lantern_red"); m.box((X - 1.0, e * .5, .52), (.03, .12, .05), "orange")
    m.box((X - .99, 0, .42), (.02, .34, .1), "plate"); m.box((X, 0, 1.96), (.3, .3, .03), "ivory"); m.ball((X, 0, 1.93), (.06, .06, .05), "lamp", 8, 5); m.box((X, .60, .35), (.5, .14, .03), "chrome"); m.box((X, -.60, .35), (.5, .14, .03), "chrome")
@kind("tuktuk_khmer")
def _(m): tuktuk(m)
@kind("bus_city")
def _(m):
    c, c2 = "coat_orange", "coat_white"; W_, zt = 1.25, 3.0
    loft(m, [carhull(x, w, a, b, 9, 28) for x, w, a, b in ((-4.8, 1.12, .55, 2.8), (-4.74, 1.22, .45, 2.95), (-4.4, W_, .38, zt), (0, W_, .36, zt), (4.3, W_, .38, zt), (4.68, 1.22, .42, 2.94), (4.84, 1.12, .5, 2.7), (4.88, 1.0, .58, 2.3))], c); loft(m, [carhull(x, w, .36, .98, 9, 24) for x, w in ((-4.83, 1.1), (-4.76, 1.235), (4.4, 1.262), (4.72, 1.235), (4.91, 1.08))], c2); [rods(m, [(-4.4, e * 1.266, z), (4.3, e * 1.266, z)], .022, mm, 5) for e in (-1, 1) for z, mm in ((1.02, "gold"), (1.28, c2), (1.36, "coat_wine"))]
    for e in (-1, 1):
        m.box((-.25 if e < 0 else -.1, e * 1.252, 2.06), (7.7, .025, .92), "glass_dark"); [m.box((-4.1 + k * 1.3, e * 1.262, 2.06), (.09, .03, .96), "tyre") for k in range(7)]; rods(m, [(-4.1, e * 1.265, 1.58), (3.7, e * 1.265, 1.58)], .018, "chrome", 5); rods(m, [(-4.1, e * 1.265, 2.53), (3.7, e * 1.265, 2.53)], .018, "chrome", 5)
        for k in range(6): x = -3.5 + k * 1.3; m.box((x, e * 1.268, 2.34), (1.1, .006, .012), "chrome"); [m.cyl((x + d * (.44 - .035 * j), e * 1.266, 2.5), (x + d * (.5 - .016 * j), e * 1.266, 1.66), .024, .016, "cloth_red", 5) for d in (-1, 1) for j in range(4)]
        for x in (-2.7, 3.0): Q = [-.25 + (pi + .5) * k / 20 for k in range(21)]; f_ = tuple(range(21)); m.add([(x + .6 * math.cos(t), e * 1.272, .52 + .6 * math.sin(t)) for t in Q], [f_, tuple(reversed(f_))], "tyre"); torus(m, (x, e * 1.262, .52), .6, .03, "chrome", 18, 5, -.1, pi + .1); alloy(m, x, e * 1.175, .47, .47, .3, e, 8); [m.ball((x + .17 * math.cos(k * .785), e * 1.315, .47 + .17 * math.sin(k * .785)), (.022, .015, .022), "spoke", 6, 4) for k in range(8)]
        m.ball((4.8, e * .88, .78), (.13, .2, .13), "chrome", 12, 7); m.ball((4.84, e * .88, .78), (.12, .17, .105), "lamp", 12, 7); m.ball((4.72, e * 1.1, .8), (.13, .09, .08), "orange", 8, 5); m.box((-4.8, e * .98, 1.15), (.06, .2, .5), "lantern_red"); m.box((-4.8, e * .98, .82), (.06, .2, .12), "orange"); pipe(m, [(4.6, e * 1.15, 2.85), (5.0, e * 1.28, 2.8), (5.12, e * 1.34, 2.5)], .028, "tyre", 1, 6); m.ball((5.12, e * 1.34, 2.28), (.07, .13, .24), c, 9, 7); m.box((5.05, e * 1.34, 2.28), (.01, .18, .36), "glass")
        [m.box((-3.9 + k * .09, e * 1.264, .7), (.03, .02, .3), "tyre") for k in range(7)]; m.box((.1, e * 1.266, .68), (2.2, .012, .02), "tyre"); [m.box((.1 + d, e * 1.266, .67), (.02, .012, .46), "tyre") for d in (-1.1, 0, 1.1)]
    m.add([(4.9, -1.04, 1.32), (4.9, 1.04, 1.32), (4.895, 1.04, 2.2), (4.865, 1.02, 2.56), (4.865, -1.02, 2.56), (4.895, -1.04, 2.2)], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], "glass_dark"); rods(m, [(4.905, 0, 1.33), (4.9, 0, 2.2), (4.87, 0, 2.56)], .018, "tyre", 5); rods(m, [(4.9, -1.06, 1.31), (4.9, 1.06, 1.31), (4.895, 1.06, 2.2), (4.865, 1.04, 2.58), (4.865, -1.04, 2.58), (4.895, -1.06, 2.2), (4.9, -1.06, 1.31)], .02, "tyre", 5); [rods(m, [(4.93, y, 1.36), (4.925, y + .55, 1.95)], .012, "tyre", 4) for y in (-.85, .1)]; m.box((4.84, 0, 2.74), (.1, 1.5, .18), "lantern_gold", (0, -.25, 0)); m.box((4.93, 0, .86), (.05, 1.1, .2), "tyre"); [m.box((4.95, 0, .8 + k * .06), (.03, 1.06, .016), "chrome") for k in range(3)]; m.box((4.955, 0, .56), (.02, .44, .12), "plate"); m.ball((4.95, 0, 1.12), (.03, .1, .1), "chrome", 10, 6)
    m.box((3.98, -1.256, 1.55), (.8, .03, 1.95), "glass_dark"); [m.box((3.98 + d, -1.266, 1.55), (.05, .03, 1.98), "chrome") for d in (-.42, 0, .42)]; m.box((3.98, -1.36, .5), (.8, .24, .05), "tyre"); m.box((-4.83, 0, 2.1), (.03, 1.7, .8), "glass_dark"); m.box((-4.84, 0, .7), (.03, .44, .12), "plate"); m.box((-4.84, 0, 1.25), (.03, 1.5, .5), "tyre"); [m.box((-4.86, 0, 1.06 + k * .08), (.03, 1.46, .03), c) for k in range(6)]; rods(m, [(-4.86, .7, .4), (-4.98, .7, .4)], .05, "chrome", 8)
    loft(m, [carhull(x, w, zt - .03, zt + h_, 6, 16) for x, w, h_ in ((-2.2, .6, .05), (-2.0, .78, .2), (-.2, .78, .2), (.1, .6, .05))], c2); [m.box((-1.9 + k * .16, 0, zt + .205), (.05, 1.2, .012), "tyre") for k in range(11)]; rods(m, [(.6, -.9, zt + .1), (3.8, -.9, zt + .1), (3.8, .9, zt + .1), (.6, .9, zt + .1), (.6, -.9, zt + .1)], .022, "chrome", 5); m.box((1.5, .1, zt + .18), (.8, .6, .3), "wood_pale"); m.box((2.5, -.2, zt + .2), (.7, .8, .32), "cloth_blue"); m.ball((3.2, .3, zt + .18), (.3, .3, .2), "straw", 9, 6)

# ================= TREES =================
# A trunk with roots, real branches that get thinner, and single leaves turned to the light.
for n, c in dict(leaf_t1="#3f8f42", leaf_t2="#5aa845", leaf_t3="#7cbc4a", leaf_t4="#2c6f3c", leaf_y1="#c9d04a", leaf_p1="#3c8a42", leaf_p2="#5ca548", leaf_p3="#8fbf55").items():
    if n not in MATS: mat(n, c, two=True)
for n, c in dict(trunk_bark="#8a6a52", trunk_dark="#5f4638", trunk_coco="#b09a7e").items():
    if n not in MATS: mat(n, c)
def leafcard(m, p, out, L, w, mt, droop=.25):      # one leaf: two faces with a fold in the middle
    n = Vector(out).normalized(); t = n.orthogonal().normalized(); t.rotate(Matrix.Rotation(R2.uniform(0, 6.28), 3, n)); t = (t + n * .12 - Vector((0, 0, droop))).normalized(); s = t.cross(n).normalized() * w; p = Vector(p)
    m.add([p, p + t * L * .45 + s - n * .02, p + t * L, p + t * L * .45 - s - n * .02], [(0, 1, 2), (0, 2, 3)], mt)
def puff(m, c, r, mts, n=44, L=.34, w=.085, flat_=.82, core="leaf_t1", cen=None, flowers=None, fn=0):      # leaves round one branch end
    m.ball(c, (r * .68, r * .68, r * .68 * flat_), core, 8, 5); c = Vector(c); cen = Vector(cen or (0, 0, c.z - 1))
    for k in range(n):
        z = 1 - 1.75 * (k + .5) / n; q = math.sqrt(max(0, 1 - z * z)); a = k * 2.39996 + R2.uniform(-.25, .25); d = Vector((q * math.cos(a), q * math.sin(a), z)); p = c + Vector((d.x, d.y, d.z * flat_)) * r * R2.uniform(.72, 1.02); o = (d + (c - cen).normalized() * .35 + Vector((R2.uniform(-.35, .35), R2.uniform(-.35, .35), R2.uniform(0, .5)))); leafcard(m, p, o, L * R2.uniform(.75, 1.15), w * R2.uniform(.85, 1.15), mts[min(len(mts) - 1, int(max(0, (d.z + 1) / 2 * len(mts) + R2.uniform(-.7, .7))))])
    for k in range(fn): a = R2.uniform(0, 6.28); z = R2.uniform(-.1, 1); q = math.sqrt(1 - z * z); m.ball(c + Vector((q * math.cos(a), q * math.sin(a), z * flat_)) * r * 1.03, (.085, .085, .065), R2.choice(flowers), 5, 3)
def roots(m, r, mt, n=6, h=.55, spread=2.3):
    for k in range(n): a = k * 2 * pi / n + R2.uniform(-.2, .2); x, y = math.cos(a), math.sin(a); m.tube([(x * r * .45, y * r * .45, h), (x * r * 1.0, y * r * 1.0, h * .35), (x * r * spread, y * r * spread, -.04)], r * .42, mt, .3, 6)
def tree_(m, seed, h=2.5, r=.24, arms=5, spread=1.55, rise=1.35, mts=("leaf_t1", "leaf_t2", "leaf_t3"), n=72, pr=.8, flat_=.8, flowers=None, fn=0, trunk="trunk_bark", L=.5, top=True):
    R2.seed(seed); b = R2.uniform(-.14, .14); m.tube([(0, 0, -.05), (b, .05, h * .45), (0, b, h)], r * 1.15, trunk, .72, 10); roots(m, r, trunk)
    for k in range(3): a = R2.uniform(0, 6.28); z = h * R2.uniform(.3, .7); m.ball((r * .95 * math.cos(a) + b * .7, r * .95 * math.sin(a), z), (.06, .06, .08), "trunk_dark", 6, 4)
    ends = []; cen = (0, 0, h + .6)
    for i in range(arms):
        a = i * 2 * pi / arms + R2.uniform(-.22, .22); s = spread * R2.uniform(.85, 1.1); u = rise * R2.uniform(.75, 1.1); x, y = math.cos(a), math.sin(a); e = (x * s, y * s, h + u); mid_ = (x * s * .5, y * s * .5, h + u * .62); m.tube([(x * .05, y * .05, h * .84), mid_, e], r * .55, trunk, .42, 7); ends.append(e)
        for d in (-.62, .62):
            q = s * R2.uniform(.75, .95); w = (q * math.cos(a + d), q * math.sin(a + d), h + u * R2.uniform(.5, .9)); m.tube([mid_, ((mid_[0] + w[0]) / 2, (mid_[1] + w[1]) / 2, (mid_[2] + w[2]) / 2 + .1), w], r * .26, trunk, .4, 5)
            if d > 0: ends.append(w)
    if top: m.tube([(0, 0, h * .9), (.08, -.06, h + rise * .8), (0, 0, h + rise * 1.35)], r * .5, trunk, .4, 7); ends.append((0, 0, h + rise * 1.45)); ends.append((.3, -.25, h + rise * .95))
    for e in ends: puff(m, e, pr * R2.uniform(.88, 1.12), mts, n, L, L * .26, flat_=flat_, cen=cen, flowers=flowers, fn=fn)
@kind("tree_round")
def _(m): tree_(m, 1)
@kind("tree_shade")      # wide like an umbrella
def _(m): tree_(m, 2, 2.6, .27, 6, 2.0, .95, n=76, pr=.88, flat_=.62)
@kind("tree_tall")
def _(m): tree_(m, 3, 3.0, .22, 4, 1.15, 1.7, ("leaf_t4", "leaf_t1", "leaf_t2"), 74, .84, .95)
@kind("tree_golden")      # covered with yellow flowers
def _(m): tree_(m, 4, 2.3, .2, 5, 1.35, 1.4, ("leaf_t2", "petal_yellow", "petal_yellow", "petal_orange"), 84, .8, .9, ("petal_yellow", "petal_yellow", "petal_orange"), 10, L=.42)
@kind("tree_flame")      # wide, with red flowers on top
def _(m): tree_(m, 5, 2.4, .24, 6, 1.95, .85, ("leaf_t1", "leaf_t2", "petal_red", "petal_red"), 76, .86, .58, ("petal_red", "petal_orange"), 9)
@kind("tree_fruit")      # mango tree with fruit that hangs
def _(m):
    tree_(m, 6, 1.9, .25, 5, 1.5, 1.3, ("leaf_t4", "leaf_t1", "leaf_t2", "leaf_y1"), 74, .88, .88, L=.56)
    for k in range(16): a = k * 2.4; q = R2.uniform(1.3, 2.1); z = R2.uniform(2.25, 2.75); x, y = q * math.cos(a), q * math.sin(a); m.cyl((x, y, z), (x, y, z + .3), .008, .008, "stem", 4); m.ball((x, y, z - .07), (.075, .065, .1), ("skin_banana", "petal_orange", "leaf_y1")[k % 3], 7, 5)
@kind("tree_big")      # the old tree of the village: thick trunk, hanging roots
def _(m):
    R2.seed(7); m.tube([(0, 0, -.05), (.12, .04, .8), (-.05, .1, 1.7), (0, 0, 2.4)], .5, "trunk_bark", .74, 14); roots(m, .46, "trunk_bark", 9, .9, 2.5); [m.tube([(.42 * math.cos(a), .42 * math.sin(a), 0), (.36 * math.cos(a + .2), .36 * math.sin(a + .2), 1.1), (.28 * math.cos(a + .5), .28 * math.sin(a + .5), 2.2)], .1, "trunk_dark" if i % 3 == 0 else "trunk_bark", .6, 6) for i, a in enumerate(k * .785 for k in range(8))]; ends = []
    for i in range(8):
        a = i * pi / 4 + R2.uniform(-.15, .15); s = R2.uniform(1.75, 2.35); u = R2.uniform(.55, 1.15); x, y = math.cos(a), math.sin(a); mid_ = (x * s * .5, y * s * .5, 2.3 + u * .6); e = (x * s, y * s, 2.3 + u); m.tube([(x * .1, y * .1, 2.0), mid_, e], .2, "trunk_bark", .4, 8); ends.append(e)
        for d in (-.4, .4): w = (s * 1.05 * math.cos(a + d), s * 1.05 * math.sin(a + d), 2.35 + u * .7); m.tube([mid_, w], .09, "trunk_bark", .5, 5); ends.append(w) if d > 0 else None
        for d in (.35, .6, .85): X, Y = x * s * d, y * s * d; m.tube([(X, Y, 2.2 + u * d), (X + .03, Y, 1.5), (X, Y + .03, R2.uniform(.5, 1.2))], .016, "trunk_dark", .5, 4)
    for i in range(5): a = i * 1.257 + .3; ends.append((.95 * math.cos(a), .95 * math.sin(a), 3.75))
    ends.append((0, 0, 4.15))
    for e in ends: puff(m, e, .86 * R2.uniform(.9, 1.12), ("leaf_t4", "leaf_t1", "leaf_t2", "leaf_t3"), 100, .44, .115, .74, cen=(0, 0, 2.4))
    m.cyl((0, 0, .98), (0, 0, 1.24), .565, .55, "cloth_red", 16); m.cyl((0, 0, 1.06), (0, 0, 1.12), .575, .57, "gold_cloth", 16)      # cloth for the spirit of the tree
@kind("tree_wild")      # a light tree for forests
def _(m):
    R2.seed(8); m.tube([(0, 0, -.5), (.08, 0, 1.3), (0, .05, 2.7)], .2, "trunk_bark", .6, 7); [m.tube([(0, 0, 1.9), (x * .5, y * .5, 2.5), (x, y, z)], .09, "trunk_bark", .5, 5) for x, y, z in ((.75, .1, 3.0), (-.6, .55, 3.1), (-.25, -.7, 3.15))]
    for x, y, z, r in ((.75, .1, 3.1, .98), (-.6, .55, 3.15, .95), (-.25, -.7, 3.25, .92), (.05, .05, 4.0, .9)): puff(m, (x, y, z), r, ("leaf_t4", "leaf_t1", "leaf_t2"), 62, .66, .18, .85, cen=(0, 0, 2.6))
for k_, (cs, s_) in enumerate(((("leaf_pine", "leaf_pine2", "leaf_pine3"), 1.0), (("leaf_pine2", "leaf_pine", "leaf_pine3"), 1.35))):
    @kind(f"tree_pine{k_}")
    def _(m, s=s_, cs=cs):      # pine: every row is a ring of hanging branches
        R2.seed(20); m.cyl((0, 0, -.5), (0, 0, 5.1 * s), .17 * s, .03 * s, "trunk_bark", 7)
        for j in range(8):
            z = (1.0 + .56 * j) * s; r = (1.55 - .175 * j) * s; n = 11 - j // 2
            for k in range(n): a = k * 2 * pi / n + j * .5; x, y = math.cos(a), math.sin(a); w = r * .30; m.add([(x * .05, y * .05, z + .42 * s), (x * r * .6 - y * w, y * r * .6 + x * w, z + .05 * s), (x * r, y * r, z - .2 * s), (x * r * .6 + y * w, y * r * .6 - x * w, z + .05 * s), (x * r * .6, y * r * .6, z + .17 * s)], [(0, 4, 1), (4, 2, 1), (0, 3, 4), (4, 3, 2)], cs[(j + k) % 3])
@kind("palm_khmer")      # the sugar palm: round fan leaves, black fruit
def _(m):
    R2.seed(9); m.tube([(0, 0, -.05), (.06, .03, 3), (-.03, 0, 6), (0, 0, 8.7)], .3, "trunk_dark", .68, 12); [m.cyl((0, 0, .35 + i * .42), (0, 0, .40 + i * .42), .315 - i * .0045, .31 - i * .0045, "trunk_bark", 12) for i in range(19)]; [m.tube([(.2 * math.cos(a), .2 * math.sin(a), 0), (.38 * math.cos(a), .38 * math.sin(a), -.03)], .07, "trunk_dark", .5, 5) for a in (k * .7 for k in range(9))]
    for i in range(14): a = i * 2.4; z = 7.6 + .07 * i; m.tube([(.18 * math.cos(a), .18 * math.sin(a), z), (.42 * math.cos(a), .42 * math.sin(a), z + .32)], .045, "trunk_bark", .4, 4)
    for i in range(34):
        a, e = i * 2.39996, -.62 + 2.05 * (i / 33) ** .9; d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); o = Vector((0, 0, 8.72)); c = o + d * 1.25; m.cyl(o, c, .03, .022, "leaf_p2" if i > 7 else "palm_dry", 4); u = Vector((0, 0, 1)).cross(d); u = u.normalized() if u.length > .1 else Vector((1, 0, 0)); u.rotate(Matrix.Rotation(R2.uniform(-.5, .5), 3, d)); n = d.cross(u); N_ = 18; mt = "palm_dry" if i < 7 else R2.choice(("leaf_p1", "leaf_p1", "leaf_p2"))
        for k in range(N_): t = -2.0 + 4.0 * (k + .5) / N_; h_ = 4.0 / N_ / 2; f = lambda q, r, z: c + (d * math.cos(q) + u * math.sin(q)) * r + n * z; L = 1.15 * (1 - .16 * abs(t) / 2) * R2.uniform(.93, 1.05); m.add([c, f(t - h_, L * .62, .0), f(t, L, -.10 - .05 * R2.random()), f(t + h_, L * .62, .0), f(t, L * .6, .055)], [(0, 1, 4), (1, 2, 4), (0, 4, 3), (4, 2, 3)], mt)
    for g in range(3):
        a = g * 2.1 + .4; m.tube([(.15 * math.cos(a), .15 * math.sin(a), 8.5), (.5 * math.cos(a), .5 * math.sin(a), 8.35), (.55 * math.cos(a), .55 * math.sin(a), 7.9)], .03, "leaf_p2", .6, 5); [(m.ball((.5 * math.cos(a) + .17 * math.cos(k * 1.3), .5 * math.sin(a) + .17 * math.sin(k * 1.3), 8.22 - .13 * k), (.135, .135, .125), "black", 8, 6), m.ball((.5 * math.cos(a) + .17 * math.cos(k * 1.3), .5 * math.sin(a) + .17 * math.sin(k * 1.3), 8.34 - .13 * k), (.07, .07, .03), "leaf_y1", 6, 4)) for k in range(6)]
def frond(m, o, a, L, e, drop, mt, n=20, w=.62, rib="leaf_p3"):      # one long leaf with many small ones
    x, y = math.cos(a), math.sin(a); f = lambda t: Vector(o) + Vector((x * L * t * (1 - .1 * t * t), y * L * t * (1 - .1 * t * t), e * t - drop * t * t)); m.tube([f(0), f(.33), f(.66), f(1)], .035, rib, .2, 5); s = Vector((-y, x, 0))
    for k in range(n):
        t = .14 + .86 * k / (n - 1); p = f(t); d = (f(min(1, t + .03)) - f(max(0, t - .03))).normalized(); q = w * math.sin(pi * (.16 + .80 * t)) ** .7 * R2.uniform(.9, 1.06)
        for g in (-1, 1): tip = p + s * g * q * .88 + d * q * .45 - Vector((0, 0, q * (.42 + .2 * R2.random()))); mid_ = p + (tip - p) * .45 + Vector((0, 0, .05)); m.add([p - d * .03, mid_ - d * .035, tip, mid_ + d * .045, p + d * .03], [(0, 1, 3, 4), (1, 2, 3)], mt)
@kind("palm_coco")
def _(m):
    R2.seed(10); P = [(0, 0, -.05), (.35, 0, 1.8), (.75, 0, 4.0), (.95, 0, 6.0), (1.0, 0, 7.4)]; m.tube(P, .21, "trunk_coco", .6, 11); [m.tube([(.15 * math.cos(a), .15 * math.sin(a), .25), (.38 * math.cos(a), .38 * math.sin(a), -.03)], .09, "trunk_coco", .5, 5) for a in (k * .9 for k in range(7))]
    for i in range(26): t = i / 26; z = .3 + 6.9 * t; x = 1.0 * (1 - (1 - z / 7.4) ** 1.75); m.cyl((x, 0, z), (x + .01, 0, z + .035), .205 - .075 * t + .012, .205 - .075 * t + .012, "trunk_bark", 11)
    o = (1.0, 0, 7.45)
    for i in range(17): a = i * 2.39996; u = i / 16; frond(m, o, a, 3.05 * R2.uniform(.92, 1.05) * (1 - .22 * u), .35 + 2.5 * u, 2.75 - .9 * u, "palm_dry" if i == 0 else R2.choice(("leaf_p1", "leaf_p1", "leaf_p2")), 21)
    m.cyl((1, 0, 7.4), (1, 0, 8.3), .05, .01, "leaf_p3", 6)
    for i in range(8): a = i * .785; m.ball((1.0 + .27 * math.cos(a), .27 * math.sin(a), 7.16 - .09 * (i % 2)), (.15, .15, .18), ("leaf_p2", "leaf_y1", "clay")[i % 3], 9, 7)
@kind("palm_banana")
def _(m):
    R2.seed(11)
    def plant(X, Y, k, n):
        m.tube([(X, Y, -.03), (X + .03, Y, .9 * k), (X, Y, 1.95 * k)], .17 * k, "leaf_p3", .68, 9); [m.cyl((X + .1 * k * math.cos(j * 2), Y + .1 * k * math.sin(j * 2), .05), (X + .06 * k * math.cos(j * 2), Y + .06 * k * math.sin(j * 2), (1.2 + .2 * j) * k), .09 * k, .06 * k, ("leaf_p2", "palm_dry", "leaf_p3")[j], 7) for j in range(3)]
        for i in range(n):
            a = i * 2.4 + X; u = i / max(1, n - 1); L = 2.1 * k * (1 - .25 * u); e, dr = (1.0 + 1.9 * u) * k, (2.1 - .9 * u) * k; x, y = math.cos(a), math.sin(a); f = lambda t: Vector((X + x * L * t, Y + y * L * t, 1.9 * k + e * t - dr * t * t)); s = Vector((-y, x, 0)); m.tube([f(0), f(.35), f(.7), f(1)], .032 * k, "leaf_p3", .25, 5); mt = "palm_dry" if i == 0 else ("leaf_p2", "leaf_t3", "leaf_p1")[i % 3]; N_ = 13
            for q in range(N_):      # the wind tears a banana leaf into strips
                t0, t1 = .16 + .84 * q / N_, .16 + .84 * (q + 1) / N_ - (.014 if R2.random() < .5 else 0); W = [.36 * k * math.sin(pi * (.05 + .93 * t)) ** .55 for t in (t0, t1)]
                for g in (-1, 1): dz = R2.uniform(.06, .17) * k; p0, p1 = f(t0), f(t1); m.add([p0, p1, p1 + s * g * W[1] * .55 + Vector((0, 0, .035)), p1 + s * g * W[1] - Vector((0, 0, dz)), p0 + s * g * W[0] - Vector((0, 0, dz)), p0 + s * g * W[0] * .55 + Vector((0, 0, .035))], [(0, 1, 2, 5), (5, 2, 3, 4)], mt)
    plant(0, 0, 1, 10); plant(.55, .3, .62, 6); plant(-.35, .45, .45, 5)
    m.tube([(0, 0, 1.95), (.3, -.1, 2.1), (.45, -.15, 1.7), (.46, -.16, 1.0)], .035, "leaf_p3", .8, 6)
    for j in range(5):
        for k in range(8): a = k * .785 + j * .3; z = 1.72 - .14 * j; m.tube([(.455 + .04 * math.cos(a), -.155 + .04 * math.sin(a), z), (.455 + .13 * math.cos(a), -.155 + .13 * math.sin(a), z + .01), (.455 + .15 * math.cos(a), -.155 + .15 * math.sin(a), z + .1)], .024, "skin_banana" if j < 2 else "leaf_y1", .6, 4)
    m.ball((.46, -.16, .92), (.07, .07, .13), "petal_purple", 8, 6)
@kind("bush_flower")
def _(m):
    R2.seed(12); [m.tube([(0, 0, 0), (.25 * math.cos(a), .25 * math.sin(a), .35)], .025, "trunk_bark", .6, 4) for a in (k * 1.05 for k in range(6))]
    for k in range(5): a = k * 1.257; puff(m, (.4 * math.cos(a), .4 * math.sin(a), .36 + .1 * (k % 2)), .38, ("leaf_t4", "leaf_t1", "leaf_t2"), 52, .3, .085, .9, cen=(0, 0, 0))
    puff(m, (0, 0, .62), .4, ("leaf_t1", "leaf_t2", "leaf_t3"), 52, .3, .085, .9, cen=(0, 0, 0))
    for k in range(13):
        a = k * 2.4; z = .34 + .044 * k; q = .76 * math.sqrt(max(.01, 1 - ((z - .3) / .62) ** 2)); c = Vector((q * math.cos(a), q * math.sin(a), z)); [m.ball(c + Vector((.045 * math.cos(j * 1.257), .045 * math.sin(j * 1.257), .01)), (.034, .034, .024), ("petal_pink", "petal_orange", "petal_white")[k % 3], 5, 3) for j in range(5)]; m.ball(c + Vector((0, 0, .025)), (.02, .02, .02), "petal_yellow", 5, 3)
@kind("leaf_umbrella")      # a big taro leaf, used like an umbrella
def _(m):
    m.tube([(0, 0, 0), (.02, 0, .5), (-.03, 0, 1.0), (.02, 0, 1.22)], .016, "leaf_p3", .7, 6); N_ = 18; c = Vector((.02, 0, 1.22)); P = []
    for k in range(N_): a = k * 2 * pi / N_; r = .42 * (1 + .28 * math.cos(a)) * (.72 if abs(a - pi) < .2 else 1); P.append(c + Vector((r * math.cos(a), r * math.sin(a) * .95, -.13 * (r / .42) ** 2 + .02 * math.cos(a * 5))))
    I = [c + (p - c) * .55 + Vector((0, 0, .025)) for p in P]; m.add([c] + I + P, [(0, 1 + k, 1 + (k + 1) % N_) for k in range(N_)] + [(1 + k, 1 + N_ + k, 1 + N_ + (k + 1) % N_, 1 + (k + 1) % N_) for k in range(N_)], "leaf_t2"); [m.tube([c + Vector((0, 0, .008)), I[k] + Vector((0, 0, .01)), P[k] + Vector((0, 0, .008))], .008, "leaf_p3", .4, 4) for k in (0, 2, 4, 6, 8, 10, 12, 14, 16)]
@kind("bush_green")
def _(m):
    R2.seed(13); [puff(m, (.34 * math.cos(a), .34 * math.sin(a), .36 + .08 * (k % 2)), .4, ("leaf_t4", "leaf_t1", "leaf_t2"), 46, .32, .07, .95, cen=(0, 0, -.3)) for k, a in enumerate(j * 2.09 for j in range(3))]; puff(m, (0, 0, .66), .36, ("leaf_t1", "leaf_t2", "leaf_t3"), 40, .32, .07, .95, cen=(0, 0, 0))

# ================= LOTUS AND TULIPS =================
# Every petal is one curved piece: white at the bottom, colour in the middle, darker at the tip.
for n, c in dict(petal_lw="#fff3ee", petal_lp="#ffb3cd", petal_ld="#f0679c", petal_cream="#fff6d6", petal_lilac="#b98ae0", petal_wine="#8e2550", leaf_l1="#3f9a62", leaf_l2="#58b070", leaf_l3="#a6d48a", leaf_tu="#5d9f63", leaf_tv="#7ab877").items():
    if n not in MATS: mat(n, c, two=True)
def petal(m, o, a, L, w, t0, t1, mts, cup=.35, r0=.0, nu=4, nv=3, lean=(0, 0), tip=.10):
    """One petal from point o, looking to direction a. t0, t1 = how far it leans out at the bottom and at the tip (0 = straight up, 1.57 = flat)."""
    x, y = math.cos(a), math.sin(a); r, z, P = r0, 0, []
    for i in range(nu + 1):
        t = i / nu; th = t0 + (t1 - t0) * t; W = w * (math.sin(math.pi * min(1, .14 + .80 * t ** 1.15)) ** .75) * (1 if i < nu else tip)
        for j in range(nv + 1): s = -1 + 2 * j / nv; q = cup * W * s * s; rr, zz = r - q * math.cos(th), z + q * math.sin(th); P.append((o[0] + lean[0] * zz + x * rr - y * W * s, o[1] + lean[1] * zz + y * rr + x * W * s, o[2] + zz))
        r += math.sin(th) * L / nu; z += math.cos(th) * L / nu
    for i in range(nu): m.add([P[i * (nv + 1) + j] for j in range(nv + 1)] + [P[(i + 1) * (nv + 1) + j] for j in range(nv + 1)], [(j, j + 1, nv + 2 + j, nv + 1 + j) for j in range(nv)], mts[min(len(mts) - 1, int(i * len(mts) / nu))], True)
PINK_L, WHITE_L = ("petal_lw", "petal_lp", "petal_lp", "petal_ld"), ("petal_cream", "petal_lw", "petal_lw", "petal_lp")
def lotus(m, x, y, z, s=.2, open_=1.0, mts=PINK_L, full=True):
    """One lotus. open_: 0 is a closed bud, .5 half open, 1 wide open with the yellow middle."""
    rings = ((8, 1.0, .30, 1.28, 1.52), (8, .96, .28, .95, 1.02), (7, .84, .25, .58, .55), (5, .66, .2, .3, .1)) if full else ((7, 1.0, .33, 1.22, 1.42), (6, .9, .3, .66, .6))
    for k, (n, L, w, a0, a1) in enumerate(rings):
        for i in range(n): a = i * 2 * pi / n + k * .42; petal(m, (x, y, z + k * .012 * s), a, L * s, w * s, a0 * open_ + .42 * (1 - open_), a1 * open_ - .62 * (1 - open_), mts, .42, .07 * s)
    if open_ > .55:
        m.cyl((x, y, z + .05 * s), (x, y, z + .34 * s), .09 * s, .2 * s, "leaf_y1", 12); [m.ball((x + .12 * s * math.cos(i * 1.05) * (i < 6), y + .12 * s * math.sin(i * 1.05) * (i < 6), z + .345 * s), (.026 * s, .026 * s, .02 * s), "leaf_l1", 5, 3) for i in range(7)]
        for i in range(18 if full else 7): a = i * 2.4; q = .30 * s + .05 * s * (i % 3); m.tube([(x + .12 * s * math.cos(a), y + .12 * s * math.sin(a), z + .06 * s), (x + q * math.cos(a), y + q * math.sin(a), z + .32 * s)], .010 * s, "petal_yellow", 1, 3); full and m.ball((x + q * math.cos(a), y + q * math.sin(a), z + .34 * s), (.022 * s, .022 * s, .035 * s), "petal_orange", 5, 3)
def lotusleaf(m, x, y, z, r, up=True, tilt=0, a0=0, foot=-.15):
    """A round lotus leaf with light lines. up: it stands above the water like a bowl; if not, it swims on the water with a small cut."""
    N_ = 20; gap = 0 if up else .22; A = [a0 + gap / 2 + (2 * pi - gap) * k / N_ for k in range(N_ + 1)]; f = lambda a, u: (x + r * u * math.cos(a), y + r * u * math.sin(a), z + ((.30 * u * u - .05) * r + .05 * r * u * math.sin(a * 5 + a0) if up else .05 * r * max(0, u - .85) * 5 + .004) + tilt * r * u * math.cos(a - a0))
    c = f(0, 0); U_ = (.45, .85, 1.0); V_ = [c] + [f(a, u) for u in U_ for a in A]; n = N_ + 1; m.add(V_, [(0, 1 + k, 2 + k) for k in range(N_)] + [(1 + k, 1 + n + k, 2 + n + k, 2 + k) for k in range(N_)], "leaf_l2", True); m.add(V_, [(1 + n + k, 1 + 2 * n + k, 2 + 2 * n + k, 2 + n + k) for k in range(N_)], "leaf_l1", True)
    for k in range(0, N_, 2): a = A[k] + .02; p, q = Vector(f(a, .06)), Vector(f(a, .9)); md = Vector(f(a, .45)); s = Vector((-math.sin(a), math.cos(a), 0)) * r * .016; h = Vector((0, 0, .006)); m.add([p + h, md + s + h, q + h, md - s + h], [(0, 1, 2, 3)], "leaf_l3")
    m.cyl((x, y, c[2]), (x, y, c[2] + .012), r * .06, r * .05, "leaf_l3", 8)
    if up: m.tube([(x + .05 if foot < 0 else 0, y if foot < 0 else 0, foot), (x + .02 if foot < 0 else x * .6, y if foot < 0 else y * .6, z * .5 + foot * .5), (x, y, c[2])], .014, "leaf_tu", .8, 5)
def lstem(m, x, y, z): m.tube([(x + .04, y - .03, -.15), (x + .02, y, z * .5), (x, y, z)], .012, "leaf_tu", .9, 5)
def podlotus(m, x, y, z, s=.1): lstem(m, x, y, z); m.cyl((x, y, z), (x, y, z + s), s * .22, s * .75, "leaf_tv", 12); m.cyl((x, y, z + s), (x, y, z + s * 1.08), s * .75, s * .7, "leaf_y1", 12); [m.ball((x + s * .42 * math.cos(i) * (i > 0), y + s * .42 * math.sin(i) * (i > 0), z + s * 1.1), (s * .1, s * .1, s * .07), "leaf_l1", 5, 3) for i in range(7)]
@kind("lotuspads")      # lotus on the water: leaves that swim, leaves that stand, flowers, a bud
def _(m):
    R2.seed(31)
    for x, y, r in ((0, .05, .5), (.85, .35, .4), (-.75, .5, .44), (.2, .98, .34), (-.45, -.72, .38), (.72, -.6, .46)): lotusleaf(m, x, y, .012, r, False, 0, x * 5 + y)
    for x, y, z, r in ((-.15, .5, .34, .33), (.42, -.12, .42, .30)): lotusleaf(m, x, y, z, r, True, .12, x * 7)
    for x, y, z, s, o_, c in ((.08, .12, .40, .25, 1, PINK_L), (-.62, .12, .30, .22, .85, WHITE_L), (.75, -.25, .34, .2, .5, PINK_L)): lstem(m, x, y, z); lotus(m, x, y, z, s, o_, c, False)
    lstem(m, -.2, -.38, .36); lotus(m, -.2, -.38, .36, .17, .0, PINK_L, False)
@kind("lotus_bed")      # 2.4 m of thick lotus field: big leaves and many flowers
def _(m):
    R2.seed(32)
    for k in range(17): a = k * 2.4; q = .28 * math.sqrt(k + .4); lotusleaf(m, q * math.cos(a), q * math.sin(a), (.012, .38, .55, .3)[k % 4] + .05 * R2.random(), R2.uniform(.30, .42), k % 4 > 0, .15, a)
    for k in range(8): a = k * 2.4 + 1; q = .2 + .36 * math.sqrt(k); x, y, z = q * math.cos(a), q * math.sin(a), R2.uniform(.55, .85); lstem(m, x, y, z); lotus(m, x, y, z, R2.uniform(.2, .27), (1, .9, .5, 1, 0, .8, 1, .3)[k], (PINK_L, PINK_L, PINK_L, WHITE_L)[k % 4], False)
    podlotus(m, .5, .5, .66); podlotus(m, -.7, -.2, .58)
@kind("lotus_open")      # one big lotus for close pictures, 60 cm wide, with a leaf
def _(m): lotusleaf(m, .1, .05, .012, .55, False); lotusleaf(m, -.42, .28, .34, .34, True, .1); lstem(m, 0, 0, .3); lotus(m, 0, 0, .3, .32)
@kind("vase_lotus")      # offering of lotus: open flowers in front, buds behind
def _(m):
    m.cyl((0, 0, 0), (0, 0, .05), .1, .085, "gold", 16); m.cyl((0, 0, .05), (0, 0, .2), .08, .135, "gold", 16); m.cyl((0, 0, .2), (0, 0, .3), .135, .10, "gold", 16); m.cyl((0, 0, .3), (0, 0, .325), .115, .12, "gold", 16); [m.ball((.137 * math.cos(k * .524), .137 * math.sin(k * .524), .2), (.016, .016, .024), "petal_red", 6, 4) for k in range(12)]
    for k, (x, y, z, s, o_) in enumerate(((0, -.03, .58, .15, 1), (.17, .02, .66, .12, .75), (-.17, .03, .64, .12, .7), (.08, .1, .78, .12, .1), (-.07, .11, .8, .12, 0), (.2, .1, .56, .1, 0), (-.21, .08, .54, .1, .2))): m.tube([(0, 0, .28), (x * .55, y * .55, .45), (x, y, z)], .009, "leaf_tu", 1, 5); lotus(m, x, y, z, s, o_, WHITE_L if k in (1,) else PINK_L, k == 0)
    for a in (-.6, .9, 2.2, 3.9): lotusleaf(m, .16 * math.cos(a), .16 * math.sin(a), .36, .12, True, .2, a, .29)
def tulip(m, x, y, h, c, s=.055, open_=.4, fine=False, lean=(0, 0)):
    nu, nv = (5, 4) if fine else (2, 2); dark = {"petal_yellow": "petal_orange", "petal_white": "petal_cream", "petal_pink": "petal_ld", "petal_red": "petal_wine", "petal_orange": "petal_red", "petal_lilac": "petal_purple", "petal_purple": "petal_lilac", "tint_pink": "petal_lw"}.get(c, c); X, Y = x + lean[0], y + lean[1]; m.tube([(x, y, 0), (x + lean[0] * .4, y + lean[1] * .4, h * .55), (X, Y, h)], .008, "leaf_tv", .9, 5 if fine else 3)
    for k in range(2): [petal(m, (X, Y, h - .01), i * 2.094 + k * 1.047 + x * 9, s * (2.35 - .1 * k), s * (.86 - .05 * k), .92 - .1 * k, -.52 + .62 * open_ - .1 * k, ((c, c, c, c, dark) if fine else (c, c)) if c != "tint_pink" else (c,), .5, .004, nu, nv, tip=.25) for i in range(3)]
    if fine: m.cyl((X, Y, h), (X, Y, h + s * .9), .007, .009, "leaf_y1", 6); [m.ball((X + .018 * math.cos(i), Y + .018 * math.sin(i), h + s * .85), (.005, .005, .014), "trunk_dark", 4, 3) for i in range(6)]
    for i in range(2 + fine):      # long leaves that hold the stem
        a = x * 13 + y * 7 + i * 2.5; L = h * R2.uniform(.7, .95); petal(m, (x, y, 0), a, L, .022 + .006 * fine, .12, .75 + .2 * i, ("leaf_tu", "leaf_tv") if i % 2 else ("leaf_tu",), .5, .004, 4 if fine else 2, 2 if fine else 1, tip=.05)
TUL = dict(red="petal_red", yellow="petal_yellow", pink="petal_pink", white="petal_white", orange="petal_orange", lilac="petal_lilac")
for n_t, c_t in TUL.items():
    @kind(f"tulip_row_{n_t}")      # 2 m of tulips in one colour: put many next to each other for a field
    def _(m, c=c_t):
        R2.seed(len(c)); m.box((0, 0, .02), (2.0, .62, .05), "soil")
        for i in range(10):
            for j in range(3): tulip(m, -.9 + i * .2 + R2.uniform(-.04, .04), -.2 + j * .2 + R2.uniform(-.03, .03), R2.uniform(.34, .46), c, R2.uniform(.048, .06), R2.uniform(.1, .7), False, (R2.uniform(-.03, .03), R2.uniform(-.03, .03)))
@kind("tulips")      # a group of tulips in many colours, for close pictures
def _(m):
    R2.seed(41)
    for k in range(13): a = k * 2.4; q = .09 * math.sqrt(k); tulip(m, q * math.cos(a), q * math.sin(a), R2.uniform(.34, .5), list(TUL.values())[k % 6], R2.uniform(.052, .066), R2.uniform(.1, .9), True, (q * .3 * math.cos(a), q * .3 * math.sin(a)))
@kind("tulip_pot")
def _(m):
    R2.seed(42); m.cyl((0, 0, 0), (0, 0, .3), .17, .23, "pot_white", 18); m.cyl((0, 0, .26), (0, 0, .32), .245, .25, "pot_blue", 18); m.cyl((0, 0, .31), (0, 0, .325), .22, .22, "soil", 14); T0 = m.T.copy(); m.T = T0 @ Matrix.Translation((0, 0, .31)); [tulip(m, .15 * math.cos(k * 2.4) * (k > 0), .15 * math.sin(k * 2.4) * (k > 0), R2.uniform(.3, .42), "tint_pink", .062, .35, True, (.06 * math.cos(k * 2.4), .06 * math.sin(k * 2.4))) for k in range(8)]; m.T = T0
@kind("vase_tulips")
def _(m):
    R2.seed(43); m.cyl((0, 0, 0), (0, 0, .24), .07, .085, "glass", 14); m.cyl((0, 0, .01), (0, 0, .15), .062, .07, "window", 12); T0 = m.T.copy(); m.T = T0 @ Matrix.Translation((0, 0, .08)); [tulip(m, 0, 0, .36 + .03 * (k % 3), "tint_pink" if k % 3 else "petal_white", .055, .4, True, (.05 * k ** .5 * math.cos(k * 2.4), .05 * k ** .5 * math.sin(k * 2.4))) for k in range(8)]; m.T = T0

# ================= NAGA, LIKE AT A KHMER PAGODA =================
# One body of a snake, one wide hood, seven heads. Scales on the neck and the back, wide plates on the belly,
# open mouths with teeth and a tongue, a flame crest on every head, flame leaves round the hood.
for n, c in dict(naga_gold="#e9b23c", naga_deep="#b9781f", naga_green="#2f8a6a", naga_teal="#4fb08a", naga_red="#b3262e", naga_belly="#ffe2a0", naga_mouth="#8f1626").items():
    if n not in MATS: mat(n, c, two=True, rough=.45)
def flame(m, p, d, side, h, w, mt="naga_gold", th=.03, curl=.35):
    """A Khmer flame leaf: wide at the bottom, one small hook at the side, a tip that bends. d = where it points, side = where it bends."""
    p, d, s = Vector(p), Vector(d).normalized(), Vector(side).normalized(); n = d.cross(s).normalized(); f = lambda a, b, c=0: p + d * h * a + s * w * b + n * c
    L = [(0, -.5), (.18, -.62), (.42, -.50), (.66, -.16), (.86, .18 * curl * 2), (1.0, .55 * curl * 2)]; Rr = [(0, .5), (.16, .66), (.30, .78), (.34, .46), (.50, .44), (.68, .30), (.84, .34 * curl * 2 + .06)]; out = L + Rr[::-1]; k = len(out)
    V = [f(a, b, th / 2) for a, b in out] + [f(a, b, -th / 2) for a, b in out] + [f(.36, -.02, th * 1.15), f(.36, -.02, -th * 1.15)]; m.add(V, [(i, (i + 1) % k, 2 * k) for i in range(k)] + [(k + (i + 1) % k, k + i, 2 * k + 1) for i in range(k)] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], mt)
def scale_(m, p, n, d, w, l, mt):      # one scale: a small shield that lies on the skin and stands up a little at the tip
    p, n, d = Vector(p), Vector(n).normalized(), Vector(d).normalized(); s = n.cross(d).normalized(); m.add([p - s * w * .5, p + s * w * .5, p + s * w * .46 + d * l * .55 + n * .012, p + d * l + n * .022, p - s * w * .46 + d * l * .55 + n * .012, p + d * l * .45 + n * .034], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], mt)
def nagahead(m, p, yaw, pitch, s):
    """A head that looks to -y, turned by yaw, tipped by pitch. p = where the neck ends."""
    T0 = m.T.copy(); m.T = T0 @ Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Scale(s, 4); E_ = 10; ring_ = lambda y, w, z0, z1: [(w * math.cos(a), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.sin(a)) for a in (k * 2 * pi / E_ for k in range(E_))]
    loft(m, [ring_(*q) for q in ((.16, .085, -.07, .09), (.06, .125, -.06, .145), (-.05, .135, -.02, .16), (-.15, .105, .01, .125), (-.25, .078, .035, .10), (-.33, .062, .05, .115), (-.385, .04, .065, .135), (-.40, .012, .09, .125))], "naga_gold")      # skull and upper jaw
    loft(m, [ring_(*q) for q in ((.10, .09, -.10, -.01), (-.02, .095, -.125, -.045), (-.14, .075, -.165, -.10), (-.24, .055, -.185, -.13), (-.31, .03, -.18, -.145), (-.325, .008, -.168, -.155))], "naga_gold")      # lower jaw, open
    m.add([(-.085, -.02, -.035), (.085, -.02, -.035), (.055, -.32, .055), (-.055, -.32, .055), (-.075, -.02, -.05), (.075, -.02, -.05), (.045, -.26, -.128), (-.045, -.26, -.128), (-.09, .0, -.04), (.09, .0, -.04)], [(0, 1, 2, 3), (4, 5, 6, 7)], "naga_mouth"); m.box((0, -.005, -.045), (.17, .02, .07), "naga_mouth")
    m.tube([(0, -.02, -.075), (0, -.17, -.085), (0, -.30, -.075), (0, -.36, -.05)], .026, "petal_red", .35, 6); [m.tube([(0, -.35, -.055), (e * .03, -.40, -.03)], .008, "petal_red", .3, 4) for e in (-1, 1)]
    for e in (-1, 1):
        for y, z, h in ((-.345, .062, .075), (-.27, .045, .04), (-.21, .032, .036), (-.15, .018, .034), (-.09, .002, .03)): m.cyl((e * (.052 + (.345 + y) * .16), y, z), (e * (.05 + (.345 + y) * .16), y - .006, z - h), .012, .001, "ivory", 5)
        for y, z, h in ((-.285, -.13, .06), (-.21, -.108, .034), (-.14, -.09, .03)): m.cyl((e * (.032 + (.285 + y) * .22), y, z - .005), (e * (.034 + (.285 + y) * .22), y, z + h), .011, .001, "ivory", 5)
        m.ball((e * .088, -.115, .135), (.044, .048, .046), "white", 10, 7); m.ball((e * .104, -.15, .138), (.022, .018, .024), "black", 8, 6); m.ball((e * .104, -.166, .147), (.006, .005, .006), "white", 5, 4); m.tube([(e * .03, -.19, .145), (e * .085, -.165, .192), (e * .135, -.10, .19), (e * .15, -.02, .225)], .017, "naga_red", .35, 6)      # eye and brow
        m.ball((e * .03, -.375, .125), (.02, .024, .018), "naga_gold", 7, 5); m.ball((e * .032, -.394, .128), (.008, .006, .008), "naga_mouth", 5, 4); flame(m, (e * .10, .06, .0), (e * .85, .45, .35), (0, 0, 1), .24, .15, "naga_red", .02); flame(m, (e * .095, .04, -.04), (e * .8, .5, -.35), (0, 0, -1), .17, .11, "naga_gold", .02)      # nose and ear flames
    flame(m, (0, -.34, .10), (0, -.35, 1), (0, 1, 0), .13, .07, "naga_gold", .022, .5); flame(m, (0, -.02, .13), (0, .18, 1), (0, 1, 0), .40, .20, "naga_gold", .032, .45); flame(m, (0, -.07, .13), (0, -.02, 1), (0, 1, 0), .25, .13, "naga_red", .045, .45); [flame(m, (e * .05, .02, .13), (e * .42, .2, 1), (0, 1, 0), .26, .12, "naga_gold", .022, .4) for e in (-1, 1)]; m.ball((0, -.17, .135), (.022, .022, .022), "naga_red", 7, 5); m.cyl((0, -.27, -.18), (0, -.24, -.27), .022, .003, "naga_gold", 6); m.T = T0
def nagabody(m, pts, r=.2, step=.17):
    """The long body: a round tube with scales on the back and flames along the top. Use it for the railing behind a naga too."""
    BV = [Vector(p) for p in pts]; m.tube(pts, r, "naga_green", .96, 14); L = [(b - a).length for a, b in zip(BV, BV[1:])]; n_ = int(sum(L) / step)
    for i in range(n_):
        t = i * step; k = 0
        while k < len(L) - 1 and t > L[k]: t -= L[k]; k += 1
        c = BV[k].lerp(BV[k + 1], min(1, t / L[k])); d = (BV[k] - BV[k + 1]).normalized(); n0 = Vector((0, 0, 1)) - d * d.z
        if n0.length < .35: continue
        n0.normalize(); s0 = d.cross(n0)
        for j in range(-4, 5): a = (j + .5 * (i % 2)) * .40; n = n0 * math.cos(a) + s0 * math.sin(a); scale_(m, c + n * (r * .985), n, d, r * .48, step * .78, ("naga_green", "naga_teal")[(i + j) % 2])
        if i % 3 == 1: flame(m, c + n0 * r * .95, n0 + d * .5, d, .17, .12, "naga_gold", .03, .5)
@kind("naga")
def _(m):      # the naga that guards a bridge or the steps of a pagoda. Looks to the south (-y), the body goes to the north
    R2.seed(51)
    for z, w, h, c in ((.07, 1.32, .14, "stone"), (.19, 1.18, .12, "ivory"), (.43, .94, .24, "ivory"), (.62, 1.12, .10, "ivory")): m.box((0, .12, z), (w, w * .95, h), c)
    for z, w in ((.262, 1.10), (.565, 1.02), (.682, 1.06)): m.box((0, .12, z), (w, w * .95, .035), "naga_gold")
    for e_ in range(4):      # lotus petals round the foot
        for k in range(7): u = -.45 + .15 * k; x, y = ((u, -.45), (u, .45), (-.47, u), (.47, u))[e_]; nx, ny = ((0, -1), (0, 1), (-1, 0), (1, 0))[e_]; m.add([(x + ny * .07, .12 + y + nx * .07, .30), (x - ny * .07, .12 + y - nx * .07, .30), (x - ny * .06 + nx * .05, .12 + y - nx * .06 + ny * .05, .42), (x + nx * .09, .12 + y + ny * .09, .52), (x + ny * .06 + nx * .05, .12 + y + nx * .06 + ny * .05, .42)], [(0, 1, 2, 4), (4, 2, 3)], ("naga_red", "naga_gold")[k % 2])
    nagabody(m, [(0, 1.62, .98), (0, 1.1, .96), (0, .72, .90), (0, .42, .84), (0, .18, .92), (0, .13, 1.10), (0, .16, 1.24)]); m.cyl((0, 1.56, .98), (0, 1.66, .98), .215, .215, "naga_gold", 14)
    # hood: one wide curved shield. u = left to right, v = up
    cz, H_ = 1.02, 1.30; W_ = lambda v: .20 + .62 * math.sin(pi * min(1, v * .78 + .02)) ** 1.25; hood = lambda u, v, off=0: Vector((W_(v) * u, -.10 * v - .24 * u * u * (.35 + .65 * v) + .10 - off + .12 * (1 - v), cz + H_ * v * (1 - .30 * u * u)))
    NU, NV = 18, 12; G = [[hood(-1 + 2 * i / NU, j / NV) for i in range(NU + 1)] for j in range(NV + 1)]; BK_ = [[hood(-1 + 2 * i / NU, j / NV, -.09 * (1 - abs(-1 + 2 * i / NU) ** 3) - .03) for i in range(NU + 1)] for j in range(NV + 1)]; q = NU + 1
    for g, mt in ((G, "naga_red"), (BK_, "naga_green")): m.add([p for row in g for p in row], [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(NV) for i in range(NU)], mt, True)
    rim = [(-1, j / NV) for j in range(NV + 1)] + [(-1 + 2 * i / NU, 1) for i in range(1, NU)] + [(1, 1 - j / NV) for j in range(NV + 1)]; m.tube([hood(u, v, -.02) for u, v in rim], .034, "naga_gold", 1, 7)
    for j in range(11):      # scales of the hood, front and back
        v = .96 - j * .083
        for i in range(-7, 8):
            u = (i + .5 * (j % 2)) / 7.6
            if abs(u) > .93: continue
            e_ = .02; p = hood(u, v); tu = hood(u + e_, v) - hood(u - e_, v); tv = hood(u, v - e_) - hood(u, v + e_); n = tu.cross(tv).normalized(); n = n if n.y < 0 else -n; w = W_(v) * .25; scale_(m, hood(u, v, -.085 * (1 - abs(u) ** 3) - .035), -n, tv, w * .62, .15, ("naga_green", "naga_teal")[(i + j) % 2])
            if abs(u) > .30: scale_(m, p + n * .004, n, tv, w * .52, .12, ("naga_gold", "naga_deep")[(i + j) % 2])
    A7 = [(-.96, .56), (-.74, .80), (-.40, .965), (0, 1.05), (.40, .965), (.74, .80), (.96, .56)]; S7 = (.74, .84, .94, 1.18, .94, .84, .74)
    for (u, v), s in sorted(zip(A7, S7), key=lambda q: -abs(q[0][0])):      # seven necks that rise out of one chest, each with its belly plates
        end = hood(u * .97, v, .10); st = Vector((u * .10, -.03, 1.12)); md = hood(u * .58, v * .56, .07); P = [st, md, end]; curve = lambda t: st * (1 - t) ** 2 + (md * 2 - (st + end) / 2) * 2 * t * (1 - t) + end * t * t; m.tube([curve(t / 6) for t in range(7)], .088 * s, "naga_gold", .95, 9)
        for k in range(13): t = .12 + k * .07; c = curve(t); d = (curve(min(1, t + .03)) - curve(t - .03)).normalized(); f = Vector((0, -1, 0)); f = (f - d * f.dot(d)).normalized(); x_ = d.cross(f).normalized(); r = .094 * s; m.add([c + f * r * .80 - x_ * r * .74, c + f * r * 1.12 - x_ * r * .34, c + f * r * 1.12 + x_ * r * .34, c + f * r * .80 + x_ * r * .74, c + d * .062 + f * r * .86 + x_ * r * .74, c + d * .062 + f * r * 1.28 + x_ * r * .34, c + d * .062 + f * r * 1.28 - x_ * r * .34, c + d * .062 + f * r * .86 - x_ * r * .74], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], ("naga_belly", "gold")[k % 2])
        nagahead(m, end + Vector((0, -.05, .02)), u * .62, .10, s * .92)
    for k in range(7):      # wide belly plates of the chest
        z = .78 + .075 * k; y = -.115 - .10 * math.sin(pi * min(1, k / 7)) - .02; w = .13 + .02 * k; m.add([(-w, y + .10, z), (-w * .5, y, z), (w * .5, y, z), (w, y + .10, z), (w * 1.02, y + .075, z + .085), (w * .52, y - .035, z + .085), (-w * .52, y - .035, z + .085), (-w * 1.02, y + .075, z + .085)], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], ("naga_belly", "gold")[k % 2])
    c = (0, -.265, 1.30); m.cyl((0, -.20, 1.30), (0, -.285, 1.30), .125, .11, "naga_gold", 16); m.cyl((0, -.285, 1.30), (0, -.30, 1.30), .07, .05, "naga_red", 12); [m.ball((.092 * math.cos(a), -.29, 1.30 + .092 * math.sin(a)), (.022, .014, .022), "naga_gold", 7, 4) for a in (k * pi / 4 for k in range(8))]      # round jewel on the chest
    for k, (u, v) in enumerate([(-1, .22), (-1, .40), (-.87, .705), (-.58, .90), (-.2, 1.0), (.2, 1.0), (.58, .90), (.87, .705), (1, .40), (1, .22)]):      # flame leaves between the heads
        p = hood(u, v, -.03); d = Vector((u * 1.0, .12, .55 + v * .9 * (1 - abs(u) * .5))); flame(m, p, d, (-math.copysign(1, u) * .3, 0, 1), .30 if v > .5 else .24, .17, ("naga_gold", "naga_red")[k % 2 if 0 else 0], .035, .45)
    [cluster(m, e * .62, -.42, .16, .17, ["petal_yellow", "petal_orange", "petal_white"], 5) for e in (-1, 1)]

# ================= ANIMALS =================
# Each animal is made of a body, a head, legs, a tail (and wings, ears, a trunk), so the video kit can make it walk, eat, sit, sleep and fly.
# All look to -y. RIG says where each piece turns. beast(m, "cow") puts the pieces together for a still one.
for n, c in dict(furp_cow="#b9744a", fur_calf="#d9a06a", hide_buffalo="#5d5a63", hide_pig="#f0a9a2", furp_goat="#8a5a3c", furp_dog="#d99a55", fur_dog2="#7a4c33", furt_cat="#ee9a48", furt_cat2="#8f8f9c", feather_hen="#b5562c", feather_rooster="#d9782b", feather_chick="#ffdc5e", feather_duck="#fffdf4", feather_egret="#ffffff", feather_pigeon="#8d98b4", feather_green="#1f6f5f", feather_dark="#3b3550", hide_elephant="#8b8794", beast_pink="#f2a59c", beast_horn="#e6d6b4", beast_hoof="#3a2f33", beast_eye="#120d14", beast_beak="#f0962e", beast_comb="#d8342f", beast_shine="#ffffff").items():
    if n not in MATS: mat(n, c, two=True, rough=.8)
def flesh(m, make, mt, vox=.04, soft=6, faces=1400):
    """Simple round shapes that touch each other become one smooth skin."""
    t = M(); make(t); d = bpy.data.meshes.new("flesh"); d.from_pydata([tuple(v) for v in t.v], [], [f for f in t.f]); o = bpy.data.objects.new("flesh", d); bpy.context.scene.collection.objects.link(o)
    a = o.modifiers.new("r", "REMESH"); a.mode = "VOXEL"; a.voxel_size = vox; b = o.modifiers.new("s", "SMOOTH"); b.iterations = soft; b.factor = .5; c = o.modifiers.new("d", "DECIMATE"); dg = bpy.context.evaluated_depsgraph_get(); n = len(o.evaluated_get(dg).data.polygons); c.ratio = 1.0; o.update_tag(); tri = n * 2
    c.ratio = min(1, faces / max(1, tri)); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).data; m.add([v.co.copy() for v in e.vertices], [tuple(p.vertices) for p in e.polygons], mt, True); bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
def eyes(m, x, y, z, r, side=.75):
    for e in (-1, 1): m.ball((e * x, y, z), (r * (1 - side * .5), r, r), "beast_eye", 10, 7); m.ball((e * (x + r * .35), y - r * .62, z + r * .42), (r * .28,) * 3, "beast_shine", 6, 4)
def earleaf(m, e, o, d, L, w, mt, inn="beast_pink"):
    for k, (c, s, off) in enumerate(((mt, 1, 0), (inn, .68, -.006))): o_, d_ = Vector(o), Vector((e * d[0], d[1], d[2])).normalized(); u = d_.cross(Vector((0, 1, .2))).normalized(); m.add([o_ + d_ * L * a * s + u * w * b * s + Vector((0, off - .01 * (1 - abs(b)), 0)) for a, b in ((0, -.35), (.35, -.55), (.75, -.34), (1, 0), (.75, .34), (.35, .55), (0, .35), (.4, 0))], [(i, (i + 1) % 7, 7) for i in range(7)], c, True)
RIG = {}
def atneck(m, nm): m.T = Matrix.Translation(Vector(RIG[nm]["neck"]) - Vector(RIG[nm]["head"]))
def leg(m, L, r, mt, hoof="beast_hoof", back=False, paw=False, vox=.03):
    k = .07 * L if back else -.02 * L; flesh(m, lambda t: (t.ball((0, 0, -.03), (r * 1.35, r * 1.75, r * 1.9), "x", 10, 8), t.tube([(0, 0, 0), (0, -k * .6, -L * .45), (0, k * 1.3, -L * .62), (0, k * .4, -L * .93)], r, "x", .58, 8), paw and t.ball((0, -r * .35, -L + r * .5), (r * .95, r * 1.35, r * .55), "x", 9, 6)), mt, vox, 4, 260)
    if not paw: m.cyl((0, k * .4, -L), (0, k * .4, -L * .90), r * .86, r * .68, hoof, 9)
# ---------- big animals with hooves ----------
def b_cow(t): [t.ball(*q, "x", 14, 10) for q in (((0, -.50, 1.08), (.31, .40, .38)), ((0, 0, 1.04), (.37, .74, .42)), ((0, .52, 1.10), (.32, .38, .36)), ((0, -.46, 1.46), (.11, .24, .18)), ((0, -.84, .98), (.05, .22, .26)))]; t.ball((0, -.62, 1.14), (.20, .2, .22), "x", 12, 9)
def h_cow(t): [t.ball(*q, "x", 12, 9) for q in (((0, -.04, .02), (.15, .18, .15)), ((0, -.20, -.07), (.11, .17, .11)), ((0, -.38, -.15), (.095, .11, .085)))]; t.tube([(0, .46, -.31), (0, .18, -.14), (0, 0, 0)], .20, "x", .74, 10)
RIG["cow"] = dict(neck=(0, -1.06, 1.45), head=(0, -.64, 1.16), legs=((.20, -.52, .92), (.20, .56, .92)), tail=(0, .86, 1.26)); RIG["buffalo"] = dict(neck=(0, -1.14, 1.36), head=(0, -.70, 1.08), legs=((.26, -.52, .86), (.25, .60, .86)), tail=(0, .96, 1.22))
@kind("beast_cow_body")
def _(m): flesh(m, b_cow, "furp_cow", .045, 10, 1500); m.ball((0, .18, .68), (.13, .15, .08), "beast_pink", 9, 6)
@kind("beast_cow_head")
def _(m):
    atneck(m, "cow"); flesh(m, h_cow, "furp_cow", .03, 6, 900); m.T = m.T @ Matrix.Translation(-Vector(RIG["cow"]["neck"])); m.tube([(-.17, -.92, 1.32), (-.12, -1.0, 1.12), (0, -1.03, 1.02), (.12, -1.0, 1.12), (.17, -.92, 1.32)], .016, "petal_red", 1, 6); m.cyl((0, -1.04, 1.01), (0, -1.05, .90), .03, .055, "gold", 9); m.T = m.T @ Matrix.Translation(Vector(RIG["cow"]["neck"])); m.ball((0, -.45, -.165), (.085, .045, .062), "beast_pink", 12, 8); [m.ball((e * .04, -.49, -.15), (.014, .008, .018), "beast_eye", 6, 5) for e in (-1, 1)]; eyes(m, .125, -.15, .045, .036); m.tube([(-.05, -.47, -.205), (0, -.485, -.215), (.05, -.47, -.205)], .006, "beast_eye", 1, 4)
    for e in (-1, 1): earleaf(m, e, (e * .12, .0, .07), (1, .1, .05), .24, .14, "furp_cow"); m.tube([(e * .07, .0, .13), (e * .16, -.01, .22), (e * .15, -.03, .36)], .032, "beast_horn", .18, 8)
@kind("beast_cow_legf")
def _(m): leg(m, .92, .085, "furp_cow")
@kind("beast_cow_legb")
def _(m): leg(m, .92, .098, "furp_cow", back=True)
@kind("beast_cow_tail")
def _(m): m.tube([(0, 0, 0), (0, .07, -.12), (0, .07, -.42), (0, .05, -.62)], .026, "furp_cow", .5, 7); m.ball((0, .05, -.70), (.045, .045, .11), "beast_hoof", 8, 6)
def b_buf(t): [t.ball(*q, "x", 14, 10) for q in (((0, -.54, 1.0), (.38, .44, .42)), ((0, 0, .95), (.45, .82, .47)), ((0, .56, 1.02), (.39, .42, .40)))]; t.ball((0, -.68, 1.06), (.26, .24, .27), "x", 12, 9)
@kind("beast_buffalo_body")
def _(m): flesh(m, b_buf, "hide_buffalo", .05, 10, 1500)
@kind("beast_buffalo_head")
def _(m):
    atneck(m, "buffalo"); flesh(m, lambda t: ([t.ball(*q, "x", 12, 9) for q in (((0, -.04, .02), (.18, .20, .16)), ((0, -.22, -.09), (.13, .20, .12)), ((0, -.42, -.18), (.12, .12, .095)))], t.tube([(0, .48, -.30), (0, .18, -.14), (0, 0, 0)], .25, "x", .72, 10)), "hide_buffalo", .034, 6, 900); m.T = m.T @ Matrix.Translation(-Vector(RIG["buffalo"]["neck"])); m.tube([(-.20, -.95, 1.28), (-.1, -1.02, 1.05), (0, -1.05, .98), (.1, -1.02, 1.05), (.20, -.95, 1.28)], .03, "petal_cream" if "petal_cream" in MATS else "petal_white", 1, 6); m.T = m.T @ Matrix.Translation(Vector(RIG["buffalo"]["neck"])); m.ball((0, -.50, -.18), (.095, .04, .06), "beast_hoof", 12, 8); eyes(m, .15, -.16, .04, .036)
    for e in (-1, 1): earleaf(m, e, (e * .15, .02, .02), (1, .1, -.2), .27, .13, "hide_buffalo"); m.ball((e * .047, -.54, -.165), (.018, .008, .016), "beast_eye", 6, 5); m.tube([(e * .09, .03, .12), (e * .36, .10, .14), (e * .58, .26, .24), (e * .52, .40, .42)], .062, "beast_hoof", .14, 9)
@kind("beast_buffalo_legf")
def _(m): leg(m, .86, .115, "hide_buffalo", vox=.036)
@kind("beast_buffalo_legb")
def _(m): leg(m, .86, .128, "hide_buffalo", back=True, vox=.036)
@kind("beast_buffalo_tail")
def _(m): m.tube([(0, 0, 0), (0, .07, -.12), (0, .07, -.40), (0, .05, -.58)], .03, "hide_buffalo", .5, 7); m.ball((0, .05, -.65), (.04, .04, .09), "beast_eye", 8, 6)
RIG["pig"] = dict(head=(0, -.44, .46), legs=((.13, -.28, .30), (.13, .32, .30)), tail=(0, .56, .52))
@kind("beast_pig_body")
def _(m): flesh(m, lambda t: [t.ball(*q, "x", 14, 10) for q in (((0, -.28, .44), (.22, .28, .24)), ((0, .04, .43), (.262, .44, .275)), ((0, .34, .46), (.22, .24, .24)))], "hide_pig", .032, 12, 1000); [m.ball((e * .07, y, .185), (.016, .016, .02), "beast_pink", 6, 4) for e in (-1, 1) for y in (-.05, .1, .24)]
@kind("beast_pig_head")
def _(m): flesh(m, lambda t: [t.ball(*q, "x", 12, 9) for q in (((0, -.06, .02), (.17, .19, .17)), ((0, -.22, -.03), (.10, .12, .09)), ((.09, -.10, -.05), (.07, .09, .07)), ((-.09, -.10, -.05), (.07, .09, .07)))], "hide_pig", .024, 5, 600); m.cyl((0, -.32, -.03), (0, -.37, -.03), .075, .07, "beast_pink", 14); [m.ball((e * .027, -.373, -.03), (.014, .006, .022), "beast_eye", 6, 5) for e in (-1, 1)]; eyes(m, .10, -.19, .07, .024, .3); [earleaf(m, e, (e * .09, -.06, .15), (.5, -.55, .55), .17, .17, "hide_pig") for e in (-1, 1)]
@kind("beast_pig_legf")
def _(m): leg(m, .30, .068, "hide_pig", "beast_pink", vox=.02)
@kind("beast_pig_legb")
def _(m): leg(m, .30, .075, "hide_pig", "beast_pink", True, vox=.02)
@kind("beast_pig_tail")
def _(m): m.tube([(.0 + .035 * math.sin(a), .012 * a, .035 * math.cos(a) - .03) for a in (k * .9 for k in range(10))], .013, "hide_pig", .5, 6)
RIG["goat"] = dict(neck=(0, -.50, .90), head=(0, -.31, .67), legs=((.10, -.26, .52), (.10, .30, .52)), tail=(0, .48, .72))
@kind("beast_goat_body")
def _(m): flesh(m, lambda t: ([t.ball(*q, "x", 14, 10) for q in (((0, -.24, .62), (.16, .22, .20)), ((0, .03, .61), (.19, .36, .215)), ((0, .30, .64), (.16, .20, .18)))], t.ball((0, -.32, .66), (.11, .10, .12), "x", 10, 8)), "furp_goat", .026, 12, 1000)
@kind("beast_goat_head")
def _(m):
    atneck(m, "goat"); flesh(m, lambda t: [t.ball(*q, "x", 12, 9) for q in (((0, -.03, .02), (.085, .11, .085)), ((0, -.15, -.04), (.058, .10, .055)))] and t.tube([(0, .22, -.24), (0, .07, -.12), (0, 0, 0)], .10, "x", .78, 9), "furp_goat", .018, 6, 700); m.ball((0, -.245, -.045), (.03, .015, .02), "beast_pink", 8, 5); eyes(m, .07, -.08, .035, .022); m.cyl((0, -.17, -.08), (0, -.16, -.22), .03, .004, "beast_horn", 7)
    for e in (-1, 1): earleaf(m, e, (e * .07, .0, .03), (1, .1, -.35), .16, .08, "furp_goat"); m.tube([(e * .035, .01, .08), (e * .06, .07, .20), (e * .09, .18, .22)], .02, "beast_horn", .25, 7)
@kind("beast_goat_legf")
def _(m): leg(m, .52, .045, "furp_goat", vox=.016)
@kind("beast_goat_legb")
def _(m): leg(m, .52, .054, "furp_goat", back=True, vox=.016)
@kind("beast_goat_tail")
def _(m): m.tube([(0, 0, 0), (0, .05, .05), (0, .10, .03)], .028, "furp_goat", .4, 7)
# ---------- dogs and cats ----------
for nm, fur, big, cat_ in (("dog", "furp_dog", 1.0, 0), ("dog2", "fur_dog2", 1.05, 0), ("cat", "furt_cat", .62, 1), ("cat2", "furt_cat2", .60, 1)):
    RIG[nm] = dict(head=(0, -.31 * big, (.60 if not cat_ else .58) * big), legs=((.085 * big, -.20 * big, .36 * big), (.085 * big, .24 * big, .36 * big)), tail=(0, .37 * big, .48 * big))
    @kind(f"beast_{nm}_body")
    def _(m, fur=fur, k=big, cat_=cat_): flesh(m, lambda t: ([t.ball([q * k for q in c], [q * k for q in r], "x", 14, 10) for c, r in (((0, -.18, .43), (.135, .18, .155)), ((0, .05, .425), (.135, .27, .142)), ((0, .24, .43), (.125, .16, .14)))], t.tube([(0, -.22 * k, .48 * k), (0, -.28 * k, .55 * k), (0, -.32 * k, .62 * k)], .092 * k, "x", .9, 9)), fur, .022 * k, 12, 900); m.ball((0, -.305 * k, .45 * k), (.075 * k, .05 * k, .09 * k), "petal_white", 9, 7); m.tube([(.10 * k * math.cos(a), -.27 * k + .055 * k * math.sin(a), .54 * k + .035 * k * math.sin(a)) for a in (i * 2 * pi / 10 for i in range(11))], .014 * k, "petal_red", 1, 6); m.ball((0, -.335 * k, .50 * k), (.022 * k,) * 3, "gold", 8, 6)
    @kind(f"beast_{nm}_head")
    def _(m, fur=fur, k=big, cat_=cat_):
        if cat_:
            flesh(m, lambda t: [t.ball([q * k for q in c], [q * k for q in r], "x", 12, 9) for c, r in (((0, -.05, .03), (.165, .145, .14)), ((.06, -.15, -.02), (.06, .05, .045)), ((-.06, -.15, -.02), (.06, .05, .045)))], fur, .018 * k, 5, 600); [m.ball((e * .03 * k, -.195 * k, -.022 * k), (.036 * k, .025 * k, .028 * k), "petal_white", 8, 6) for e in (-1, 1)]; m.ball((0, -.215 * k, .006 * k), (.016 * k, .012 * k, .011 * k), "beast_pink", 7, 5); eyes(m, .078 * k, -.168 * k, .05 * k, .034 * k, .2)
            for e in (-1, 1):
                earleaf(m, e, (e * .095 * k, -.03 * k, .13 * k), (.35, 0, 1), .15 * k, .15 * k, fur); [m.tube([(e * .05 * k, -.20 * k, (-.02 + .012 * j) * k), (e * .20 * k, -.20 * k, (-.03 + .045 * j) * k)], .003 * k, "beast_shine", .5, 3) for j in (-1, 0, 1)]
        else:
            flesh(m, lambda t: [t.ball([q * k for q in c], [q * k for q in r], "x", 12, 9) for c, r in (((0, -.04, .03), (.125, .135, .115)), ((0, -.17, -.02), (.065, .11, .055)))], fur, .018 * k, 5, 600); m.ball((0, -.22 * k, -.035 * k), (.05 * k, .065 * k, .036 * k), "petal_white", 9, 7); m.ball((0, -.285 * k, .008 * k), (.026 * k, .02 * k, .019 * k), "beast_eye", 9, 6); eyes(m, .07 * k, -.135 * k, .065 * k, .026 * k, .3); m.ball((0, -.265 * k, -.072 * k), (.022 * k, .03 * k, .010 * k), "beast_pink", 7, 5)
            for e in (-1, 1): earleaf(m, e, (e * .10 * k, .0, .10 * k), (.75, -.1, .62) if nm == "dog" else (.9, -.15, -.35), .15 * k, .12 * k, fur)
    @kind(f"beast_{nm}_legf")
    def _(m, fur=fur, k=big): leg(m, .36 * k, .042 * k, fur, paw=True, vox=.014 * k)
    @kind(f"beast_{nm}_legb")
    def _(m, fur=fur, k=big): leg(m, .36 * k, .052 * k, fur, back=True, paw=True, vox=.014 * k)
    @kind(f"beast_{nm}_tail")
    def _(m, fur=fur, k=big, cat_=cat_): m.tube([(0, 0, 0), (0, .14 * k, .10 * k), (0, .18 * k, .28 * k), (0, .10 * k, .44 * k)] if cat_ else [(0, 0, 0), (0, .11 * k, .09 * k), (0, .12 * k, .22 * k), (0, .03 * k, .28 * k)], .03 * k, fur, .6, 8)
# ---------- birds ----------
def bird(nm, k, body, wing, legs_, neck, beak, tail, comb=0, flat=0, leg_mt="beast_beak"):
    RIG[nm] = dict(head=(0, -neck[0] * k, neck[1] * k), legs=((.045 * k, .0, legs_ * k),), tail=(0, .2 * k, (legs_ + .16) * k), wing=(.10 * k, -.08 * k, (legs_ + .19) * k)); z0 = legs_ + .12; hx, hz = neck[0], neck[1]
    @kind(f"beast_{nm}_body")
    def _(m): flesh(m, lambda t: (t.ball((0, 0, z0 * k), (.125 * k, .20 * k, .125 * k), "x", 14, 10), t.ball((0, -.09 * k, (z0 + .02) * k), (.105 * k, .11 * k, .11 * k), "x", 12, 9), t.ball((0, .15 * k, (z0 + .04) * k), (.07 * k, .12 * k, .06 * k), "x", 10, 8), t.tube([(0, -.12 * k, (z0 + .05) * k), (0, -(hx * .55 + .07) * k, (z0 * .45 + hz * .55) * k), (0, -hx * k, (hz - .01) * k)], (.062 if not flat else .05) * k, "x", .62, 8)), body, .017 * k, 4, 620)
    @kind(f"beast_{nm}_head")
    def _(m):
        q = k * (1 if hz < .75 else .8); m.ball((0, -.01 * q, .03 * q), (.058 * q, .068 * q, .06 * q), "feather_green" if nm == "duck2" else body, 12, 9); eyes(m, .043 * q, -.035 * q, .045 * q, .014 * q, .4)
        if flat: m.ball((0, -.10 * q, .018 * q), (.032 * q, .065 * q, .013 * q), "beast_beak", 10, 6)
        else: m.cyl((0, -.06 * q, .028 * q), (0, -(.06 + beak) * q, .016 * q), .019 * q, .002, "beast_beak", 8)
        if comb: [m.ball((0, (-.045 + .03 * j) * q, (.092 + .018 * comb * (1 - abs(j - 1) * .5)) * q), (.008 * q, .019 * q, .026 * comb * q), "beast_comb", 7, 5) for j in range(4)]; [m.ball((e * .014 * q, -.075 * q, -.022 * q), (.010 * q, .012 * q, .024 * comb * q), "beast_comb", 7, 5) for e in (-1, 1)]
    @kind(f"beast_{nm}_legf")
    def _(m):
        m.cyl((0, 0, .03 * k), (0, .005 * k, -legs_ * .55 * k), .014 * k, .010 * k, leg_mt, 6); m.cyl((0, .005 * k, -legs_ * .55 * k), (0, 0, -(legs_ - .006) * k), .010 * k, .009 * k, leg_mt, 6)
        if flat: m.add([(0, .02 * k, -(legs_ - .01) * k), (-.045 * k, -.075 * k, -(legs_ - .006) * k), (0, -.09 * k, -(legs_ - .006) * k), (.045 * k, -.075 * k, -(legs_ - .006) * k)], [(0, 1, 2), (0, 2, 3)], leg_mt)
        else: [m.cyl((0, 0, -(legs_ - .008) * k), (.065 * k * math.sin(a), -.065 * k * math.cos(a), -(legs_ - .006) * k), .008 * k, .004 * k, leg_mt, 5) for a in (-.6, 0, .6, 3.14)]
    @kind(f"beast_{nm}_wing")      # the right wing, folded along the body; it turns round its shoulder
    def _(m):
        for j, (L, w_, z_, c_) in enumerate(((.30, .062, 0, wing), (.235, .068, .010, body), (.16, .066, .019, wing))): petal(m, (0, 0, z_ * k), pi / 2, L * k, w_ * k, 1.66, 1.62, (c_,), -.22, 0, 4, 3, tip=.12)
    @kind(f"beast_{nm}_tail")
    def _(m): tail(m, k)
fan_ = lambda mt, n, L, up, w=.03: lambda m, k: [petal(m, (0, 0, 0), pi / 2 + (i - (n - 1) / 2) * .16, L * k, w * k, up, up + .35, (mt,), .1, 0, 3, 1, tip=.5) for i in range(n)]
bird("hen", 1.0, "feather_hen", "feather_dark", .19, (.17, .56), .05, fan_("feather_dark", 5, .15, .75), 1); bird("chick", .42, "feather_chick", "feather_chick", .15, (.13, .44), .035, fan_("feather_chick", 3, .06, .9)); bird("duck", 1.05, "feather_duck", "feather_duck", .11, (.19, .52), .05, fan_("feather_duck", 5, .12, .95), 0, 1); bird("duckling", .5, "feather_chick", "feather_chick", .09, (.16, .42), .05, fan_("feather_chick", 3, .07, .9), 0, 1)
bird("rooster", 1.18, "feather_rooster", "feather_green", .22, (.17, .64), .05, lambda m, k: [m.tube([(x * k, 0, 0), (x * 1.6 * k, .12 * k, (.16 + .03 * i) * k), (x * 2.0 * k, (.25 + .02 * i) * k, (.16 - .04 * i) * k), (x * 2.1 * k, .30 * k, (.02 - .03 * i) * k)], .017 * k, "feather_green" if i % 2 else "feather_dark", .3, 6) for i, x in enumerate((-.03, -.015, 0, .015, .03, .0))], 1.7)
bird("egret", 1.0, "feather_egret", "feather_egret", .44, (.20, .98), .13, fan_("feather_egret", 4, .12, 1.5), 0, 0, "beast_hoof"); bird("pigeon", .72, "feather_pigeon", "feather_dark", .10, (.15, .38), .04, fan_("feather_dark", 5, .15, 1.45), 0, 0, "beast_comb")
# ---------- elephant ----------
RIG["elephant"] = dict(head=(0, -1.15, 2.15), legs=((.42, -.72, 1.25), (.42, .80, 1.25)), tail=(0, 1.35, 1.95), ear=(.36, -.02, .04), trunk=(0, -.52, -.18))
@kind("beast_elephant_body")
def _(m): flesh(m, lambda t: [t.ball(*q, "x", 16, 12) for q in (((0, -.66, 1.72), (.66, .66, .72)), ((0, .05, 1.70), (.76, .86, .76)), ((0, .74, 1.66), (.66, .64, .70)), ((0, -1.10, 2.02), (.38, .36, .42)))], "hide_elephant", .09, 7, 1500)
@kind("beast_elephant_head")
def _(m):
    flesh(m, lambda t: [t.ball(*q, "x", 14, 10) for q in (((0, -.12, .10), (.42, .42, .46)), ((.16, -.14, .40), (.22, .26, .20)), ((-.16, -.14, .40), (.22, .26, .20)), ((0, -.42, -.10), (.25, .22, .28)), ((0, -.30, -.36), (.16, .18, .14)))], "hide_elephant", .06, 6, 1000); eyes(m, .33, -.38, .06, .05, .5); [m.tube([(e * .17, -.50, -.26), (e * .23, -.74, -.42), (e * .22, -.96, -.38)], .06, "beast_horn", .25, 9) for e in (-1, 1)]
@kind("beast_elephant_trunk")
def _(m): m.tube([(0, .06, .05), (0, -.14, -.22), (0, -.20, -.66), (0, -.16, -1.10), (0, -.24, -1.38), (0, -.40, -1.44)], .20, "hide_elephant", .36, 12); [m.tube([(.165 * (1 - .1 * i) * math.cos(a), -.155 - .012 * i + .165 * (1 - .1 * i) * math.sin(a), -.30 - .15 * i) for a in (pi + .3 + j * (pi - .6) / 6 for j in range(7))], .011, "hide_buffalo", 1, 4) for i in range(6)]
@kind("beast_elephant_ear")      # the right ear; it turns round the edge at the head
def _(m): V_ = [(0, 0, .30), (.24, .10, .42), (.52, .20, .34), (.66, .26, .02), (.56, .22, -.34), (.30, .12, -.58), (.06, .02, -.30), (.30, .05, .0)]; m.add(V_, [(i, (i + 1) % 7, 7) for i in range(7)], "hide_elephant", True); m.add([(x * .84 + .03, y - .016, z * .84) for x, y, z in V_], [(i, (i + 1) % 7, 7) for i in range(7)], "beast_pink", True)
@kind("beast_elephant_legf")
def _(m): leg(m, 1.25, .25, "hide_elephant", "hide_elephant", vox=.07); [m.ball((-.11 + .11 * i, -.19 + .03 * abs(i - 1), -1.20), (.055, .03, .05), "beast_horn", 8, 5) for i in range(3)]
@kind("beast_elephant_legb")
def _(m): leg(m, 1.25, .26, "hide_elephant", "hide_elephant", True, vox=.07); [m.ball((-.11 + .11 * i, -.14 + .03 * abs(i - 1), -1.20), (.055, .03, .05), "beast_horn", 8, 5) for i in range(3)]
@kind("beast_elephant_tail")
def _(m): m.tube([(0, 0, 0), (0, .10, -.2), (0, .10, -.62), (0, .06, -.86)], .04, "hide_elephant", .5, 7); m.ball((0, .06, -.93), (.04, .04, .11), "beast_eye", 8, 6)
def pieces(nm):      # (part, place, mirror) for every piece of an animal
    r = RIG[nm]; out = [("body", (0, 0, 0), 1), ("head", r["head"], 1), ("tail", r["tail"], 1)]
    for i, (x, y, z) in enumerate(r["legs"]): out += [("legf" if i == 0 else "legb", (e * x, y, z), 1) for e in (1, -1)]
    if "wing" in r: out += [("wing", (e * r["wing"][0], *r["wing"][1:]), e) for e in (1, -1)]
    if "ear" in r: h = Vector(r["head"]); out += [("ear", tuple(h + Vector((e * r["ear"][0], *r["ear"][1:]))), e) for e in (1, -1)] + [("trunk", tuple(h + Vector(r["trunk"])), 1)]
    return out
def beast(m, nm, x=0, y=0, z=0, rz=0, s=1):
    T0 = m.T.copy(); R_ = T0 @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Scale(s, 4)
    for p, at, e in pieces(nm):
        d = KIND[f"beast_{nm}_{p}"]; W = R_ @ Matrix.Translation(at) @ (Matrix.Rotation(e * 1.12, 4, "Y") if p == "wing" else Matrix()) @ Matrix.Diagonal((e, 1, 1, 1)); by = {}
        for f in d.polygons: by.setdefault(f.material_index, []).append(f)
        for i, fs in by.items():
            ids = {}; [ids.setdefault(v, len(ids)) for f in fs for v in f.vertices]; m.T = W; m.add([d.vertices[v].co.copy() for v in ids], [tuple(ids[v] for v in (f.vertices if e > 0 else reversed(f.vertices))) for f in fs], d.materials[i].name, fs[0].use_smooth)
    m.T = T0
for nm in ("dog", "dog2", "cat", "cat2", "cow", "buffalo", "pig", "goat", "hen", "rooster", "egret", "pigeon", "elephant"):
    @kind(nm)
    def _(m, nm=nm): beast(m, nm)
@kind("ducks")
def _(m): beast(m, "duck"); [beast(m, "duckling", x, y, 0, r) for x, y, r in ((.1, .5, .2), (-.1, .82, -.1), (.12, 1.12, .1))]
@kind("hen_chicks")
def _(m): beast(m, "hen"); [beast(m, "chick", x, y, 0, r) for x, y, r in ((.3, -.2, 1), (-.28, .05, 3), (.22, .35, 2), (-.1, -.42, .3))]

# ================= NEW YEAR, PALACE RIVERSIDE, CAFE, CODING ROOM =================
# "lit_" materials are walls with lamps on them: they shine at night.
for n, c in dict(lit_yellow="#f4c34e", lit_cream="#fff0cf", lit_gold="#f2b134", lit_red="#a8323a", brick_red="#a9503c", neon_gold="#ffcf5a", neon_pink="#ff7fb0", code_dark="#1b2140").items():
    if n not in MATS: mat(n, c, two=n.startswith("lit_"))
def letters(m, text, size, mt, depth=.09, at=(0, 0, 0)):      # one Khmer number as a real solid shape
    import os; p = os.path.join(os.path.dirname(PARTS), "../_story-kit/assets/fonts/KhmerOSKoulen.ttf"); f = bpy.data.fonts.load(p, check_existing=True); c = bpy.data.curves.new("tmp_text", "FONT"); c.body = text; c.font = f; c.size = size; c.extrude = depth / 2; c.bevel_depth = .018 * size; c.bevel_resolution = 1; c.resolution_u = 4
    o = bpy.data.objects.new("tmp_text", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; cx = (min(xs) + max(xs)) / 2; k = size / max(.01, max(ys) - min(ys)); y0 = min(ys)
    m.add([(at[0] + (v.co.x - cx) * k, at[1] - v.co.z, at[2] + (v.co.y - y0) * k) for v in me.vertices], [tuple(q.vertices) for q in me.polygons if q.normal.z > .9], mt); m.add([(at[0] + (v.co.x - cx) * k, at[1] - v.co.z, at[2] + (v.co.y - y0) * k) for v in me.vertices], [tuple(q.vertices) for q in me.polygons if q.normal.z <= .9], "gold"); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me)
for d_ in range(10):
    @kind(f"number_{d_}")      # Khmer numbers that shine, 1 m high. Four next to each other make a year
    def _(m, d=d_): letters(m, "០១២៣៤៥៦៧៨៩"[d], 1.0, "lantern_gold", .12, (0, 0, .1)); [m.cyl((x, .05, 0), (x, .05, .3), .018, .018, "tyre", 5) for x in (-.16, .16)]; m.box((0, .05, .02), (.5, .3, .04), "tyre")
def bulbs_(m, a, b, n=10, sag=.3, r=.05, cs=("lantern_gold", "lantern_pink", "lantern_gold", "lantern_blue")):
    a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); [m.cyl(f(i / 8), f((i + 1) / 8), .01, .01, "tyre", 4) for i in range(8)]; [m.ball(f(i / n) - Vector((0, 0, .06)), (r, r, r * 1.3), cs[i % len(cs)], 7, 5) for i in range(1, n)]
def baisei(m, x, y, z, h):      # golden cone made of folded banana leaves
    for q in range(7): u = q / 7; m.cyl((x, y, z + h * u), (x, y, z + h * (u + .15)), .30 * (1 - u) * h ** .3, .2 * (1 - u) * h ** .3, ("lit_gold", "gold")[q % 2], 12)
    [m.ball((x + .3 * math.cos(k * .785), y + .3 * math.sin(k * .785), z + .05), (.07, .07, .06), ("petal_red", "petal_white")[k % 2], 6, 4) for k in range(8)]; m.cyl((x, y, z + h), (x, y, z + h + .25), .03, .004, "petal_red", 6)
def khroof(m, x, y, z, w, d, h, mt="roof_tile", trim="gold", turn=0, tips=True):      # curved roof with golden tails. The gable looks along y, or along x with turn
    T0 = m.T.copy(); m.T = T0 @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(pi / 2 if turn else 0, 4, "Z"); m.roof(w, d, h, 0, mt, "leaf_gold", kick=.36, trim=trim)
    if tips:
        for e in (-1, 1):
            horn(m, (0, e * (d / 2 - .05), h - .06), e, .28 * h + .45, .05 + .02 * h)
            for s in (-1, 1): m.tube([(s * w / 2, e * (d / 2 - .04), .0), (s * (w / 2 + .14), e * (d / 2 - .02), .07), (s * (w / 2 + .2), e * (d / 2), .28 + .05 * h)], .05 + .01 * h, trim, .2, 5)
    for k in range(int(d / .5)): m.ball((0, -d / 2 + .25 + k * .5, h + .03), (.05, .1, .07), trim, 6, 4)
    m.T = T0
@kind("festival_stage")
def _(m):      # wooden stage with a golden roof, curtain, lights and loudspeakers. 9.4 m wide
    W, T = 9.4, 1.05; m.box((0, 0, T / 2), (W, 4.8, T), "lit_red"); [m.box((0, -2.35 + i * .2, T + .02), (W + .1, .186, .05), ("wood", "wood_pale")[i % 5 == 0]) for i in range(24)]; m.box((0, -2.46, T - .06), (W + .16, .08, .16), "gold")
    for i in range(9):      # cloth in curves along the front
        x = -W / 2 + (i + .5) * W / 9; P = [(x - W / 18 + W / 9 * k / 8, -2.49, T - .14) for k in range(9)]; Q = [(p[0], -2.52, T - .2 - .34 * math.sin(pi * k / 8)) for k, p in enumerate(P)]; m.add(P + Q, [(k, k + 1, 10 + k, 9 + k) for k in range(8)] + [(9 + k, 10 + k, k + 1, k) for k in range(8)], ("lantern_gold", "cloth_red", "petal_pink")[i % 3] if 0 else ("gold_cloth", "cloth_red", "pink_cloth")[i % 3]); m.ball((x - W / 18, -2.53, T - .16), (.1, .07, .1), "petal_yellow", 8, 5)
    for k in range(4): m.box((0, -2.55 - .26 * (3 - k), T * (k + .5) / 4 - .13 * 0), (2.2, .3, .06), "wood_pale"); m.box((0, -2.55 - .26 * (3 - k), T * (k + .5) / 8), (2.1, .26, T * (k + .5) / 4), "wood_dark")
    for x in (-W / 2 + .3, W / 2 - .3):
        for y in (-2.0, 2.2): m.cyl((x, y, T), (x, y, T + 3.95), .16, .14, "lacquer", 14); [m.cyl((x, y, T + a), (x, y, T + a + .13), .23, .22, "gold", 12) for a in (.06, .45, 1.9, 3.3, 3.78)]; m.tube([(x + math.copysign(.9, -x), y, T + 3.9), (x + math.copysign(.4, -x), y, T + 3.6), (x + math.copysign(.1, -x), y, T + 3.1)], .06, "gold", .5, 5)
    m.box((0, -2.05, T + 3.98), (W + .3, .3, .26), "gold"); m.box((0, 2.2, T + 3.98), (W + .3, .3, .26), "gold"); [m.box((e * (W / 2 - .3), 0, T + 3.98), (.3, 4.4, .26), "gold") for e in (-1, 1)]
    khroof(m, 0, 0, T + 4.1, W + 1.8, 5.8, 2.5); khroof(m, 0, 0, T + 5.35, W * .64, 6.3, 2.35); khroof(m, 0, 0, T + 6.5, W * .34, 6.8, 1.9); m.cyl((0, 0, T + 8.3), (0, 0, T + 10.6), .24, .01, "gold", 10); [m.cyl((0, 0, T + 8.5 + k * .35), (0, 0, T + 8.6 + k * .35), .32 - .05 * k, .3 - .05 * k, "gold", 10) for k in range(4)]
    for i in range(38): x = -W / 2 + .45 + i * (W - .9) / 37; m.cyl((x, 2.05, T), (x, 2.05, T + 3.9), .15, .14, ("cloth_blue", "petal_purple", "cloth_blue")[i % 3], 7)
    for s in (-1, 1): [m.cyl((s * (W / 2 - .35 - .17 * k), -1.75, T + 3.9), (s * (W / 2 - .32 - .08 * k), -1.75, T + 1.5), .1, .07, "cloth_red", 7) for k in range(6)]; m.ball((s * (W / 2 - .5), -1.8, T + 1.5), (.28, .14, .1), "gold", 9, 5); [m.cyl((s * (W / 2 - .35 - .05 * k), -1.75, T + 1.5), (s * (W / 2 - .34 - .09 * k), -1.75, T + .1), .07, .1, "cloth_red", 7) for k in range(5)]
    for x, h in ((-2.1, 1.1), (-1.15, 1.7), (0, 2.4), (1.15, 1.7), (2.1, 1.1)): m.cyl((x, 1.45, T), (x, 1.45, T + .25), .36, .3, "gold", 12); baisei(m, x, 1.45, T + .25, h)
    bulbs_(m, (-W / 2 - .5, -2.9, T + 4.0), (0, -3.15, T + 6.3), 18, .15, .065); bulbs_(m, (W / 2 + .5, -2.9, T + 4.0), (0, -3.15, T + 6.3), 18, .15, .065); bulbs_(m, (-W / 2, -2.5, T + 3.8), (W / 2, -2.5, T + 3.8), 30, .18, .055)
    for s in (-1, 1):
        for i in range(3): z = .55 + i * 1.02; m.box((s * (W / 2 + .95), -1.5, z), (1.05, .85, .98), "tyre"); [(m.cyl((s * (W / 2 + .95), -1.93, z + a), (s * (W / 2 + .95), -1.96, z + a), r, r, "engine", 18), m.cyl((s * (W / 2 + .95), -1.96, z + a), (s * (W / 2 + .95), -1.985, z + a), r * .5, r * .3, "tyre", 12)) for a, r in ((-.1, .34), (.34, .1))]; [m.box((s * (W / 2 + .95) + a, -1.94, z), (.03, .03, .96), "chrome") for a in (-.5, .5)]
        m.cyl((s * (W / 2 + 1.8), -2.4, 0), (s * (W / 2 + 1.8), -2.4, 4.6), .05, .04, "chrome", 8); m.cyl((s * (W / 2 + 1.2), -2.4, 4.5), (s * (W / 2 + 2.4), -2.4, 4.5), .035, .035, "chrome", 6); [(m.cyl((s * (W / 2 + 1.3 + k * .33), -2.4, 4.42), (s * (W / 2 + 1.25 + k * .31), -2.68, 4.2), .09, .13, "tyre", 9), m.ball((s * (W / 2 + 1.25 + k * .31), -2.69, 4.19), (.1, .05, .1), LAN[k], 8, 5)) for k in range(4)]; m.ball((s * 3.9, -2.2, T + .2), (.2, .2, .17), "clay", 10, 6); cluster(m, s * 3.9, -2.2, T + .48, .26, ["petal_red", "petal_yellow"], 6)
@kind("flower_balls")
def _(m):      # round table with a hill of flower balls, for the New Year dance
    m.cyl((0, 0, 0), (0, 0, .86), .84, .9, "cloth_red", 28); m.cyl((0, 0, .86), (0, 0, .93), .93, .93, "gold", 28); [m.add([(.9 * math.cos(a - .1), .9 * math.sin(a - .1), .86), (.9 * math.cos(a + .1), .9 * math.sin(a + .1), .86), (.95 * math.cos(a), .95 * math.sin(a), .55)], [(0, 1, 2), (2, 1, 0)], "gold_cloth") for a in (k * pi / 12 for k in range(24))]
    for r, n, z in ((.66, 20, 1.02), (.5, 15, 1.17), (.34, 10, 1.32), (.17, 6, 1.46)): m.cyl((0, 0, .9), (0, 0, z), r * .9, r * .8, "lit_red", 14); [m.ball((r * math.cos(a), r * math.sin(a), z), (.105, .105, .105), ("petal_pink", "petal_white", "petal_orange", "petal_red", "petal_yellow")[k % 5], 8, 6) for k, a in enumerate(j * 2 * pi / n + r for j in range(n))]
    m.ball((0, 0, 1.62), (.14, .14, .14), "petal_pink", 9, 6)
@kind("loudspeaker_pole")
def _(m):      # horn loudspeakers: the whole village hears everything
    m.cyl((0, 0, 0), (0, 0, 5.4), .1, .07, "wood_dark", 10); m.box((0, 0, 4.7), (1.2, .08, .08), "wood_dark"); m.box((0, -.1, 1.5), (.3, .2, .4), "metal"); m.tube([(0, -.1, 1.7), (.09, -.08, 3), (0, -.09, 4.7)], .012, "tyre", 1, 4)
    for x, z, a in ((-.55, 4.95, -2.3), (.55, 4.95, -.85), (0, 5.6, -1.57)):
        d = Vector((math.cos(a), math.sin(a), -.1)).normalized(); o = Vector((x, 0, z)); m.cyl(o - d * .18, o, .1, .1, "engine", 10); P = [(0, .05), (.16, .07), (.32, .14), (.46, .29), (.5, .35)]; [m.cyl(o + d * p, o + d * q, r, s, "ivory", 18) for (p, r), (q, s) in zip(P, P[1:])]; m.cyl(o + d * .5, o + d * .505, .33, .33, "engine", 18); m.ball(o + d * .47, (.08, .08, .08), "ivory", 8, 5)
@kind("sound_desk")
def _(m):      # the sound table: mixer, laptop, microphone, amplifiers
    [m.box((0, -.34 + i * .17, .86), (2.1, .162, .06), ("wood", "wood_pale")[i % 2]) for i in range(5)]; [m.box((a, b, .42), (.09, .09, .84), "wood_dark") for a in (-.95, .95) for b in (-.33, .33)]; [m.box((-.93 + i * .155, -.43, .5), (.155, .02, .66), ("cloth_red", "cloth_white")[i % 2]) for i in range(13)]
    m.box((-.55, 0, .96), (.74, .5, .12), "tyre", (.12, 0, 0)); [(m.box((-.85 + i * .1, -.06, 1.03), (.018, .26, .01), "code_dark"), m.box((-.85 + i * .1, -.06 + .1 * math.sin(i * 2), 1.045), (.05, .035, .035), ("petal_red", "petal_blue", "petal_yellow", "petal_white")[i % 4]), [m.cyl((-.85 + i * .1, .1 + .06 * q, 1.035), (-.85 + i * .1, .1 + .06 * q, 1.065), .016, .014, ("petal_orange", "petal_pink")[q], 7) for q in (0, 1)]) for i in range(7)]
    m.box((.3, .02, .9), (.5, .34, .025), "metal"); m.box((.3, .2, 1.08), (.5, .025, .34), "metal", (-.2, 0, 0)); m.box((.3, .183, 1.08), (.46, .01, .3), "screen", (-.2, 0, 0)); [m.box((.3, -.1 + k * .05, .917), (.42, .035, .008), "tyre") for k in range(5)]
    for i in range(3): m.box((.85, 0, .96 + i * .15), (.34, .4, .13), "tyre"); [m.box((.74 + q * .05, -.205, .96 + i * .15), (.03, .012, .04), ("lantern_green", "lantern_green", "lantern_gold", "lantern_red")[q]) for q in range(4)]
    m.cyl((-.05, -.2, .89), (-.05, -.2, .92), .1, .09, "tyre", 14); m.tube([(-.05, -.2, .92), (-.05, -.18, 1.15), (-.12, -.26, 1.3)], .012, "chrome", 1, 6); m.cyl((-.12, -.26, 1.3), (-.18, -.34, 1.38), .025, .035, "tyre", 9); m.ball((-.19, -.36, 1.4), (.05, .05, .05), "chrome", 9, 6)
def can(m, x, y, z, c="coat_green"): m.cyl((x, y, z), (x, y, z + .15), .038, .038, c, 10); m.cyl((x, y, z + .15), (x, y, z + .165), .036, .03, "chrome", 10); m.cyl((x, y, z + .05), (x, y, z + .09), .0395, .0395, "gold", 10)
@kind("river_table")
def _(m):      # folding table by the river: ice bucket, cans, grilled sticks, two stools
    m.box((0, 0, .73), (1.3, .78, .035), "petal_orange"); m.box((0, 0, .715), (1.34, .82, .03), "chrome"); [(m.cyl((s * .55, e * .3, 0), (s * .55, -e * .3, .7), .016, .016, "chrome", 6)) for s in (-1, 1) for e in (-1, 1)]; z = .75
    m.cyl((-.35, .05, z), (-.35, .05, z + .24), .12, .17, "chrome", 16); m.cyl((-.35, .05, z + .24), (-.35, .05, z + .25), .178, .178, "chrome", 16); [m.box((-.35 + .08 * math.cos(k * 1.1), .05 + .08 * math.sin(k * 1.1), z + .26), (.07, .07, .07), "glass", (k, k * .7, k)) for k in range(7)]; can(m, -.33, .1, z + .18)
    can(m, .02, .12, z); can(m, .14, -.05, z); can(m, .3, .2, z); m.cyl((-.08, -.18, z), (-.08, -.18, z + .13), .035, .042, "glass", 10); m.cyl((.42, -.1, z), (.42, -.1, z + .13), .035, .042, "glass", 10)
    m.cyl((.18, -.24, z), (.18, -.24, z + .02), .1, .15, "pot_white", 16); [(m.cyl((.06, -.3 + k * .04, z + .035), (.34, -.28 + k * .04, z + .035), .005, .005, "straw", 4), [m.ball((.11 + .05 * q, -.298 + k * .04, z + .04), (.026, .02, .02), "fur_brown", 6, 4) for q in range(4)]) for k in range(4)]
    for x, c in ((-1.0, "tint_blue"), (1.0, "tint_red")): m.box((x, 0, .44), (.36, .36, .05), c); [m.cyl((x + a * .17, b * .17, 0), (x + a * .13, b * .13, .43), .024, .024, c, 6) for a in (-1, 1) for b in (-1, 1)]; [m.box((x, b * .15, .2), (.28, .02, .035), c) for b in (-1, 1)]
@kind("cafe_table")
def _(m):      # round cafe table with red check cloth, lotus and iced coffee
    m.cyl((0, 0, 0), (0, 0, .05), .36, .32, "tyre", 20); m.cyl((0, 0, .05), (0, 0, .72), .055, .05, "tyre", 10); m.cyl((0, 0, .72), (0, 0, .75), .47, .47, "wood", 26); N_ = 26
    for i in range(8):
        for j in range(8):
            x, y = -.42 + .12 * i, -.42 + .12 * j; m.box((x, y, .758), (.12, .12, .008), ("cloth_red", "cloth_white", "petal_pink")[0 if (i + j) % 2 == 0 and i % 2 else 1 if (i + j) % 2 == 0 else 2])
    for s, ax in ((-1, 0), (1, 0), (-1, 1), (1, 1)): [m.box(((-.42 + .12 * i, s * .485, .70) if ax else (s * .485, -.42 + .12 * i, .70)), ((.12, .008, .12) if ax else (.008, .12, .12)), ("cloth_red", "cloth_white")[i % 2]) for i in range(8)]
    m.cyl((0, .1, .76), (0, .1, .98), .05, .07, "pot_blue", 12); [(m.tube([(0, .1, .9), (.06 * math.cos(a), .1 + .06 * math.sin(a), 1.12), (.12 * math.cos(a), .1 + .12 * math.sin(a), z_)], .008, "leaf_tu", 1, 5), lotus(m, .12 * math.cos(a), .1 + .12 * math.sin(a), z_, .12, o_, PINK_L, False)) for a, z_, o_ in ((4.4, 1.2, 1), (.6, 1.28, .5), (2.5, 1.32, 0))]
    for x in (-.25, .25): m.cyl((x, -.18, .762), (x, -.18, .92), .035, .045, "glass", 10); m.cyl((x, -.18, .77), (x, -.18, .89), .034, .042, "fur_brown", 10); [m.box((x + .012 * q, -.18, .91 + .015 * q), (.035, .035, .035), "petal_white", (q, q, 0)) for q in (-1, 0, 1)]; m.cyl((x, -.18, .8), (x + .03, -.18, 1.02), .006, .006, "petal_red", 5); m.cyl((x, -.18, .758), (x, -.18, .764), .06, .06, "wood_dark", 12)
@kind("umbrella_red")
def _(m):      # big red and yellow cloth umbrella with a wooden pole
    m.cyl((0, 0, 0), (0, 0, .12), .26, .22, "stone", 14); m.cyl((0, 0, .1), (0, 0, 2.75), .035, .03, "wood", 8); N_ = 16; R_ = [(0, 2.72), (.55, 2.56), (1.1, 2.3), (1.45, 2.05)]
    for (r, z), (q, w), cs in zip(R_, R_[1:], (("cloth_red",), ("cloth_red", "petal_orange"), ("gold_cloth", "cloth_red"))):
        for k in range(N_): a, b = k * 2 * pi / N_, (k + 1) * 2 * pi / N_; m.add([(r * math.cos(a), r * math.sin(a), z), (q * math.cos(a), q * math.sin(a), w), (q * math.cos(b), q * math.sin(b), w), (r * math.cos(b), r * math.sin(b), z)], [(0, 1, 2, 3)], cs[k % len(cs)])
    for k in range(N_): a, b = k * 2 * pi / N_, (k + 1) * 2 * pi / N_; c = (a + b) / 2; m.add([(1.45 * math.cos(a), 1.45 * math.sin(a), 2.05), (1.47 * math.cos(c), 1.47 * math.sin(c), 1.88), (1.45 * math.cos(b), 1.45 * math.sin(b), 2.05)], [(0, 1, 2)], "cloth_red"); m.cyl((0, 0, 2.2), (1.4 * math.cos(a), 1.4 * math.sin(a), 2.06), .009, .009, "wood_dark", 4) if k % 2 == 0 else None; m.ball((1.28 * math.cos(c), 1.28 * math.sin(c), 2.19), (.035, .035, .03), "petal_yellow", 6, 4)
    m.ball((0, 0, 2.78), (.06, .06, .08), "gold", 8, 6)
@kind("palace_lamp")
def _(m):      # street lamp with two round lights, gold and bronze
    m.cyl((0, 0, 0), (0, 0, .3), .24, .18, "engine", 12); m.cyl((0, 0, .3), (0, 0, .42), .16, .1, "gold", 12); m.cyl((0, 0, .42), (0, 0, 3.3), .065, .05, "tyre", 10); [m.cyl((0, 0, z), (0, 0, z + .07), .1, .1, "gold", 10) for z in (.9, 2.3, 3.2)]; m.ball((0, 0, 3.42), (.09, .09, .14), "gold", 8, 6)
    for e in (-1, 1): m.tube([(0, 0, 3.0), (e * .3, 0, 3.28), (e * .55, 0, 3.12), (e * .55, 0, 2.98)], .028, "gold", 1, 6); m.cyl((e * .55, 0, 2.92), (e * .55, 0, 2.99), .09, .05, "gold", 10); m.ball((e * .55, 0, 2.76), (.17, .17, .18), "lamp", 12, 8)
@kind("code_desk")
def _(m):      # desk of a programmer: two screens, keyboard, many cups of coffee
    m.box((0, 0, .75), (2.7, .8, .06), "wood"); m.box((0, 0, .71), (2.66, .76, .03), "wood_dark"); [m.box((s * 1.2, 0, .36), (.1, .7, .7), "tyre") for s in (-1, 1)]; m.box((.9, 0, .5), (.5, .66, .4), "wood_dark"); [m.box((.9, -.335, .6 - k * .19), (.44, .012, .16), "wood") for k in (0, 1)]
    for s in (-1, 1):
        a = s * -.22; c, n = math.cos(a), math.sin(a); X = lambda u, v: (s * .62 + u * c - v * n, .18 + u * n + v * c); q = lambda u, v, z, d, mt: m.box((*X(u, v), z), d, mt, (0, 0, a)); q(0, .03, 1.3, (1.1, .05, .68), "tyre"); q(0, 0, 1.3, (1.04, .012, .62), "code_dark"); q(0, .06, .93, (.07, .05, .3), "engine"); q(0, .04, .79, (.34, .22, .02), "engine"); q(0, -.008, 1.545, (1.04, .01, .12), "lantern_gold" if s < 0 else "lantern_green")
        for k in range(9): w = (.5, .3, .62, .22, .44, .56, .18, .36, .5)[(k + (s > 0) * 4) % 9]; q(-.47 + w / 2 + .07 * (k % 3), -.008, 1.44 - k * .05, (w, .01, .022), ("lantern_blue", "lantern_green", "lantern_pink", "lantern_white", "lantern_gold")[(k * 2 + (s > 0)) % 5] if "lantern_white" in MATS else LAN[k % 5])
    m.box((0, -.18, .795), (.78, .24, .025), "tyre"); [m.box((-.35 + i * .058, -.25 + j * .05, .812), (.046, .038, .014), ("engine", "petal_orange")[(i, j) in ((0, 3), (12, 1))]) for i in range(13) for j in range(4)]; m.ball((.52, -.18, .8), (.04, .06, .025), "tyre", 8, 5); m.box((.52, -.18, .783), (.24, .22, .006), "code_dark")
    for k, (x, y) in enumerate(((-1.15, -.12), (-1.0, .02), (-1.2, .1), (-.95, -.24))): m.cyl((x, y, .78), (x, y, .97), .038, .052, "glass" if k else "fur_brown", 10); m.cyl((x, y, .97), (x, y, .985), .055, .05, "petal_white", 10); m.cyl((x, y, .9), (x + .03, y, 1.08), .006, .006, "petal_red", 5); m.cyl((x, y, .85), (x, y, .91), .047, .05, "wood_pale", 10)
    m.cyl((1.15, .1, .78), (1.15, .1, .8), .1, .1, "tyre", 12); m.tube([(1.15, .1, .8), (1.22, .16, 1.15), (1.02, .05, 1.38)], .014, "tyre", 1, 6); m.cyl((1.02, .05, 1.4), (.97, .0, 1.27), .05, .12, "petal_orange", 12); m.ball((.97, .0, 1.27), (.07, .07, .05), "lamp", 8, 5); [m.box((1.0, -.22, .79 + k * .03), (.26 - .02 * k, .2, .028), ("petal_blue", "petal_red", "petal_yellow")[k], (0, 0, .1 * k)) for k in range(3)]
@kind("boat_cruise")
def _(m):      # river boat with two decks and strings of lights. Front looks east (+x)
    loft(m, [[(x, w * math.cos(t), z0 + (z1 - z0) * (.5 + .5 * math.sin(t))) for t in (k * 2 * pi / 14 for k in range(14))] for x, w, z0, z1 in ((-5.2, 1.0, .1, .95), (-4.8, 1.5, -.3, .98), (-2, 1.75, -.5, .9), (2, 1.75, -.5, .9), (4.4, 1.2, -.25, 1.05), (5.9, .2, .55, 1.3))], "coat_white"); rods(m, [(-5.1, -1.35, .7), (-2, -1.78, .62), (2, -1.78, .62), (4.4, -1.22, .78), (5.8, -.2, 1.1)], .05, "coat_wine"); rods(m, [(-5.1, 1.35, .7), (-2, 1.78, .62), (2, 1.78, .62), (4.4, 1.22, .78), (5.8, .2, 1.1)], .05, "coat_wine")
    m.box((-.6, 0, .9), (8.0, 2.9, .08), "wood_pale"); m.box((-.8, 0, 1.75), (6.4, 2.2, 1.5), "lit_cream"); [m.box((-3.4 + k * .88, e * 1.11, 1.85), (.62, .03, .75), "window") for k in range(7) for e in (-1, 1)]; m.box((-.8, 0, 2.55), (7.4, 3.0, .1), "coat_wine"); [m.cyl((x, e * 1.4, 2.6), (x, e * 1.4, 4.2), .04, .04, "gold", 6) for x in (-4.2, -2.2, -.2, 1.8, 2.7) for e in (-1, 1)]; [rods(m, [(-4.3, e * 1.42, 3.2), (2.7, e * 1.42, 3.2)], .025, "gold", 5) for e in (-1, 1)]; khroof(m, -.8, 0, 4.2, 3.6, 7.6, .9, turn=1)
    for e in (-1, 1): bulbs_(m, (-4.4, e * 1.6, 4.2), (2.9, e * 1.6, 4.2), 22, .2, .07); bulbs_(m, (2.9, e * 1.3, 4.1), (5.8, 0, 1.6), 10, .2, .06); bulbs_(m, (-4.5, e * 1.5, 2.5), (2.9, e * 1.5, 2.5), 22, .1, .06)
    for k in range(4): m.cyl((-3.4 + k * 1.6, 0, 2.6), (-3.4 + k * 1.6, 0, 3.2), .28, .32, "cloth_red", 10)

# ================= KHMER LIGHTS =================
# Glowing lines and patterns from Khmer culture. They shine softly by day and glow at night (neon_ materials).
for n, c in dict(neon_gold="#ffc23a", neon_amber="#ff8f2a", neon_rose="#ff4f94", neon_jade="#35e6a0", neon_sky="#3fb4ff", neon_violet="#a06bff", neon_milk="#fff0cf", neon_ruby="#ff3a3f").items():
    if n not in MATS: mat(n, c)
NEON = ["neon_gold", "neon_rose", "neon_jade", "neon_sky", "neon_violet", "neon_amber"]
def line_(m, pts, c, r=.018, n=5): m.tube([Vector(p) for p in pts], r, c, 1, n)
def curl(m, x, z, s, a0, e, c, y=0, r=.016, turns=1.35):
    """One kbach curl: a line that rolls in like a young fern. e = 1 or -1: which side it rolls to."""
    P = []; N_ = 11
    for i in range(N_): u = i / (N_ - 1); a = a0 + e * u * turns * 2 * pi * .72; q = s * (1 - u) ** .8 * .62; P.append((x + s * .62 * math.cos(a0) - q * math.cos(a) + s * .0, y, z + s * .62 * math.sin(a0) - q * math.sin(a)))
    line_(m, P, c, r)
def kflame(m, x, z, h, w, c, c2=None, y=0, r=.018, e=0):
    """A flame leaf drawn with one line, with a small one inside."""
    L = [(x - w * .18, y, z), (x - w * .5, y, z + h * .30), (x - w * .34, y, z + h * .58), (x - w * .08 + e * w * .1, y, z + h * .80), (x + e * w * .30, y, z + h)]; Rr = [(x + w * .18, y, z), (x + w * .5, y, z + h * .30), (x + w * .34, y, z + h * .58), (x + w * .12 + e * w * .1, y, z + h * .80), (x + e * w * .30, y, z + h)]
    line_(m, L, c, r); line_(m, Rr, c, r); c2 and h > .16 and kflame(m, x, z + h * .14, h * .50, w * .48, c2, None, y - .004, r * .8, e)
def phka(m, x, z, s, c, c2, y=0, n=8, r=.016):
    """A round flower (phka chan) with two rows of petals."""
    for k in range(n):
        a = k * 2 * pi / n; f = lambda q, d: (x + s * q * math.cos(a + d), y, z + s * q * math.sin(a + d)); line_(m, [f(.34, -.34), f(.78, -.28), f(1.0, 0), f(.78, .28), f(.34, .34)], c, r)
        a += pi / n; line_(m, [f(.26, -.3), f(.50, -.22), f(.60, 0), f(.50, .22), f(.26, .3)], c2, r * .85)
    line_(m, [(x + s * .2 * math.cos(a), y, z + s * .2 * math.sin(a)) for a in (i * 2 * pi / 10 for i in range(11))], c2, r); m.ball((x, y, z), (s * .09, r * 1.4, s * .09), c, 9, 6)
@kind("kbach_panel")      # 1.6 x 1.0 m board with a glowing Khmer pattern, for walls, stages and shops. It looks to -y
def _(m):
    m.box((0, .03, .5), (1.6, .05, 1.0), "lacquer"); [m.box((0, .01, z), (1.66, .07, .05), "gold") for z in (.0, 1.0)]; [m.box((x, .01, .5), (.05, .07, 1.0), "gold") for x in (-.82, .82)]; phka(m, 0, .5, .30, "neon_gold", "neon_rose", -.02)
    for e in (-1, 1):
        curl(m, e * .34, .5, .30, pi / 2 * (1 - e) + e * .5, e, "neon_gold", -.02); curl(m, e * .34, .5, .30, pi / 2 * (1 - e) - e * .5, -e, "neon_gold", -.02); kflame(m, e * .64, .56, .34, .20, "neon_jade", "neon_gold", -.02, e=-e); T0 = m.T.copy(); m.T = T0 @ Matrix.Translation((0, 0, 1.0)) @ Matrix.Diagonal((1, 1, -1, 1)); kflame(m, e * .64, .56, .34, .20, "neon_jade", "neon_gold", -.02, e=-e); m.T = T0
def crown(m, x, z, w, h, n, y=0, cols=("neon_gold", "neon_rose", "neon_jade")):
    """A row of flame leaves, highest in the middle, like the front of a pagoda roof."""
    for i in range(n): u = -1 + 2 * i / (n - 1); kflame(m, x + u * w / 2, z + h * .9 * (1 - abs(u)) ** 1.1, h * (.34 + .30 * (1 - abs(u))), w / n * 1.15, cols[i % len(cols) if False else (abs(i - n // 2)) % len(cols)], "neon_milk", y, .02, e=-.5 * u)
    for s_ in (-1, 1): line_(m, [(x + s_ * w / 2 * 1.06, y, z - .02), (x + s_ * w / 4, y, z + h * .42), (x, y, z + h * .88)], "neon_amber", .026)
@kind("kbach_crown")      # glowing roof front, 3 m wide, to put above a door, a stage or a gate
def _(m): crown(m, 0, .1, 2.8, .95, 11); phka(m, 0, .42, .26, "neon_rose", "neon_gold"); line_(m, [(-1.6, 0, .06), (0, 0, .06), (1.6, 0, .06)], "neon_gold", .03); [curl(m, e * .42, .30, .34, pi / 2 * (1 - e) + e * .35, e, "neon_jade") for e in (-1, 1)]
@kind("naga_light")      # a naga drawn with light, 2.4 m high, for both sides of a gate
def _(m):
    m.box((0, .1, .09), (.9, .5, .18), "stone"); m.box((0, .1, .2), (.8, .42, .05), "gold"); line_(m, [(-.16, 0, .22), (-.30, 0, .7), (-.2, 0, 1.1), (-.62, 0, 1.5), (-.60, 0, 1.95), (0, 0, 2.38)], "neon_gold", .03); line_(m, [(.16, 0, .22), (.30, 0, .7), (.2, 0, 1.1), (.62, 0, 1.5), (.60, 0, 1.95), (0, 0, 2.38)], "neon_gold", .03)
    for k in range(5): z = .34 + k * .17; w = .2 + .05 * math.sin(k); line_(m, [(-w, -.01, z), (0, -.03, z - .05), (w, -.01, z)], "neon_jade", .016)
    for k, (x, z, s) in enumerate(((-.42, 1.55, .85), (-.24, 1.82, .95), (0, 1.98, 1.15), (.24, 1.82, .95), (.42, 1.55, .85))): kflame(m, x, z, .26 * s, .15 * s, "neon_rose", "neon_milk", -.02, .014, e=.4 * (x < 0) - .4 * (x > 0)); line_(m, [(x * .25, -.02, 1.12), (x * .8, -.02, z - .2), (x, -.02, z)], "neon_jade", .018); [m.ball((x + q * .03, -.03, z + .07), (.016, .012, .016), "neon_sky", 6, 4) for q in (-1, 1)]
    phka(m, 0, 1.35, .13, "neon_gold", "neon_rose", -.03, 7, .010)
def boathull(m, L, W, c, trim):
    n = 14; f = lambda t: (W * (1 - abs(t) ** 2.6) ** .7 + .03, .34 + .55 * abs(t) ** 3.2)
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; (wa, za), (wb, zb) = f(a), f(b); A, B = a * L / 2, b * L / 2
        for e in (-1, 1): flat_(m, [(A, e * wa, za), (B, e * wb, zb), (B, e * wb * .45, zb - .42), (A, e * wa * .45, za - .42)], c); flat_(m, [(A, e * (wa + .02), za + .05), (B, e * (wb + .02), zb + .05), (B, e * (wb + .02), zb - .07), (A, e * (wa + .02), za - .07)], trim)
        flat_(m, [(A, -wa * .8, za - .2), (B, -wb * .8, zb - .2), (B, wb * .8, zb - .2), (A, wa * .8, za - .2)], "wood_pale")
@kind("prateep")      # illuminated boat of the Water Festival (bondet pratip), 9 m long: a light picture with a temple, nagas and flowers. It looks to -y
def _(m):
    boathull(m, 9.0, .9, "lacquer", "gold"); m.box((0, 0, .46), (7.2, 1.3, .08), "wood_dark"); m.box((0, .1, 1.05), (6.6, .08, 1.1), "beast_hoof" if "beast_hoof" in MATS else "black"); [m.cyl((x, .2, .4), (x, .2, (4.2, 3.3, 1.9, 1.5)[abs(x)]), .04, .03, "wood_dark", 6) for x in (-3, -2, -1, 0, 1, 2, 3)]
    for z, c in ((.56, "neon_gold"), (.66, "neon_ruby")): line_(m, [(-3.9, -.02, z + .34), (-3.2, -.02, z), (0, -.02, z - .02), (3.2, -.02, z), (3.9, -.02, z + .34)], c, .028)
    for i in range(9): phka(m, -2.8 + i * .7, 1.08, .26, NEON[i % 6], "neon_milk", -.02, 7, .014)
    line_(m, [(-3.3, -.02, 1.52), (0, -.02, 1.52), (3.3, -.02, 1.52)], "neon_gold", .028)
    for x, h, w in ((0, 2.5, 1.15), (-1.25, 1.8, .9), (1.25, 1.8, .9)):      # three towers of a temple
        for k in range(5): u = k / 5; z = 1.56 + h * .78 * u; r = w / 2 * (1 - u ** 1.5 * .9); line_(m, [(x - r, 0, z), (x, -.01, z - .03), (x + r, 0, z)], "neon_gold" if k % 2 == 0 else "neon_amber", .024); [line_(m, [(x + s * r, 0, z), (x + s * r * 1.04, 0, z + h * .08), (x + s * w / 2 * (1 - ((k + 1) / 5) ** 1.5 * .9), 0, z + h * .156)], "neon_gold", .024) for s in (-1, 1)]; k < 4 and kflame(m, x, z + .03, h * .15, r * .7, "neon_rose", None, -.02, .014)
        kflame(m, x, 1.56 + h * .76, h * .30, w * .26, "neon_milk", "neon_gold", 0, .02)
    for e in (-1, 1): line_(m, [(e * 2.0, 0, 1.6), (e * 2.7, 0, 1.75), (e * 3.3, 0, 1.55), (e * 3.9, 0, 1.3), (e * 4.25, 0, 1.75), (e * 4.1, 0, 2.3), (e * 4.35, 0, 2.55)], "neon_jade", .034); [kflame(m, e * (2.3 + .32 * k), 1.72 - .03 * k, .34, .2, "neon_rose", None, 0, .014, e=e) for k in range(5)]; [kflame(m, e * (4.02 + .16 * k), 2.30 + .05 * k, .36, .15, "neon_gold", None, -.01, .014, e=e) for k in range(3)]; m.ball((e * 4.18, -.03, 2.38), (.03, .02, .03), "neon_sky", 6, 4)
@kind("star_khmer")      # big star lamp with a flower inside, 1.5 m, on a pole
def _(m):
    m.cyl((0, 0, 0), (0, 0, 2.4), .035, .03, "gold", 7); m.cyl((0, 0, 0), (0, 0, .1), .2, .16, "gold", 10); c = 3.05; P = [(.72 * (1 if k % 2 == 0 else .42) * math.sin(k * pi / 5), 0, c + .72 * (1 if k % 2 == 0 else .42) * math.cos(k * pi / 5)) for k in range(10)]
    for k in range(10): line_(m, [P[k], tuple((a + b) / 2 for a, b in zip(P[k], P[(k + 1) % 10])), P[(k + 1) % 10]], NEON[(k // 2) % 5], .024)
    phka(m, 0, c, .24, "neon_gold", "neon_milk", 0, 8, .012); [line_(m, [(x, 0, c - .55), (x * 1.1, .02, c - .8), (x * .9, 0, c - 1.05)], "neon_gold", .010) for x in (-.36, -.3, .3, .36)]
def outline(m, pts, c="neon_gold", gap=.55, r=.055):
    """Small lamps along a line, like the lights on the palace on a festival night."""
    for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); n = max(1, round((b - a).length / gap)); [m.ball(a.lerp(b, k / n), (r, r, r), c, 5, 3) for k in range(n)]

# ---------- THE NIGHT MARKET ----------
# stall_*  an empty stall with its roof (3.4 m wide, the counter is .90 m high).   sell_*  the goods for a stall: put both at the same point.
# night_*  big things: gate, stage, carousel... Any story can use them in "props".
def stripes(m, P, Q, n, a, b):      # a cloth between two lines of points, in n coloured stripes
    P, Q = [Vector(p) for p in P], [Vector(q) for q in Q]
    for k in range(n): flat_(m, [P[0].lerp(P[1], k / n), P[0].lerp(P[1], (k + 1) / n), Q[0].lerp(Q[1], (k + 1) / n), Q[0].lerp(Q[1], k / n)], [a, b][k % 2])
def valance(m, x0, x1, y, z, n, a, b, h=.2):      # the cloth edge with round teeth
    w = (x1 - x0) / n
    for k in range(n): c = x0 + (k + .5) * w; flat_(m, [(c - w / 2, y, z), (c + w / 2, y, z), (c + w / 2, y, z - h * .55), (c + w * .25, y, z - h * .92), (c, y, z - h), (c - w * .25, y, z - h * .92), (c - w / 2, y, z - h * .55)], [a, b][k % 2])
def heap(m, x, y, z, r, cs, n, s, sq=.8):      # a hill of round things
    for k in range(n): t = (k + .5) / n; q = r * math.sqrt(t); a = k * 2.4; m.ball((x + q * math.cos(a), y + q * math.sin(a), z + s * .5 + (1 - t) * r * .62), (s, s, s * sq), cs[k % len(cs)], 6, 4)
def tray(m, x, y, z, w, d, c="metal", h=.05): m.box((x, y, z + .01), (w, d, .02), c); [m.box((x, y + e * d / 2, z + h / 2), (w, .02, h), c) for e in (-1, 1)]; [m.box((x + e * w / 2, y, z + h / 2), (.02, d, h), c) for e in (-1, 1)]
def cup(m, x, y, z, c, h=.17, r=.045, straw="petal_red"): m.cyl((x, y, z), (x, y, z + h), r * .78, r, c, 9); m.cyl((x, y, z + h), (x, y, z + h + .015), r * 1.08, r * 1.08, "petal_white", 9); m.cyl((x, y, z + h), (x + .03, y, z + h + .11), .007, .007, straw, 4)
def bottle(m, x, y, z, c, h=.22): m.cyl((x, y, z), (x, y, z + h * .65), .032, .032, c, 7); m.cyl((x, y, z + h * .65), (x, y, z + h), .03, .012, c, 7); m.cyl((x, y, z + h), (x, y, z + h + .025), .016, .016, "petal_red", 6)
def plush(m, x, y, z, c, s=1, ear="round"):
    m.ball((x, y, z + .13 * s), (.12 * s, .1 * s, .13 * s), c, 9, 6); m.ball((x, y - .01, z + .33 * s), (.12 * s, .11 * s, .11 * s), c, 9, 6); m.ball((x, y - .1 * s, z + .30 * s), (.05 * s, .04 * s, .04 * s), "petal_white", 7, 5); m.ball((x, y - .135 * s, z + .315 * s), (.016 * s,) * 3, "black", 5, 4)
    for e in (-1, 1): m.ball((x + e * .09 * s, y, z + (.43 if ear == "round" else .50) * s), (.04 * s, .03 * s, (.04 if ear == "round" else .1) * s), c, 6, 5); m.ball((x + e * .045 * s, y - .1 * s, z + .36 * s), (.014 * s,) * 3, "black", 5, 4); m.ball((x + e * .12 * s, y - .04 * s, z + .17 * s), (.05 * s, .05 * s, .07 * s), c, 6, 5); m.ball((x + e * .07 * s, y - .09 * s, z + .04 * s), (.06 * s, .07 * s, .05 * s), c, 6, 5)
def glows(m, pts, cs, r=.045): [m.ball(p, (r, r, r * 1.15), cs[k % len(cs)], 6, 4) for k, p in enumerate(pts)]
def line(n, a, b): a, b = Vector(a), Vector(b); return [a.lerp(b, k / (n - 1)) for k in range(n)]
ZC = .90
def base_(m, wood, a, b):      # posts, counter with a cloth, shelf and a cloth wall at the back
    for x in (-1.62, 1.62): m.cyl((x, -1.0, 0), (x, -1.0, 2.32), .04, .04, "wood_dark", 7); m.cyl((x, 1.05, 0), (x, 1.05, 2.5), .04, .04, "wood_dark", 7)
    m.box((0, -.55, .43), (3.2, .72, .84), wood); m.box((0, -.56, .875), (3.36, .86, .05), "wood_pale"); [m.box((x, -.925, .42), (.05, .03, .8), "wood_dark") for x in (-1.58, -.53, .53, 1.58)]
    valance(m, -1.66, 1.66, -1.0, .88, 13, a, b, .26); m.box((0, 1.06, 1.15), (3.2, .03, 2.1), a); [m.box((0, 1.03, z), (3.1, .02, .05), b) for z in (.35, 2.0)]; m.box((0, .88, 1.0), (3.1, .34, .04), "wood_pale"); [m.box((x, .9, .5), (.05, .3, 1.0), "wood_dark") for x in (-1.5, 0, 1.5)]
    m.cyl((0, 0, 2.12), (0, 0, 2.3), .008, .008, "black", 4); m.ball((0, 0, 2.05), (.08, .08, .1), "lamp", 8, 6); m.cyl((0, 0, 2.1), (0, 0, 2.2), .16, .03, "metal", 10)
def peak(m, a, b):
    base_(m, "wood_teal" if a != "petal_blue" else "wood_blue", a, b); c = (0, 0, 3.35); q = [(-1.85, -1.3, 2.35), (1.85, -1.3, 2.35), (1.85, 1.2, 2.35), (-1.85, 1.2, 2.35)]
    for k in range(4): A, B = Vector(q[k]), Vector(q[(k + 1) % 4]); n = 7; [flat_(m, [A.lerp(B, i / n), A.lerp(B, (i + 1) / n), (A.lerp(B, (i + 1) / n) * .45 + Vector(c) * .55 - Vector((0, 0, .17))), (A.lerp(B, i / n) * .45 + Vector(c) * .55 - Vector((0, 0, .17)))], [a, b][i % 2]) for i in range(n)]; [flat_(m, [(A.lerp(B, i / n) * .45 + Vector(c) * .55 - Vector((0, 0, .17))), (A.lerp(B, (i + 1) / n) * .45 + Vector(c) * .55 - Vector((0, 0, .17))), c], [a, b][i % 2]) for i in range(n)]
    valance(m, -1.85, 1.85, -1.3, 2.37, 14, b, a); m.cyl(c, (0, 0, 3.8), .02, .02, "gold", 5); flat_(m, [(0, 0, 3.78), (.42, .02, 3.68), (0, 0, 3.56)], "petal_red"); m.ball((0, 0, 3.82), (.05, .05, .05), "gold", 7, 5); glows(m, line(13, (-1.8, -1.33, 2.13), (1.8, -1.33, 2.13)), ["neon_milk", "neon_amber"])
def slope(m, a, b):
    base_(m, "wood_yellow", a, b); stripes(m, [(-1.85, 1.2, 2.95), (1.85, 1.2, 2.95)], [(-1.85, -.4, 2.75), (1.85, -.4, 2.75)], 12, a, b); stripes(m, [(-1.85, -.4, 2.75), (1.85, -.4, 2.75)], [(-1.85, -1.45, 2.3), (1.85, -1.45, 2.3)], 12, a, b); valance(m, -1.85, 1.85, -1.45, 2.31, 12, a, b, .24)
    [m.cyl((x, -1.0, 2.25), (x, -1.44, 2.3), .02, .02, "metal", 5) for x in (-1.62, 1.62)]; [(m.cyl((x, -1.25, 2.2), (x, -1.25, 2.32), .007, .007, "black", 4), m.ball((x, -1.25, 2.08), (.11, .11, .13), c, 9, 6), m.cyl((x, -1.25, 1.94), (x, -1.25, 1.82), .018, .03, "gold", 5)) for x, c in ((-1.3, "lantern_red"), (1.3, "lantern_gold"))]
def khmer_(m):
    base_(m, "wood_dark", "petal_red", "gold_cloth" if "gold_cloth" in MATS else "petal_yellow"); W, D = 4.0, 2.9
    for w, d, z, h in ((W, D, 2.36, .62), (W * .62, D * .62, 2.86, .62)):
        q = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; t = [(x * .45, y * .45) for x, y in q]
        for k in range(4): flat_(m, [(*q[k], z), (*q[(k + 1) % 4], z), (*t[(k + 1) % 4], z + h), (*t[k], z + h)], "roof_tile"); m.tube([(*q[k], z), (q[k][0] * 1.08, q[k][1] * 1.08, z + .1), (q[k][0] * 1.13, q[k][1] * 1.13, z + .32)], .035, "gold", .3, 5)
        m.box((0, -d / 2, z), (w, .05, .1), "gold"); m.box((0, d / 2, z), (w, .05, .1), "gold"); [m.box((e * w / 2, 0, z), (.05, d, .1), "gold") for e in (-1, 1)]
    m.cyl((0, 0, 3.4), (0, 0, 4.1), .09, .01, "gold", 8); glows(m, line(15, (-1.95, -1.48, 2.32), (1.95, -1.48, 2.32)), ["neon_gold"]); glows(m, line(9, (-1.2, -.93, 2.84), (1.2, -.93, 2.84)), ["neon_milk"], .035)
def arch_(m, a, b):
    base_(m, "wood_green", a, b); n = 10; P = [(-1.85 * math.cos(pi * k / n), 2.3 + .85 * math.sin(pi * k / n)) for k in range(n + 1)]
    for k in range(n): (xa, za), (xb, zb) = P[k], P[k + 1]; flat_(m, [(xa, -1.35, za), (xb, -1.35, zb), (xb, 1.2, zb), (xa, 1.2, za)], [a, b][k % 2])
    flat_(m, [(x, 1.15, z) for x, z in P], a); m.tube([(x, -1.36, z) for x, z in P], .03, "neon_gold", 1, 5); glows(m, [(x * .93, -1.37, 2.28 + (z - 2.3) * .9) for x, z in P], ["neon_rose", "neon_milk"], .04)
def modern(m, neon, a):
    base_(m, "black", a, "petal_white"); m.box((0, -.1, 2.42), (3.7, 2.7, .1), "black"); m.box((0, -1.42, 2.66), (3.7, .08, .56), "black")
    line_(m, [(-1.8, -1.47, 2.40), (1.8, -1.47, 2.40), (1.8, -1.47, 2.92), (-1.8, -1.47, 2.92), (-1.8, -1.47, 2.40)], neon, .022); line_(m, [(-1.6, -.93, .2), (1.6, -.93, .2)], neon, .02); [line_(m, [(x, -1.05, .1), (x, -1.05, 2.3)], neon, .016) for x in (-1.62, 1.62)]
for n_k, f_k in (("red", lambda m: peak(m, "petal_red", "petal_white")), ("blue", lambda m: peak(m, "petal_blue", "petal_white")), ("yellow", lambda m: slope(m, "petal_yellow", "petal_white")), ("pink", lambda m: slope(m, "petal_pink", "petal_white")), ("khmer", khmer_), ("green", lambda m: arch_(m, "leaf_light", "petal_white")), ("purple", lambda m: arch_(m, "petal_purple", "petal_yellow")), ("neon_rose", lambda m: modern(m, "neon_rose", "petal_purple")), ("neon_sky", lambda m: modern(m, "neon_sky", "petal_blue"))): kind("stall_" + n_k)(f_k)

@kind("sell_grill")      # meat on sticks over red coals
def _(m):
    m.box((-.45, -.6, ZC + .09), (1.9, .46, .18), "black"); m.box((-.45, -.6, ZC + .175), (1.8, .36, .02), "lantern_red"); [m.cyl((-1.35 + k * .2, -.85, ZC + .2), (-1.35 + k * .2, -.35, ZC + .2), .008, .008, "metal", 4) for k in range(10)]
    for k in range(14): x = -1.3 + k * .13; m.cyl((x, -.98, ZC + .22), (x, -.38, ZC + .22), .008, .008, "bamboo", 4); c = ("petal_orange", "fur_brown", "petal_red")[k // 5]; [m.ball((x, -.80 + q * .1, ZC + .23), (.045, .048, .035), c if q % 2 or k // 5 else "leaf_light", 6, 4) for q in range(5)]
    tray(m, 1.0, -.6, ZC, .8, .6); [(m.cyl((.68 + k * .1, -.85, ZC + .04 + .03 * (k % 2)), (.68 + k * .1, -.38, ZC + .04 + .03 * (k % 2)), .007, .007, "bamboo", 4), [m.ball((.68 + k * .1, -.75 + q * .11, ZC + .06 + .03 * (k % 2)), (.04, .05, .03), ("petal_red", "petal_orange")[k % 2], 6, 4) for q in range(4)]) for k in range(7)]
    [bottle(m, -1.4 + k * .1, .85, 1.02, c) for k, c in enumerate(("petal_red", "petal_orange", "fur_brown", "petal_red"))]; m.ball((.3, .88, 1.1), (.22, .15, .1), "leaf_light", 9, 6); heap(m, .95, .88, 1.02, .2, ["petal_red", "leaf_light"], 12, .05)
@kind("sell_seafood")      # crabs, prawns, squid and fish on ice
def _(m):
    for x, w in ((-1.08, 1.0), (0, 1.0), (1.08, 1.0)): tray(m, x, -.58, ZC, w, .72, "petal_blue", .1); [m.box((x + U(-.42, .42), -.58 + U(-.28, .28), ZC + .06), (.11, .1, .07), "petal_white", (U(0, 1), U(0, 1), U(0, 3))) for _ in range(24)]
    for x, y in ((-1.3, -.75), (-.9, -.72), (-1.1, -.42)):
        m.ball((x, y, ZC + .16), (.13, .1, .06), "petal_red", 9, 6); [m.ball((x + e * .05, y - .1, ZC + .2), (.014,) * 3, "black", 4, 3) for e in (-1, 1)]
        for e in (-1, 1): [m.tube([(x + e * .1, y + q * .05, ZC + .16), (x + e * .19, y + q * .07, ZC + .21), (x + e * .23, y + q * .09, ZC + .12)], .011, "petal_red", .6, 4) for q in (-1, 0, 1)]; m.ball((x + e * .17, y - .13, ZC + .18), (.045, .055, .035), "petal_orange", 6, 4)
    for k in range(9): x, y = -.38 + (k % 5) * .18, -.78 + (k // 5) * .34; m.tube([(x - .06, y, ZC + .13), (x, y + .05, ZC + .19), (x + .07, y, ZC + .15), (x + .06, y - .06, ZC + .12)], .034, "petal_orange", .45, 6); m.ball((x - .07, y, ZC + .15), (.035, .03, .03), "petal_pink", 6, 4)
    for k in range(4): y = -.82 + k * .16; m.ball((1.05, y, ZC + .15), (.3, .055, .05), ("metal", "petal_blue", "petal_pink", "metal")[k], 10, 5); flat_(m, [(1.33, y, ZC + .15), (1.45, y + .06, ZC + .19), (1.45, y - .06, ZC + .12)], "metal"); m.ball((.83, y - .03, ZC + .18), (.013,) * 3, "black", 4, 3)
    [m.ball((-.9 + k * .22, .88, 1.05), (.09, .08, .04), ("petal_white", "petal_yellow")[k % 2], 7, 4) for k in range(9)]; [m.cyl((x, .9, 1.02), (x, .9, 1.24), .16, .19, "metal", 12) for x in (-1.3, 1.3)]
@kind("sell_noodles")      # fried noodles: two big pans, eggs, bowls, sauces
def _(m):
    for x in (-.95, -.05): m.cyl((x, -.6, ZC), (x, -.6, ZC + .1), .2, .23, "black", 12); m.cyl((x, -.6, ZC + .09), (x, -.6, ZC + .11), .19, .19, "flame", 10); m.cyl((x, -.6, ZC + .12), (x, -.6, ZC + .24), .2, .4, "metal", 18); m.cyl((x, -.6, ZC + .19), (x, -.6, ZC + .2), .34, .34, "petal_orange", 16); [m.tube([(x + U(-.25, .25), -.6 + U(-.25, .25), ZC + .2), (x + U(-.25, .25), -.6 + U(-.25, .25), ZC + .28), (x + U(-.25, .25), -.6 + U(-.25, .25), ZC + .2)], .014, "petal_yellow", 1, 4) for _ in range(15)]; heap(m, x, -.6, ZC + .2, .2, ["leaf_light", "petal_red", "petal_white"], 9, .035); m.cyl((x + .3, -.6, ZC + .24), (x + .62, -.72, ZC + .42), .018, .018, "wood_dark", 5)
    tray(m, 1.0, -.72, ZC, .7, .4, "bamboo", .06); [m.ball((.74 + (k % 5) * .13, -.84 + (k // 5) * .12, ZC + .08), (.05, .05, .062), "petal_white", 7, 5) for k in range(15)]; [m.cyl((x, -.32, ZC + .03 * k), (x, -.32, ZC + .03 * k + .03), .08, .12, ("pot_white", "pot_blue")[k % 2], 12) for x in (.75, 1.1) for k in range(6)]
    [bottle(m, -1.45 + k * .13, .86, 1.02, c) for k, c in enumerate(("petal_red", "fur_brown", "petal_yellow", "petal_orange", "leaf_light"))]; heap(m, .1, .88, 1.02, .24, ["petal_yellow"], 14, .07, .6); heap(m, .8, .88, 1.02, .2, ["leaf_light", "leaf"], 12, .07); heap(m, 1.3, .88, 1.02, .14, ["petal_red"], 10, .045)
@kind("sell_sugarcane")      # sugarcane juice with the pressing machine
def _(m):
    m.box((-.5, -.55, ZC + .22), (.62, .42, .44), "leaf_light"); [m.cyl((-.5, -.8, ZC + z), (-.5, -.3, ZC + z), .085, .085, "metal", 12) for z in (.34, .53)]; m.box((-.5, -.55, ZC + .68), (.66, .46, .06), "metal"); m.tube([(-.94, -.55 + .3 * math.cos(a), ZC + .44 + .3 * math.sin(a)) for a in [k * pi / 8 for k in range(17)]], .022, "petal_red", 1, 6); [m.cyl((-.94, -.55, ZC + .44), (-.94, -.55 + .3 * math.cos(a), ZC + .44 + .3 * math.sin(a)), .014, .014, "metal", 4) for a in (0, 1.57, 3.14, 4.71)]; [m.cyl((-.5 + .05 * k, -.95, ZC + .44), (-.52 + .05 * k, -.12, ZC + .47), .024, .024, "leaf_light", 6) for k in (-1, 1)]
    for k in range(16): x = -1.45 + k * .1 if k < 8 else .7 + (k - 8) * .1; m.cyl((x, .9 + .05 * (k % 2), 0), (x + U(-.06, .06), .98, 2.15 + U(-.15, .1)), .027, .024, ("leaf_light", "petal_purple", "rice_ripe")[k % 3], 6); [m.cyl((x, .9 + .05 * (k % 2), z), (x, .9 + .05 * (k % 2), z + .02), .032, .032, "petal_white", 6) for z in (.5, 1.1, 1.6)]
    [cup(m, .15 + (k % 6) * .14, -.8 + (k // 6) * .17, ZC, "petal_yellow", .18) for k in range(12)]; m.ball((1.25, -.5, ZC + .13), (.17, .17, .13), "petal_orange", 10, 7); heap(m, .95, -.35, ZC, .17, ["petal_orange"], 11, .055); m.cyl((.3, -.32, ZC), (.3, -.32, ZC + .3), .13, .15, "glass", 12); m.cyl((.3, -.32, ZC), (.3, -.32, ZC + .22), .125, .138, "petal_yellow", 12)
@kind("sell_shakes")      # fruit shakes
def _(m):
    for k, c in enumerate(("petal_orange", "petal_pink", "leaf_light", "petal_purple")): x = -1.35 + k * .36; m.box((x, -.42, ZC + .07), (.19, .19, .14), "petal_white"); m.cyl((x, -.42, ZC + .14), (x, -.42, ZC + .40), .07, .1, c, 9); m.cyl((x, -.42, ZC + .40), (x, -.42, ZC + .44), .105, .07, "black", 9)
    [cup(m, -1.45 + k * .17, -.82, ZC, ("petal_orange", "petal_pink", "leaf_light", "petal_yellow", "petal_purple", "petal_red")[k % 6], .2, .05, ("petal_blue", "petal_red")[k % 2]) for k in range(9)]
    for k, cs in enumerate((["petal_orange"], ["petal_red"], ["leaf_light"], ["petal_yellow"])): x = .28 + (k % 2) * .7; y = -.78 + (k // 2) * .4; m.cyl((x, y, ZC), (x, y, ZC + .08), .16, .2, "bamboo", 12); heap(m, x, y, ZC + .04, .17, cs, 12, .062)
    [(m.cyl((-1.3 + k * .33, .88, 1.02), (-1.3 + k * .33, .88, 1.38), .11, .11, "glass", 10), heap(m, -1.3 + k * .33, .88, 1.04, .075, [PET[k % 6]], 9, .045), heap(m, -1.3 + k * .33, .88, 1.2, .075, [PET[k % 6]], 8, .045)) for k in range(9)]
@kind("sell_sweets")      # Khmer sweets in big bowls
def _(m):
    for k in range(10):
        x, y = -1.3 + (k % 5) * .65, -.78 + (k // 5) * .42; c = ("petal_pink", "leaf_light", "petal_yellow", "petal_purple", "petal_white", "petal_orange", "petal_red", "petal_white", "leaf", "rice_ripe")[k]; m.cyl((x, y, ZC), (x, y, ZC + .13), .15, .2, ("metal", "pot_white")[k % 2], 14); m.cyl((x, y, ZC + .11), (x, y, ZC + .125), .185, .185, c, 12); heap(m, x, y, ZC + .09, .13, [c, "petal_white"] if k % 3 else [c], 9, .04); m.cyl((x + .06, y, ZC + .15), (x + .19, y - .04, ZC + .34), .011, .011, "metal", 4)
    for k in range(6): x = -1.25 + k * .5; m.cyl((x, .88, 1.02), (x, .88, 1.05), .2, .2, "gold", 14); [m.box((x - .09 + .09 * (q % 3), .82 + .1 * (q // 3), 1.09), (.075, .08, .07), [PET[k % 6], "leaf_light"][q % 2]) for q in range(6)]; [m.box((x - .045 + .09 * (q % 2), .87, 1.155), (.07, .07, .06), PET[(k + 2) % 6]) for q in range(2)]
@kind("sell_fruit")      # fruit in hills, durian, bananas, cut watermelon
def _(m):
    for k, (c, s) in enumerate(((["petal_orange", "petal_yellow"], .075), (["petal_pink"], .085), (["petal_red", "petal_orange"], .05), (["leaf_light"], .08))): x = -1.25 + k * .62; m.box((x, -.56, ZC + .05), (.56, .68, .1), "bamboo"); heap(m, x, -.56, ZC + .06, .26, c, 22, s)
    for x, y in ((1.15, -.78), (1.4, -.5), (1.12, -.4)): m.ball((x, y, ZC + .13), (.14, .16, .13), "leaf_light", 9, 7); [m.cyl((x + .13 * math.cos(a) * math.cos(b), y + .15 * math.sin(a) * math.cos(b), ZC + .13 + .12 * math.sin(b)), (x + .18 * math.cos(a) * math.cos(b), y + .2 * math.sin(a) * math.cos(b), ZC + .13 + .17 * math.sin(b)), .022, .002, "rice_ripe", 4) for a in [q * .9 for q in range(7)] for b in (0, .6, 1.1)]
    for k in range(6): x = -1.3 + k * .36; m.ball((x, .88, 1.12), (.17, .1, .1), ("leaf", "petal_red")[k % 2], 10, 6)
    for x in (-1.2, -.5, .5, 1.2): m.cyl((x, .2, 2.05), (x, .2, 2.3), .008, .008, "rope", 4); [m.tube([(x, .2, 2.05), (x + .12 * math.cos(a), .2 + .12 * math.sin(a), 1.95), (x + .14 * math.cos(a), .2 + .14 * math.sin(a), 1.78)], .026, "skin_banana", .6, 5) for a in [q * .9 for q in range(7)]]
@kind("sell_insects")      # fried crickets, spiders and worms
def _(m):
    for k in range(6):
        x, y = -1.1 + (k % 3) * 1.08, -.78 + (k // 3) * .42; m.cyl((x, y, ZC), (x, y, ZC + .05), .3, .36, "metal", 16); c = (["fur_brown", "wood_dark"], ["black", "fur_brown"], ["rice_ripe", "fur_brown"], ["petal_orange", "fur_brown"], ["wood_dark"], ["fur_brown", "petal_yellow"])[k]
        for q in range(34): r = .28 * math.sqrt(q / 34); a = q * 2.4; m.ball((x + r * math.cos(a), y + r * math.sin(a), ZC + .07 + (.28 - r) * .5), (.05, .019, .019) if k != 4 else (.028, .028, .022), c[q % len(c)], 5, 3)
        if k == 4:
            for q in range(6): px, py = x + .17 * math.cos(q), y + .15 * math.sin(q); m.ball((px, py, ZC + .2), (.05, .06, .035), "black", 7, 5); [m.tube([(px, py, ZC + .2), (px + .08 * math.cos(b), py + .08 * math.sin(b), ZC + .25), (px + .12 * math.cos(b), py + .12 * math.sin(b), ZC + .17)], .008, "black", .6, 4) for b in [w * pi / 4 for w in range(8)]]
        heap(m, x + .2, y - .2, ZC + .05, .05, ["petal_red", "leaf_light"], 4, .025)
    [m.cyl((-1.3 + k * .3, .88, 1.02), (-1.3 + k * .3, .88, 1.2), .05, .1, "petal_white", 8) for k in range(9)]; [m.ball((-1.3 + k * .3, .88, 1.22), (.08, .08, .05), ("fur_brown", "rice_ripe")[k % 2], 7, 4) for k in range(9)]
@kind("sell_icecream")      # glass box with ice cream, a big cone on top
def _(m):
    m.box((-.3, -.58, ZC + .14), (2.3, .66, .28), "petal_white"); m.box((-.3, -.92, ZC + .14), (2.3, .02, .16), "petal_pink")
    for k in range(12): x, y = -1.25 + (k % 6) * .38, -.72 + (k // 6) * .3; c = ("petal_pink", "petal_yellow", "wood_dark", "leaf_light", "petal_purple", "petal_orange", "petal_white", "petal_blue", "petal_red", "fur_cream", "petal_pink", "leaf_light")[k]; m.box((x, y, ZC + .285), (.32, .26, .02), "metal"); [m.ball((x + U(-.08, .08), y + U(-.06, .06), ZC + .31), (.09, .08, .05), c, 7, 5) for _ in range(3)]
    for k in range(5): x = 1.02 + (k % 3) * .2; y = -.8 + (k // 3) * .25; m.cyl((x, y, ZC), (x, y, ZC + .18), .008, .055, "rice_ripe", 8); m.ball((x, y, ZC + .22), (.065,) * 3, PET[k], 8, 6)
    m.cyl((1.25, .55, 1.0), (1.25, .55, 1.72), .03, .25, "rice_ripe", 12); m.ball((1.25, .55, 1.82), (.28, .28, .22), "petal_pink", 12, 8); m.ball((1.25, .55, 2.04), (.2, .2, .17), "petal_white", 11, 7); m.ball((1.25, .55, 2.2), (.06,) * 3, "petal_red", 7, 5); [m.cyl((-1.3 + k * .24, .88, 1.02), (-1.3 + k * .24, .88, 1.34), .07, .07, [PET[k % 6], "petal_white"][k % 2], 8) for k in range(9)]
def tee(m, x, y, z, c, mark, s=1):
    m.box((x, y, z - .2 * s), (.34 * s, .03, .42 * s), c); [m.box((x + e * .22 * s, y, z - .08 * s), (.17 * s, .03, .15 * s), c, (0, e * .55, 0)) for e in (-1, 1)]; m.ball((x, y - .018, z - .17 * s), (.08 * s, .008, .08 * s), mark, 8, 5); m.cyl((x, y, z + .01), (x, y, z + .1), .006, .006, "metal", 4)
@kind("sell_shirts")      # T-shirts on rails and in piles
def _(m):
    m.cyl((-1.55, .3, 2.12), (1.55, .3, 2.12), .016, .016, "metal", 6); [tee(m, -1.32 + k * .53, .3, 2.0, ("petal_red", "petal_white", "petal_blue", "petal_yellow", "black", "petal_pink")[k], ("petal_yellow", "petal_red", "petal_white", "petal_purple", "gold", "petal_white")[k]) for k in range(6)]; [tee(m, -1.3 + k * .52, 1.0, 1.86, ("leaf_light", "petal_orange", "petal_purple", "petal_white", "petal_red", "petal_blue")[k], "petal_white" if k != 3 else "petal_blue") for k in range(6)]
    for k in range(7): x = -1.3 + k * .43; [m.box((x, -.56 + U(-.01, .01), ZC + .03 + q * .055), (.36, .46, .05), PET[(k + q * 2) % 6]) for q in range(3 + k % 3)]
@kind("sell_shoes")      # shoes on steps
def _(m):
    for r in range(3):
        m.box((0, -.78 + r * .3, ZC + .05 + r * .14), (3.1, .3, .1), "petal_white"); m.box((0, -.64 + r * .3, ZC + r * .07), (3.1, .02, .14 * r + .02), "petal_white")
        for k in range(9): x = -1.38 + k * .345; c = PET[(k + r * 2) % 6]; z = ZC + .1 + r * .14; [(m.box((x + e * .065, -.79 + r * .3, z + .012), (.095, .25, .025), "petal_white"), m.ball((x + e * .065, -.85 + r * .3, z + .05), (.045, .09, .04), c, 7, 5), m.ball((x + e * .065, -.71 + r * .3, z + .07), (.042, .05, .055), c, 7, 5)) for e in (-1, 1)]
    [m.box((-1.3 + (k % 7) * .43, .9, 1.1 + .17 * (k // 7)), (.36, .26, .15), ("petal_orange", "petal_blue", "petal_white", "petal_red")[(k + k // 7) % 4]) for k in range(20)]
@kind("sell_toys")      # soft toys, windmills and balloons
def _(m):
    for k in range(8): plush(m, -1.35 + k * .385, -.5, ZC, ("petal_pink", "fur_brown", "petal_yellow", "petal_blue", "petal_white", "petal_purple", "fur_grey", "petal_orange")[k], .95, ("long", "round")[k % 2])
    for k in range(7): plush(m, -1.25 + k * .42, .88, 1.02, ("petal_yellow", "petal_pink", "fur_brown", "petal_orange", "leaf_light", "petal_white", "petal_blue")[k], 1.25, ("round", "long")[k % 2])
    for k in range(6): x = -1.4 + k * .56; m.cyl((x, -.88, ZC), (x, -.88, ZC + .42), .008, .008, "bamboo", 4); [flat_(m, [(x, -.9, ZC + .42), (x + .11 * math.cos(a), -.9, ZC + .42 + .11 * math.sin(a)), (x + .1 * math.cos(a + .8), -.93, ZC + .42 + .1 * math.sin(a + .8))], PET[(k + q) % 6]) for q, a in enumerate([w * pi / 3 for w in range(6)])]
    for k in range(13): a, r = k * 2.4, .1 + .09 * math.sqrt(k); p = (1.55 + r * math.cos(a), .1 + r * math.sin(a), 3.0 + .33 * (k % 3) + .12 * math.sin(k)); m.cyl((1.55, .1, 2.0), p, .004, .004, "petal_white", 3); m.ball(p, (.16, .16, .2), PET[k % 6], 9, 7)
@kind("sell_phones")      # phone cases, headphones, small lights
def _(m):
    for r in range(4): [(m.box((-1.38 + k * .25, 1.0, 1.2 + r * .25), (.13, .02, .21), PET[(k * 2 + r) % 6]), m.cyl((-1.42 + k * .25, .985, 1.27 + r * .25), (-1.42 + k * .25, .98, 1.27 + r * .25), .016, .016, "black", 6)) for k in range(12)]
    m.box((0, -.58, ZC + .1), (3.1, .66, .2), "petal_white"); m.box((0, -.58, ZC + .215), (3.1, .66, .02), "glass")
    for k in range(13): m.box((-1.4 + k * .233, -.72, ZC + .24), (.12, .22, .022), ("black", "petal_pink", "petal_blue", "petal_white")[k % 4]); m.box((-1.4 + k * .233, -.72, ZC + .253), (.1, .19, .005), "screen" if k % 2 else "neon_sky")
    for k in range(5): x = -1.25 + k * .62; m.tube([(x - .09, -.42, ZC + .27), (x - .08, -.42, ZC + .42), (x, -.42, ZC + .47), (x + .08, -.42, ZC + .42), (x + .09, -.42, ZC + .27)], .014, PET[k], 1, 5); [m.ball((x + e * .09, -.42, ZC + .28), (.03, .045, .055), PET[k], 7, 5) for e in (-1, 1)]
    line_(m, [(-1.5, .97, 2.12), (1.5, .97, 2.12)], "neon_violet", .022)
def krama(m, x, y, z, w, h, c):      # the checked cotton scarf of Cambodia
    m.box((x, y, z - h / 2), (w, .012, h), "petal_white"); n = 4; [m.box((x - w / 2 + (k + .5) * w / n, y - .008, z - h / 2), (w / n * .5, .004, h), c) for k in range(n)]; q = max(3, round(h / (w / n))); [m.box((x, y - .011, z - (k + .5) * h / q), (w, .004, h / q * .5), c) for k in range(q)]; [m.cyl((x - w / 2 + .02 + k * w / 7, y, z - h), (x - w / 2 + .02 + k * w / 7, y, z - h - .05), .006, .006, c, 3) for k in range(7)]
@kind("sell_krama")      # kramas, silver bowls and small statues
def _(m):
    m.cyl((-1.55, .3, 2.14), (1.55, .3, 2.14), .016, .016, "bamboo", 6); [krama(m, -1.3 + k * .435, .3, 2.13, .34, .62, ("petal_red", "petal_blue", "petal_purple", "leaf", "petal_orange", "petal_red", "petal_blue")[k]) for k in range(7)]
    for k in range(5): x = -1.35 + k * .3; [m.box((x, -.7, ZC + .03 + q * .055), (.25, .36, .05), ("petal_red", "petal_white", "petal_blue", "petal_purple")[(k + q) % 4]) for q in range(4)]
    for k in range(4): x = .25 + k * .33; m.cyl((x, -.78, ZC), (x, -.78, ZC + .09), .06, .12, ("metal", "gold")[k % 2], 12); m.ball((x, -.78, ZC + .1), (.11, .11, .05), ("metal", "gold")[k % 2], 10, 5); m.cyl((x, -.78, ZC + .14), (x, -.78, ZC + .22), .02, .003, "gold", 6)
    for x in (.35, .95): m.ball((x, -.42, ZC + .15), (.13, .09, .1), "wood_dark", 9, 6); m.ball((x - .13, -.42, ZC + .2), (.07, .06, .07), "wood_dark", 8, 6); m.tube([(x - .18, -.42, ZC + .2), (x - .25, -.42, ZC + .12), (x - .28, -.42, ZC + .18)], .02, "wood_dark", .6, 5); [m.cyl((x + a, -.42 + b, ZC), (x + a, -.42 + b, ZC + .12), .03, .03, "wood_dark", 6) for a in (-.07, .08) for b in (-.05, .05)]; m.box((x, -.42, ZC + .24), (.13, .15, .03), "petal_red")
    m.box((0, .88, 1.05), (1.5, .3, .06), "stone"); [(m.cyl((x, .88, 1.08), (x, .88, 1.08 + h * .55), r, r * .9, "stone", 10), m.cyl((x, .88, 1.08 + h * .55), (x, .88, 1.08 + h), r * .95, .01, "stone", 10)) for x, h, r in ((0, .62, .12), (-.3, .42, .09), (.3, .42, .09), (-.58, .32, .07), (.58, .32, .07))]
@kind("sell_bags")      # bags, hats and sunglasses
def _(m):
    m.cyl((-1.55, .3, 2.14), (1.55, .3, 2.14), .016, .016, "metal", 6); [(m.box((x, .3, 1.72), (.3, .13, .25), c), m.box((x, .225, 1.78), (.31, .02, .11), c2), m.tube([(x - .1, .3, 1.84), (x - .07, .3, 2.06), (x, .3, 2.13), (x + .07, .3, 2.06), (x + .1, .3, 1.84)], .011, c2, 1, 4), m.ball((x, .21, 1.75), (.02, .01, .02), "gold", 6, 4)) for x, c, c2 in [(-1.3 + k * .43, PET[k % 6], ("wood_dark", "petal_white")[k % 2]) for k in range(7)]]
    for k in range(6): x = -1.3 + k * .52; c = ("rice_ripe", "petal_pink", "petal_white", "petal_blue", "straw", "petal_red")[k]; m.cyl((x, -.44, ZC), (x, -.44, ZC + .02), .2, .2, c, 16); m.ball((x, -.44, ZC + .05), (.11, .11, .11), c, 11, 7); m.cyl((x, -.44, ZC + .02), (x, -.44, ZC + .05), .115, .113, ("petal_red", "petal_white")[k % 2], 12)
    for k in range(9): x = -1.4 + k * .35; [m.ball((x + e * .055, -.83, ZC + .05), (.045, .012, .035), ("black", "petal_purple", "petal_orange")[k % 3], 8, 5) for e in (-1, 1)]; m.box((x, -.83, ZC + .06), (.05, .012, .012), "gold")
    [(m.box((-1.25 + k * .5, .88, 1.2), (.38, .22, .36), PET[(k + 3) % 6]), m.box((-1.25 + k * .5, .76, 1.13), (.28, .03, .18), "petal_white")) for k in range(6)]
@kind("sell_flowers")      # flowers in buckets, jasmine chains
def _(m):
    for k in range(6): x = -1.3 + k * .52; m.cyl((x, -.56, ZC), (x, -.56, ZC + .2), .11, .15, ("pot_blue", "metal", "pot_white")[k % 3], 11); cloud(m, [(x + r * math.cos(a), -.56 + r * math.sin(a), ZC + .42 - r * .6) for r, n in ((0, 1), (.15, 6)) for a in [q * 2 * pi / n for q in range(n)]], PET[k], .085, .4)
    for k in range(12): x = -1.45 + k * .26; [m.ball((x, .3, 2.1 - q * .075), (.028, .028, .034), ("petal_white", "petal_white", "petal_yellow", "petal_white", "petal_white", "petal_white", "petal_red")[q], 6, 4) for q in range(7)]
    m.cyl((-1.55, .3, 2.14), (1.55, .3, 2.14), .012, .012, "bamboo", 5); [(m.cyl((-1.2 + k * .6, .88, 1.02), (-1.2 + k * .6, .88, 1.3), .03, .14, ("petal_pink", "petal_white")[k % 2], 9), cloud(m, [(-1.2 + k * .6 + .1 * math.cos(a), .88 + .1 * math.sin(a), 1.36) for a in range(6)], PET[(k + 2) % 6], .07, .3)) for k in range(5)]
@kind("sell_corn")      # grilled corn, bananas and eggs
def _(m):
    m.box((-.3, -.6, ZC + .08), (2.1, .5, .16), "black"); m.box((-.3, -.6, ZC + .155), (2.0, .4, .02), "lantern_red"); [m.box((-.3, -.8 + k * .1, ZC + .18), (2.0, .012, .012), "metal") for k in range(5)]
    for k in range(8): x = -1.2 + k * .17; m.cyl((x, -.84, ZC + .225), (x, -.44, ZC + .225), .034, .046, ("petal_yellow", "rice_ripe")[k % 2], 8); [m.ball((x + U(-.02, .02), -.8 + q * .08, ZC + .262), (.016, .02, .008), "wood_dark", 5, 3) for q in range(5)]; m.cyl((x, -.44, ZC + .225), (x, -.28, ZC + .24), .035, .01, "leaf_light", 6)
    for k in range(5): x = .28 + k * .1; m.ball((x, -.62, ZC + .225), (.038, .17, .036), ("skin_banana", "fur_brown")[k % 2], 7, 6)
    tray(m, 1.15, -.6, ZC, .6, .62, "bamboo"); heap(m, 1.15, -.6, ZC + .03, .25, ["petal_white", "fur_cream"], 18, .055, 1.15); [(m.cyl((-1.3 + k * .2, .82, 1.06), (-1.3 + k * .2, 1.0, 1.06), .038, .05, "petal_yellow", 7), flat_(m, [(-1.35 + k * .2, .95, 1.05), (-1.25 + k * .2, .95, 1.05), (-1.3 + k * .2, .98, 1.3)], "leaf_light")) for k in range(14)]
@kind("sell_bread")      # bread with meat: num pang
def _(m):
    m.box((-.55, -.5, ZC + .02), (1.8, .6, .04), "petal_red"); [m.cyl((x, y, ZC), (x, y, ZC + .55), .014, .014, "metal", 5) for x in (-1.43, .33) for y in (-.79, -.21)]; m.box((-.55, -.5, ZC + .56), (1.84, .64, .03), "petal_red"); m.box((-.55, -.5, ZC + .29), (1.78, .56, .015), "glass")
    for k in range(14): x, z = -1.3 + (k % 7) * .25, ZC + (.09 if k < 7 else .36); m.ball((x, -.5, z), (.07, .22, .055), ("petal_orange", "fur_brown", "rice_ripe")[k % 3], 8, 7); [m.box((x, -.6 + q * .1, z + .052), (.07, .014, .008), "fur_cream", (0, 0, .5)) for q in range(3)]
    for k in range(4): x = .6 + (k % 2) * .5; y = -.75 + (k // 2) * .4; m.cyl((x, y, ZC), (x, y, ZC + .07), .15, .19, "metal", 12); heap(m, x, y, ZC + .03, .14, (["leaf_light"], ["petal_orange"], ["petal_red", "petal_pink"], ["petal_white"])[k], 11, .05)
    for x in (-1.1, -.3, .5, 1.2): m.cyl((x, .88, 1.02), (x, .88, 1.22), .15, .2, "bamboo", 12); [m.cyl((x + .09 * math.cos(a), .88 + .07 * math.sin(a), 1.1), (x + .15 * math.cos(a), .88 + .1 * math.sin(a), 1.55), .038, .03, "petal_orange", 6) for a in range(7)]
@kind("sell_fried")      # balls, rolls and sausages on sticks
def _(m):
    for x in (-1.1, -.35): m.box((x, -.6, ZC + .1), (.66, .56, .2), "metal"); m.box((x, -.6, ZC + .205), (.58, .48, .01), "petal_yellow"); heap(m, x, -.6, ZC + .19, .2, ["petal_orange", "rice_ripe"], 15, .05); m.cyl((x, -.85, ZC + .22), (x, -1.15, ZC + .36), .014, .014, "black", 5)
    for k in range(18): x, y = .15 + (k % 9) * .155, -.85 + (k // 9) * .36; m.cyl((x, y, ZC + .02), (x, y + .03, ZC + .36), .008, .008, "bamboo", 4); c = ("petal_orange", "petal_white", "petal_red", "fur_brown")[(k // 3) % 4]; [m.ball((x, y + .008 * q, ZC + .12 + q * .075), (.042, .042, .038), c, 7, 5) for q in range(3)] if k // 3 % 2 == 0 else m.cyl((x, y, ZC + .09), (x, y + .02, ZC + .3), .03, .03, c, 7)
    m.box((.77, -.67, ZC + .02), (1.5, .62, .05), "wood_dark"); [bottle(m, -1.4 + k * .14, .86, 1.02, ("petal_red", "petal_yellow", "petal_orange")[k % 3]) for k in range(6)]; [m.cyl((-.2 + k * .28, .88, 1.02), (-.2 + k * .28, .88, 1.16), .09, .12, ("petal_white", "petal_red")[k % 2], 9) for k in range(6)]
@kind("sell_milktea")      # cold milk tea, one giant cup on the counter
def _(m):
    for k in range(14): x, y = -1.4 + (k % 7) * .2, -.82 + (k // 7) * .24; c = ("fur_cream", "petal_pink", "fur_brown", "leaf_light", "petal_purple")[k % 5]; cup(m, x, y, ZC, c, .21, .055, "petal_purple"); [m.ball((x + .03 * math.cos(q * 1.3), y - .045 + .02 * (q % 2), ZC + .02 + .012 * q), (.013,) * 3, "black", 4, 3) for q in range(5)]
    m.cyl((.95, -.5, ZC), (.95, -.5, ZC + .78), .2, .29, "fur_cream", 16); m.cyl((.95, -.5, ZC + .78), (.95, -.5, ZC + .83), .31, .31, "petal_white", 16); m.cyl((.95, -.5, ZC + .8), (1.05, -.5, ZC + 1.2), .035, .035, "petal_pink", 8); [m.ball((.95 + .205 * math.cos(a) * (1 + z * .25), -.5 + .205 * math.sin(a) * (1 + z * .25), ZC + .05 + z), (.045, .045, .045), "black", 6, 5) for a in [q * .7 for q in range(9)] for z in (0, .1, .2)]; [m.ball((.95 + e * .1, -.765, ZC + .5), (.022, .012, .03), "black", 6, 5) for e in (-1, 1)]; m.tube([(.89, -.765, ZC + .43), (.95, -.775, ZC + .4), (1.01, -.765, ZC + .43)], .01, "petal_red", 1, 5)
    for k in range(4): x = -1.2 + k * .42; m.cyl((x, .86, 1.02), (x, .86, 1.5), .15, .15, ("metal", "petal_white")[k % 2], 12); m.cyl((x, .72, 1.1), (x, .66, 1.1), .018, .018, "black", 5)
    m.box((.95, .95, 1.55), (1.0, .03, .75), "board"); [m.box((.95 + U(-.1, .1), .93, 1.82 - q * .11), (.6, .01, .03), PET[q % 6]) for q in range(6)]
@kind("sell_darts")      # game: break the balloons and win a toy
def _(m):
    m.box((0, 1.0, 1.55), (3.1, .04, 1.25), "petal_blue"); [m.ball((-1.35 + (k % 10) * .3, .93, 1.07 + (k // 10) * .31), (.11, .1, .13), PET[(k * 7 + k // 10) % 6], 8, 6) for k in range(40)]
    [plush(m, -1.3 + k * .87, -.45, ZC, ("petal_pink", "petal_yellow", "fur_brown", "petal_blue")[k], 1.5, ("long", "round")[k % 2]) for k in range(4)]; [(m.cyl((-.95 + k * .2, -.85, ZC + .02), (-.95 + k * .2, -.68, ZC + .03), .009, .004, "metal", 5), m.cyl((-.95 + k * .2, -.93, ZC + .02), (-.95 + k * .2, -.85, ZC + .02), .024, .008, PET[k % 6], 4)) for k in range(10)]
    [plush(m, -1.2 + k * .8, .2, 1.78, ("fur_grey", "petal_orange", "petal_purple", "petal_white")[k], .8, ("round", "long")[k % 2]) for k in range(4)]; m.cyl((-1.6, .2, 1.77), (1.6, .2, 1.77), .018, .018, "bamboo", 5)
@kind("sell_rings")      # game: throw rings on bottles
def _(m):
    m.box((0, .35, .55), (3.0, 1.0, .1), "petal_yellow"); [(bottle(m, -1.3 + (k % 9) * .325, 0 + (k // 9) * .23, .6, PET[(k + k // 9) % 6], .28)) for k in range(36)]; [m.tube([(x + .07 * math.cos(a), y + .07 * math.sin(a), z) for a in [q * pi / 5 for q in range(11)]], .011, c, 1, 5) for x, y, z, c in ((-.65, 0, .78, "petal_red"), (.33, .46, .78, "petal_blue"), (.98, .23, .78, "petal_white"), (-.9, -.6, ZC + .02, "petal_red"), (-.7, -.65, ZC + .02, "petal_blue"), (-.5, -.58, ZC + .02, "petal_yellow"))]
    [plush(m, .3 + k * .45, -.5, ZC, ("petal_white", "petal_pink", "petal_orange")[k], 1.1, "long" if k == 1 else "round") for k in range(3)]; [plush(m, -1.25 + k * .5, .92, 1.5, PET[k], .95, ("long", "round")[k % 2]) for k in range(6)]; m.box((0, .95, 1.48), (3.1, .26, .04), "wood_pale")

# ---------- big things of the night market ----------
@kind("night_gate")      # the great gate, 11 m wide and 8 m high: nagas, Khmer patterns in light, three roofs
def _(m):
    for e in (-1, 1):
        x = e * 4.5; m.box((x, 0, .3), (1.7, 1.5, .6), "stone"); m.box((x, 0, .68), (1.5, 1.3, .16), "gold"); m.cyl((x, 0, .76), (x, 0, 5.0), .46, .42, "petal_red", 14); [m.cyl((x, 0, z), (x, 0, z + .16), .54, .54, "gold", 14) for z in (.95, 2.9, 4.7)]
        for z in (1.8, 3.8): phka(m, x, z, .32, "neon_gold", "neon_rose", -.47, 7, .018)
        m.cyl((x, 0, 5.0), (x, 0, 5.2), .5, .8, "gold", 12)
        for w, z, h in ((2.6, 5.5, .8), (1.7, 6.1, .8), (.95, 6.7, .9)):
            q = [(-w / 2, -w * .4), (w / 2, -w * .4), (w / 2, w * .4), (-w / 2, w * .4)]; t = [(a * .4, b * .4) for a, b in q]; [flat_(m, [(x + q[k][0], q[k][1], z), (x + q[(k + 1) % 4][0], q[(k + 1) % 4][1], z), (x + t[(k + 1) % 4][0], t[(k + 1) % 4][1], z + h), (x + t[k][0], t[k][1], z + h)], "roof_tile") for k in range(4)]; outline(m, [(x - w / 2, -w * .4 - .03, z), (x + w / 2, -w * .4 - .03, z)], "neon_gold", .22, .045); [m.tube([(x + a, b, z), (x + a * 1.15, b * 1.15, z + .12), (x + a * 1.2, b * 1.2, z + .4)], .05, "gold", .3, 5) for a, b in q]
        m.cyl((x, 0, 7.5), (x, 0, 8.5), .1, .01, "gold", 8); m.ball((x, 0, 7.6), (.14, .14, .14), "neon_gold", 8, 6)
    m.box((0, 0, 5.1), (9.0, .6, .5), "petal_red"); m.box((0, 0, 5.38), (9.2, .74, .1), "gold"); m.box((0, 0, 4.82), (9.0, .68, .08), "gold"); [m.box((0, e * .31, 5.1), (8.0, .02, .34), "leaf_gold") for e in (-1, 1)]
    q = 3.6; [flat_(m, [(-q, e * 1.0, 5.45), (q, e * 1.0, 5.45), (q * .55, 0, 6.7), (-q * .55, 0, 6.7)], "roof_tile") for e in (-1, 1)]; [flat_(m, [(e * q, -1, 5.45), (e * q, 1, 5.45), (e * q * .55, 0, 6.7)], "gold") for e in (-1, 1)]; outline(m, [(-q, -1.03, 5.45), (q, -1.03, 5.45)], "neon_milk", .24, .05); outline(m, [(-q * .55, -.05, 6.74), (q * .55, -.05, 6.74)], "neon_gold", .22, .05)
    crown(m, 0, 6.6, 2.8, 1.2, 11); phka(m, 0, 7.05, .36, "neon_rose", "neon_gold", -.08)
    for e in (-1, 1): line_(m, [(e * 4.0, -.3, 4.72), (e * 3.3, -.3, 4.2), (e * 2.4, -.3, 4.45), (e * 1.6, -.3, 4.72)], "neon_jade", .03); curl(m, e * 3.5, 4.35, .32, pi / 2, e, "neon_rose"); [m.ball((e * (3.8 - k * .4), 0, 4.3), (.16, .16, .2), ("lantern_red", "lantern_gold")[k % 2], 9, 7) for k in range(3)]
@kind("night_stage")      # show stage, 7 m wide: metal frame, screen, lamps, drums, loudspeakers
def _(m):
    m.box((0, 0, .4), (7.0, 3.8, .8), "black"); m.box((0, 0, .82), (7.1, 3.9, .05), "wood_dark"); line_(m, [(-3.5, -1.96, .7), (3.5, -1.96, .7)], "neon_rose", .03); line_(m, [(-3.5, -1.96, .2), (3.5, -1.96, .2)], "neon_sky", .03); [m.box((2.4, -2.1 - k * .28, .32 - k * .15), (1.2, .3, .64 - k * .3), "metal") for k in range(2)]
    T = lambda a, b: ([m.cyl(tuple(Vector(a) + Vector(d)), tuple(Vector(b) + Vector(d)), .028, .028, "metal", 5) for d in ((.12, .12, 0), (-.12, .12, 0), (.12, -.12, 0), (-.12, -.12, 0))])
    for x in (-3.4, 3.4): T((x, -1.7, 0), (x, -1.7, 5.2)); T((x, 1.7, 0), (x, 1.7, 5.2)); [m.cyl((x - .12, -1.82, .3 + k * .5), (x + .12, -1.82, .8 + k * .5), .016, .016, "metal", 4) for k in range(9)]
    for y in (-1.7, 1.7): [m.cyl((-3.5, y + a, 5.2 + b), (3.5, y + a, 5.2 + b), .028, .028, "metal", 5) for a in (-.12, .12) for b in (-.12, .12)]; [m.cyl((-3.4 + k * .4, y - .12, 5.08), (-3.2 + k * .4, y - .12, 5.32), .014, .014, "metal", 4) for k in range(17)]
    m.box((0, 0, 5.38), (7.4, 4.2, .08), "black"); n = 28; [m.box((-3.3 + 6.6 * (k + .5) / n, 1.62 + .05 * (k % 2), 2.95), (6.6 / n, .05, 4.2), ("petal_purple", "petal_red")[k % 2]) for k in range(n)]
    m.box((0, 1.5, 3.05), (4.4, .08, 2.3), "black"); m.box((0, 1.45, 3.05), (4.2, .02, 2.1), "lit_red" if "lit_red" in MATS else "petal_red"); phka(m, 0, 3.05, .8, "neon_gold", "neon_milk", 1.40, 11, .03); [phka(m, e * 1.5, 3.05, .42, "neon_rose", "neon_gold", 1.40, 7, .02) for e in (-1, 1)]
    for k in range(7): x = -3 + k; m.cyl((x, -1.7, 5.05), (x, -1.55, 4.75), .1, .15, "black", 9); m.cyl((x, -1.56, 4.77), (x, -1.53, 4.71), .135, .135, ("neon_rose", "neon_gold", "neon_sky")[k % 3], 9)
    for e in (-1, 1): [(m.box((e * 3.0, -1.35, .85 + .42 + k * .84), (.75, .6, .82), "black"), m.cyl((e * 3.0, -1.66, 1.25 + k * .84), (e * 3.0, -1.68, 1.25 + k * .84), .28, .28, "metal", 14), m.cyl((e * 3.0, -1.68, 1.25 + k * .84), (e * 3.0, -1.69, 1.25 + k * .84), .2, .1, "black", 14)) for k in range(2)]
    m.cyl((-.9, .7, 1.2), (-.9, .2, 1.2), .33, .33, "petal_red", 16); m.cyl((-.9, .19, 1.2), (-.9, .2, 1.2), .31, .31, "petal_white", 16); [m.cyl((x, .5, .85 + h), (x, .5, 1.05 + h), .17, .17, "petal_red", 12) for x, h in ((-1.35, .35), (-.45, .35), (-.1, .2))]; [m.cyl((x, .7, 1.8), (x, .7, 1.81), .22, .22, "gold", 14) for x in (-1.6, .1)]; [m.cyl((x, .7, .85), (x, .7, 1.8), .012, .012, "metal", 4) for x in (-1.6, .1)]
    m.box((1.4, .5, 1.42), (1.1, .35, .1), "black"); m.box((1.4, .4, 1.475), (1.0, .14, .015), "petal_white"); [m.cyl((1.4 - .4 * e, .5, .85), (1.4 + .4 * e, .5, 1.4), .018, .018, "metal", 5) for e in (-1, 1)]
@kind("night_wheelbase")      # legs and boarding floor of the big wheel
def _(m):
    for y in (-1.15, 1.15): [m.cyl((e * 3.2, y * 1.25, 0), (0, y, 8.5), .15, .12, "petal_white", 10) for e in (-1, 1)]; m.cyl((-1.7, y * 1.13, 3.5), (1.7, y * 1.13, 3.5), .07, .07, "petal_white", 8); [outline(m, [(e * 3.2, y * 1.25 - .17, .3), (0, y - .15, 8.4)], "neon_rose", .5, .05) for e in (-1, 1)]
    m.cyl((0, -1.4, 8.5), (0, 1.4, 8.5), .2, .2, "gold", 14); m.box((0, 0, .15), (5.4, 3.2, .3), "petal_red"); m.box((0, 0, .31), (5.5, 3.3, .04), "wood_pale"); [m.box((0, -1.75 - k * .25, .1 - k * .03), (1.8, .28, .2 - k * .08), "wood_dark") for k in range(2)]; [(m.cyl((x, -1.6, .3), (x, -1.6, 1.1), .025, .025, "gold", 6)) for x in (-2.6, -1.8, -1.0, 1.0, 1.8, 2.6)]; [m.cyl((a, -1.6, 1.1), (b, -1.6, 1.1), .022, .022, "gold", 6) for a, b in ((-2.6, -1.0), (1.0, 2.6))]
def bigwheel(m):
    R_, n = 5.9, 10; C = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))
    for y in (-.75, .75):
        for r, t in ((R_, .07), (R_ * .62, .045)): [m.cyl(C(r, k * pi / 20, y), C(r, (k + 1) * pi / 20, y), t, t, "petal_white", 6) for k in range(40)]
        for k in range(n): a = k * 2 * pi / n; m.cyl(C(.2, a, y * .9), C(R_, a, y), .04, .04, ("petal_red", "petal_yellow")[k % 2], 6); m.cyl(C(R_ * .62, a, y), C(R_, a + pi / n, y), .022, .022, "petal_white", 4); m.cyl(C(R_ * .62, a + 2 * pi / n, y), C(R_, a + pi / n, y), .022, .022, "petal_white", 4)
        e = 1 if y > 0 else -1; glows(m, [C(R_, k * 2 * pi / 60, y + e * .09) for k in range(60)], ["neon_gold", "neon_rose", "neon_sky"], .075); [glows(m, [C(1.1 + q * .55, k * 2 * pi / n, y + e * .06) for q in range(8)], [("neon_milk", "neon_gold")[k % 2]], .055) for k in range(n)]
        m.cyl((0, y, 0), (0, y + e * .1, 0), .6, .5, "gold", 18); phka(m, 0, 0, .9, "neon_rose", "neon_gold", y + e * .14, 11, .03)
    [m.cyl(C(R_, k * 2 * pi / n, -.75), C(R_, k * 2 * pi / n, .75), .05, .05, "metal", 6) for k in range(n)]
def cabin(c):
    def go(m): m.cyl((0, 0, -.12), (0, 0, 0), .05, .05, "metal", 6); m.cyl((0, 0, -.55), (0, 0, -.1), .68, .08, c, 14); glows(m, [(.66 * math.cos(a), .66 * math.sin(a), -.56) for a in [k * pi / 6 for k in range(12)]], ["neon_milk"], .04); [m.cyl((.5 * math.cos(a), .5 * math.sin(a), -1.5), (.58 * math.cos(a), .58 * math.sin(a), -.5), .022, .022, "petal_white", 5) for a in (.78, 2.35, 3.93, 5.5)]; m.cyl((0, 0, -1.85), (0, 0, -1.25), .42, .6, c, 14); m.cyl((0, 0, -1.3), (0, 0, -1.24), .62, .62, "petal_white", 14); m.cyl((0, 0, -1.62), (0, 0, -1.55), .55, .57, "petal_white", 14)
    return go
@kind("night_carousel")      # carousel floor, middle and roof (the horses are separate, they turn)
def _(m):
    R_ = 3.3; m.cyl((0, 0, 0), (0, 0, .28), R_ + .15, R_ + .1, "petal_red", 30); m.cyl((0, 0, .28), (0, 0, .33), R_, R_, "wood_pale", 30); m.cyl((0, 0, .3), (0, 0, 3.3), .75, .75, "petal_white", 16); [m.box((.77 * math.cos(a), .77 * math.sin(a), 1.8), (.03, .34, 2.2), "gold" if k % 2 else "petal_pink", (0, 0, a)) for k, a in enumerate([q * pi / 6 for q in range(12)])]; glows(m, [((R_ + .16) * math.cos(a), (R_ + .16) * math.sin(a), .16) for a in [k * pi / 18 for k in range(36)]], ["neon_gold"], .045)
    n = 20
    for k in range(n): a, b = k * 2 * pi / n, (k + 1) * 2 * pi / n; c = ("petal_red", "petal_white")[k % 2]; P = lambda r, q, z: (r * math.cos(q), r * math.sin(q), z); flat_(m, [P(R_ + .35, a, 3.2), P(R_ + .35, b, 3.2), P(1.5, b, 4.1), P(1.5, a, 4.1)], c); flat_(m, [P(1.5, a, 4.1), P(1.5, b, 4.1), (0, 0, 5.0)], c); flat_(m, [P(R_ + .35, a, 3.25), P(R_ + .35, b, 3.25), P(R_ + .35, b, 2.95), P(R_ + .35, (a + b) / 2, 2.78), P(R_ + .35, a, 2.95)], ("petal_yellow", "petal_pink")[k % 2]); m.ball(P(R_ + .38, a, 3.25), (.065,) * 3, ("neon_gold", "neon_rose")[k % 2], 7, 5); m.ball(P(R_ + .4, (a + b) / 2, 2.84), (.045,) * 3, "neon_milk", 6, 4)
    m.cyl((0, 0, 5.0), (0, 0, 5.5), .05, .02, "gold", 7); m.ball((0, 0, 5.1), (.16, .16, .16), "gold", 10, 7); flat_(m, [(0, 0, 5.5), (.55, 0, 5.38), (0, 0, 5.22)], "petal_yellow")
def horse(c, mane):
    def go(m):
        m.cyl((0, 0, -1.0), (0, 0, 1.75), .028, .028, "gold", 8); m.ball((0, 0, 0), (.42, .17, .2), c, 12, 8); m.cyl((.3, 0, .06), (.5, 0, .5), .13, .09, c, 9); m.ball((.58, 0, .55), (.19, .085, .095), c, 10, 7); [m.cyl((.5, e * .05, .62), (.49, e * .06, .74), .03, .005, c, 5) for e in (-1, 1)]; [m.ball((.66, e * .075, .58), (.018,) * 3, "black", 5, 4) for e in (-1, 1)]
        m.tube([(.46, 0, .68), (.34, 0, .52), (.26, 0, .32), (.14, 0, .2)], .055, mane, .8, 6); m.tube([(-.4, 0, .08), (-.58, 0, .1), (-.66, 0, -.14), (-.62, 0, -.32)], .06, mane, .4, 6); m.box((0, 0, .17), (.34, .33, .06), "petal_red"); m.ball((-.13, 0, .24), (.06, .13, .08), "gold", 8, 5); m.tube([(.68, .09, .5), (.3, .17, .3), (.08, .14, .24)], .012, "petal_red", 1, 4); m.tube([(.68, -.09, .5), (.3, -.17, .3), (.08, -.14, .24)], .012, "petal_red", 1, 4)
        for x, e, k in ((.28, 1, .3), (.28, -1, .12), (-.3, 1, -.3), (-.3, -1, -.1)): m.cyl((x, e * .1, -.1), (x + k, e * .1, -.36), .065, .04, c, 7); m.cyl((x + k, e * .1, -.36), (x + k - .1, e * .1, -.6), .04, .032, c, 7); m.ball((x + k - .1, e * .1, -.62), (.05, .04, .035), "black", 6, 4)
    return go
@kind("night_castle")      # bouncy castle, 5 m
def _(m):
    m.box((0, 0, .28), (5.0, 4.4, .5), "petal_yellow"); [m.cyl((x, -2.15, .55), (x, 2.15, .55), .25, .25, ("petal_orange", "petal_yellow")[k % 2], 10) for k, x in enumerate([-2.2 + q * .49 for q in range(10)])]
    for x, y in ((-2.3, -2), (2.3, -2), (-2.3, 2), (2.3, 2)): m.cyl((x, y, .2), (x, y, 2.9), .42, .38, "petal_blue", 14); [m.cyl((x, y, z), (x, y, z + .12), .47, .47, "petal_white", 14) for z in (.9, 1.7, 2.5)]; m.cyl((x, y, 2.9), (x, y, 4.0), .55, .03, "petal_red", 14); m.ball((x, y, 4.02), (.1,) * 3, "neon_gold", 7, 5)
    [m.cyl((-2.3, 2, .8 + k * .5), (2.3, 2, .8 + k * .5), .26, .26, ("petal_pink", "petal_purple")[k % 2], 10) for k in range(4)]; [[m.cyl((e * 2.35, -2, .8 + k * .5), (e * 2.35, 2, .8 + k * .5), .24, .24, ("petal_pink", "petal_purple")[k % 2], 10) for k in range(2)] for e in (-1, 1)]; m.tube([(-2.3, -2, 2.8), (-1.5, -2, 3.5), (0, -2, 3.85), (1.5, -2, 3.5), (2.3, -2, 2.8)], .28, "leaf_light", 1, 10); m.ball((0, -2.1, 4.0), (.5, .3, .42), "petal_yellow", 12, 8); [m.ball((e * .17, -2.38, 4.08), (.06, .04, .08), "black", 7, 5) for e in (-1, 1)]; m.tube([(-.2, -2.38, 3.9), (0, -2.42, 3.82), (.2, -2.38, 3.9)], .03, "petal_red", 1, 5); m.box((0, -2.6, .12), (2.2, .9, .2), "petal_orange")
@kind("night_ticket")      # small ticket house
def _(m):
    m.box((0, 0, .5), (1.5, 1.2, 1.0), "petal_red"); m.box((0, .55, 1.5), (1.5, .08, 1.1), "petal_red"); [m.box((e * .7, 0, 1.5), (.08, 1.2, 1.1), "petal_yellow") for e in (-1, 1)]; m.box((0, -.62, 1.02), (1.6, .3, .06), "wood_pale"); [m.box((-.6 + k * .24, -.61, .5), (.1, .02, .9), "petal_white") for k in range(6)]
    n = 8; [flat_(m, [(1.15 * math.cos(a), 1.0 * math.sin(a), 2.05), (1.15 * math.cos(b), 1.0 * math.sin(b), 2.05), (0, 0, 2.9)], ("petal_red", "petal_white")[k % 2]) for k, (a, b) in enumerate([(q * 2 * pi / n, (q + 1) * 2 * pi / n) for q in range(n)])]; glows(m, [(1.15 * math.cos(a), 1.0 * math.sin(a), 2.03) for a in [q * 2 * pi / 16 for q in range(16)]], ["neon_gold", "neon_rose"], .05); m.ball((0, 0, 2.95), (.1,) * 3, "gold", 8, 6); m.ball((0, 0, 1.85), (.09, .09, .11), "lamp", 7, 5)
@kind("night_truck")      # coffee truck, 4.4 m, sells to -y
def _(m):
    c = "coat_mint" if "coat_mint" in MATS else "petal_blue"; m.box((.3, 0, 1.35), (3.5, 1.9, 1.7), c); m.box((.3, 0, .55), (3.5, 1.85, .14), "petal_white"); m.box((.3, 0, 2.24), (3.6, 2.0, .1), "petal_white"); m.box((-1.85, 0, .95), (.9, 1.8, .9), c); m.box((-1.75, 0, 1.65), (.7, 1.7, .6), "glass"); m.box((-1.7, 0, 1.98), (.8, 1.82, .1), c); [(m.ball((-2.31, e * .62, .95), (.05, .15, .15), "lamp", 9, 6)) for e in (-1, 1)]; m.box((-2.33, 0, .6), (.08, 1.8, .16), "metal")
    for x in (-1.5, 1.3): [(m.cyl((x, e * .78, .38), (x, e * 1.0, .38), .38, .38, "black", 16), m.cyl((x, e * 1.0, .38), (x, e * 1.02, .38), .2, .2, "metal", 12)) for e in (-1, 1)]
    m.box((.4, -.97, 1.55), (2.3, .05, .85), "lit_cream" if "lit_cream" in MATS else "fur_cream"); m.box((.4, -1.13, 1.1), (2.5, .36, .05), "wood_pale"); stripes(m, [(-.8, -.97, 2.1), (1.6, -.97, 2.1)], [(-.8, -1.75, 1.95), (1.6, -1.75, 1.95)], 10, "petal_red", "petal_white"); valance(m, -.8, 1.6, -1.75, 1.95, 10, "petal_red", "petal_white", .16); [cup(m, -.6 + k * .2, -1.16, 1.12, ("wood_dark", "fur_cream", "fur_brown")[k % 3], .17) for k in range(5)]; m.box((1.05, -1.1, 1.28), (.45, .26, .32), "metal"); glows(m, line(13, (-1.4, -1.03, 2.32), (2.05, -1.03, 2.32)), ["neon_milk", "neon_gold"])
    m.cyl((.3, 0, 2.3), (.3, 0, 2.85), .26, .36, "petal_white", 14); m.cyl((.3, 0, 2.83), (.3, 0, 2.86), .33, .33, "wood_dark", 14); m.tube([(.64, 0, 2.75), (.86, 0, 2.68), (.84, 0, 2.48), (.6, 0, 2.45)], .05, "petal_white", 1, 6)
@kind("night_mat")      # a family mat with a low table full of food
def _(m):
    m.box((0, 0, .012), (2.3, 1.9, .024), "petal_red"); [m.box((0, y, .026), (2.3, .07, .006), "petal_yellow") for y in (-.82, .82)]; [m.box((x, 0, .027), (.07, 1.9, .006), "petal_yellow") for x in (-1.02, 1.02)]; [m.box((-.75 + k * .3, 0, .0265), (.14, 1.5, .004), "petal_orange") for k in range(6)]
    m.cyl((0, 0, .24), (0, 0, .28), .46, .46, "wood_pale", 20); [m.cyl((.3 * math.cos(a), .3 * math.sin(a), .02), (.3 * math.cos(a), .3 * math.sin(a), .25), .025, .025, "wood_dark", 5) for a in (.8, 2.4, 3.9, 5.5)]
    m.cyl((0, 0, .28), (0, 0, .36), .1, .16, "metal", 12); m.cyl((0, 0, .345), (0, 0, .35), .145, .145, "petal_orange", 12); heap(m, 0, 0, .33, .1, ["petal_red", "leaf_light", "petal_white"], 8, .03)
    for k in range(5): a = k * 1.257 + .3; x, y = .31 * math.cos(a), .31 * math.sin(a); m.cyl((x, y, .28), (x, y, .295), .075, .1, "pot_white", 10); heap(m, x, y, .285, .06, [PET[k], "leaf_light"], 6, .024)
    [cup(m, .2 * math.cos(a), .2 * math.sin(a), .28, c, .1, .03) for a, c in ((.9, "petal_orange"), (2.9, "petal_pink"), (4.9, "leaf_light"))]; [m.ball((x, y, .07), (.2, .2, .06), c, 9, 5) for x, y, c in ((-.78, .35, "petal_blue"), (.78, -.3, "petal_purple"), (-.2, -.72, "petal_pink"), (.3, .7, "leaf_light"))]; [(m.box((1.35, -.4 + k * .25, .03), (.24, .09, .04), PET[k]), m.box((1.35, -.3 + k * .25, .03), (.24, .09, .04), PET[k])) for k in range(3)]
@kind("night_totem")      # tall light pillar with a star, for corners
def _(m):
    m.box((0, 0, .15), (.9, .9, .3), "stone"); m.box((0, 0, 2.3), (.5, .5, 4.2), "petal_red"); [m.box((0, 0, z), (.6, .6, .1), "gold") for z in (.35, 2.3, 4.4)]
    for z, c in ((1.0, "neon_rose"), (1.75, "neon_gold"), (3.0, "neon_jade"), (3.75, "neon_rose")): phka(m, 0, z, .2, c, "neon_milk", -.27, 7, .014)
    [line_(m, [(e * .25, -.26, .4), (e * .25, -.26, 4.3)], "neon_gold", .018) for e in (-1, 1)]; m.cyl((0, 0, 4.4), (0, 0, 4.8), .2, .05, "gold", 10); P = [((.55 if k % 2 == 0 else .23) * math.sin(k * pi / 5), 0, 5.3 + (.55 if k % 2 == 0 else .23) * math.cos(k * pi / 5)) for k in range(11)]; line_(m, P, "neon_gold", .03); m.ball((0, 0, 5.3), (.14, .08, .14), "neon_rose", 9, 6)

# ---------- THE NIGHT MARKET, PART 2: riverside, fun houses, alley, carts ----------
@kind("night_ghosthouse")      # front of the ghost house, 6 m: crooked planks, a big mouth as the door, eyes that glow
def _(m):
    for k in range(20): x = -2.85 + k * .3; h = 3.5 + .5 * math.sin(k * 1.7) + (1.0 - abs(x) * .28); m.box((x, .2, h / 2), (.29, .14, h), ("petal_purple", "black")[k % 2], (0, .02 * math.sin(k * 2.3), 0))
    m.box((0, 1.4, 1.7), (5.7, 2.3, 3.4), "black"); m.ball((0, .1, 1.35), (1.0, .16, 1.35), "black", 18, 12); m.box((0, .0, .02), (1.5, .9, .05), "petal_red")
    for e in (-1, 1): [m.cyl((e * (.18 + k * .24), -.03, 2.66 - .16 * k ** 1.3), (e * (.18 + k * .24), -.05, 2.18 - .2 * k), .11, .01, "petal_white", 7) for k in range(4)]; m.ball((e * .95, .05, 3.35), (.46, .12, .36), "petal_white", 14, 9); m.ball((e * .88, -.06, 3.32), (.2, .06, .24), "neon_jade", 12, 8); m.ball((e * .86, -.12, 3.32), (.07, .03, .15), "black", 8, 6); m.tube([(e * .45, -.02, 3.62), (e * 1.0, -.06, 3.92), (e * 1.5, -.02, 3.72)], .07, "black", .6, 6); m.box((e * 2.15, .08, 1.9), (.9, .08, 1.1), "neon_violet"); [m.box((e * 2.15 + a, .03, 1.9), (.06, .05, 1.1), "black") for a in (-.2, .2)]; m.box((e * 2.15, .03, 1.9), (.9, .05, .06), "black"); m.box((e * 2.15, .0, 1.25), (1.1, .3, .07), "wood_dark", (0, e * .09, 0))
    for x, z, s in ((-2.3, 4.0, 1), (2.45, 4.3, .8), (.1, 4.9, .7)): m.ball((x, -.1, z), (.09 * s, .07 * s, .12 * s), "black", 7, 5); [flat_(m, [(x, -.1, z + .05 * s), (x + e * .22 * s, -.12, z + .2 * s), (x + e * .48 * s, -.1, z + .1 * s), (x + e * .34 * s, -.1, z - .02 * s), (x + e * .2 * s, -.1, z - .1 * s)], "black") for e in (-1, 1)]; [m.ball((x + e * .03 * s, -.17, z + .03 * s), (.014, .01, .014), "neon_ruby", 5, 4) for e in (-1, 1)]
    for x, s in ((-1.55, 1), (1.62, .85)): m.ball((x, -.55, .55 * s), (.24 * s, .2 * s, .3 * s), "petal_white", 12, 8); m.cyl((x, -.55, .02), (x, -.55, .55 * s), .33 * s, .24 * s, "petal_white", 12); [m.ball((x + e * .08 * s, -.74 * s - .01 + (-.55 + .55 * s), .62 * s), (.035, .025, .055), "black", 6, 5) for e in (-1, 1)]; m.ball((x, -.74 * s + (-.55 + .55 * s), .47 * s), (.045, .02, .06), "black", 6, 5)
    for x in (-2.6, 2.6): m.cyl((x, -.5, 0), (x, -.5, 1.0), .03, .03, "black", 5); m.ball((x, -.5, 1.15), (.15, .15, .18), "neon_amber", 9, 7); [m.ball((x + e * .05, -.64, 1.18), (.02, .02, .03), "black", 5, 4) for e in (-1, 1)]
    for e in (-1, 1): [line_(m, [(e * 2.85, .05, 4.1), (e * (2.85 - .8 * math.sin(a)), .03, 4.1 - .8 * math.cos(a))], "petal_white", .008) for k, a in enumerate((0, .5, 1.0, 1.5))]; [line_(m, [(e * (2.85 - r * math.sin(a)), .03, 4.1 - r * math.cos(a)) for a in (0, .5, 1.0, 1.5)], "petal_white", .007) for r in (.25, .5, .75)]
def arcade_(m, x, y, z, c, n, s=1):
    b = lambda a, d, k, r=None: m.box((x + a[0] * s, y + a[1] * s, z + a[2] * s), tuple(v * s for v in d), k, r) if r else m.box((x + a[0] * s, y + a[1] * s, z + a[2] * s), tuple(v * s for v in d), k)
    b((0, .1, .48), (.72, .62, .96), c); b((0, .22, 1.4), (.72, .4, .95), c); b((0, -.02, 1.38), (.6, .06, .5), "black"); b((0, -.055, 1.38), (.54, .02, .44), "screen"); b((0, -.1, 1.0), (.72, .42, .08), "black"); b((0, -.05, 1.78), (.72, .2, .22), n)
    m.cyl((x - .18 * s, y - .18 * s, z + 1.04 * s), (x - .18 * s, y - .18 * s, z + 1.15 * s), .015 * s, .015 * s, "metal", 5); m.ball((x - .18 * s, y - .18 * s, z + 1.17 * s), (.035 * s,) * 3, "petal_red", 7, 5); [m.cyl((x + (.05 + k * .09) * s, y - .18 * s, z + 1.04 * s), (x + (.05 + k * .09) * s, y - .18 * s, z + 1.06 * s), .03 * s, .03 * s, ("petal_yellow", "petal_red", "leaf_light")[k], 8) for k in range(3)]; b((0, -.215, .5), (.3, .02, .3), "metal"); [b((e * .365, .0, .9), (.015, .2, 1.5), n) for e in (-1, 1)]
@kind("night_arcadefront")      # front of the game hall, 6 m: neon arrows, glass, machines inside
def _(m):
    m.box((0, 2.5, 1.9), (6, .14, 3.8), "petal_purple"); m.box((0, 1.5, 3.8), (6, 2.1, .1), "black"); [m.box((e * 2.97, 1.5, 1.9), (.08, 2.1, 3.8), "petal_purple") for e in (-1, 1)]; line_(m, [(-2.8, 2.4, 2.4), (2.8, 2.4, 2.4)], "neon_sky", .04); m.box((0, .3, 3.3), (6.1, .5, 1.2), "petal_blue"); [m.box((e * 2.85, .2, 1.6), (.3, .6, 3.2), "petal_purple") for e in (-1, 1)]; m.box((0, .9, .06), (5.4, 1.3, .1), "petal_white"); [m.box((-2.45 + (k % 8) * .7, .6 + (k // 8) * .5, .115), (.34, .24, .01), "black") for k in range(16)]; m.box((0, .36, 2.66), (5.5, .1, .1), "neon_rose")
    for k in range(5): arcade_(m, -2.05 + k * 1.02, 1.0, 0, ("petal_red", "petal_yellow", "petal_blue", "petal_pink", "leaf_light")[k], ("neon_sky", "neon_jade", "neon_rose", "neon_gold", "neon_violet")[k], .95)
    line_(m, [(-3.0, .02, 2.74), (3.0, .02, 2.74), (3.0, .02, 3.86), (-3.0, .02, 3.86), (-3.0, .02, 2.74)], "neon_sky", .04)
    for e in (-1, 1): [line_(m, [(e * (2.75 - k * .3), .02, 3.62), (e * (2.5 - k * .3), .02, 3.3), (e * (2.75 - k * .3), .02, 2.98)], ("neon_rose", "neon_gold")[k % 2], .03) for k in range(3)]; line_(m, [(e * 2.85, -.12, .3), (e * 2.85, -.12, 2.6)], "neon_jade", .03)
    P = [(0, .02, 4.0), (-.3, .02, 4.45), (-.55, .02, 4.3), (-.4, .02, 4.9), (0, .02, 5.15), (.4, .02, 4.9), (.55, .02, 4.3), (.3, .02, 4.45), (0, .02, 4.0)]; line_(m, P, "neon_gold", .035); [m.ball((e * .16, .0, 4.75), (.06, .03, .08), "neon_milk", 7, 5) for e in (-1, 1)]
@kind("arcade_machine")
def _(m): arcade_(m, 0, 0, 0, "petal_red", "neon_sky")
@kind("claw_machine")      # glass box full of soft toys
def _(m):
    m.box((0, 0, .45), (1.1, 1.0, .9), "petal_pink"); m.box((0, 0, 2.05), (1.14, 1.04, .26), "petal_pink"); [m.box((a * .53, b * .48, 1.42), (.05, .05, 1.05), "petal_white") for a in (-1, 1) for b in (-1, 1)]; m.box((0, .48, 1.42), (1.0, .02, 1.05), "neon_violet"); [plush(m, -.34 + (k % 4) * .22, -.25 + (k // 4) * .25, .9 + .07 * (k // 4), PET[k % 6], .62, ("round", "long")[k % 2]) for k in range(12)]
    m.cyl((.1, 0, 1.55), (.1, 0, 1.93), .015, .015, "metal", 5); m.ball((.1, 0, 1.54), (.07, .07, .05), "metal", 8, 5); [m.tube([(.1, 0, 1.53), (.1 + .12 * math.cos(a), .12 * math.sin(a), 1.45), (.1 + .06 * math.cos(a), .06 * math.sin(a), 1.34)], .012, "metal", 1, 4) for a in (0, 2.1, 4.2)]; m.box((.0, -.56, .84), (.7, .16, .06), "petal_yellow"); m.ball((-.15, -.56, .95), (.05,) * 3, "petal_red", 7, 5); m.cyl((.15, -.56, .87), (.15, -.56, .9), .05, .05, "leaf_light", 9); m.box((.25, -.505, .4), (.34, .02, .34), "black"); glows(m, line(8, (-.5, -.54, 2.05), (.5, -.54, 2.05)), ["neon_gold", "neon_rose"], .04)
@kind("night_tent")      # the fortune teller's round tent with moons and stars
def _(m):
    n = 14; R_ = 1.9; P = lambda r, a, z: (r * math.cos(a), 1.3 + r * math.sin(a), z)
    for k in range(n):
        a, b = k * 2 * pi / n, (k + 1) * 2 * pi / n; c = ("petal_purple", "petal_blue")[k % 2]; front = abs((a + b) / 2 - 1.5 * pi) < .5
        if not front: flat_(m, [P(R_, a, 0), P(R_, b, 0), P(R_, b, 2.3), P(R_, a, 2.3)], c)
        flat_(m, [P(R_ * 1.12, a, 2.25), P(R_ * 1.12, b, 2.25), P(.5, b, 3.5), P(.5, a, 3.5)], c); flat_(m, [P(.5, a, 3.5), P(.5, b, 3.5), (0, 1.3, 4.3)], c); flat_(m, [P(R_ * 1.13, a, 2.28), P(R_ * 1.13, b, 2.28), P(R_ * 1.13, (a + b) / 2, 1.96)], "petal_yellow"); m.ball(P(R_ * 1.14, (a + b) / 2, 1.96), (.045,) * 3, "neon_gold", 6, 4)
    for e in (-1, 1): m.tube([(e * .15, -.62, 2.25), (e * .6, -.68, 1.7), (e * .85, -.55, 1.0), (e * .95, -.5, .05)], .14, "petal_pink", 1, 8); m.ball((e * .86, -.62, 1.0), (.17, .15, .07), "gold", 9, 6)
    m.cyl((0, 1.1, 0), (0, 1.1, .72), .5, .42, "petal_red", 16); m.cyl((0, 1.1, .72), (0, 1.1, .75), .52, .52, "petal_yellow", 16); m.cyl((0, 1.1, .75), (0, 1.1, .83), .1, .14, "gold", 10); m.ball((0, 1.1, .99), (.18,) * 3, "neon_sky", 14, 10); m.box((0, 2.9, 1.2), (2.2, .03, 2.2), "petal_blue"); [m.ball((-.8 + k * .33, 2.85, 1.5 + .4 * math.sin(k * 2.1)), (.04, .02, .04), "neon_gold", 5, 4) for k in range(6)]
    m.ball((0, 1.3, 4.35), (.1,) * 3, "gold", 8, 6); line_(m, [(.26 * math.cos(a), 1.3, 4.75 + .3 * math.sin(a)) for a in [-1.9 + q * 3.8 / 10 for q in range(11)]] + [(-.02 + .17 * math.cos(a), 1.3, 4.75 + .24 * math.sin(a)) for a in [1.7 - q * 3.4 / 8 for q in range(9)]], "neon_gold", .03)
@kind("night_wings")      # photo wall: stand in the middle and you have wings of light
def _(m):
    m.box((0, .1, 1.7), (4.6, .16, 3.4), "black"); [m.box((0, .1, z), (4.8, .24, .12), "gold") for z in (.06, 3.44)]; [m.box((e * 2.34, .1, 1.7), (.14, .24, 3.4), "gold") for e in (-1, 1)]
    for e in (-1, 1):
        for r, (n, c) in enumerate(((7, "neon_milk"), (6, "neon_rose"), (4, "neon_gold"))):
            for k in range(n): a = 1.15 - k * .33; L = (1.55, 1.1, .7)[r] * (1 - .05 * k); x0, z0 = e * .42, 1.45 - k * .05; x1, z1 = x0 + e * L * math.cos(a), z0 + L * math.sin(a); nx, nz = -math.sin(a) * .1 * e, math.cos(a) * .1; line_(m, [(x0, -.0 - .01 * r, z0), (x0 + (x1 - x0) * .55 + nx, -.01 * r, z0 + (z1 - z0) * .55 + nz), (x1, -.01 * r, z1), (x0 + (x1 - x0) * .55 - nx, -.01 * r, z0 + (z1 - z0) * .55 - nz)], c, .02)
    line_(m, [(.3 * math.cos(a), -.01, 2.85 + .1 * math.sin(a)) for a in [q * pi / 8 for q in range(17)]], "neon_gold", .025); [m.ball((-2.0 + k * .57, .0, 3.15), (.05,) * 3, ("neon_gold", "neon_rose")[k % 2], 6, 4) for k in range(8)]; cloud(m, [(e * (2.0 + U(-.2, .2)), -.15 + U(-.1, .1), .12 + U(0, .4)) for e in (-1, 1) for _ in range(14)], "petal_pink", .1, .6)
@kind("night_massage")      # a chair for foot massage
def _(m):
    m.box((0, .1, .3), (.8, .9, .26), "petal_red"); m.box((0, .55, .78), (.8, .22, .9), "petal_red", (-.35, 0, 0)); [m.box((e * .46, .12, .46), (.16, .9, .2), "wood_dark") for e in (-1, 1)]; m.box((0, .62, 1.12), (.46, .16, .2), "petal_white", (-.35, 0, 0)); m.box((0, -.72, .2), (.55, .45, .3), "petal_red"); m.box((0, -.72, .37), (.5, .4, .05), "petal_white"); m.cyl((.62, -.9, 0), (.62, -.9, .18), .2, .26, "metal", 12); m.cyl((.62, -.9, .14), (.62, -.9, .15), .24, .24, "petal_blue", 12); [m.ball((.62 + .1 * math.cos(a), -.9 + .1 * math.sin(a), .16), (.045, .045, .02), "petal_pink", 6, 4) for a in (0, 2, 4)]
@kind("night_pavilion")      # open wooden pavilion, 5.4 x 3
def _(m):
    m.box((0, 1.3, .07), (5.6, 3.0, .14), "wood_pale"); [m.cyl((x, y, .1), (x, y, 2.7), .07, .07, "wood_dark", 8) for x, y in ((-2.6, -.05), (2.6, -.05), (-2.6, 2.7), (0, 2.7), (2.6, 2.7))]; m.box((0, 2.72, 1.4), (5.3, .06, 2.6), "bamboo"); [m.box((0, 2.68, z), (5.3, .05, .07), "wood_dark") for z in (.9, 1.9)]
    for y0, z0, y1, z1 in ((-.6, 2.5, 1.3, 3.6), (3.2, 2.5, 1.3, 3.6)): flat_(m, [(-3.1, y0, z0), (3.1, y0, z0), (2.6, y1, z1), (-2.6, y1, z1)], "thatch")
    [flat_(m, [(e * 3.1, -.6, 2.5), (e * 3.1, 3.2, 2.5), (e * 2.6, 1.3, 3.6)], "thatch") for e in (-1, 1)]; [(m.cyl((x, -.2, 2.25), (x, -.2, 2.55), .007, .007, "black", 3), m.ball((x, -.2, 2.08), (.17, .17, .2), c, 10, 7)) for x, c in ((-1.9, "lantern_gold"), (-.65, "lantern_pink"), (.65, "lantern_gold"), (1.9, "lantern_pink"))]
def cart_(m, a, b):      # a small cart with two wheels and a round umbrella
    m.box((0, 0, .62), (1.5, .8, .5), a); m.box((0, 0, .89), (1.6, .9, .05), "wood_pale"); [m.box((-.62 + k * .31, -.41, .62), (.14, .02, .44), b) for k in range(5)]; [(m.cyl((x, -.44, .3), (x, -.5, .3), .3, .3, "black", 16), m.cyl((x, -.5, .3), (x, -.52, .3), .22, .22, b, 14), m.cyl((x, -.52, .3), (x, -.54, .3), .05, .05, "gold", 8)) for x in (-.45, .45)]; [(m.cyl((x, .44, .3), (x, .5, .3), .3, .3, "black", 16)) for x in (-.45, .45)]; m.cyl((.95, 0, .8), (.7, 0, .8), .025, .025, "metal", 6)
    m.cyl((-.0, .3, .9), (0, .3, 2.5), .03, .03, "metal", 7); n = 12; [flat_(m, [(1.25 * math.cos(q), .1 + 1.25 * math.sin(q), 2.2), (1.25 * math.cos(w), .1 + 1.25 * math.sin(w), 2.2), (0, .2, 2.75)], (a, b)[k % 2]) for k, (q, w) in enumerate([(i * 2 * pi / n, (i + 1) * 2 * pi / n) for i in range(n)])]; glows(m, [(1.25 * math.cos(q), .1 + 1.25 * math.sin(q), 2.16) for q in [i * 2 * pi / n for i in range(n)]], ["neon_milk", "neon_gold"], .04); m.ball((0, .1, 2.0), (.08, .08, .1), "lamp", 7, 5)
@kind("cart_candy")      # cotton candy
def _(m):
    cart_(m, "petal_pink", "petal_white"); m.cyl((-.35, 0, .91), (-.35, 0, 1.12), .36, .4, "metal", 18); m.cyl((-.35, 0, 1.1), (-.35, 0, 1.11), .36, .36, "petal_white", 16); m.ball((-.35, 0, 1.2), (.2, .2, .12), "petal_pink", 10, 7)
    for k in range(7): x, y, z = .15 + (k % 4) * .17, -.28 + (k // 4) * .3, 1.35 + .12 * (k % 2); m.cyl((x, y, .9), (x, y, z), .01, .01, "bamboo", 4); c = ("petal_pink", "petal_blue", "petal_yellow", "petal_purple")[k % 4]; [m.ball((x + a, y + b, z + d), (.11, .11, .12), c, 8, 6) for a, b, d in ((0, 0, .1), (.06, .02, .02), (-.06, -.02, .02), (0, .03, .2))]
@kind("cart_eggs")      # duck eggs in a steaming basket
def _(m): cart_(m, "petal_orange", "petal_yellow"); m.cyl((-.3, 0, .91), (-.3, 0, 1.12), .34, .4, "bamboo", 16); heap(m, -.3, 0, 1.06, .33, ["petal_white", "fur_cream", "petal_blue"], 26, .07, 1.2); [m.cyl((.25 + k * .22, -.2, .91), (.25 + k * .22, -.2, 1.0), .07, .09, ("petal_white", "petal_red")[k % 2], 8) for k in range(3)]; heap(m, .4, .15, .91, .16, ["leaf_light", "leaf"], 12, .05); [bottle(m, .62, .1 + k * .1, .91, ("petal_red", "petal_yellow")[k]) for k in range(2)]
@kind("cart_coconut")
def _(m): cart_(m, "leaf_light", "petal_white"); [(m.ball((-.5 + (k % 5) * .24, -.2 + (k // 5) * .25, 1.02), (.12, .12, .12), "leaf_light", 9, 7), m.cyl((-.5 + (k % 5) * .24, -.2 + (k // 5) * .25, 1.1), (-.5 + (k % 5) * .24, -.2 + (k // 5) * .25, 1.14), .05, .05, "petal_white", 8)) for k in range(10)]; [m.cyl((-.5 + k * .48, -.2, 1.12), (-.46 + k * .48, -.2, 1.34), .008, .008, "petal_red", 4) for k in range(3)]
@kind("cart_popcorn")
def _(m): cart_(m, "petal_red", "petal_white"); m.box((-.2, 0, 1.25), (.8, .6, .66), "glass"); [m.box((-.2 + a * .4, b * .3, 1.25), (.04, .04, .7), "gold") for a in (-1, 1) for b in (-1, 1)]; m.box((-.2, 0, 1.62), (.9, .7, .08), "petal_red"); heap(m, -.2, -.05, .93, .3, ["petal_yellow", "petal_white"], 40, .045); [(m.cyl((.38 + k * .17, -.2, .91), (.38 + k * .17, -.2, 1.1), .05, .08, ("petal_red", "petal_white")[k % 2], 8), m.ball((.38 + k * .17, -.2, 1.12), (.08, .08, .05), "petal_yellow", 7, 4)) for k in range(3)]
@kind("alley_wall")      # old wall 2.6 m, with pipes, a fan box and posters
def _(m):
    m.box((0, 0, 1.45), (2.62, .18, 2.9), "petal_orange"); m.box((0, -.02, .3), (2.64, .2, .6), "stone"); m.box((0, 0, 2.93), (2.7, .28, .1), "stone"); [m.box((-1.0 + U(0, 2), -.096, 1.0 + U(0, 1.6)), (.34, .01, .13), "fur_brown") for _ in range(9)]; m.cyl((1.15, -.16, 0), (1.15, -.16, 2.9), .05, .05, "metal", 8); [m.cyl((1.15, -.16, z), (1.15, -.16, z + .06), .07, .07, "metal", 8) for z in (.7, 1.9)]
    m.box((.35, -.28, 2.2), (.8, .36, .56), "petal_white"); m.cyl((.25, -.47, 2.2), (.25, -.49, 2.2), .21, .21, "black", 16); [m.cyl((.25 - .2 * math.cos(a), -.5, 2.2 - .2 * math.sin(a)), (.25 + .2 * math.cos(a), -.5, 2.2 + .2 * math.sin(a)), .008, .008, "metal", 4) for a in (0, .8, 1.57, 2.36)]; m.tube([(.7, -.2, 1.95), (.78, -.14, 1.5), (.78, -.14, .3)], .018, "black", 1, 5)
    for k, (x, z, c) in enumerate(((-.85, 1.5, "petal_yellow"), (-.45, 1.42, "petal_pink"), (-.8, 2.15, "petal_blue"))): m.box((x, -.1, z), (.36, .01, .5), c, (0, .06 * (k - 1), 0)); m.ball((x, -.108, z + .06), (.1, .005, .1), "petal_white", 9, 5); m.box((x, -.108, z - .15), (.24, .005, .03), "black")
@kind("alley_things")      # gas bottles, crates, bins, a wok tub: the back of a kitchen
def _(m):
    for k, x in enumerate((-.75, -.42)): m.cyl((x, .1, .03), (x, .1, .62), .16, .16, ("petal_blue", "petal_orange")[k], 12); m.ball((x, .1, .62), (.16, .16, .1), ("petal_blue", "petal_orange")[k], 12, 6); m.cyl((x, .1, .68), (x, .1, .78), .05, .05, "metal", 8)
    [m.box((.1 + (k % 2) * .02, .1, .14 + k * .26), (.5, .38, .24), ("petal_red", "petal_yellow", "petal_blue")[k]) for k in range(3)]; [[m.box((.1, -.095, .14 + k * .26 + d), (.42, .01, .03), "black") for d in (-.05, .05)] for k in range(3)]; m.cyl((.75, .05, 0), (.75, .05, .6), .22, .27, "leaf", 14); m.cyl((.75, .05, .6), (.75, .05, .66), .29, .26, "leaf_light", 14); m.ball((.72, -.34, .14), (.2, .17, .15), "black", 9, 6); m.cyl((-.55, -.42, 0), (-.55, -.42, .2), .28, .34, "metal", 16); [m.cyl((-.55 + U(-.1, .1), -.42, .1 + k * .03), (-.55 + U(-.1, .1), -.42, .12 + k * .03), .2, .2, ("petal_white", "petal_blue")[k % 2], 12) for k in range(6)]
@kind("float_lamp")      # a small lotus boat with a light, for the water
def _(m): m.cyl((0, 0, 0), (0, 0, .05), .2, .22, "leaf_light", 10); [m.ball((.13 * math.cos(a), .13 * math.sin(a), .1), (.07, .04, .1), ("petal_pink", "petal_white")[k % 2], 5, 4) for k, a in enumerate([q * pi / 4 for q in range(8)])]; m.cyl((0, 0, .05), (0, 0, .2), .03, .03, "petal_yellow", 6); m.ball((0, 0, .25), (.05, .05, .09), "flame", 6, 5)
@kind("night_lightbox")      # a menu that glows, on two legs
def _(m): m.box((0, 0, .85), (.62, .14, 1.1), "black"); m.box((0, -.075, .85), (.54, .01, 1.0), "lit_cream" if "lit_cream" in MATS else "fur_cream"); m.cyl((0, -.085, 1.08), (0, -.095, 1.08), .17, .17, "petal_white", 14); heap(m, 0, -.1, 1.02, .08, ["petal_orange", "leaf_light", "petal_red"], 7, .035); [m.box((-.05, -.085, .74 - k * .1), (.3, .005, .03), "petal_red") for k in range(3)]; [m.box((.19, -.085, .74 - k * .1), (.08, .005, .04), "petal_blue") for k in range(3)]; [m.box((e * .25, 0, .15), (.05, .36, .3), "black") for e in (-1, 1)]; line_(m, [(-.31, -.07, .31), (-.31, -.07, 1.39), (.31, -.07, 1.39), (.31, -.07, .31)], "neon_rose", .012)
@kind("night_arrows")      # a post with coloured arrows
def _(m): m.cyl((0, 0, 0), (0, 0, 2.5), .045, .04, "wood_dark", 7); m.ball((0, 0, 2.55), (.08,) * 3, "neon_gold", 7, 5); [flat_(m, [(e * -.35, -.06, z + .11), (e * .35, -.06, z + .11), (e * .5, -.06, z), (e * .35, -.06, z - .11), (e * -.35, -.06, z - .11)], c) or m.box((e * -.02, -.045, z), (.68, .02, .2), c) or glows(m, [(e * .38, -.075, z)], ["neon_milk"], .025) for z, e, c in ((2.2, 1, "petal_red"), (1.92, -1, "petal_blue"), (1.64, 1, "petal_yellow"), (1.36, -1, "petal_pink"))]

# ---------- THE COUNTRY ROAD: vehicles to talk in, houses on legs, field things, roadside stalls ----------
for n, c in (("dirt_red", "#b85a2e"), ("dirt_red1", "#a64e27"), ("dirt_red2", "#964420")):
    if n not in MATS: mat(n, c, dirt(c), 6)
if "grass_gold" not in MATS: mat("grass_gold", "#8c9438", grass("#8c9438"), 9)
if "pond_water" not in MATS: mat("pond_water", "#1c4a42")
def grid_(m, x0, x1, y, z0, z1, n, c, r=.014): [m.cyl((x0 + (x1 - x0) * k / n, y, z0), (x0 + (x1 - x0) * k / n, y, z1), r, r, c, 5) for k in range(n + 1)]
@kind("remork")      # a motorbike pulls an open trailer with two long benches. Front = +x
def _(m):
    m.at(1.72); motorbike(m, "coat_teal", "coat_white"); m.at(); W, X0, X1 = .72, -2.15, .35
    for e in (-1, 1): wire_wheel(m, -1.05, .31, .31, .045, 20, .05, .06, e * .84); guard(m, (-1.05, e * .84, .31), .37, .18, .2, 2.94, "coat_teal", 10, .03)
    m.cyl((-1.05, -.84, .31), (-1.05, .84, .31), .025, .025, "engine", 8); m.box((-.9, 0, .5), (2.5, 1.44, .07), "wood"); m.box((-.9, 0, .44), (2.54, 1.48, .06), "tyre"); rods(m, [(.35, 0, .48), (.8, 0, .6), (1.0, 0, .74)], .03, "engine", 7); rods(m, [(.3, -.5, .47), (.8, 0, .6), (.3, .5, .47)], .02, "engine", 6)
    for e in (-1, 1):
        m.box((-.9, e * W, .72), (2.5, .05, .4), "coat_teal"); [m.box((-.9, e * (W + .028), z), (2.5, .012, .025), "coat_yellow") for z in (.56, .88)]; [m.ball((-1.9 + k * .5, e * (W + .03), .72), (.1, .012, .07), "coat_yellow", 9, 5) for k in range(5)]; rods(m, [(X0, e * W, 1.06), (X1, e * W, 1.06)], .018, "chrome", 6); grid_(m, X0, X1, e * W, .92, 1.06, 8, "chrome", .011)
        m.box((-.9, e * .5, .80), (2.3, .36, .08), "seat_brown"); m.box((-.9, e * .5, .66), (2.3, .3, .2), "coat_teal"); [m.cyl((x, e * W, .9), (x, e * W, 2.02), .02, .02, "chrome", 7) for x in (X0, -.9, X1)]; m.box((X0 - .03, e * .6, .74), (.03, .12, .1), "lantern_red")
    m.box((X1, 0, .74), (.05, 1.44, .44), "coat_teal"); m.box((X0, 0, .58), (.05, 1.44, .12), "coat_teal"); m.box((X0 - .03, 0, .6), (.02, .34, .1), "plate")
    R_ = [[(x, .86 * t, 2.04 + .2 * (1 - t * t) - q) for q, ts in ((0, [-1, -.7, -.35, 0, .35, .7, 1]), (.03, [1, .7, .35, 0, -.35, -.7, -1])) for t in ts] for x in (-2.4, -1.6, -.9, -.2, .62)]; loft(m, R_, "cloth_blue", False); [rods(m, [(x, -.84, 2.02), (x, -.42, 2.17), (x, 0, 2.21), (x, .42, 2.17), (x, .84, 2.02)], .016, "chrome", 5) for x in (X0, -.9, X1)]
    for e in (-1, 1): [m.add([(-2.4 + k * .252, e * .86, 2.04), (-2.148 + k * .252, e * .86, 2.04), (-2.274 + k * .252, e * .88, 1.9)], [(0, 1, 2), (2, 1, 0)], ("cloth_white", "coat_yellow")[k % 2]) for k in range(12)]
    [m.ball((.6, -.7 + .2 * k, 2.06), (.03, .03, .035), ("lantern_gold", "lantern_red")[k % 2], 6, 4) for k in range(8)]
@kind("oxcart")      # wooden cart, the two cows walk in front of it
def _(m):
    for e in (-1, 1):
        y = e * .78; torus(m, (-.1, y, .66), .62, .045, "wood_dark", 26, 6); torus(m, (-.1, y, .66), .665, .016, "tyre", 26, 4); [m.cyl((-.1, y, .66), (-.1 + .6 * math.cos(a), y, .66 + .6 * math.sin(a)), .03, .022, "wood", 5) for a in (k * pi / 6 for k in range(12))]; m.cyl((-.1, y - .1, .66), (-.1, y + .1, .66), .11, .11, "wood_dark", 10); m.ball((-.1, y + e * .11, .66), (.05,) * 3, "gold", 7, 5)
        m.tube([(-1.5, e * .6, .95), (-.6, e * .6, .9), (.9, e * .58, .92), (1.25, e * .5, 1.02)], .035, "wood", 1, 6); m.tube([(-1.6, e * .78, 1.42), (-.4, e * .76, 1.34), (.9, e * .7, 1.38), (1.25, e * .6, 1.5)], .026, "bamboo", 1, 6)
        [m.cyl((-1.4 + k * .29, e * .6, .92), (-1.45 + k * .3, e * .775, 1.4), .014, .014, "bamboo", 5) for k in range(10)]; m.tube([(-1.5, e * .68, 1.15), (1.15, e * .64, 1.16)], .018, "bamboo", 1, 5)
    m.cyl((-.1, -.8, .66), (-.1, .8, .66), .035, .035, "wood_dark", 8); [m.box((-1.4 + k * .215, 0, .94), (.19, 1.2, .035), ("wood", "wood_pale")[k % 2]) for k in range(13)]; m.box((.95, 0, 1.06), (.3, 1.1, .05), "wood_dark")
    m.tube([(-1.5, 0, .88), (.9, 0, .86), (2.2, 0, .98), (3.3, 0, 1.18), (3.9, 0, 1.62), (4.15, 0, 2.25)], .045, "wood_dark", .5, 8); m.tube([(4.15, 0, 2.25), (4.13, .02, 2.42)], .03, "petal_red", .6, 6); m.tube([(3.05, -.85, 1.22), (3.05, -.42, 1.32), (3.05, 0, 1.2), (3.05, .42, 1.32), (3.05, .85, 1.22)], .04, "wood_dark", 1, 7); [m.tube([(3.05, y + .2 * q, 1.28), (3.1, y + .17 * q, .82)], .016, "rope", 1, 5) for y in (-.45, .45) for q in (-1, 1)]
    m.ball((-1.0, .25, 1.05), (.35, .28, .14), "straw", 9, 6)
def stilt_(m, w, r, sh):      # village house on legs, 5.2 x 4.4
    F = 1.9; [m.cyl((x, y, 0), (x, y, F), .09, .09, "wood_dark", 8) for x in (-2.4, -.8, .8, 2.4) for y in (-1.3, .6, 2.5)]; m.box((0, .6, F), (5.3, 4.3, .12), "wood_dark"); m.box((0, 1.3, F + 1.25), (5.0, 2.7, 2.4), w); [m.box((-2.45 + k * .35, -.06, F + 1.25), (.025, .012, 2.4), "wood_dark") for k in range(15)]; [m.box((e * 2.51, -.0 + k * .4, F + 1.25), (.012, .025, 2.4), "wood_dark") for k in range(7) for e in (-1, 1)]
    for x in (-1.55, 1.55): m.box((x, -.08, F + 1.3), (.95, .05, 1.05), "wood_deep"); m.box((x, -.1, F + 1.3), (.8, .04, .9), "window"); [m.box((x + e * .68, -.12, F + 1.3), (.42, .04, 1.0), sh, (0, 0, e * .25)) for e in (-1, 1)]
    m.box((0, -.08, F + 1.0), (.9, .05, 1.9), "wood_deep"); m.box((0, -.1, F + 1.0), (.76, .04, 1.78), sh); [m.cyl((x, -1.45, F), (x, -1.45, F + .8), .03, .03, "wood", 6) for x in (-2.55, -1.9, -1.25, -.6, .6, 1.25, 1.9, 2.55)]; [m.box((e * 1.58, -1.45, F + .8), (2.0, .06, .06), "wood") for e in (-1, 1)]; [m.cyl((x, -1.45, F), (x, -1.45, F + 2.35), .05, .05, "wood_dark", 7) for x in (-2.55, 2.55)]
    for k in range(8): m.box((0, -1.6 - k * .24, F - .12 - k * .23), (1.0, .26, .05), "wood"); 
    [m.cyl((e * .5, -1.5, F), (e * .5, -3.45, .1), .04, .04, "wood_dark", 6) for e in (-1, 1)]
    for a, b in (((-1.9, 2.25), (.6, 4.0)), ((3.1, 2.25), (.6, 4.0))): flat_(m, [(-3.1, a[0], F + a[1] - .05), (3.1, a[0], F + a[1] - .05), (3.0, b[0], F + b[1] - .05), (-3.0, b[0], F + b[1] - .05)], r); [m.cyl((-3.05 + k * .61, a[0], F + a[1]), (-2.97 + k * .594, b[0], F + b[1]), .03, .03, r, 5) for k in range(11)]
    [flat_(m, [(e * 2.52, -.05, F + 2.4), (e * 2.52, 2.65, F + 2.4), (e * 2.52, .9, F + 3.72)], w) for e in (-1, 1)]; m.cyl((-3.1, .6, F + 3.98), (3.1, .6, F + 3.98), .07, .07, "wood_dark", 7)
    m.tube([(-2.3, 1.2, 1.25), (-1.6, 1.2, .72), (-.9, 1.2, 1.25)], .2, "cloth_green", 1, 8); m.box((1.5, .8, .48), (1.7, 1.3, .07), "bamboo"); [m.cyl((1.5 + a * .75, .8 + b * .55, 0), (1.5 + a * .75, .8 + b * .55, .46), .04, .04, "wood_dark", 6) for a in (-1, 1) for b in (-1, 1)]; [m.ball((2.9, -.9 + k * .75, .42), (.33, .33, .42), "clay", 12, 8) for k in range(2)]; [m.cyl((2.9, -.9 + k * .75, .78), (2.9, -.9 + k * .75, .88), .2, .24, "clay", 12) for k in range(2)]
@kind("stilt_red")
def _(m): stilt_(m, "wood", "tile_red", "wood_blue")
@kind("stilt_green")
def _(m): stilt_(m, "wood_green", "tin_grey", "wood_yellow")
@kind("stilt_thatch")
def _(m): stilt_(m, "wood_pale", "thatch", "wood_teal")
@kind("bamboo_clump")
def _(m):
    for k in range(20):
        a = k * 2.4; r = .12 + .05 * k ** .9; x, y = r * math.cos(a), r * math.sin(a); H = 4.6 + 1.9 * R2.random(); b = .5 + 1.5 * R2.random(); P = [(x + b * u * u * math.cos(a), y + b * u * u * math.sin(a), H * u - .5 * b * u ** 3) for u in (0, .25, .5, .75, 1)]; m.tube(P, .045, ("bamboo", "leaf_gold")[k % 3 == 2], .35, 6)
        for q in range(11): u = .35 + .065 * q; i = min(3, int(u * 4)); f = u * 4 - i; p = [P[i][j] + (P[i + 1][j] - P[i][j]) * min(1, f) for j in range(3)]; [flat_(m, [tuple(p), (p[0] + .2 * math.cos(w) - .05 * math.sin(w), p[1] + .2 * math.sin(w) + .05 * math.cos(w), p[2] + .03), (p[0] + .48 * math.cos(w), p[1] + .48 * math.sin(w), p[2] - .2), (p[0] + .2 * math.cos(w) + .05 * math.sin(w), p[1] + .2 * math.sin(w) - .05 * math.cos(w), p[2] + .03)], ("leaf_light", "leaf_m2", "leaf_gold")[(q + k) % 3]) for w in (a + q * 2.2, a + q * 2.2 + 2.5)]
@kind("haystack")
def _(m):
    m.cyl((0, 0, 0), (0, 0, 3.1), .05, .04, "wood_dark", 6); n = 20; Z_ = [(0, 1.15), (.35, 1.38), (.9, 1.3), (1.5, 1.0), (2.1, .62), (2.6, .28), (2.85, .06)]; rg = [[((r + .05 * math.sin(k * 5 + z * 9)) * math.cos(k * 2 * pi / n), (r + .05 * math.sin(k * 5 + z * 9)) * math.sin(k * 2 * pi / n), z) for k in range(n)] for z, r in Z_]; loft(m, rg, "straw"); [m.cyl((1.25 * math.cos(a), 1.25 * math.sin(a), .25 + .1 * (k % 3)), (1.55 * math.cos(a + .08), 1.55 * math.sin(a + .08), .02), .012, .006, "straw", 3) for k, a in enumerate(j * 2 * pi / 46 for j in range(46))]
@kind("anthill")      # red earth hill made by termites
def _(m): [m.cyl((x, y, 0), (x + d, y, h), r, r * .18, "dirt_red", 11) for x, y, h, r, d in ((0, 0, 1.5, .75, .05), (.5, .1, .95, .5, .1), (-.48, .12, 1.05, .52, -.08), (.1, -.4, .7, .5, 0))]
@kind("rail_fence")
def _(m): [m.cyl((x, 0, 0), (x, 0, 1.0 + .06 * math.sin(x * 7)), .05, .045, "wood_dark", 6) for x in (-1.5, 0, 1.5)]; [m.cyl((-1.55, .05, z), (1.55, .05, z + .05), .03, .028, "wood_pale", 6) for z in (.4, .78)]
@kind("far_palm")      # simple shape, only for the tree line far away
def _(m): m.cyl((0, 0, 0), (.3, 0, 9), .2, .15, "trunk", 5); [flat_(m, [(.3, 0, 9), (.3 + 1.1 * math.cos(a - .3), 1.1 * math.sin(a - .3), 9 + 1.1 * e), (.3 + 2.1 * math.cos(a), 2.1 * math.sin(a), 9 + 1.3 * e), (.3 + 1.1 * math.cos(a + .3), 1.1 * math.sin(a + .3), 9 + 1.1 * e)], ("leaf_m2", "leaf_dark")[k % 2]) for k in range(16) for a, e in ((k * .8, 1.1 - .17 * k),)]
@kind("palm_lite")      # sugar palm with few points, for places the camera does not come close to
def _(m):
    m.cyl((0, 0, 0), (.05, 0, 4.6), .26, .19, "trunk_coco", 7); m.cyl((.05, 0, 4.6), (.12, 0, 9.3), .19, .17, "trunk_coco", 7)
    for k in range(34):
        a = k * 2.4; e = 1.25 - 2.3 * (k / 33) ** 1.1; L = 1.0 + .35 * (k % 3) / 2; c_, s_ = math.cos(a), math.sin(a); o = Vector((.12, 0, 9.35)); d = Vector((c_ * math.cos(e), s_ * math.cos(e), math.sin(e))); q = Vector((-s_, c_, 0)); n = d.cross(q); h = o + d * L; col = "palm_dry" if k > 25 else ("leaf_p1", "leaf_p2", "leaf_p3")[k % 3]; m.cyl(tuple(o), tuple(h), .025, .018, "leaf_p2", 3)
        P_ = [h + (d * math.cos(t) + q * math.sin(t)) * (1.02 - .12 * abs(t)) - Vector((0, 0, .16 * abs(t))) for t in (-1.5, -1.1, -.7, -.35, 0, .35, .7, 1.1, 1.5)]; I_ = [h + (d * math.cos(t) + q * math.sin(t)) * .62 for t in (-1.3, -.9, -.52, -.17, .17, .52, .9, 1.3)]; m.add([tuple(h)] + [tuple(v) for z in zip(P_, I_ + [h]) for v in z], [(0, 2 * j + 1, 2 * j + 2) for j in range(8)] + [(0, 2 * j + 2, 2 * j + 3) for j in range(8)], col)
@kind("power_pole")
def _(m): m.cyl((0, 0, 0), (0, 0, 7.6), .13, .09, "concrete", 9); [m.box((0, 0, z), (.09, 1.9 - .5 * k, .1), "wood_dark") for k, z in enumerate((7.3, 6.6))]; [m.cyl((0, y, 7.35), (0, y, 7.52), .05, .035, "cloth_red", 7) for y in (-.85, -.3, .3, .85)]; [m.cyl((0, y, 6.65), (0, y, 6.8), .05, .035, "cloth_red", 7) for y in (-.6, .6)]; torus(m, (.14, 0, 4.6), .22, .02, "black", 14, 5); m.box((.12, 0, 2.4), (.1, .3, .4), "metal")
def shade_(m, c, c2):      # simple roadside stall: bamboo posts, a cloth roof and a table. The goods are at .90
    [m.cyl((x, y, 0), (x, y, 2.45 if y < 0 else 2.1), .04, .035, "bamboo", 6) for x in (-1.5, 1.5) for y in (-.9, .9)]; n = 10; [flat_(m, [(-1.8 + k * .36, -1.25, 2.5 - .05 * math.sin((k + .0) * .314)), (-1.44 + k * .36, -1.25, 2.5 - .05 * math.sin((k + 1) * .314)), (-1.44 + k * .36, 1.15, 2.08 - .1 * math.sin((k + 1) * .314)), (-1.8 + k * .36, 1.15, 2.08 - .1 * math.sin(k * .314))], (c, c2)[k % 2]) for k in range(n)]
    m.box((0, -.1, .87), (2.8, 1.1, .06), "wood_pale"); [m.cyl((a, b, 0), (a, b, .86), .04, .04, "wood_dark", 6) for a in (-1.3, 1.3) for b in (-.55, .35)]; m.box((0, -.64, .6), (2.8, .02, .5), c); m.box((-1.15, .75, .3), (.55, .45, .55), "cloth_red"); m.box((-1.15, .75, .6), (.6, .5, .06), "cloth_white")
@kind("shade_green")
def _(m): shade_(m, "cloth_green", "cloth_green")
@kind("shade_blue")
def _(m): shade_(m, "cloth_blue", "cloth_white")
@kind("shade_orange")
def _(m): shade_(m, "cloth_orange", "gold_cloth")
@kind("gas_stand")      # petrol in glass bottles, as in every village
def _(m): [m.cyl((x, y, 0), (x, y, 1.5 if y > 0 else 1.0), .03, .03, "wood_dark", 5) for x in (-.6, .6) for y in (-.15, .2)]; [m.box((0, .02 + k * .1, .45 + k * .5), (1.35, .3, .04), "wood_pale") for k in range(2)]; [(m.cyl((-.5 + j * .2, .02 + k * .1, .47 + k * .5), (-.5 + j * .2, .02 + k * .1, .68 + k * .5), .055, .055, ("petal_yellow", "petal_red", "leaf_light")[(j + k) % 3], 9), m.cyl((-.5 + j * .2, .02 + k * .1, .68 + k * .5), (-.5 + j * .2, .02 + k * .1, .8 + k * .5), .05, .02, ("petal_yellow", "petal_red", "leaf_light")[(j + k) % 3], 8)) for j in range(6) for k in range(2)]; m.cyl((.95, 0, 0), (.95, 0, .85), .27, .27, "coat_red", 14); m.tube([(.95, 0, .88), (1.0, -.1, 1.25), (.8, -.2, 1.0), (.7, -.25, .5)], .02, "tyre", 1, 5)
@kind("road_shop")      # two floors: shop with folding doors, balcony, tin roof. 5 m wide
def _(m):
    m.box((0, 2.2, 1.6), (5, 4.2, 3.2), "shop_lemon"); m.box((0, 2.2, 4.7), (5, 4.2, 3.0), "wall_mint"); m.box((0, .06, 1.35), (4.3, .1, 2.7), "dark2"); [m.box((-2.0 + k * .28, .02, 1.35), (.25, .05, 2.65), "wood_teal", (0, 0, .5 * (-1) ** k)) for k in (0, 1, 2, 12, 13, 14)]; [m.box((-1.0 + k * .7, .3, .5 + j * .55), (.5, .3, .4), ("petal_red", "petal_yellow", "leaf_light", "petal_blue")[(j + k) % 4]) for k in range(4) for j in range(3)]
    m.box((0, -.55, 3.2), (5.2, 1.3, .14), "wood_dark"); [m.cyl((-2.5 + k * .385, -1.12, 3.25), (-2.5 + k * .385, -1.12, 4.1), .03, .03, "cream", 6) for k in range(14)]; m.box((0, -1.12, 4.12), (5.2, .09, .08), "wood_teal"); [m.box((x, .06, 4.6), (1.0, .06, 2.0), "wood_teal") for x in (-1.5, 0, 1.5)]; [m.box((x, .02, 4.6 + z), (.8, .03, .05), "wood_dark") for x in (-1.5, 0, 1.5) for z in (-.7, -.5, -.3, -.1, .1, .3, .5, .7)]
    flat_(m, [(-2.8, -1.5, 6.1), (2.8, -1.5, 6.1), (2.8, 2.2, 7.6), (-2.8, 2.2, 7.6)], "tin_red"); flat_(m, [(-2.8, 4.7, 6.3), (2.8, 4.7, 6.3), (2.8, 2.2, 7.6), (-2.8, 2.2, 7.6)], "tin_red"); [m.cyl((-2.75 + k * .5, -1.5, 6.13), (-2.75 + k * .5, 2.2, 7.63), .035, .035, "tin_red", 5) for k in range(12)]; flat_(m, [(-2.7, -1.25, 2.95), (2.7, -1.25, 2.95), (2.7, .0, 3.15), (-2.7, 0, 3.15)], "cloth_green"); [flat_(m, [(e * 2.5, .1, 6.2), (e * 2.5, 4.3, 6.2), (e * 2.5, 2.2, 7.5)], "wall_mint") for e in (-1, 1)]
@kind("road_hall")      # big open noodle hall, 11 x 7, with a lotus on the front of the roof
def _(m):
    m.box((0, 3.4, .07), (11.6, 7.6, .14), "tile_sand"); [m.cyl((x, y, .1), (x, y, 3.3), .12, .12, "wood_teal", 8) for x in (-5.3, -1.9, 1.9, 5.3) for y in (0, 3.4, 6.8)]; [m.cyl((x, y, .1), (x, y, .5), .18, .15, "stone", 8) for x in (-5.3, -1.9, 1.9, 5.3) for y in (0, 3.4, 6.8)]; [m.box((0, y, 3.3), (11.2, .16, .2), "wood_teal") for y in (0, 3.4, 6.8)]; [m.box((x, 3.4, 3.35), (.14, 7, .18), "wood_teal") for x in (-5.3, -1.9, 1.9, 5.3)]
    for e in (-1, 1): flat_(m, [(e * 6.5, -1.1, 3.0), (e * 6.5, 7.9, 3.0), (0, 7.9, 5.6), (0, -1.1, 5.6)], "tile_red"); [m.cyl((e * 6.5, -1.1 + k * .75, 3.03), (0, -1.1 + k * .75, 5.63), .045, .045, "tile_red", 5) for k in range(13)]; [m.box((e * (.35 + k * .62), 3.4, 5.36 - k * .248), (.05, 8.6, .08), "wood_pale") for k in range(10)]
    flat_(m, [(-5.9, -.7, 3.22), (5.9, -.7, 3.22), (0, -.7, 5.52)], "wood_pale"); [flat_(m, [(0, -.74, 3.35), (1.9 * math.cos(a - .13), -.74, 3.35 + 1.75 * math.sin(a - .13)), (2.15 * math.cos(a), -.74, 3.35 + 1.95 * math.sin(a)), (1.9 * math.cos(a + .13), -.74, 3.35 + 1.75 * math.sin(a + .13))], ("petal_pink", "petal_white")[k % 2]) for k, a in enumerate(.32 + j * .25 for j in range(11))]; m.cyl((0, -.72, 3.4), (0, -.8, 3.4), .42, .42, "petal_yellow", 16)
    m.box((0, 7.1, 1.6), (11.2, .12, 3.0), "wall_mint"); [m.box((-5.3 + k * .53, 7.02, .8), (.5, .05, 1.5), ("petal_yellow", "wall_mint", "petal_red", "petal_white")[k % 4]) for k in range(21)]; m.box((2.6, 5.9, .62), (4.4, .8, .95), "wood_teal"); m.box((2.6, 5.85, 1.12), (4.6, .95, .07), "wood_pale"); [(m.cyl((1.0 + k * 1.1, 5.85, 1.15), (1.0 + k * 1.1, 5.85, 1.6), .28, .34, ("metal", "clay")[k % 2], 14), m.cyl((1.0 + k * 1.1, 5.85, 1.6), (1.0 + k * 1.1, 5.85, 1.64), .36, .3, "metal", 14)) for k in range(4)]
    for x, y in ((-3.6, 1.7), (3.6, 1.7), (-3.6, 4.6)): m.box((x, y, .82), (1.9, .85, .06), "wood_honey"); [m.cyl((x + a * .85, y + b * .33, .14), (x + a * .85, y + b * .33, .8), .03, .03, "wood_teal", 6) for a in (-1, 1) for b in (-1, 1)]; [(m.cyl((x + a * .55, y + b * .72, .14), (x + a * .55, y + b * .72, .56), .17, .14, "cloth_red", 10)) for a in (-1, 1) for b in (-1, 1)]; [m.cyl((x - .5 + k * .5, y, .85), (x - .5 + k * .5, y, .93), .09, .13, "petal_white", 10) for k in range(3)]; m.cyl((x + .15, y + .2, .85), (x + .15, y + .2, 1.05), .04, .04, "petal_red", 7)
    [(m.cyl((x, .2, 2.9), (x, .2, 3.2), .007, .007, "black", 3), m.ball((x, .2, 2.72), (.17, .17, .2), c, 10, 7)) for x, c in ((-3.6, "lantern_gold"), (0, "lantern_red"), (3.6, "lantern_gold"))]
