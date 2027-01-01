"""Mountain nature, north of the village: peaks, pine forest, waterfall with a pool, stream, lake, hanging bridge,
camp, farm terraces, a viewpoint and a small mountain hut. Seen far away from the village too. Run once, after 06_homes.py."""
import bmesh
from mathutils import noise
exec(open(PARTS).read()); R2.seed(77)
for n, c in dict(lagoon="#3fb3c6", lagoon_hi="#a5e6ea", rock="#9b8f85", rock_hi="#bcb3a9", rock_dark="#776c68", rock_moss="#84985f", grass_hi="#8fbf58", grass_deep="#5f9d48", leaf_pine="#2f7a4c", leaf_pine2="#3f9158", leaf_pine3="#57a765", leaf_moss="#8fbf4a", tent_a="#ff8a3d", tent_b="#ffd257", log="#8a5b3c", log_end="#e0b884", fire_a="#ffb52e", fire_b="#ff5a2a", terrace_a="#a8d24e", terrace_b="#e6c94f", mush="#f0503c").items():
    if n not in MATS: mat(n, c, two=n.startswith(("leaf", "tent")), glow=1 if n.startswith("fire") else 0)
def quad(m, pts, c): n = len(pts); m.add(pts, [tuple(range(n)), tuple(reversed(range(n)))], c)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a)))); mixx = lambda a, b, t: a + (b - a) * t
# ---------- make room: take the old round hills in the north away ----------
h = bpy.data.objects["hills"]; bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); seen = set(); kill = []
for v in bm.verts:
    if v.index in seen: continue
    st, isl = [v], []; seen.add(v.index)
    while st: a = st.pop(); isl.append(a); [(seen.add(b.index), st.append(b)) for b in (e.other_vert(a) for e in a.link_edges) if b.index not in seen]
    c = sum((a.co for a in isl), Vector()) / len(isl)
    if c.y > 60 and -185 < c.x < 62: kill += isl
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(h.data); bm.free()
# ---------- the shape of the land ----------
PEAKS = [(-72, 268, 100, 88), (-118, 292, 74, 70), (-18, 300, 78, 68), (-150, 250, 52, 55), (18, 262, 46, 48), (-20, 214, 33, 36), (-112, 222, 30, 40), (-45, 232, 48, 44), (-90, 240, 58, 46)]
POOL, LAKE = (-55, 173, 4.18, 12.6), (-106, 126, .5, 15.5)
PADS = [(-55, 173, 4.7, 15, 21), (-55, 203, 28.0, 10, 15), (-20, 211, 30, 8.5, 15), (-62, 126, .9, 9, 20), (-18, 137, 1.6, 9, 20), (-95, 168, 6, 9, 17), (-106, 126, .9, 19, 27), (-88, 195, 15, 10.5, 18), (-58.3, 149, 5.1, 2.6, 8), (-77.7, 149, 5.1, 2.6, 8)]
# Water only runs down: spring high in the rock, small cascade, waterfall, pool, stream, lake, and out to the west. z falls at every point.
SPRING = [(-70, 221, 41), (-65, 214, 35), (-60, 207, 30.4), (-56, 199, 27.8), (-55, 188.8, 27.4)]; STREAM = [(-62, 163.5, 4.12), (-66, 156, 3.4), (-68, 149, 2.7), (-72, 141, 1.9), (-80, 136, 1.3), (-93, 131, .5)]; OUTLET = [(-119, 122, .48), (-136, 117, .38), (-160, 115, .3), (-181, 114, .2)]
TRAIL = [(-3, 108), (-10, 122), (-18, 137), (-34, 142), (-47, 146), (-58.5, 149)]; TRAIL_B = [(-77.5, 149), (-88, 155), (-95, 166), (-91, 178), (-86.5, 189)]; TRAIL_C = [(-34, 142), (-48, 133), (-62, 126)]; TRAIL2 = [(-18, 137), (-6, 158), (-12, 178), (-4, 196), (-20, 209)]; TRAILS = [TRAIL, TRAIL_B, TRAIL_C, TRAIL2]
def near(P, x, y):
    best = (9e9, 0)
    for a, b in zip(P, P[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy))); d = math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)
        if d < best[0]: best = (d, mixx(a[2], b[2], t) if len(a) > 2 else 0)
    return best
def land(x, y):
    e = ss(108, 150, y) * ss(-180, -150, x) * (1 - ss(18, 40, x) * (1 - ss(165, 200, y))); z = 2.2 * e + 3 * ss(130, 190, y) * e; rid = 0
    for px, py, ht, r in PEAKS:
        d = math.hypot(x - px, y - py) / r
        if d < 1: z = max(z, z * .35 + ht * (1 - d) ** 1.25 + 0) if ht * (1 - d) ** 1.25 > z * .65 else z; rid = max(rid, 1 - d)
    n1 = noise.fractal(Vector((x * .035, y * .035, 3.1)), 1, 2.1, 5); n2 = 1 - abs(noise.noise(Vector((x * .06, y * .06, 9)))) * 2; z += e * (n1 * (1.6 + 15 * rid) + n2 * 11 * rid * (.3 + rid))
    z = z * max(e, ss(108, 114, y) * .2) - .08 * (1 - e)
    for px, py, pz, a, b in PADS: z = mixx(pz, z, ss(a, b, math.hypot(x - px, y - py)))
    for px, py, pz, R_ in (POOL, LAKE): d = math.hypot(x - px, y - py); z = mixx(pz - 1.5, z, ss(R_ - 2.6, R_ + .9, d)) if d < R_ + .9 else z
    if 183 < y < 215: w = 1 - ss(10, 16, abs(x + 55)); z = mixx(z, mixx(min(z, 4.7), max(z, 28), ss(185.6, 188.4, y)), w if y < 200 else 0)
    for P in (SPRING, STREAM, OUTLET):      # the bed is lower than the water, the banks are always higher
        d, zz = near(P, x, y)
        if d < 7.5 and not (P is SPRING and y < 188.2): z = mixx(zz - .6, mixx(max(z, zz + .45), z, ss(4.4, 7.5, d)), ss(1.5, 4.2, d))
    return z - .10 * (1 - ss(.6, 1.6, min(near(T_, x, y)[0] for T_ in TRAILS)))
X0, X1, Y0, Y1, st = -182, 76, 106, 352, 2.15; NX, NY = int((X1 - X0) / st), int((Y1 - Y0) / st); GZ = {}
for i in range(NX + 1):
    for j in range(NY + 1): x, y = X0 + i * st, Y0 + j * st; GZ[i, j] = (x + (U(-.5, .5) if land(x, y) > 9 else 0), y + (U(-.5, .5) if land(x, y) > 9 else 0), land(x, y) - 9 * (ss(325, 350, y)))
faces = {}; SL = {}
for i in range(NX):
    for j in range(NY): A, B, C, D_ = (Vector(GZ[k]) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))); SL[i, j] = (C - A).cross(D_ - B).normalized().z
for i in range(NX):
    for j in range(NY):
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; A, B, C, D_ = (Vector(GZ[k]) for k in q); Q_ = [SL[i + a, j + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if (i + a, j + b) in SL]; nz = sum(Q_) / len(Q_); c = (A + B + C + D_) / 4
        if max(A.z, B.z, C.z, D_.z) < -.02: continue
        d = min(near(T_, c.x, c.y)[0] for T_ in TRAILS); k = noise.noise(Vector((c.x * .08, c.y * .08, 1)))
        mt = "rock_hi" if c.z > 62 + 8 * k else ("rock_dark" if k > .35 else "rock") if nz < .66 + .0016 * c.z else "rock_moss" if nz < .74 else "grass_deep" if c.z > 9 and k > -.1 else "grass_hi" if k > .15 else "grass"
        for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])): faces.setdefault(mt, []).append(f)
from mathutils.bvhtree import BVHTree
keys = list(GZ); NUMB = {k: i for i, k in enumerate(keys)}; TREE_ = BVHTree.FromPolygons([GZ[k] for k in keys], [tuple(NUMB[k] for k in f) for F_ in faces.values() for f in F_]); tiles_ = {}
for mt, F_ in faces.items(): [tiles_.setdefault((f[0][0] // 12, f[0][1] // 12), {}).setdefault(mt, []).append(f) for f in F_]
for (a, b), part_ in tiles_.items():
    m = M()
    for mt, F_ in part_.items(): ix = {}; [ix.setdefault(k, len(ix)) for f in F_ for k in f]; m.add([GZ[k] for k in ix], [tuple(ix[k] for k in f) for f in F_], mt)
    m.obj(f"mountain_land_{a}_{b}", "Ground")
def H(x, y): p = TREE_.ray_cast(Vector((x, y, 300)), Vector((0, 0, -1)))[0]; return max(p.z if p else 0, 0)
m = M()
for P in TRAILS:   # the path lies on the land like a ribbon with a soft, uneven edge
    V_ = [Vector((*p, 0)) for p in P]; L = []
    for i in range(len(V_) - 1):
        p0, p1, p2, p3 = V_[max(0, i - 1)], V_[i], V_[i + 1], V_[min(len(V_) - 1, i + 2)]; n = int((p2 - p1).length / .7)
        for k in range(n): t = k / n; L.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    vs, fs = [], []
    for i, p in enumerate(L):
        d = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]).normalized(); s = Vector((d.y, -d.x, 0)); w0 = 1.55 + .35 * noise.noise(p * .5); w1 = 1.55 + .35 * noise.noise(p * .5 + Vector((9, 9, 0)))
        for e in (-w0, -w0 * .5, 0, w1 * .5, w1): q = p + s * e; vs.append((q.x, q.y, H(q.x, q.y) + (.07 if abs(e) < 1 else .03)))
        if i: fs += [((i - 1) * 5 + a, (i - 1) * 5 + a + 1, i * 5 + a + 1, i * 5 + a) for a in range(4)]
    m.add(vs, fs, "dirt")
m.obj("mountain_path", "Ground")
# ---------- water ----------
def ribbon(name, P, half, mat_, n=14, tau=None):
    """A strip of water. Its second coordinate is the way the water runs, in metres (or in seconds of falling), so the picture can move with the real speed."""
    V_ = [Vector(p) for p in P]; L = []
    for i in range(len(V_) - 1):
        p0, p1, p2, p3 = V_[max(0, i - 1)], V_[i], V_[i + 1], V_[min(len(V_) - 1, i + 2)]
        for k in range(n + (i == len(V_) - 2)): t = k / n; q = .5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3); q.z = mixx(p1.z, p2.z, t); L.append(q)
    vs, fs, uv, run = [], [], [], 0; K = 6
    for i, p in enumerate(L):
        d = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]); d.z = 0; d.normalize(); s_ = Vector((d.y, -d.x, 0)); run += (p - L[i - 1]).length if i else 0
        for k in range(K + 1): u = k / K; h_ = half(i / (len(L) - 1)) if callable(half) else half; vs.append(tuple(p + s_ * (u * 2 - 1) * h_)); uv.append((u, run))
        if i: fs += [((i - 1) * (K + 1) + k, i * (K + 1) + k, i * (K + 1) + k + 1, (i - 1) * (K + 1) + k + 1) for k in range(K)]
    sheet(name, vs, fs, uv, mat_)
def sheet(name, vs, fs, uv, mat_):
    m = M(); m.add(vs, fs, mat_); o = m.obj(name, "Ground"); L_ = o.data.uv_layers.new(name="flow") if not o.data.uv_layers else o.data.uv_layers[0]; from_ = [min(range(len(vs)), key=lambda i: (Vector(vs[i]) - q.co).length_squared) for q in o.data.vertices]
    for l in o.data.loops: L_.data[l.index].uv = uv[from_[l.vertex_index]]
for n_, c_ in dict(water_pool="#1f8fa0", water_lake="#1f8fa0", water_flow="#2a9db0", water_fall="#dff4fa").items():
    if n_ not in MATS: mat(n_, c_, two=True)
w = M(); w.cyl((POOL[0], POOL[1], 4.1), (POOL[0], POOL[1], POOL[2]), POOL[3], POOL[3], "water_pool", 48); w.obj("mountain_pool", "Ground"); w = M(); w.cyl((LAKE[0], LAKE[1], .4), (LAKE[0], LAKE[1], LAKE[2]), LAKE[3], LAKE[3], "water_lake", 48); w.obj("mountain_lake", "Ground")
ribbon("mountain_spring", SPRING, lambda t: 2.0 + 1.2 * t, "water_flow"); ribbon("mountain_stream", STREAM, 3.3, "water_flow"); ribbon("mountain_outlet", OUTLET, 3.2, "water_flow")
# the waterfall is a real throw: out with 2.6 m/s, down with 9.8 m/s2. Three sheets that start with a little different speed.
for q_, (v0, half0, off) in enumerate(((2.3, 2.9, 0), (2.65, 2.75, .9), (3.0, 2.3, 2.1))):
    vs, fs, uv = [], [], []; h0 = 27.42; T_ = math.sqrt((h0 - 4.0) / 4.9); N_, K = 26, 12
    for i in range(N_ + 1):
        ta = T_ * i / N_
        for k in range(K + 1): u = k / K; hw = half0 * (1 + .10 * i / N_); vs.append((-55 + (u * 2 - 1) * hw, 188.9 - v0 * ta - .25 * math.cos((u * 2 - 1) * 1.5), h0 - 4.9 * ta * ta)); uv.append((u + off, ta))
        if i: fs += [((i - 1) * (K + 1) + k, i * (K + 1) + k, i * (K + 1) + k + 1, (i - 1) * (K + 1) + k + 1) for k in range(K)]
    sheet(f"mountain_fall_{q_}", vs, fs, uv, "water_fall")
bpy.context.view_layer.update()
# ---------- new parts, all reusable ----------
def boulder(m, x, y, z, r, c="rock", sq=.75):
    n, k = 9, 6; off = U(0, 99); vs = []
    for j in range(k + 1):
        for i in range(n): a, b = 2 * pi * i / n, pi * j / k; d = Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))); q = r * (.82 + .42 * noise.noise(d * 1.4 + Vector((off, 0, 0)))); vs.append((x + d.x * q, y + d.y * q, z + d.z * q * sq))
    m.add(vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)], c)
def cone(m, z0, z1, r, c, n=9):
    o = U(0, 6); P = [(r * (1 if i % 2 else .78) * math.cos(o + 2 * pi * i / (2 * n)), r * (1 if i % 2 else .78) * math.sin(o + 2 * pi * i / (2 * n)), z0 - (.16 * r if i % 2 else 0)) for i in range(2 * n)]; m.add(P + [(0, 0, z1), (0, 0, z0 + .2 * (z1 - z0))], [(i, (i + 1) % (2 * n), 2 * n) for i in range(2 * n)] + [((i + 1) % (2 * n), i, 2 * n + 1) for i in range(2 * n)], c)
for k_, (s_, cs) in enumerate(((1, ("leaf_pine", "leaf_pine2", "leaf_pine3")), (1.25, ("leaf_pine2", "leaf_pine", "leaf_pine2")))):
    @kind(f"pine{k_}")
    def _(m, s=s_, cs=cs): m.cyl((0, 0, -.5), (0, 0, 1.5 * s), .2 * s, .15 * s, "trunk", 7); [cone(m, (1.0 + .95 * j) * s, (2.7 + .95 * j) * s, (1.5 - .3 * j) * s, cs[j % 3]) for j in range(4)]
def leaves_(m, c, r, col):
    for _ in range(14): d = Vector((R2.gauss(0, 1), R2.gauss(0, 1), R2.gauss(0, 1))).normalized(); p = Vector(c) + d * r * .95; s = d.orthogonal().normalized(); t = d.cross(s); quad(m, [p, p + d * .2 + s * .12, p + d * .38, p + d * .2 - s * .12], col)
@kind("foresttree")
def _(m): m.tube([(0, 0, -.5), (.08, 0, 1.3), (0, .05, 2.6)], .2, "trunk", .6, 7); [(m.ball((x, y, z), (r, r, r * .85), c, 9, 6), leaves_(m, (x, y, z), r, c)) for x, y, z, r, c in ((.6, 0, 3.0, 1.1, "leaf_a"), (-.5, .5, 3.1, 1.05, "leaf_b"), (-.2, -.6, 3.2, 1.0, "leaf_c"), (.05, .05, 3.9, .95, "leaf_b"))]
@kind("boulder0")
def _(m): boulder(m, 0, 0, .35, .8); boulder(m, .85, .2, .2, .45, "rock_dark"); m.ball((0, -.1, .88), (.45, .4, .09), "leaf_moss", 9, 5)
@kind("boulder1")
def _(m): boulder(m, 0, 0, .8, 1.5, "rock", .95); boulder(m, -1.3, -.3, .35, .7, "rock_hi"); m.ball((.1, 0, 2.0), (.7, .6, .12), "leaf_moss", 9, 5)
@kind("fern")
def _(m):
    for k in range(9): a = k * .7; r = U(.5, .75); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * .11; p = [d * r * t + Vector((0, 0, .5 * math.sin(pi * (.15 + .75 * t)))) for t in (.05, .4, .75, 1)]; quad(m, [p[0], p[1] + s, p[2] + s * .8, p[3], p[2] - s * .8, p[1] - s], PK(["leaf_light", "leaf", "leaf_pine3"]))
@kind("log")
def _(m): m.cyl((-.9, 0, .24), (.9, 0, .24), .24, .22, "log", 12); [(m.cyl((e * .9, 0, .24), (e * .92, 0, .24), .2, .2, "log_end", 12), m.cyl((e * .92, 0, .24), (e * .93, 0, .24), .1, .1, "log", 10)) for e in (-1, 1)]; m.ball((.3, 0, .46), (.3, .18, .05), "leaf_moss", 8, 4)
@kind("mushrooms")
def _(m): [(m.cyl((x, y, 0), (x, y, h_), .035, .03, "petal_white", 7), m.ball((x, y, h_), (r, r, r * .7), "mush", 10, 6), [m.ball((x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), h_ + r * .5), (.02,) * 3, "petal_white", 5, 4) for a in (0, 2, 4)]) for x, y, h_, r in ((0, 0, .22, .13), (.18, .05, .15, .1), (-.12, .1, .12, .08))]
@kind("campfire")
def _(m): [m.ball((.42 * math.cos(a), .42 * math.sin(a), .07), (.12, .1, .09), "rock", 7, 5) for a in [k * pi / 4.5 for k in range(9)]]; [m.cyl((.3 * math.cos(a), .3 * math.sin(a), .05), (-.05 * math.cos(a), -.05 * math.sin(a), .36), .05, .05, "log", 7) for a in (0, 1.3, 2.6, 3.9, 5.2)]; [m.tube([(x, y, .12), (x * 1.3, y, .12 + h_ * .5), (x * .3, y, .12 + h_)], r, c, .05, 7) for x, y, h_, r, c in ((0, 0, .7, .17, "fire_a"), (.12, .05, .5, .12, "fire_b"), (-.12, .03, .46, .12, "fire_b"))]
@kind("tent")
def _(m):
    for e in (-1, 1): [quad(m, [(e * 1.2 * (1 - j / 4), -1.2, 1.6 * j / 4), (e * 1.2 * (1 - j / 4), 1.3, 1.6 * j / 4), (e * 1.2 * (1 - (j + 1) / 4), 1.3, 1.6 * (j + 1) / 4), (e * 1.2 * (1 - (j + 1) / 4), -1.2, 1.6 * (j + 1) / 4)], "tent_a" if j % 2 else "tent_b") for j in range(4)]; quad(m, [(e * 1.2, -1.2, 0), (e * .45, -1.35, 0), (0, -1.2, 1.6)], "tent_a")
    quad(m, [(-1.2, 1.3, 0), (1.2, 1.3, 0), (0, 1.3, 1.6)], "tent_a"); m.box((0, 0, .03), (2.2, 2.4, .05), "petal_blue"); m.tube([(0, -1.25, 1.62), (0, 1.35, 1.62)], .03, "log", 1, 6)
@kind("trailsign")
def _(m): m.cyl((0, 0, 0), (0, 0, 1.9), .07, .06, "log", 8); [(m.box((e * .2, -.07, z), (.95, .06, .26), "wood_pale", (0, e * .05, 0)), m.add([(e * .68, -.1, z + .13), (e * .68, -.1, z - .13), (e * .86, -.1, z), (e * .68, -.04, z + .13), (e * .68, -.04, z - .13), (e * .86, -.04, z)], [(0, 1, 2), (2, 1, 0), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], "wood_pale")) for e, z in ((1, 1.6), (-1, 1.25))]; m.add([(.0, -.12, 1.54), (.12, -.12, 1.54), (.06, -.12, 1.68)], [(0, 1, 2), (2, 1, 0)], "leaf_pine")
@kind("bamboos")
def _(m):
    for k in range(9): x, y = U(-.6, .6), U(-.4, .4); h_ = U(3.6, 5.2); b = U(-.5, .5); m.tube([(x, y, 0), (x + b * .2, y, h_ * .5), (x + b, y, h_)], .05, "bamboo", .6, 6); [quad(m, [(x + b * t, y, h_ * t), (x + b * t + .22 * math.cos(a), y + .22 * math.sin(a), h_ * t + .02), (x + b * t + .55 * math.cos(a), y + .55 * math.sin(a), h_ * t - .18), (x + b * t + .2 * math.cos(a + .3), y + .2 * math.sin(a + .3), h_ * t - .05)], PK(["leaf_light", "leaf_b"])) for t in (.6, .72, .84, .95) for a in (U(0, 2), U(2, 4), U(4, 6))]
CNT = {}
def grow(n, x, y, k=1, rz=None, dz=0): CNT[n] = CNT.get(n, 0) + 1; place(KIND[n], f"decor_{n}_{CNT[n] + 2000}", "Nature" if "Nature" in B_COLL else "Decor", (x, y, H(x, y) - .06 + dz), U(0, 6.28) if rz is None else rz, k)
B_COLL = COLL
# ---------- forest ----------
SPOTS = [(-62, 126, 9), (-18, 137, 6.5), (-55, 173, 17.5), (-55, 150, 5), (-95, 168, 8), (-20, 211, 9), (-106, 126, 17), (-88, 196, 7), (-68, 149, 12), (-106, 149, 10), (-87, 191, 9), (-57, 133, 6), (-68, 139, 6)]; open_ = lambda x, y, r=1.2: all(math.hypot(x - a, y - b) > c for a, b, c in SPOTS) and min(near(W_, x, y)[0] for W_ in (SPRING, STREAM, OUTLET)) > 3.4 and min(near(T_, x, y)[0] for T_ in TRAILS) > 1.9 + r and not (-64 < x < -46 and 108 < y < 215) and not (abs(x + 62) < 5 and y < 126)
T = 0
for _ in range(9000):
    x, y = U(-172, 34), U(113, 285)
    if T > 560: break
    z = H(x, y); g = math.hypot(H(x + 1.5, y) - H(x - 1.5, y), H(x, y + 1.5) - H(x, y - 1.5)) / 3
    if z < .5 or z > 58 or g > .95 or not open_(x, y) or noise.noise(Vector((x * .05, y * .05, 4))) < -.22 or any((x - a) ** 2 + (y - b) ** 2 < 5.3 for a, b, _ in USED[-400:]): continue
    grow("foresttree" if z < 9 and R2.random() < .6 else PK(["pine0", "pine1"]), x, y, U(.8, 1.35) * (1 if z < 30 else .8)); USED.append((x, y, 1)); T += 1
for _ in range(5000):
    x, y = U(-130, 8), U(112, 215); z = H(x, y)
    if CNT.get("fern", 0) > 190: break
    if z > .4 and math.hypot(H(x + 1, y) - H(x - 1, y), H(x, y + 1) - H(x, y - 1)) < 1.3 and min(near(T_, x, y)[0] for T_ in TRAILS) > 1.9 and min(near(W_, x, y)[0] for W_ in (SPRING, STREAM, OUTLET)) > 2.6 and math.hypot(x + 55, y - 173) > 14.5 and math.hypot(x + 106, y - 126) > 17.2 and all(math.hypot(x - a, y - b) > 2.6 for a, b, _ in SPOTS): grow(PK(["fern", "fern", "fern", "flowers0", "flowers1", "flowers2", "flowers4", "mushrooms", "boulder0", "tuft0", "tuft1"]), x, y, U(.8, 1.5))
# ---------- waterfall: cliff stones left and right ----------
m = M()
for s in (-1, 1):
    for c_, (off, r0) in enumerate(((4.7, 1.75), (7.3, 2.2), (10.2, 2.0))):      # stones stand on stones, big ones at the bottom
        z = 3.2; top = (27.2, 25, 15)[c_]
        while z < top: r_ = r0 * (1.25 - .35 * z / 28) * U(.9, 1.12); boulder(m, -55 + s * (off + U(-.25, .25)), 187.5 + U(-.25, .25) - .8 * (1 - z / 28), z + r_ * .55, r_, PK(["rock", "rock", "rock_dark", "rock_hi", "rock_moss"]), .95); z += r_ * 1.15
    for k in range(5): boulder(m, -55 + s * (4.9 + .5 * k), 185.2 - k * .5, 3.9 + .1 * k, U(.9, 1.5), PK(["rock", "rock_dark"]))
for k in range(34):
    a = k * 2 * pi / 34; x, y = POOL[0] + 12.9 * math.cos(a), POOL[1] + 12.9 * math.sin(a)
    if y < 184 and near(STREAM, x, y)[0] > 3.6 and not (abs(x + 55) < 3.4 and y < 165): boulder(m, x, y, H(x, y) + .05, U(.45, .95), PK(["rock", "rock_hi", "rock_dark"]))
for k in range(30): i = R2.randrange(len(STREAM) - 1); a = Vector(STREAM[i]).lerp(Vector(STREAM[i + 1]), R2.random()); (lambda X, Y_: boulder(m, X, Y_, H(X, Y_) + .05, U(.3, .7), PK(["rock", "rock_hi"])))(a.x + PK([-1, 1]) * U(2.9, 3.6), a.y + U(-1, 1))
m.obj("mountain_rocks", "Ground")
# ---------- hanging bridge over the stream, in front of the waterfall ----------
m = M(); A, B_ = Vector((-77, 149, 5.2)), Vector((-59, 149, 5.2)); pt = lambda t, s=0, u=0: A.lerp(B_, t) + Vector((0, s, u - 1.0 * math.sin(pi * t)))
[m.box(pt((k + .5) / 48), (.33, 1.5, .07), PK(["wood_pale", "log", "wood_pale"]), (0, math.atan(1.0 * pi / 18 * math.cos(pi * (k + .5) / 48)), 0)) for k in range(48)]
for s in (-.78, .78): m.tube([pt(k / 20, s, 1.0) for k in range(21)], .045, "rope", 1, 6); m.tube([pt(k / 20, s, .5) for k in range(21)], .03, "rope", 1, 5); [m.cyl(pt(k / 24, s, 0), pt(k / 24, s, 1.0), .018, .018, "rope", 4) for k in range(1, 24)]; [m.cyl(P - Vector((0, 0, 1.6)) + Vector((0, s, 0)), P + Vector((0, s, 1.35)), .14, .12, "log", 9) for P in (A, B_)]
for P, e in ((A, -1), (B_, 1)): m.box(P + Vector((e * .7, 0, -.1)), (1.5, 1.9, .2), 'log')
m.obj("mountain_bridge", "Ground")
# ---------- viewpoint deck, looking down on the village ----------
m = M(); zt = 30.15; m.box((-20, 206, zt - .08), (9, 6, .16), "wood_pale"); [m.box((-24.4 + k * .4, 206, zt + .01), (.36, 6, .03), "log" if k % 4 == 0 else "wood_pale") for k in range(23)]; [m.cyl((x, y, zt - 9), (x, y, zt), .16, .16, "log", 8) for x in (-24, -20, -16) for y in (203.3, 206)]
[m.cyl((x, 203.1, zt), (x, 203.1, zt + 1.0), .06, .06, "log", 7) for x in [-24.4 + 1.1 * k for k in range(9)]]; [m.tube([(-24.4, 203.1, zt + z), (-15.6, 203.1, zt + z)], .05, "log", 1, 6) for z in (.5, 1.0)]; [m.tube([(x, 203.1, zt + 1.0), (x, 208.8, zt + 1.0)], .05, "log", 1, 6) for x in (-24.4, -15.6)]; [m.cyl((x, y, zt), (x, y, zt + 1.0), .06, .06, "log", 7) for x in (-24.4, -15.6) for y in (204.6, 206.2, 207.8)]
m.obj("mountain_deck", "Ground")
# ---------- hut of a mountain family, terraces ----------
old = set(bpy.data.objects); house("mountain_hut", -88, 197, 0, "wood", "thatch", 5.2, 5, 1.1, stuff=0); bpy.context.view_layer.update()
for o in set(bpy.data.objects) - old:
    if o.parent is None: o.location.z += H(-88, 195)
m = M()
for t in range(6):
    for k in range(20): a0, a1 = pi * (1.12 + .76 * k / 20), pi * (1.12 + .76 * (k + 1) / 20); r0, r1 = 5 + 2.3 * t, 7.3 + 2.3 * t; z = 8.6 - 1.05 * t; c = (-118, 176); P = lambda r, a, z: (c[0] + r * math.cos(a) * 1.3, c[1] + r * math.sin(a), z); quad(m, [P(r0, a0, z), P(r0, a1, z), P(r1, a1, z), P(r1, a0, z)], "terrace_a" if t % 2 else "terrace_b"); quad(m, [P(r1, a0, z), P(r1, a1, z), P(r1, a1, z - 3.2), P(r1, a0, z - 3.2)], "soil")
m.obj("mountain_terraces", "Ground")
# ---------- things and people spots ----------
for n, x, y, k, r in (("tent", -98.2, 171.2, 1.15, .35), ("tent", -92.4, 171.8, 1.05, -.4), ("campfire", -95.2, 168.9, 1.1, 0), ("log", -97.2, 168.6, 1, 1.3), ("log", -93.2, 168.9, 1, -1.2), ("trailsign", -14.8, 137.6, 1, .1), ("trailsign", -58.4, 126.4, 1, .1), ("boulder1", -67, 128.6, 1, 0), ("boulder1", -11.5, 141, 1, 1), ("bamboos", -23.4, 139.6, 1, 0), ("bamboos", -25.2, 141.5, 1.1, 1), ("log", -21.8, 138.6, 1, .3), ("boulder1", -41.5, 165, 1.1, 2), ("mushrooms", -19.9, 138.9, 1.5, 0), ("fern", -16, 139.1, 1.3, 0), ("fern", -20.8, 139.9, 1.2, 0)): grow(n, x, y, k, r)
lamp(-92.6, 170.5, H(-92.6, 170.5) + 1.75); spot("spot_mountain_foot", -62, 125, H(-62, 125), 0); spot("spot_forest", -18, 136.5, H(-18, 136.5), 0); spot("spot_waterfall", -55, 157.6, H(-55, 157.6), 0); spot("spot_hanging_bridge", -68, 149, pt(.5).z + .05, -.36); spot("spot_camp", -95.2, 166.4, H(-95, 166.4), 0); spot("spot_viewpoint", -20, 205.2, zt + .03, N); spot("spot_lake", -106, 109.6 if 0 else 143.2, H(-106, 143.2), N)
for s in [o for o in bpy.data.objects if o.name.startswith("spot_") and o.location.y > 105]: print("SPOT", s.name, [round(v, 1) for v in s.matrix_world.translation])
m = M(); [m.box((-104.6, 141.2 - .36 * k, .95), (1.7, .32, .07), PK(["wood_pale", "log"])) for k in range(17)]; [m.cyl((-104.6 + a, y, -.5), (-104.6 + a, y, 1.0), .09, .09, "log", 7) for a in (-.75, .75) for y in (140.9, 138, 135.4)]; m.obj("mountain_pier", "Ground")
for k, (x, y) in enumerate(((-112, 133), (-98, 131), (-110, 120), (-100, 119), (-95.5, 125))): place(next(o.data for o in bpy.data.objects if o.name.startswith("decor_lotuspads")), f"decor_lotuspads_{2100 + k}", "Decor", (x, y, .56), k, 1.1)
boat = next(o for o in bpy.data.objects if re.match(r"boat_\d+$", o.name)); boat.type == "MESH" and place(boat.data, "boat_61", "Movable", (-108.5, 134.5, .5), .9)
keep_ = [o.location for o in bpy.data.objects if o.name.startswith("spot_") and o.location.y > 100]
for o in [o for o in bpy.data.objects if re.match(r"decor_(flowers|tuft|fern|mushrooms|boulder0).*_2\d\d\d$", o.name) and any((o.location - k).length < 4.6 for k in keep_)]: bpy.data.objects.remove(o)
save_list(); print("MOUNTAINS", T, CNT)
