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
def blade(m, x, y, h, lean, c, w=.035): a = U(0, 6.3); dx, dy = math.cos(a), math.sin(a); m.add([(x - dy * w, y + dx * w, 0), (x + dy * w, y - dx * w, 0), (x + dx * lean, y + dy * lean, h)], [(0, 1, 2), (2, 1, 0)], c)
for i in range(3):
    @kind(f"tuft{i}")
    def _(m): [blade(m, U(-.16, .16), U(-.16, .16), U(.16, .34), U(.03, .14), PK(["leaf_light", "leaf", "stem"])) for _ in range(13)]
for i, c in enumerate(PET):
    @kind(f"flowers{i}")
    def _(m):
        for _ in range(7): x, y, h = U(-.28, .28), U(-.28, .28), U(.2, .42); m.cyl((x, y, 0), (x, y, h), .012, .01, "stem", 4); bloom(m, x, y, h, c, U(.05, .075)); blade(m, x, y, h * .7, .1, "leaf_light")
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

# ---------- animals ----------
def animal(m, fur, belly, ear):
    m.ball((0, .1, .34), (.15, .3, .15), fur, 10, 7); m.ball((0, -.22, .54), (.16, .15, .15), fur, 10, 7); m.ball((0, -.35, .50), (.07, .07, .055), belly, 7, 5); m.ball((0, -.42, .53), (.025, .02, .02), "black", 6, 4); [m.ball((e * .06, -.345, .585), (.02, .015, .025), "black", 6, 4) for e in (-1, 1)]
    [m.cyl((e * .09, y, .3), (e * .09, y, 0), .045, .04, fur, 7) for e in (-1, 1) for y in (-.08, .28)]; m.tube([(0, .38, .4), (0, .5, .5), (.04, .5, .7)], .035, fur, .6, 6)
    for e in (-1, 1): m.cyl((e * .09, -.2, .64), (e * .11, -.2, .78), .05, .008, fur, 6) if ear else m.ball((e * .15, -.2, .53), (.035, .06, .1), "fur_brown", 7, 5)
for n, a in dict(dog=("fur_cream", "petal_white", False), dog2=("fur_brown", "fur_cream", False), cat=("petal_orange", "petal_white", True), cat2=("fur_grey", "petal_white", True)).items():
    @kind(n)
    def _(m): animal(m, *a)
@kind("ducks")
def _(m): [(m.ball((x, y, .17 * k), (.11 * k, .17 * k, .11 * k), c, 9, 6), m.ball((x, y - .14 * k, .34 * k), (.075 * k,) * 3, c, 8, 6), m.ball((x, y - .23 * k, .33 * k), (.045 * k, .06 * k, .02 * k), "petal_orange", 6, 4), [m.cyl((x + e * .04 * k, y, .08 * k), (x + e * .04 * k, y, 0), .012, .02, "petal_orange", 5) for e in (-1, 1)]) for x, y, k, c in ((0, 0, 1.25, "petal_white"), (.1, .5, .7, "petal_yellow"), (-.1, .82, .7, "petal_yellow"), (.12, 1.12, .7, "petal_yellow"))]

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
@kind("lotuspads")
def _(m): [(m.cyl((x, y, .01), (x, y, .025), s, s, LEAF[k % 3], 12)) for k, (x, y, s) in enumerate([(0, 0, .5), (.8, .3, .38), (-.7, .5, .42), (.2, .9, .33), (-.4, -.7, .36), (.7, -.6, .45)])]; [[m.ball((x + .1 * math.cos(a), y + .1 * math.sin(a), .22), (.07, .07, .15), "petal_pink", 7, 5) for a in [k * 1.05 for k in range(6)]] + [m.ball((x, y, .22), (.07, .07, .08), "petal_yellow", 7, 5)] for x, y in ((.1, .1), (-.6, .55), (.75, -.5))]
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
@kind("vase_lotus")
def _(m):
    m.cyl((0, 0, 0), (0, 0, .3), .09, .13, "gold", 14)
    for k in range(5): a = k * 1.257; r = .13 if k else 0; x, y, z = r * math.cos(a), r * math.sin(a), .62 + .06 * (k % 2); m.cyl((0, 0, .3), (x, y, z), .009, .009, "stem", 4); m.ball((x, y, z + .07), (.055, .055, .1), "tint_pink", 8, 7); [m.ball((x + .045 * math.cos(b), y + .045 * math.sin(b), z + .05), (.035, .035, .07), "tint_pink", 6, 5) for b in ring(1, 0) and (0, 1.57, 3.14, 4.7)]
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
@kind("naga")
def _(m):      # the naga that guards a bridge: five heads like an open fan. Looks to the south (-y)
    m.box((0, .1, .18), (1.05, 1.0, .36), "stone"); m.box((0, .1, .39), (.86, .82, .08), "gold"); m.tube([(0, 1.3, .95), (0, .8, .75), (0, .35, .62), (0, .12, .95), (0, .05, 1.35)], .2, "temple_gold" if "temple_gold" in MATS else "gold", 1.0, 9)
    fan = [(.52 * math.cos(a) * (1 if k % 2 else 1.06), 1.62 + .78 * math.sin(a) * (1 if k % 2 else 1.1)) for k, a in enumerate([-.55 + i * (pi + 1.1) / 10 for i in range(11)])] + [(-.14, .98), (.14, .98)]; fan = fan[:11] + fan[11:]; n = len(fan)
    m.add([(x, .02, z) for x, z in fan] + [(x, .16, z) for x, z in fan], [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], "lacquer")
    for k in range(5):
        a = .25 + k * (pi - .5) / 4; x, z = .40 * math.cos(a), 1.62 + .58 * math.sin(a); s = 1.15 if k == 2 else .95
        m.tube([(0, .0, 1.1), (x * .6, -.06, 1.1 + (z - 1.1) * .6), (x, -.1, z)], .085, "gold", .9, 7); m.ball((x, -.19, z + .02), (.105 * s, .17 * s, .10 * s), "gold", 9, 6); m.ball((x, -.31, z - .01), (.07, .07, .05), "lacquer", 6, 4)
        for e in (-1, 1): m.ball((x + e * .06, -.27, z + .075), (.028, .028, .028), "white", 6, 4); m.ball((x + e * .062, -.293, z + .078), (.014, .012, .014), "black", 5, 3)
        m.cyl((x, -.14, z + .09), (x * 1.18, -.08, z + .3 * s), .05, .004, "gold", 6)
    for k in range(5): m.ball((0, -.12 + .012 * k, .72 + .13 * k), (.14, .07, .06), "ivory", 7, 4)
    [cluster(m, e * .5, -.3, .12, .2, ["petal_yellow", "petal_orange", "petal_white"], 5) for e in (-1, 1)]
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
