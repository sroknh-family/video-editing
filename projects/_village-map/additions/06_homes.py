"""Three homes that show how much money a family has, and two rooms.
    poor_house    palm-leaf walls, grass roof, thin bamboo posts
    middle_house  old wooden house on posts, wide concrete stairs, bamboo blinds (from the user's first photo)
    rich_house    red-wood mansion with gate, fountain, gardens and car port (from the user's second photo)
Run once, after 05_shops_and_rooms.py."""
exec(open(PARTS).read()); R2.seed(61)
for n, c in dict(h_wood="#5f3f2f", h_wood2="#835a42", h_rail="#a8917a", h_wall="#efe6d3", h_dark="#231a1c", h_blind="#d9a861", h_blind2="#b98746", h_cem="#c4b097", h_cem2="#96846d", h_gravel="#d8d4cf", h_white="#f7f4ec", h_tarp="#35d0c4", r_wood="#7d3623", r_wood2="#5c2417", r_wood3="#9a4c2e", r_tile="#d2573a", r_tile2="#b8452e", r_black="#26242b", r_pave="#9a9ca8", r_pave2="#848694", r_mosaic="#c9a48e", r_stone="#a8a39a", r_gold="#e8b84a", p_leaf="#cdae74", p_leaf2="#b08f58", p_pole="#9a7a4f", p_mud="#b98a5f", marble="#f2ece4", marble2="#cbb9a8", velvet="#a81f35").items():
    if n not in MATS: mat(n, c)
for n, c in dict(leaf_m1="#5cab35", leaf_m2="#82c93f", leaf_m3="#3a8331", leaf_m4="#b4dc4e").items():
    if n not in MATS: mat(n, c, two=True)
def quad(m, pts, c): n = len(pts); m.add(pts, [tuple(range(n)), tuple(reversed(range(n)))], c)
def sweep(cx, cy, rx, ry):
    """Takes trees, grass and small things away from the building land."""
    for o in [o for o in bpy.data.objects if o.parent is None and abs(o.matrix_world.translation.x - cx) < rx and abs(o.matrix_world.translation.y - cy) < ry and re.match(r"decor_|tree|palm|bush|banana|big_tree", o.name) and not o.name.startswith("decor_lights")]: bpy.data.objects.remove(o)
TREE, PALM = next(o.data for o in bpy.data.objects if re.match(r"tree", o.name)), next(o.data for o in bpy.data.objects if re.match(r"palm", o.name))

# ---------- plants with real leaves ----------
def leaves(m, c, r, n, size=(.34, .58), cols=("leaf_m1", "leaf_m2", "leaf_m3", "leaf_m4")):
    c = Vector(c)
    for _ in range(n):
        d = Vector((R2.gauss(0, 1), R2.gauss(0, 1), R2.gauss(0, 1))).normalized(); p = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * U(.82, 1.08); L = U(*size); t = (Vector((d.x, d.y, -.55)) + Vector((U(-.5, .5), U(-.5, .5), U(-.3, .3)))).normalized(); s = t.cross(d); s = (s if s.length > .05 else t.orthogonal()).normalized() * L * .2; quad(m, [p, p + t * L * .45 + s, p + t * L, p + t * L * .45 - s], PK(cols))
def mango():
    m = M(); m.tube([(0, 0, 0), (.1, 0, 1.6), (-.05, .1, 3.4), (.2, 0, 5)], .42, "h_wood2", .6, 12); [m.tube([(0, 0, 2.9 + k * .3), (1.3 * math.cos(a), 1.3 * math.sin(a), 4.1 + k * .2), (2.7 * math.cos(a), 2.7 * math.sin(a), 4.8 + k * .2)], .2, "h_wood2", .4, 8) for k, a in enumerate((.4, 1.9, 3.3, 4.7))]
    for k in range(11): a = k * 2.4; r = 2.5 if k < 8 else .9; c = (r * math.cos(a), r * math.sin(a), 5.2 + .35 * (k % 3) + (1.1 if k > 7 else 0)); m.ball(c, (1.25, 1.25, .85), "leaf_m3", 10, 7); leaves(m, c, (1.35, 1.35, .95), 150)
    return m
def shrub(): m = M(); m.ball((0, 0, .42), (.42, .42, .38), "leaf_m3", 9, 6); leaves(m, (0, 0, .48), (.55, .55, .5), 120, (.24, .42)); return m
def tallplant():
    m = M(); m.cyl((0, 0, 0), (0, 0, .34), .2, .28, "clay", 14); m.cyl((0, 0, .33), (0, 0, .36), .24, .24, "soil", 12)
    for k in range(4): a = k * 1.7; x, y, z = .22 * math.cos(a), .22 * math.sin(a), 1.5 + .35 * k; m.tube([(0, 0, .3), (x * .6, y * .6, z * .6), (x, y, z)], .03, "h_wood2", .6, 6); [quad(m, [(x, y, z), (x + .17 * math.cos(b) - .05 * math.sin(b), y + .17 * math.sin(b) + .05 * math.cos(b), z + .1), (x + .46 * math.cos(b), y + .46 * math.sin(b), z + U(-.1, .12)), (x + .17 * math.cos(b) + .05 * math.sin(b), y + .17 * math.sin(b) - .05 * math.cos(b), z + .1)], PK(["leaf_m2", "leaf_m4", "leaf_m1"])) for b in [j * .7 for j in range(9)]]
    return m
def topiary(): m = M(); m.cyl((0, 0, 0), (0, 0, .5), .26, .34, "r_black", 14); m.cyl((0, 0, .5), (0, 0, .9), .05, .05, "h_wood2", 7); m.ball((0, 0, 1.2), (.45, .45, .45), "leaf_m3", 14, 9); leaves(m, (0, 0, 1.2), (.47, .47, .47), 90, (.1, .18)); return m
def hedge():
    m = M(); m.box((0, 0, .2), (1.5, .5, .4), "leaf_m3"); leaves(m, (0, 0, .25), (.78, .32, .28), 60, (.1, .18)); [bloom(m, -.65 + .19 * k, -.33 + .06 * (k % 2), .25 + .14 * (k % 3), PET[(k * 2) % 5], .075) for k in range(8)]; return m
MESH = {}
for n, f in dict(tree_mango=mango, bush_leaf=shrub, pot_tall=tallplant, pot_topiary=topiary, hedge_flower=hedge).items(): o = f().obj("tmp_" + n, "Homes"); MESH[n] = o.data; o.data.name = n; bpy.data.objects.remove(o)
NUM = {}
def stand(n, P, rz=0, k=1, z=0): NUM[n] = NUM.get(n, 0) + 1; me = MESH.get(n) or KIND.get(n); place(me, f"{'decor_' if n not in MESH or n[:3] in ('pot', 'hed') else ''}{n}_{NUM[n] + 500:03d}", "Homes", (P[0], P[1], z), rz, k)

# ---------- 1. the middle family: old wooden house on posts, as in the photo ----------
X0, Y0, rz = 21.5, -93, E; q = Euler((0, 0, rz)).to_matrix(); P = lambda a, b: (X0 + (q @ Vector((a, b, 0))).x, Y0 + (q @ Vector((a, b, 0))).y); sweep(18, -93, 15, 12)
yard("yard_middle", 15.5, -93, 24, 23, "h_gravel"); m = M(); f, zf, ze = -4.5, 2.7, 5.15
m.box((0, .2, .06), (11.6, 9.8, .12), "h_cem")
for x in (-5.2, -2.6, 0, 2.6, 5.2):
    for y in (f + .15, -2.2, 1.2, 4.3): m.box((x, y, .3), (.42, .42, .6), "h_cem2"); m.cyl((x, y, .5), (x, y, zf), .15, .13, "h_wood", 10)
m.box((0, 0, zf - .1), (11, 9.2, .2), "h_wood"); [m.box((0, y, zf - .3), (11.1, .2, .26), "h_wood") for y in (f + .1, -2.2, 1.2, 4.3)]; m.box((0, f - .02, zf - .1), (11.1, .12, .3), "h_wood2"); [m.box((-5.4 + k * .3, 0, zf + .005), (.28, 9, .02), "h_wood2" if k % 2 else "h_wood") for k in range(37)]
m.box((0, 1.1, (zf + ze) / 2), (10.6, 6.5, ze - zf), "h_wall"); [m.box((x, -2.18, (zf + ze) / 2), (.2, .1, ze - zf), "h_wood") for x in (-5.2, -2.6, 0, 2.6, 5.2)]; m.box((0, -2.2, zf + .12), (10.6, .1, .24), "h_wood"); m.box((0, -2.2, ze - .12), (10.6, .12, .3), "h_wood")
for x in (-3.9, -1.3, 1.3, 3.9):
    m.box((x, -2.2, zf + 1.02), (1.25, .1, 2.04), "h_wood"); m.box((x, -2.25, zf + 1.0), (1.0, .06, 1.9), "h_dark"); [m.box((x + e * .78, -2.32, zf + 1.0), (.5, .06, 1.9), "h_wood2") for e in (-1, 1)]; [m.box((x + e * .78, -2.36, zf + .25 + j * .17), (.4, .03, .04), "h_wood") for e in (-1, 1) for j in range(10)]
for x in (-5.35, -2.6, 0, 2.6, 5.35): m.cyl((x, f + .15, zf), (x, f + .15, ze), .1, .1, "h_wood", 10)
def slat(x, y, z, along=True):   # the cut-out boards of the railing
    w = [.05, .095, .035, .10, .035, .095, .05]
    for k in range(6): a, b = w[k], w[k + 1]; z0, z1 = z + k * .115, z + (k + 1) * .115; quad(m, [(x - a, y, z0), (x + a, y, z0), (x + b, y, z1), (x - b, y, z1)] if along else [(x, y - a, z0), (x, y + a, z0), (x, y + b, z1), (x, y - b, z1)], "h_rail")
SX, SW = 1.5, 2.1
for a, b in ((-5.35, SX - SW / 2 - .1), (SX + SW / 2 + .1, 5.35)): m.box(((a + b) / 2, f + .12, zf + .86), (b - a, .13, .09), "h_wood2"); m.box(((a + b) / 2, f + .12, zf + .12), (b - a, .1, .07), "h_wood2"); n = int((b - a) / .215); [slat(a + .1 + (b - a - .2) * i / (n - 1), f + .12, zf + .15) for i in range(n)]
for e in (-1, 1): m.box((e * 5.4, -3.3, zf + .86), (.13, 2.3, .09), "h_wood2"); [slat(e * 5.4, f + .25 + i * .215, zf + .15, False) for i in range(10)]
# hipped tile roof with white ridges and finials
Ex, Ey, rx, zr = 6.5, 5.7, 2.9, 8.5; zb = ze - .1; ym = 0
hip = lambda s, t, ln: (s, t)
def slope(A, B, C, D_, n=7):   # A-B on the eave, D_-C on the ridge, a little hollow like old roofs
    A, B, C, D_ = map(Vector, (A, B, C, D_)); g = lambda u, v: (A.lerp(B, u).lerp(D_.lerp(C, u), v)) - Vector((0, 0, .38 * math.sin(pi * v)))
    for j in range(n):
        v0, v1 = j / n, (j + 1) / n; quad(m, [g(0, v0), g(1, v0), g(1, v1), g(0, v1)], "roof_tile"); L = [g(i / 10, v0) + Vector((0, 0, .03)) for i in range(11)]; m.tube(L, .035, "r_tile2", 1, 5)
slope((-Ex, -Ey, zb), (Ex, -Ey, zb), (rx, 0, zr), (-rx, 0, zr)); slope((Ex, Ey, zb), (-Ex, Ey, zb), (-rx, 0, zr), (rx, 0, zr)); [slope((e * Ex, -e * Ey, zb), (e * Ex, e * Ey, zb), (e * rx, .01, zr), (e * rx, -.01, zr)) for e in (-1, 1)]
for a in (-1, 1):
    for b in (-1, 1): m.tube([(a * Ex, b * Ey, zb + .05), (a * (Ex + rx) / 2, b * Ey / 2, (zb + zr) / 2 - .3), (a * rx, 0, zr + .05)], .1, "h_white", 1, 6)
m.box((0, 0, zr + .08), (rx * 2 + .3, .16, .2), "h_white"); [m.tube([(-rx + k * .29, 0, zr + .15), (-rx + .145 + k * .29, 0, zr + .42), (-rx + .29 + k * .29, 0, zr + .15)], .035, "h_white", 1, 5) for k in range(20)]; [(m.cyl((e * rx, 0, zr + .1), (e * rx, 0, zr + .5), .13, .07, "h_white", 10), m.ball((e * rx, 0, zr + .6), (.12, .12, .16), "h_white", 10, 7), m.cyl((e * rx, 0, zr + .7), (e * rx, 0, zr + 1.2), .045, .01, "h_white", 7)) for e in (-1, 1)]
[m.box((0, e * Ey, zb - .05), (Ex * 2, .1, .2), "h_rail") for e in (-1, 1)]; [m.box((e * Ex, 0, zb - .05), (.1, Ey * 2, .2), "h_rail") for e in (-1, 1)]
m.box((0, 0, ze + .03), (Ex * 2 - .1, Ey * 2 - .1, .06), "h_wood2"); [m.box((-6 + k * .8, 0, ze - .02), (.08, Ey * 2 - .2, .06), "h_wood") for k in range(16)]
# bamboo blinds, half rolled up, one all the way down
def blind(a, b, y, z1, z0): n = int((z1 - z0) / .065); [m.cyl((a, y, z1 - i * .065), (b, y, z1 - i * .065), .036, .036, "h_blind2" if i % 6 == 5 else "h_blind", 5) for i in range(n)]; m.cyl((a - .03, y, z0), (b + .03, y, z0), .12, .12, "h_blind", 12); [m.cyl((x, y - .05, z1), (x, y - .05, z0), .012, .012, "h_wood", 4) for x in (a + .25, b - .25)]
blind(-5.3, -4.35, f - .02, ze, zf - .15); blind(-4.3, -2.65, f - .02, ze, 4.3); blind(-2.55, -.05, f - .02, ze, 4.25); blind(2.95, 5.3, f - .02, ze, 4.5)
quad(m, [(3.2, f - .2, ze + .5), (7.9, f - .6, 4.5), (7.9, 1.5, 4.5), (3.2, 1.5, ze + .9)], "h_tarp"); [m.cyl((7.8, y, 0), (7.8, y, 4.5), .05, .05, "h_wood2", 7) for y in (f - .5, 1.4)]
# the wide concrete stairs
n, run = 11, 3.9; y0 = f - .05
for k in range(n): zt = zf * (n - k) / (n + .0); m.box((SX, y0 - run * (k + .5) / n, zt / 2 - .05), (SW, run / n + .01, zt - .1), "h_cem"); m.box((SX, y0 - run * (k + .5) / n - .02, zt - .06), (SW + .04, run / n + .05, .1), "h_cem2")
for e in (-1, 1):
    x = SX + e * (SW / 2 + .09); a, b = Vector((x, y0, zf + .88)), Vector((x, y0 - run, 1.05)); d = b - a; m.box((a + b) / 2, (.22, d.length + .2, .15), "h_cem", (math.atan2(-d.z, -d.y), 0, 0)); a2, b2 = Vector((x, y0, zf + .02)), Vector((x, y0 - run, .2)); d = b2 - a2; m.box((a2 + b2) / 2, (.24, d.length, .22), "h_cem2", (math.atan2(-d.z, -d.y), 0, 0))
    for i in range(1, 10): p = a2.lerp(b2, i / 10); h = .72; m.cyl(p, p + Vector((0, 0, .1)), .09, .09, "h_cem", 8); m.cyl(p + Vector((0, 0, .1)), p + Vector((0, 0, .32)), .05, .1, "h_cem", 9); m.cyl(p + Vector((0, 0, .32)), p + Vector((0, 0, .6)), .1, .045, "h_cem", 9); m.cyl(p + Vector((0, 0, .6)), p + Vector((0, 0, h)), .08, .08, "h_cem", 8)
    m.box((x, y0 - run - .1, .55), (.4, .4, 1.1), "h_cem2"); m.box((x, y0 - run - .1, 1.13), (.5, .5, .1), "h_cem"); m.box((x, y0 + .05, zf + .5), (.34, .34, 1.0), "h_cem2"); m.tube([(x, y0 - .2, zf - .2), (x, y0 - 1.0, .1)], .14, "h_wood2", 1, 7)
m.box((SX - .3, y0 - run - .9, .07), (5.2, 2.2, .14), "h_cem"); m.box((SX - .3, y0 - run - 2.02, .05), (5.3, .12, .14), "clay")
# spirit shelf at the top of the stairs, the small yellow room below, roof tiles in a pile
x = SX + SW / 2 + .09; m.box((x, y0 + .05, zf + 1.05), (.75, .6, .08), "h_dark"); m.box((x + .1, y0 + .1, zf + 1.28), (.36, .32, .36), "h_wood2"); m.add([(x - .14, y0 - .1, zf + 1.45), (x + .34, y0 - .1, zf + 1.45), (x + .1, y0 - .1, zf + 1.75), (x - .14, y0 + .3, zf + 1.45), (x + .34, y0 + .3, zf + 1.45), (x + .1, y0 + .3, zf + 1.75)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], "leaf_m3"); m.cyl((x - .2, y0 - .05, zf + 1.09), (x - .2, y0 - .05, zf + 1.24), .07, .09, "r_gold", 9); [m.cyl((x - .2 + .03 * k, y0 - .05, zf + 1.2), (x - .2 + .05 * k, y0 - .05, zf + 1.5), .008, .008, "petal_red", 4) for k in (-2, -1, 0, 1, 2)]
m.box((3.4, 3.2, 1.25), (4.2, 2.2, 2.4), "f_yellow" if "f_yellow" in MATS else "cream"); m.box((3.2, 2.07, 1.5), (1.0, .06, 1.1), "r_wood"); m.box((3.2, 2.03, 1.5), (.8, .04, .9), "h_dark"); [m.box((2.85 + i * .17, 2.0, 1.5), (.04, .04, .9), "r_wood3") for i in range(5)]; [m.box((1.4 + i * .28, 2.06, .35), (.2, .05, .28), "r_wood3") for i in range(15)]
[m.box((3.0 + .17 * k, f - .15, .42), (.1, .55, .8), "h_rail", (0, .28, 0)) for k in range(8)]; m.obj("middle_house", "Homes", (X0, Y0, 0), rz); lamp(*P(0, -1), 2.3); lamp(*P(-5.0, -3.9), 4.75); lamp(*P(5.0, -3.9), 4.75)
spot("spot_middle_house", *P(SX - .6, y0 - run - 3.4), .05, rz); spot("spot_middle_house_porch", *P(-3.2, -3.25), zf, rz + pi / 2)
stand("tree_mango", P(-7.4, -9.6), .3, 1.15); stand("tree_mango", P(8.8, -8.4), 2.1, 1.0); stand("tree_mango", P(-8.5, 5), 4, 1.1); stand("tree_mango", P(7.5, 6.5), 1, 1.1)
for a, b, k in ((-1.0, y0 - 1.6, 1.15), (3.3, y0 - 1.3, 1.25), (4.6, y0 - 2.8, 1), (-3.6, y0 - .7, 1)): stand("pot_tall", P(a, b), a, k)
for a, b, k in ((3.2, y0 - 2.9, 1.5), (-.4, y0 - 3.0, 1.1), (-5.6, y0 - 1, 1.5), (-6.6, -2, 1.6), (6.0, y0 - 2, 1.6), (6.4, y0 - 4.2, 1.2), (-4.7, y0 - 2.4, 1.1), (-7, 1.5, 1.6)): stand("bush_leaf", P(a, b), a * 2, k)
for n, a, b, k in (("pot3", .15, y0 - run - .9, 1), ("pot0", 2.9, y0 - run - .9, 1), ("pot1", 3.9, y0 - run - 1.2, 1), ("pot6", -1.1, y0 - run - .7, 1.2), ("pot2", 5, y0 - run - .6, 1), ("rocks", 5.4, y0 - run - 1.7, 1), ("shoes", 1.3, y0 - run - .75, 1), ("hammock", -2.2, -.6, 1), ("firewood", 5, -1, 1), ("jars", -4.4, -3.2, 1)): stand(n, P(a, b), rz, k, .13 if n == "shoes" else 0)
bike = next(o for o in bpy.data.objects if o.name.startswith("motorbike") and o.type == "MESH"); place(bike.data, "motorbike_61", "Movable", (*P(3.9, -2.6), .12), rz + .5)

# ---------- 2. the poor family ----------
X0, Y0 = 15, -70; rz = E; P = lambda a, b: (X0 + (q @ Vector((a, b, 0))).x, Y0 + (q @ Vector((a, b, 0))).y); sweep(13, -70, 8, 7); yard("yard_poor", 12, -70, 15, 12, "p_mud"); m = M(); zf = 1.15; w, d, H = 4.2, 3.6, 1.95
for i, (x, y) in enumerate([(a, b) for a in (-2, 0, 2) for b in (-1.75, 1.75)]): m.tube([(x + U(-.12, .12), y + U(-.1, .1), 0), (x, y, zf), (x + U(-.05, .05), y, zf + H)], .055, "p_pole", 1, 6)
[m.cyl((-2.2, -1.8 + k * .16, zf), (2.2, -1.8 + k * .16, zf), .05, .05, "bamboo" if k % 3 else "p_pole", 6) for k in range(23)]
def woven(a, b, z0, z1, gaps=()):   # palm-leaf panels held by split bamboo
    A, B = Vector((*a, 0)), Vector((*b, 0)); L = (B - A).length; n = int(L / .13); o = (B - A).normalized(); s = Vector((o.y, -o.x, 0))
    for i in range(n):
        if any(g0 < i / n < g1 for g0, g1 in gaps): continue
        p, r = A.lerp(B, i / n), A.lerp(B, (i + 1.15) / n); k = U(-.05, .05); quad(m, [p + Vector((0, 0, z0 + k)) + s * U(0, .03), r + Vector((0, 0, z0 - k)) + s * U(0, .03), r + Vector((0, 0, z1)), p + Vector((0, 0, z1))], "p_leaf" if i % 3 else "p_leaf2")
    for z in (z0 + .35, (z0 + z1) / 2, z1 - .3): m.tube([A + Vector((0, 0, z)) + s * .05, B + Vector((0, 0, z)) + s * .05], .022, "p_pole", 1, 5)
woven((-2, -1.75), (2, -1.75), zf, zf + H, ((.42, .68),)); woven((2, -1.75), (2, 1.75), zf, zf + H); woven((2, 1.75), (-2, 1.75), zf, zf + H); woven((-2, 1.75), (-2, -1.75), zf, zf + H); m.box((.2, -.6, zf + .9), (1.3, .05, 1.8), "h_dark")
z0, z1 = zf + H - .25, zf + H + 1.75
for e in (-1, 1):
    for j in range(7):
        y0_, y1_ = e * (2.5 * (1 - j / 7)), e * (2.5 * (1 - (j + 1.35) / 7)); za, zb = z0 + (z1 - z0) * j / 7, z0 + (z1 - z0) * (j + 1.35) / 7
        for i in range(30): x = -2.7 + i * .18; quad(m, [(x - .02, y0_ + U(-.06, .06), za - U(.02, .16) + .05), (x + .2, y0_ + U(-.06, .06), za - U(.02, .16) + .05), (x + .19, y1_, zb + .05), (x, y1_, zb + .05)], ["straw", "p_leaf", "p_leaf2"][(i * 5 + j * 3) % 3])
m.tube([(-2.75, 0, z1), (0, 0, z1 - .07), (2.75, 0, z1)], .15, "p_leaf2", 1, 7); [quad(m, [(e * 2.3, -2.2, z0), (e * 2.3, 2.2, z0), (e * 2.3, 0, z1)], "p_leaf2") for e in (-1, 1)]
quad(m, [(-2.2, -2.45, z0 + .18), (-.9, -2.5, z0 + .14), (-.95, -1.1, z0 + 1.28), (-2.15, -1.05, z0 + 1.32)], "f_rust" if "f_rust" in MATS else "tin_red"); quad(m, [(.9, -2.52, z0 + .12), (2.3, -2.48, z0 + .2), (2.25, -1.3, z0 + 1.16), (1.0, -1.35, z0 + 1.1)], "blue"); [m.ball((x, y, z), (.13, .1, .08), "stone", 7, 5) for x, y, z in ((-1.9, -2.2, z0 + .45), (1.2, -2.25, z0 + .4), (2.0, -1.5, z0 + 1.05))]
for e in (-1, 1): m.tube([(.2 + e * .3, -1.85, zf + .05), (.2 + e * .36, -3.0, 0)], .045, "p_pole", 1, 6)
[m.cyl((-.16, -1.95 - k * .24, zf - .1 - k * .235), (.56, -1.95 - k * .24, zf - .1 - k * .235), .035, .035, "bamboo", 6) for k in range(5)]; m.tube([(-2.2, -2.4, 2.9), (-3.4, -2.7, 2.45), (-4.6, -2.9, 2.8)], .012, "rope", 1, 4); m.cyl((-4.6, -2.9, 0), (-4.6, -2.9, 2.85), .05, .04, "p_pole", 6); [quad(m, [(-2.7 - i * .5, -2.5 - i * .1, 2.62 - .05 * (i % 2)), (-3.05 - i * .5, -2.57 - i * .1, 2.58), (-3.05 - i * .5, -2.6 - i * .1, 2.58 - h), (-2.7 - i * .5, -2.53 - i * .1, 2.62 - h)], c) for i, (h, c) in enumerate(((.6, "petal_blue"), (.5, "fur_cream"), (.7, "fur_grey")))]
m.obj("poor_house", "Homes", (X0, Y0, 0), rz); lamp(*P(-1.1, -2.3), 2.7); spot("spot_poor_house", *P(.2, -5.3), .05, rz)
for n, a, b, k in (("stove", -2.9, -3.1, 1), ("firewood", 2.9, -2.2, .8), ("buckets", 1.9, -3.1, .9), ("broom", 2.3, -2.0, 1), ("trough", 3.6, -3.6, .8), ("ducks", -3.4, -4.6, .9), ("tuft0", 4.4, -2.5, 1.6), ("tuft1", -4.6, -2.0, 1.6), ("rocks", 3.9, -4.6, 1), ("dog2", 1.7, -3.9, .95)): stand(n, P(a, b), rz + .3, k)
place(PALM, "palm_61", "Homes", (*P(-4.9, 2.5), 0), 1); place(PALM, "palm_62", "Homes", (*P(5, 3), 0), 2)

# ---------- 3. the very rich family ----------
X0, Y0, rz = -33, -95, Wt; q = Euler((0, 0, rz)).to_matrix(); P = lambda a, b: (X0 + (q @ Vector((a, b, 0))).x, Y0 + (q @ Vector((a, b, 0))).y); sweep(-31, -95, 25, 23.5); G = -27
m = M(); m.box((0, -3, .03), (43, 47, .06), "lawn" if "lawn" in MATS else "grass"); m.obj("rich_lawn", "Homes", (X0, Y0, 0), rz)
m = M()                       # paving: a wide drive that goes round the fountain garden
def pave(x0, x1, y0, y1, s=1.0):
    for i in range(round((x1 - x0) / s)):
        for j in range(round((y1 - y0) / s)): m.box((x0 + (i + .5) * s, y0 + (j + .5) * s, .07), (s * .96, s * .96, .06), "r_pave" if (i * 7 + j * 3) % 5 else "r_pave2")
pave(-9, 9, -6, 4); pave(-9, -5, -18, -6); pave(5, 9, -18, -6); pave(-9, 9, G, -18); pave(9, 21, -6, 6); pave(-3, 3, G - 3, G); m.box((0, -3, .1), (17.6, .1, .04), "r_stone")
for r, c in ((2.3, "r_mosaic"), (2.05, "r_pave2"), (1.75, "marble2"), (1.2, "r_mosaic"), (.7, "r_wood3")): m.cyl((0, -2.6, .1), (0, -2.6, .125 + .004 * (2.3 - r)), r, r, c, 40)
[m.ball((1.47 * math.cos(a), -2.6 + 1.47 * math.sin(a), .125), (.16, .16, .015), "r_wood3", 8, 4) for a in [k * pi / 8 for k in range(16)]]; m.obj("rich_drive", "Homes", (X0, Y0, 0), rz)
def gable(m, cx, y0, y1, hw, z, h, mat="roof_tile", front=True, over=.9, back=False):
    """A steep Khmer roof, ridge along y, with a carved front and horns."""
    n = 9; f = lambda t, y: (hw * t, y, z + h * (1 - abs(t)) ** 1.28)
    for e in (-1, 1):
        for j in range(n):
            a, b = e * j / n, e * (j + 1) / n; (xa, _, za), (xb, _, zb) = f(a, 0), f(b, 0); quad(m, [(cx + xa, y0, za), (cx + xb, y0, zb), (cx + xb, y1, zb), (cx + xa, y1, za)], mat); m.tube([(cx + xb, y0, zb + .03), (cx + xb, y1, zb + .03)], .05, "r_tile2", 1, 5)
        for y in ([y0] if front else []) + ([y1] if back else []):
            L = [Vector((cx, y, 0)) + Vector((f(e * j / n, 0)[0], 0, f(e * j / n, 0)[2] + .07)) for j in range(n + 1)]; m.tube(L, .15, "r_wood", 1, 6); m.tube([v + Vector((0, -.1, .14)) for v in L], .05, "r_gold", 1, 5); t = L[-1]; m.tube([t, t + Vector((e * .5, 0, .12)), t + Vector((e * .8, 0, .6))], .13, "r_wood", .3, 6)
    m.tube([(cx, y0, z + h + .08), (cx, y1, z + h + .08)], .14, "r_wood", 1, 7)
    for y in ([y0] if front else []) + ([y1] if back else []): m.tube([(cx, y, z + h), (cx, y - .25, z + h + .7), (cx, y - .1, z + h + 1.3), (cx, y - .45, z + h + 1.8)], .15, "r_wood", .2, 7)
    if front:
        g = y0 + over; quad(m, [(cx - hw * .93, g, z + .05)] + [(cx + hw * .93 * (j / 6 - 1), g, z + (h * .96) * (j / 6) ** 1.28) for j in range(1, 7)] + [(cx + hw * .93 * j / 6, g, z + (h * .96) * (1 - j / 6) ** 1.28) for j in range(1, 6)] + [(cx + hw * .93, g, z + .05)], "r_wood2"); k = int(h / .42)
        for i in range(1, k): zz = z + i * .42; w = hw * .9 * (1 - ((zz - z) / h) ** (1 / 1.28)); m.box((cx, g - .05, zz), (2 * w, .06, .06), "r_wood3")
        m.cyl((cx, g - .02, z + h * .34), (cx, g - .1, z + h * .34), h * .16, h * .16, "r_gold", 24); m.cyl((cx, g - .1, z + h * .34), (cx, g - .13, z + h * .34), h * .125, h * .125, "r_wood3", 24); [m.tube([(cx, g - .14, z + h * .34), (cx + h * .11 * math.cos(a), g - .14, z + h * .34 + h * .11 * math.sin(a))], .035, "r_gold", 1, 5) for a in [j * pi / 4 for j in range(8)]]
def ridge_x(m, x0, x1, cy, hd, z, h, mat="roof_tile"):   # main roof, ridge along x
    n = 9; f = lambda t: (cy + hd * t, z + h * (1 - abs(t)) ** 1.28)
    for e in (-1, 1):
        for j in range(n): (ya, za), (yb, zb) = f(e * j / n), f(e * (j + 1) / n); quad(m, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], mat); m.tube([(x0, yb, zb + .03), (x1, yb, zb + .03)], .05, "r_tile2", 1, 5)
    for x, s in ((x0, -1), (x1, 1)): quad(m, [(x - s * .5, *f(j / 6)) for j in range(-6, 7)], "r_wood2"); [m.tube([(x, *f(e * j / n)) for j in range(n + 1)], .15, "r_wood", 1, 6) for e in (-1, 1)]; m.tube([(x, cy, z + h), (x + s * .3, cy, z + h + .8), (x + s * .1, cy, z + h + 1.4), (x + s * .5, cy, z + h + 2)], .17, "r_wood", .2, 7)
    m.tube([(x0, cy, z + h + .08), (x1, cy, z + h + .08)], .16, "r_wood", 1, 7)
def rail(m, a, b, z, y=None, x=None, h=.95, step=.2, c="r_wood"):
    p = lambda t: (t, y, 0) if y is not None else (x, t, 0); S = (b - a, .14, .1) if y is not None else (.14, b - a, .1); mid = Vector(p((a + b) / 2)); [m.box(mid + Vector((0, 0, zz)), S, c) for zz in (z + h, z + .12)]
    for i in range(int((b - a) / step)): v = Vector(p(a + (i + .5) * step)); m.cyl(v + Vector((0, 0, z + .15)), v + Vector((0, 0, z + .5)), .035, .065, "r_wood3", 6); m.cyl(v + Vector((0, 0, z + .5)), v + Vector((0, 0, z + h)), .065, .035, "r_wood3", 6)
def column(m, x, y, z0, z1, r=.24): m.box((x, y, z0 + .25), (r * 2.9, r * 2.9, .5), "r_stone"); m.cyl((x, y, z0 + .5), (x, y, z1), r, r * .86, "r_wood", 16); [m.cyl((x, y, z), (x, y, z + .12), r * 1.15, r * 1.15, "r_gold", 16) for z in (z0 + .55, z0 + 1.1, z1 - .75)]; m.box((x, y, z1 - .25), (r * 3, r * 3, .5), "r_wood2"); m.box((x, y, z1 - .52), (r * 3.3, r * 3.3, .08), "r_gold")
def door(m, x, y, z, w, h, n=2):
    m.box((x, y, z + h / 2), (w + .35, .14, h + .25), "r_wood2"); k = w / n
    for i in range(n): X = x - w / 2 + k * (i + .5); m.box((X, y - .07, z + h / 2), (k * .94, .08, h), "r_wood3"); m.box((X, y - .12, z + h * .72), (k * .66, .05, h * .4), "window"); [m.box((X + e * k * .17, y - .15, z + h * .72), (.04, .03, h * .4), "r_wood2") for e in (-1, 0, 1)]; m.box((X, y - .12, z + h * .26), (k * .66, .05, h * .3), "r_wood"); m.cyl((X, y - .13, z + h * .26), (X, y - .17, z + h * .26), k * .18, k * .18, "r_gold", 12)
m = M(); z1, z2, z3, yw = 1.2, 4.7, 8.1, 8.0       # ground floor, upper floor, roof edge, front wall
m.box((0, 12.3, z1 / 2), (27, 15, z1), "r_stone"); m.box((0, 12.3, z1 + .02), (27.3, 15.3, .12), "marble2"); [m.box((0, 4.75, .2 + k * .35), (27.05, .06, .05), "r_pave2") for k in range(3)]
m.box((0, 13.5, (z1 + z3) / 2), (25, 11, z3 - z1), "r_wood"); [m.box((0, yw - .06 - .01 * (k % 2), z1 + .1 + k * .28), (25, .05, .04), "r_wood2") for k in range(25)]; m.box((0, 11.4, z2), (26, 13.2, .3), "r_wood2"); m.box((0, 4.85, z2), (26.1, .15, .42), "r_wood3"); m.box((0, 4.76, z2 + .1), (26.1, .05, .07), "r_gold")
for s in (-1, 1):
    for x in (5.2, 8.9, 12.6): column(m, s * x, 5.3, z1, z2 - .15, .2); column(m, s * x, 5.3, z2 + .15, z3, .17)
    rail(m, min(s * 5.3, s * 12.6), max(s * 5.3, s * 12.6), z2 + .15, y=5.2); rail(m, min(s * 5.3, s * 12.6), max(s * 5.3, s * 12.6), z1, y=5.2); rail(m, 5.2, 8, z2 + .15, x=s * 12.7); rail(m, 5.2, 8, z1, x=s * 12.7)
    for x in (7.0, 10.8): door(m, s * x, yw, z1 + .05, 1.9, 2.5, 2); door(m, s * x, yw, z2 + .15, 1.9, 2.4, 2); [m.ball((s * x + e * 1.45, yw - .25, z), (.13, .13, .2), "lantern_gold", 9, 7) for e in (-1, 1) for z in (z1 + 2, z2 + 2)]
    gable(m, s * 9.1, 3.6, 12, 4.6, z3, 3.5); ridge_x(m, min(s * 4, s * 14.6), max(s * 4, s * 14.6), 11.5, 6.6, z3 - .05, 3.4)
    for k in range(3): yy = 3.9; quad(m, [(s * 13.9, yy, z2 - .5), (s * 4.6, yy, z2 - .5), (s * 4.6, 5.3, z2 + .02), (s * 13.9, 5.3, z2 + .02)], "roof_tile") if k == 0 else None
# the high middle part: four tall columns, big front roof, open hall with chandelier
for x in (-4.3, -2.35, 2.35, 4.3): column(m, x, 2.6, z1, 9.0, .33)
m.box((0, 5.2, z1 - .02), (10.4, 7, .2), "marble2"); m.box((0, 5.2, (z1 - .1) / 2), (10.3, 6.9, z1 - .1), "r_stone"); m.box((0, 2.6, 9.1), (10, .5, .5), "r_wood2"); m.box((0, 2.32, 9.1), (10, .05, .1), "r_gold"); m.box((0, 5.5, 9.3), (9.6, 6, .15), "r_wood2"); door(m, 0, yw - .05, z1 + .1, 3.4, 3.1, 4); door(m, 0, yw - .05, z2 + .2, 3.8, 2.9, 4); m.box((0, 6.6, z2), (8.4, 2.6, .28), "r_wood2"); rail(m, -4.2, 4.2, z2 + .15, y=5.4); m.box((0, 5.3, z2), (8.5, .12, .4), "r_wood3")
m.cyl((0, 4.3, 9.2), (0, 4.3, 7.9), .03, .03, "r_gold", 6)
for r, z, n in ((.95, 7.5, 12), (.62, 7.85, 8), (.3, 8.1, 5)): m.tube([(r * math.cos(k * pi / 10), 4.3 + r * math.sin(k * pi / 10), z) for k in range(21)], .035, "r_gold", 1, 5); [(m.cyl((r * math.cos(a), 4.3 + r * math.sin(a), z), (r * math.cos(a), 4.3 + r * math.sin(a), z + .18), .03, .03, "h_white", 6), m.ball((r * math.cos(a), 4.3 + r * math.sin(a), z + .25), (.06, .06, .09), "lamp", 7, 5)) for a in [j * 2 * pi / n for j in range(n)]]
gable(m, 0, 1.2, 14, 6.2, 9.2, 5.0, over=1.1); gable(m, 0, .55, 3, 6.9, 8.75, 3.3, over=.55); ridge_x(m, -8.2, 8.2, 12.5, 7.4, 9.9, 6.0)
# black stairs with red-wood rails
n = 8
for k in range(n): h = z1 * (n - k) / n; m.box((0, 1.7 - .38 * (k + .5), h / 2), (4.2 + .08 * k, .4, h), "r_black"); m.box((0, 1.7 - .38 * (k + .5), h - .01), (4.25 + .08 * k, .42, .04), "r_pave2")
for s in (-1, 1): a, b = Vector((s * 2.35, 1.7, z1 + .9)), Vector((s * 2.6, -1.4, .95)); m.tube([a, b], .09, "r_wood", 1, 7); [m.cyl(a.lerp(b, i / 8) - Vector((0, 0, .85)), a.lerp(b, i / 8), .05, .05, "r_wood3", 7) for i in range(1, 8)]; m.box((s * 2.65, -1.55, .6), (.5, .5, 1.2), "r_wood2"); m.ball((s * 2.65, -1.55, 1.35), (.2, .2, .22), "lantern_gold", 12, 8); m.box((s * 2.65, -1.55, 1.18), (.6, .6, .08), "r_gold")
m.obj("rich_house", "Homes", (X0, Y0, 0), rz); [lamp(*P(a, b), z) for a, b, z in ((0, 4.3, 7.2), (-8, 6.2, 4.2), (8, 6.2, 4.2), (-8, 6.2, 7.6), (8, 6.2, 7.6), (-2.6, -1.6, 1.7), (2.6, -1.6, 1.7))]
# fountain garden
m = M(); cy = -12; m.cyl((0, cy, .05), (0, cy, .5), 3.3, 3.3, "r_stone", 40); m.cyl((0, cy, .5), (0, cy, .58), 3.45, 3.45, "marble2", 40); m.cyl((0, cy, .58), (0, cy, .6), 3.05, 3.05, "r_wood2", 40); m.cyl((0, cy, .5), (0, cy, 1.15), .35, .28, "r_black", 16); m.cyl((0, cy, 1.1), (0, cy, 1.32), .4, 1.15, "r_black", 28); m.cyl((0, cy, 1.3), (0, cy, 1.95), .2, .16, "r_black", 14); m.cyl((0, cy, 1.9), (0, cy, 2.08), .2, .62, "r_black", 22); m.cyl((0, cy, 2.05), (0, cy, 2.5), .1, .06, "r_black", 10); m.ball((0, cy, 2.56), (.14, .14, .18), "r_gold", 10, 7)
for a in [k * pi / 7 for k in range(14)]: m.tube([(.55 * math.cos(a), cy + .55 * math.sin(a), 2.06), (.95 * math.cos(a), cy + .95 * math.sin(a), 1.9), (1.12 * math.cos(a), cy + 1.12 * math.sin(a), 1.34)], .03, "f_sky" if "f_sky" in MATS else "glass", 1, 5); m.tube([(1.1 * math.cos(a), cy + 1.1 * math.sin(a), 1.32), (1.6 * math.cos(a), cy + 1.6 * math.sin(a), 1.2), (1.95 * math.cos(a), cy + 1.95 * math.sin(a), .62)], .035, "f_sky" if "f_sky" in MATS else "glass", 1, 5)
m.obj("rich_fountain", "Homes", (X0, Y0, 0), rz); w = M(); w.cyl((0, cy, .6), (0, cy, .63), 3.0, 3.0, "water", 40); w.obj("rich_fountain_water", "Homes", (X0, Y0, 0), rz); [stand("lotuspads", P(a, b), 0, .7, .63) for a, b in ((-1.9, cy - 1), (1.9, cy + .8))]
for k in range(22):
    a = k * 2 * pi / 22; x, y = 4.5 * math.cos(a), cy + 5.2 * math.sin(a)
    if abs(x) < 1.1 and y < cy: continue
    stand("hedge_flower", P(x, y), rz + a + pi / 2, .95)
for a, b in ((-3.6, cy + 3.6), (3.6, cy + 3.6), (-3.6, cy - 3.6), (3.6, cy - 3.6)): stand("bush_leaf", P(a, b), a, 1.4)
# garden lamps, pots, trees, rocks, small pond
m = M(); m.cyl((0, 0, 0), (0, 0, .3), .16, .1, "r_black", 10); m.cyl((0, 0, .3), (0, 0, 2.5), .045, .04, "r_black", 8); m.cyl((0, 0, 2.45), (0, 0, 2.55), .2, .2, "r_black", 10); m.cyl((0, 0, 2.55), (0, 0, 2.9), .13, .18, "lamp", 8); m.cyl((0, 0, 2.9), (0, 0, 3.1), .24, .03, "r_black", 10); L = [(-4.8, -19), (4.8, -19), (-9.6, -12), (9.6, -12), (-9.6, -4), (9.6, -18), (-9.6, -21), (-4.6, -5.2), (4.6, -5.2)]; me = m.obj("decor_gardenlamp_001", "Homes", (*P(*L[0]), 0)).data; [place(me, f"decor_gardenlamp_{i + 2:03d}", "Homes", (*P(*c), 0), 0) for i, c in enumerate(L[1:])]; [lamp(*P(*c), 2.7) for c in L]
for a, b in ((-3.6, -1.2), (3.6, -1.2), (-3.5, 1), (3.5, 1), (-6, 3.2), (6, 3.2), (-9, 3.2), (9, 3.2), (-12, 3.2), (12, 3.2)): stand("pot_topiary", P(a, b), 0, 1)
for s in (-1, 1):
    for x in (6.2, 7.9, 10, 11.7): stand("pot_tall", P(s * x, 5.9), x, .62, z2 + .2); stand("pot_tall", P(s * x, 5.9), x, .7, z1 + .05)
    for x in (1.2, 3.2): stand("pot_tall", P(s * x, 5.9), x, .6, z2 + .2)
for a, b, k in ((-13, -13, 1), (-17.5, -19, .9), (-16, -4, 1), (13, -20, 1), (17, -12, 1), (-19.5, 8, 1.2), (19.5, 15, 1.2), (-18.5, 17, 1.2), (19, -22, .8)): stand("tree_mango", P(a, b), a, k)
for i, (a, b) in enumerate(((-20, -10), (20, -6), (-12, -23), (12, -10), (-15.5, 20), (16, 20), (-20, -24), (20, -17))): place(PALM, f"palm_{70 + i}", "Homes", (*P(a, b), 0), i)
for k in range(13): stand("hedge_flower", P(-10, -25.5 + k * 1.75), rz + pi / 2, 1.05); k < 10 and stand("hedge_flower", P(10, -25.5 + k * 1.75), rz - pi / 2, 1.05)
for k in range(8): stand("hedge_flower", P(-20 + k * 1.5, 3.6), rz, 1)
[stand(PK(["bush_leaf", "rocks", "flowers0", "flowers1", "flowers4"]), P(U(-20.5, -11), U(-25, 2)), U(0, 6), U(1, 1.6)) for _ in range(40)]; [stand(PK(["bush_leaf", "rocks", "flowers2", "flowers3", "flowers5"]), P(U(11, 20.5), U(-25, -8)), U(0, 6), U(1, 1.6)) for _ in range(28)]
w = M(); w.cyl((-15, -9, .07), (-15, -9, .1), 2.6, 2.6, "water", 26); w.obj("rich_pond_water", "Homes", (X0, Y0, 0), rz); [stand("rocks", P(-15 + 2.8 * math.cos(a), -9 + 2.8 * math.sin(a)), a, 1.3) for a in [k * .48 for k in range(13)]]; stand("lotuspads", P(-15, -9), 0, 1.1, .1)
# car port with two cars
m = M(); [column(m, x, y, 0, 3.5, .18) for x in (13.2, 20.6) for y in (-3, 4)]; gable(m, 16.9, -4.2, 5.2, 4.9, 3.45, 2.5); m.box((16.9, 4.6, 1.7), (8, .2, 3.4), "r_wood2"); m.obj("rich_carport", "Homes", (X0, Y0, 0), rz)
def car(c):
    m = M(); m.box((0, 0, .72), (1.85, 4.5, .62), c); m.box((0, -1.5, .98), (1.75, 1.3, .2), c); m.box((0, .45, 1.32), (1.6, 2.7, .66), "r_black"); m.box((0, .5, 1.68), (1.5, 2.3, .1), c); [(m.cyl((e * .8, y, .38), (e * .98, y, .38), .38, .38, "rubber" if "rubber" in MATS else "black", 18), m.cyl((e * .97, y, .38), (e * 1.0, y, .38), .22, .22, "metal", 12)) for e in (-1, 1) for y in (-1.4, 1.4)]; m.box((0, -2.27, .72), (1.1, .06, .3), "metal"); [m.box((e * .7, -2.27, .84), (.36, .06, .16), "lamp") for e in (-1, 1)]; m.box((0, -2.3, .42), (1.8, .1, .16), "r_black"); return m
[car(c).obj(f"car_{8 + i}1", "Movable", (*P(15 + i * 3.8, .6), .1), rz) for i, c in enumerate(("r_black", "h_white"))]
# the wall and the great gate
m = M()
for s in (-1, 1):
    m.box((s * 12.6, G, .55), (17.8, .5, 1.1), "r_stone"); [m.box((s * (4.1 + i * .6) + s * .15 * (j % 2), G - .26, .2 + j * .34), (.54, .05, .28), "r_pave" if (i + j) % 3 else "r_pave2") for i in range(29) for j in range(3)]; m.box((s * 12.6, G, 1.16), (17.8, .62, .12), "marble2"); m.box((s * 12.6, G, 1.8), (17.8, .12, 1.1), "r_wood2"); [m.box((s * (4.1 + i * .3), G - .08, 1.8), (.06, .05, 1.0), "r_wood3") for i in range(58)]; m.box((s * 12.6, G, 2.4), (17.8, .3, .14), "r_wood"); [(m.box((s * x, G, 1.45), (.7, .7, 2.9), "r_wood"), m.box((s * x, G, 2.95), (.85, .85, .1), "r_gold"), m.ball((s * x, G, 3.2), (.17, .17, .24), "lantern_gold", 10, 7), m.box((s * x, G, .5), (.82, .82, 1.0), "r_stone")) for x in (7.6, 12.1, 16.6, 21.2)]; m.box((s * 21.6, -3, 1.1), (.4, 48, 2.2), "h_white"); m.box((s * 21.6, -3, 2.25), (.6, 48, .14), "r_tile")
    m.box((s * 3.35, G, 2.2), (.95, .95, 4.4), "r_wood"); m.box((s * 3.35, G, .5), (1.1, 1.1, 1.0), "r_stone"); [m.box((s * 3.35, G, z), (1.05, 1.05, .1), "r_gold") for z in (1.15, 3.9)]; m.box((s * 3.35, G - .6, 2.9), (.24, .2, .5), "r_black"); m.box((s * 3.35, G - .64, 2.9), (.18, .2, .38), "lamp")
    X = s * 1.42; m.box((X, G, 1.85), (2.75, .16, 3.5), "r_wood2"); m.box((X, G - .09, 1.85), (2.5, .05, 3.25), "r_wood3"); [m.box((X - 1.05 + i * .3, G - .13, 1.5), (.07, .04, 2.2), "r_wood") for i in range(8)]; m.cyl((X, G - .1, 2.95), (X, G - .15, 2.95), .42, .42, "r_gold", 20); m.cyl((X, G - .15, 2.95), (X, G - .18, 2.95), .32, .32, "r_wood2", 20); m.tube([(s * .25, G - .22, 1.45), (s * .25, G - .34, 1.7), (s * .25, G - .22, 1.95)], .04, "r_gold", 1, 6); [m.tube([(X - 1.15, G - .15, z), (X - .5, G - .15, z + dz), (X, G - .15, z), (X + .5, G - .15, z - dz), (X + 1.15, G - .15, z)], .03, "r_gold", 1, 5) for z, dz in ((.55, .15), (2.45, -.1))]
m.box((0, G, 4.15), (7.8, .6, .4), "r_wood2"); m.box((0, G - .31, 4.15), (7.8, .04, .08), "r_gold"); ridge_x(m, -5, 5, G, 1.9, 4.3, 1.7); m.obj("rich_wall", "Homes", (X0, Y0, 0), rz); [lamp(*P(s * 3.35, G - 1), 2.9) for s in (-1, 1)]
for s in (-1, 1): [stand("hedge_flower", P(s * (4.8 + k * 1.55), G - .95), rz, 1.05) for k in range(11)]; [stand("bush_leaf", P(s * (5.4 + k * 3.1), G - .7), k, 1) for k in range(5)]
spot("spot_rich_gate", *P(0, G - 4.4), .05, rz); spot("spot_rich_house", *P(0, -18), .1, rz); spot("spot_rich_steps", *P(0, -3.4), .13, rz)

# ---------- rooms: rich hall and poor hut ----------
def lamp_(x, y, z): lamp(x, y, z)
x, Y = 8 * 40, 400; m = M(); w, d, H = 11, 8, 5.6; m.box((0, -2, -.1), (w + 4, d + 6, .2), "marble"); [m.box((-5.5 + i * .9, -4.4 + j * .9, .004), (.44, .44, .008), "marble2", (0, 0, pi / 4)) for i in range(13) for j in range(10)]; m.box((0, d / 2 + .1, H / 2), (w + .4, .2, H), "r_wood"); [m.box((s * (w / 2 + .1), 0, H / 2), (.2, d, H), "r_wood") for s in (-1, 1)]
for s in (-1, 1): [(m.cyl((s * X, yy, 0), (s * X, yy, H), .24, .22, "r_wood2", 18), m.cyl((s * X, yy, 0), (s * X, yy, .5), .34, .3, "r_gold", 18), m.cyl((s * X, yy, H - .6), (s * X, yy, H - .2), .26, .38, "r_gold", 18)) for X, yy in ((2.5, 3.5), (4.6, 3.3), (4.6, .2))]
for k in range(9): m.box((0, 3.9 - .0 - .27 * k, (1.62 - .18 * k) / 2), (3.0, .28, 1.62 - .18 * k), "marble2"); m.box((0, 3.9 - .27 * k - .01, 1.63 - .18 * k), (1.7, .3, .02), "velvet"); m.box((0, 3.76 - .27 * k - .01, 1.54 - .18 * k), (1.7, .02, .18), "velvet")
for s in (-1, 1): a, b = Vector((s * 1.6, 3.9, 2.45)), Vector((s * 1.6, 1.6, 1.0)); m.tube([a, b], .07, "r_gold", 1, 7); [m.cyl(a.lerp(b, i / 7) - Vector((0, 0, .8)), a.lerp(b, i / 7), .04, .04, "r_wood3", 7) for i in range(8)]; m.box((s * 1.6, 1.45, .6), (.34, .34, 1.2), "r_wood2"); m.ball((s * 1.6, 1.45, 1.35), (.17, .17, .19), "lantern_gold", 12, 8)
m.cyl((0, 3.98, 3.3), (0, 3.9, 3.3), 1.05, 1.05, "r_gold", 36); m.cyl((0, 3.9, 3.3), (0, 3.86, 3.3), .9, .9, "r_wood2", 36); [m.ball((.55 * math.cos(a), 3.84, 3.3 + .55 * math.sin(a)), (.24, .04, .13), "r_gold", 10, 6) for a in [k * pi / 4 for k in range(8)]]; m.ball((0, 3.84, 3.3), (.25, .05, .25), "r_gold", 14, 8)
for s in (-1, 1):
    m.box((s * 2.1, 3.94, 3.0), (.9, .06, 2.4), "window"); [quad(m, [(s * 2.1 + e * .62, 3.86, 4.4), (s * 2.1 + e * .12, 3.86, 4.4), (s * 2.1 + e * .5, 3.84, 2.6), (s * 2.1 + e * .62, 3.84, 1.2)], "velvet") for e in (-1, 1)]; m.box((s * 2.1, 3.84, 4.45), (1.5, .12, .22), "r_gold")
    X = s * 2.75; m.box((X, .9, .38), (.9, 2.2, .3), "velvet"); m.box((X + s * .42, .9, .8), (.2, 2.3, .9), "velvet"); m.tube([(X + s * .45, -.3, 1.25), (X + s * .45, .3, 1.42), (X + s * .45, .9, 1.55), (X + s * .45, 1.5, 1.42), (X + s * .45, 2.1, 1.25)], .07, "r_gold", 1, 7); [m.box((X, yy, .62), (.95, .16, .42), "r_gold") for yy in (-.25, 2.05)]; [m.cyl((X + a, b, 0), (X + a, b, .25), .06, .05, "r_gold", 8) for a in (-.35, .35) for b in (-.1, 1.9)]
m.box((0, d / 2 - .05, H - .25), (w, .12, .3), "r_gold"); m.obj("walls_rich", "Rooms", (x, Y, 0)); c = M(); c.box((0, 0, H + .1), (w + .4, d + .4, .2), "r_wood2"); [c.box((X, 0, H - .05), (.24, d, .2), "r_wood3") for X in (-4, -2, 0, 2, 4)]; [c.box((0, yy, H - .05), (w, .24, .2), "r_wood3") for yy in (-2, 0, 2)]
c.cyl((0, 1.0, H), (0, 1.0, 4.6), .03, .03, "r_gold", 6)
for r, z, n in ((.95, 3.95, 14), (.62, 4.3, 9), (.3, 4.55, 5)): c.tube([(r * math.cos(k * pi / 10), 1.0 + r * math.sin(k * pi / 10), z) for k in range(21)], .035, "r_gold", 1, 5); [(c.cyl((r * math.cos(a), 1.0 + r * math.sin(a), z), (r * math.cos(a), 1.0 + r * math.sin(a), z + .15), .025, .025, "h_white", 6), c.ball((r * math.cos(a), 1.0 + r * math.sin(a), z + .21), (.045, .045, .075), "lamp", 7, 5), c.ball((r * math.cos(a), 1.0 + r * math.sin(a), z - .12), (.035, .035, .08), "glass", 6, 5)) for a in [j * 2 * pi / n for j in range(n)]]
c.obj("ceiling_rich", "Rooms", (x, Y, 0)); spot("spot_room_rich", x, Y - 1.2, 0); lamp(x, Y + .6, 3.6); [hang("pot_topiary" if 0 else "pot3", x + s * 1.95, Y + 2.9, 0, 0, 1.3) for s in (-1, 1)]; hang("rug1", x, Y - 1.3, .01)
x = 9 * 40; m = M(); w, d, H = 5, 4, 2.5; [m.box((-3.4 + k * .2, -1.6, -.05), (.18, 8, .1), "p_pole" if k % 3 else "h_blind2") for k in range(35)]
woven((w / 2, d / 2), (-w / 2, d / 2), 0, H + .2, ((.18, .36),)); woven((w / 2, -d / 2), (w / 2, d / 2), 0, H + .2); woven((-w / 2, d / 2), (-w / 2, -d / 2), 0, H + .2); m.box((0, 2.3, 1.3), (w + 1, .1, 2.9), "p_leaf2"); m.box((1.15, d / 2 + .1, 1.5), (.85, .1, .8), "window"); [m.cyl((.75 + k * .2, d / 2, 1.1), (.75 + k * .2, d / 2, 1.9), .022, .022, "p_pole", 5) for k in range(5)]
quad(m, [(.3, 1.9, 2.0), (-.25, 1.88, 1.95), (-.2, 1.86, 1.2), (.28, 1.87, 1.25)], "petal_blue"); m.box((-1.5, 1.2, .02), (1.7, 1.3, .03), "straw"); [m.box((-2.2 + k * .35, 1.2, .037), (.1, 1.3, .005), "petal_red") for k in range(5)]; m.ball((-2.0, 1.5, .13), (.28, .18, .11), "fur_cream", 10, 6); [quad(m, [(-2.4, yy, .05), (-.6, yy, .05), (-1.2, 1.2, 2.3), (-1.8, 1.2, 2.3)], "glass") for yy in ()]
m.cyl((1.9, 1.3, 0), (1.9, 1.3, .25), .14, .18, "clay", 12); m.ball((1.9, 1.3, .4), (.22, .22, .15), "black", 12, 7); m.tube([(-2.4, 1.8, 2.0), (-1.4, 1.75, 1.85), (-.4, 1.8, 2.0)], .012, "rope", 1, 4); [quad(m, [(-2.1 + k * .5, 1.78, 1.9), (-1.75 + k * .5, 1.78, 1.87), (-1.77 + k * .5, 1.77, 1.35), (-2.08 + k * .5, 1.77, 1.38)], c) for k, c in enumerate(("fur_grey", "petal_red", "fur_cream"))]; m.obj("walls_poor", "Rooms", (x, Y, 0))
c = M()
for j in range(13):
    for i in range(28): X = -2.8 + i * .2; yy = 2.3 - j * .62; zz = H + .3 + .24 * j; quad(c, [(X, yy, zz - U(.05, .2)), (X + .22, yy, zz - U(.05, .2)), (X + .22, yy - .8, zz + .2), (X, yy - .8, zz + .2)], ["straw", "p_leaf", "p_leaf2"][(i * 5 + j * 3) % 3])
c.box((0, 2.3, H + .5), (6, .1, 1.4), "p_leaf2"); [c.tube([(X, 2.1, H + .2), (X, -5, H + 2.9)], .05, "p_pole", 1, 6) for X in (-2, -.7, .7, 2)]; c.tube([(-2.6, 1.4, H + .25), (2.6, 1.4, H + .25)], .06, "p_pole", 1, 6); c.obj("ceiling_poor", "Rooms", (x, Y, 0)); spot("spot_room_poor", x, Y - .4, 0); lamp(x, Y, 2.45); hang("calendar", x - .55, Y + 1.85, 1.75)
save_list(); print("HOMES", NUM)
