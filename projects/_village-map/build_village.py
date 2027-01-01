"""Builds the Khmer village map from nothing: village.blend, then village.glb.

  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python build_village.py

It stops if village.blend exists, so nobody's hand-made changes are lost. To add things later,
use add_to_village.py. Units are metres. +y is north, +x is east (the river side).
"""
import re
import bpy, math, os, sys, random
import numpy as np
from mathutils import Matrix, Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND, GLB = os.path.join(HERE, "village.blend"), os.path.join(HERE, "assets", "village.glb")
R = random.Random(11)
NP = np.random.default_rng(5)
pi = math.pi

# ---------- painted surfaces ----------
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def noise(n, blur):                       # soft blotches that repeat without a seam
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    a = np.fft.ifft2(np.fft.fft2(NP.normal(size=(n, n))) * np.exp(-f * blur * blur * 20)).real
    return (a - a.min()) / (a.max() - a.min())
def flat(n, c): return np.ones((n, n, 3)) * rgb(c)
def planks(c, k=6, n=384):
    a = flat(n, c); w = n // k
    for i in range(k):
        a[:, i * w:(i + 1) * w] *= NP.uniform(.88, 1.08)
        for _ in range(5):
            x = i * w + NP.integers(8, w - 8); y = NP.integers(0, n - 90); a[y:y + NP.integers(30, 90), x:x + 2] *= .8
        a[:, i * w:i * w + 4] *= .38
    return a
def scales(c, k=6, n=384):
    a = flat(n, c) * .5; s = n / k; Y, X = np.mgrid[0:n, 0:n]
    for r in range(-1, k + 2):            # upper tiles lie over lower tiles
        for q in range(-1, k + 1):
            cx, cy = (q + .5 + (r % 2) * .5) * s, r * s
            d = np.hypot(X - cx, Y - cy); body = ((d < s * .5) & (Y <= cy)) | ((abs(X - cx) < s * .5) & (Y > cy) & (Y < cy + s))
            edge = body & (((d > s * .42) & (Y <= cy)) | ((abs(X - cx) > s * .44) & (Y > cy)))
            a[body] = rgb(c) * (.92 + .16 * (((q % k) * 7 + (r % k) * 5) % 5) / 4); a[edge] = rgb(c) * .45
    return a
def tin(c, n=256):
    x = np.arange(n) / n; a = flat(n, c) * (.86 + .16 * np.sin(x * 2 * pi * 8))[None, :, None]
    a[(np.arange(n) % 128) < 4] *= .6; return a * (.92 + .12 * noise(n, 8))[..., None]
def thatch(c, n=384):
    a = flat(n, c); streak = np.repeat(NP.uniform(.72, 1.12, (6, n)), n // 6, 0); a *= streak[..., None]
    y = np.arange(n) % 64; a[y < 8] *= .55; return a
def grass(c, n=512):
    a = flat(n, c) * (.88 + .22 * noise(n, 14))[..., None]
    for _ in range(420):
        x, y, h = NP.integers(4, n - 6), NP.integers(4, n - 22), NP.integers(7, 17); a[y:y + h, x:x + 3] *= NP.choice([.8, 1.17])
    return a
def dirt(c, n=512):
    a = flat(n, c) * (.9 + .18 * noise(n, 12))[..., None]; Y, X = np.mgrid[0:n, 0:n]
    for _ in range(90):
        x, y, r = NP.integers(10, n - 10), NP.integers(10, n - 10), NP.uniform(2, 6); a[((X - x) / 1.5) ** 2 + (Y - y) ** 2 < r * r] *= NP.choice([.78, 1.14])
    return a
def water(c, n=512):
    a = flat(n, c); v = noise(n, 9); b = abs(v - .5); a[b < .012] = np.minimum(1, rgb(c) * 1.45 + .08); a *= (.94 + .12 * v)[..., None]; return a
def tiles(c, k=5, n=320):
    a = flat(n, c); s = n // k
    for i in range(k):
        for j in range(k): a[i * s:(i + 1) * s, j * s:(j + 1) * s] *= NP.uniform(.92, 1.06)
        a[i * s:i * s + 3] *= .6; a[:, i * s:i * s + 3] *= .6
    return a
def gold_leaf(n=256):
    a = flat(n, "#8c2230"); Y, X = np.mgrid[0:n, 0:n]; g = rgb("#f3b63f"); s = n // 2
    for i in range(2):
        for j in range(2):
            cx, cy = (i + .5) * s, (j + .5) * s
            for m in (-1, 1): a[(abs(np.hypot(X - cx - m * s * .21, Y - cy + s * .08) - s * .19) < s * .05)] = g
            a[(abs(X - cx) * 2.6 + abs(Y - cy - s * .26) < s * .17)] = rgb("#ffd36b")
    return a

MATS, SIZE = {}, {}
def mat(name, color, img=None, size=1.0, two=False, glow=0, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = not two
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    lin = [((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in rgb(color)]
    b.inputs["Base Color"].default_value = (*lin, 1); m.diffuse_color = (*lin, 1)
    if glow: b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = glow
    if img is not None:
        h, w, _ = img.shape; im = bpy.data.images.new(name, w, h)
        px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(img, 0, 1); im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im; m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    m["size"] = size; MATS[name], SIZE[name] = m, size

def make_materials():
    for n, c in dict(wood="#9a5b3c", wood_dark="#6e3f34", wood_teal="#3f9a97", wood_blue="#4f86c6", wood_yellow="#e0a94a", wood_pale="#c98f5f", wood_green="#5fa36a").items(): mat(n, c, planks(c), 1.5)
    mat("roof_tile", "#d9622f", scales("#d9622f"), 1.9); mat("roof_green", "#2f8f62", scales("#2f8f62"), 1.9); mat("roof_gold", "#eba02c", scales("#eba02c"), 1.9)
    mat("tin_blue", "#5c9fcb", tin("#5c9fcb"), 1.8); mat("tin_red", "#c4523f", tin("#c4523f"), 1.8); mat("tin_grey", "#a9b4bd", tin("#a9b4bd"), 1.8)
    mat("thatch", "#c99b52", thatch("#c99b52"), 2.0)
    mat("grass", "#74b445", grass("#74b445"), 9); mat("dirt", "#d08a55", dirt("#d08a55"), 6); mat("yard", "#d9a870", dirt("#d9a870"), 6); mat("bank", "#a8744a", dirt("#a8744a"), 4)
    mat("water", "#3f9fc0", water("#3f9fc0"), 9, rough=.3); mat("paddy_water", "#6fb0a8", water("#6fb0a8"), 7, rough=.3)
    mat("pave", "#dcc3a1", tiles("#dcc3a1"), 2.5); mat("leaf_gold", "#c98a35", gold_leaf(), 1.1)
    for n, c in dict(cream="#fbe6b5", white="#f8f4ea", yellow_wall="#f4cd63", trunk="#86604a", trunk_pale="#a98a6a", stone="#b9b2a8", concrete="#cfc8bc", red="#c93a36", blue="#2f63b5", green="#2f8f4e", orange="#f08a2c", pink="#ee6a9d", black="#2a2430", clay="#b5532f", metal="#8d99a6", straw="#e3b856", hide="#c98e5c", buffalo="#5d5560", rice_husk="#efe0b0", skin_banana="#f6d23c", hill="#6aa684", hill_far="#8dbbb5").items(): mat(n, c)
    mat("gold", "#f3b233", rough=.4)
    for n, c in dict(leaf="#3f9a4a", leaf_dark="#2b7d4a", leaf_light="#77b83f", palm="#3d8f45", palm_dry="#b48a4a", rice="#8ccb3c", rice_ripe="#e2c044", lotus="#f58fb5", cloth_red="#d8453f", cloth_blue="#3f7fd0", cloth_white="#fff1d8").items(): mat(n, c, two=True)
    mat("window", "#fff0b8"); mat("lamp", "#ffd68a", glow=1)

# ---------- shape builder ----------
class M:
    def __init__(s): s.v, s.f, s.m, s.sm, s.uv, s.T = [], [], [], [], [], Matrix()
    def at(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, k=1): s.T = Matrix.LocRotScale(Vector((x, y, z)), Euler((rx, ry, rz)), Vector((k, k, k))); return s
    def add(s, vs, fs, m, smooth=False, uv=None):
        seen, back = set(), []                # the back of a two-sided face needs its own points
        for f in fs:
            k = frozenset(f); back.append(f) if k in seen else seen.add(k)
        if back: s.add(vs, back, m, smooth, uv); fs = fs[:len(fs) - len(back)] if fs[-len(back):] == back else [f for f in fs if f not in back]
        o = len(s.v); s.v += [s.T @ Vector(v) for v in vs]
        for f in fs: s.f.append([o + i for i in f]); s.m.append(m); s.sm.append(smooth); s.uv.append(uv)
    def box(s, c, d, m, r=(0, 0, 0)):
        q = Euler(r).to_matrix(); x, y, z = d[0] / 2, d[1] / 2, d[2] / 2
        s.add([Vector(c) + q @ Vector((a * x, b * y, e * z)) for e in (-1, 1) for b in (-1, 1) for a in (-1, 1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
    def cyl(s, a, b, ra, rb, m, n=10):
        a, b = Vector(a), Vector(b); z = (b - a).normalized(); u = z.orthogonal().normalized(); w = z.cross(u)
        ring = lambda p, r: [p + (u * math.cos(k * 2 * pi / n) + w * math.sin(k * 2 * pi / n)) * r for k in range(n)]
        s.add(ring(a, ra) + ring(b, rb), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], m, True)
        s.add(ring(a, ra), [tuple(reversed(range(n)))], m); s.add(ring(b, rb), [tuple(range(n))], m)
    def ball(s, c, d, m, n=12, h=8):
        vs = [Vector((0, 0, -1))] + [Vector((math.sin(pi * i / h) * math.cos(2 * pi * k / n), math.sin(pi * i / h) * math.sin(2 * pi * k / n), -math.cos(pi * i / h))) for i in range(1, h) for k in range(n)] + [Vector((0, 0, 1))]
        fs = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)] + [(1 + i * n + k, 1 + i * n + (k + 1) % n, 1 + (i + 1) * n + (k + 1) % n, 1 + (i + 1) * n + k) for i in range(h - 2) for k in range(n)]
        t = len(vs) - 1; fs += [(t, 1 + (h - 2) * n + k, 1 + (h - 2) * n + (k + 1) % n) for k in range(n)]
        s.add([Vector(c) + Vector((p.x * d[0], p.y * d[1], p.z * d[2])) for p in vs], fs, m, True)
    def tube(s, pts, r, m, taper=1.0, n=7):
        P = [Vector(p) for p in pts]; out = []
        for i in range(len(P) - 1):       # smooth curve through the points
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for q in range(4): t = q / 4; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        out.append(P[-1]); vs = []; L = len(out); u = (out[1] - out[0]).orthogonal().normalized()
        for i, p in enumerate(out):
            z = (out[min(L - 1, i + 1)] - out[max(0, i - 1)]).normalized(); u = (u - z * u.dot(z)).normalized(); w = z.cross(u); q = r * (1 + (taper - 1) * i / (L - 1))
            vs += [p + (u * math.cos(k * 2 * pi / n) + w * math.sin(k * 2 * pi / n)) * q for k in range(n)]
        s.add(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(L - 1) for k in range(n)] + [tuple(reversed(range(n))), tuple((L - 1) * n + k for k in range(n))], m, True)
    def roof(s, w, d, h, z, m, gable=None, kick=.42, th=.12, y=0, trim=None):   # ridge runs along y
        prof = [(0, h), (w * .25, h * kick), (w / 2, 0)]
        for e in (1, -1):
            for (a, za), (b, zb) in zip(prof, prof[1:]):
                q = [(e * a, y - d / 2, z + za), (e * b, y - d / 2, z + zb), (e * b, y + d / 2, z + zb), (e * a, y + d / 2, z + za)]
                lo = [(px, py, pz - th) for px, py, pz in q]; f = [(0, 1, 2, 3)] if e > 0 else [(3, 2, 1, 0)]
                s.add(q, f, m); s.add(lo, [tuple(reversed(f[0]))], "wood_dark")
                for i, j in ((0, 1), (3, 2), (1, 2)): s.add([q[i], q[j], lo[j], lo[i]], [(0, 1, 2, 3), (3, 2, 1, 0)], trim or "wood_dark")
        if gable:
            for e in (1, -1):
                g = [(x, y + e * (d / 2 - .45), z + zz - .06) for x, zz in [(-w / 2 + .3, .05), (w / 2 - .3, .05), (w * .25, h * kick), (0, h), (-w * .25, h * kick)]]
                s.add(g, [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], gable)
    def obj(s, name, coll, loc=(0, 0, 0), rz=0, k=1, parent=None):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); names = sorted(set(s.m)); [me.materials.append(MATS[n]) for n in names]
        me.polygons.foreach_set("material_index", [names.index(m) for m in s.m]); me.polygons.foreach_set("use_smooth", s.sm)
        uv = me.uv_layers.new(name="UVMap").data; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
        for p, m, own in zip(me.polygons, s.m, s.uv):       # paint is laid on in real metres
            nrm = p.normal; u = X if abs(nrm.z) > .98 else Z.cross(nrm).normalized(); w = nrm.cross(u) if abs(nrm.z) <= .98 else Vector((0, 1, 0)); q = SIZE[m]
            for i, l in enumerate(p.loop_indices):
                if own: uv[l].uv = own[i]
                else: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = (c.dot(u) / q, c.dot(w) / q)
        return place(me, name, coll, loc, rz, k, parent)

COLL = {}
def place(me, name, coll, loc, rz=0, k=1, parent=None):
    if coll not in COLL: COLL[coll] = bpy.data.collections.new(coll); bpy.context.scene.collection.children.link(COLL[coll])
    o = bpy.data.objects.new(name, me); o.location, o.rotation_euler, o.scale = loc, (0, 0, rz), (k, k, k) if not isinstance(k, tuple) else k
    COLL[coll].objects.link(o); o.parent = parent; return o
def spot(name, x, y, z=0, rz=0, coll="Spots"): o = place(None, name, coll, (x, y, z), rz); o.empty_display_size = .8; return o
def lamp(x, y, z, n=[0]): n[0] += 1; spot(f"lamp_{n[0]:02d}", x, y, z, coll="Lamps"); m = M(); m.ball((0, 0, 0), (.13, .13, .16), "lamp"); m.cyl((0, 0, .1), (0, 0, .3), .03, .03, "black", 6); m.obj(f"bulb_{n[0]:02d}", "Lamps", (x, y, z))
def sign(name, coll, w, h, loc, rz, m="green"):      # face "sign_*" is blank: the video tool writes the Khmer
    b = M(); b.box((0, 0, 0), (w + .14, .08, h + .14), "wood_dark"); o = b.obj(name + "_frame", coll, loc, rz)
    f = M(); f.add([(-w / 2, -.05, -h / 2), (w / 2, -.05, -h / 2), (w / 2, -.05, h / 2), (-w / 2, -.05, h / 2)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); f.obj(name, coll, loc, rz)

# ---------- ground, river, roads, fields ----------
river = lambda y: 58 + 5 * math.sin(y / 26)
def ground():
    ys = [-150 + 5 * i for i in range(61)]; HW = 9
    lines = [lambda y: -150, lambda y: -60, lambda y: 0, lambda y: river(y) - HW, lambda y: river(y) - HW + 2.4, lambda y: river(y) + HW - 2.4, lambda y: river(y) + HW, lambda y: 150]
    zs = [0, 0, 0, 0, -1.5, -1.5, 0, 0]; ms = ["grass", "grass", "grass", "bank", "bank", "bank", "grass"]; g = M()
    for a, b in zip(ys, ys[1:]):
        for i in range(7): g.add([(lines[i](a), a, zs[i]), (lines[i + 1](a), a, zs[i + 1]), (lines[i + 1](b), b, zs[i + 1]), (lines[i](b), b, zs[i])], [(0, 1, 2, 3)], ms[i])
    g.obj("ground", "Ground"); w = M()
    for a, b in zip(ys, ys[1:]): w.add([(river(a) - 9, a, 0), (river(a) + 9, a, 0), (river(b) + 9, b, 0), (river(b) - 9, b, 0)], [(0, 1, 2, 3)], "water")
    w.obj("river_water", "River", (0, 0, -.6))
    h = M()
    for i in range(22):
        a = i * 2 * pi / 22 + R.uniform(-.08, .08); d = R.uniform(150, 172); h.ball((math.cos(a) * d, math.sin(a) * d, -4), (R.uniform(24, 40), R.uniform(24, 40), R.uniform(12, 26)), R.choice(["hill", "hill_far"]), 14, 8)
    h.obj("hills", "Ground")
def road(name, pts, w, m="dirt", z=.09):
    P = [Vector((*p, 0)) for p in pts]; L, N = [], []
    for a, b in zip(P, P[1:]):
        n = max(1, int((b - a).length / 1.6)); L += [a.lerp(b, i / n) for i in range(n)]
    L.append(P[-1]); vs = []
    for i, p in enumerate(L):
        t = (L[min(len(L) - 1, i + 1)] - L[max(0, i - 1)]).normalized(); s = Vector((-t.y, t.x, 0)); vs += [p + s * (w / 2 + R.uniform(-.22, .22)), p - s * (w / 2 + R.uniform(-.22, .22))]
    r = M(); r.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(L) - 1)], m); r.obj(name, "Roads", (0, 0, z))
def yard(name, x, y, w, d, m="yard", z=.045):
    r = M(); n = 28; r.add([(w / 2 * math.copysign(abs(math.cos(a)) ** .45, math.cos(a)) * R.uniform(.95, 1.03), d / 2 * math.copysign(abs(math.sin(a)) ** .45, math.sin(a)) * R.uniform(.95, 1.03), 0) for a in (i * 2 * pi / n for i in range(n))], [tuple(range(n))], m); r.obj(name, "Roads", (x, y, z))
def fields():
    W, D = 11, 13; tuft = {}
    for ripe in (0, 1):
        m = M()
        for i in range(17):
            for j in range(20):
                x, y = -W / 2 + .9 + i * (W - 1.8) / 16 + R.uniform(-.1, .1), -D / 2 + .9 + j * (D - 1.8) / 19 + R.uniform(-.1, .1)
                for b in range(5):
                    a = b * 1.257 + R.random(); h, l = R.uniform(.5, .75), R.uniform(.12, .26); c, s = math.cos(a), math.sin(a)
                    m.add([(x - s * .05, y + c * .05, 0), (x + s * .05, y - c * .05, 0), (x + c * l, y + s * l, h)], [(0, 1, 2)], "rice_ripe" if ripe else "rice")
        tuft[ripe] = m
    first = {}
    for i in range(4):
        for j in range(5):
            x, y, ripe = -72 + i * 12, -64 + j * 14, int((i + j) % 4 == 0)
            f = M(); f.add([(-W / 2, -D / 2, .06), (W / 2, -D / 2, .06), (W / 2, D / 2, .06), (-W / 2, D / 2, .06)], [(0, 1, 2, 3)], "straw" if ripe else "paddy_water")
            for a, b, c, d in ((0, -D / 2 - .25, W + 1.3, .8), (0, D / 2 + .25, W + 1.3, .8), (-W / 2 - .25, 0, .8, D), (W / 2 + .25, 0, .8, D)): f.box((a, b, .1), (c, d, .36), "grass")
            f.obj(f"paddy_{i * 5 + j + 1:02d}", "Fields", (x, y, 0)); n = f"rice_{i * 5 + j + 1:02d}"
            if ripe in first: place(first[ripe], n, "Fields", (x, y, .05), pi * (j % 2))
            else: first[ripe] = tuft[ripe].obj(n, "Fields", (x, y, .05)).data

# ---------- plants ----------
def sugar_palm():
    m = M(); m.cyl((0, 0, 0), (0, 0, 8.6), .3, .2, "trunk", 10)
    for i in range(9): m.cyl((0, 0, .6 + i * .9), (0, 0, .68 + i * .9), .33 - i * .011, .33 - i * .011, "wood_dark", 10)
    for i in range(30):
        a, e = i * 2.4, -.55 + 2.0 * (i / 29); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); c = Vector((0, 0, 8.8)) + d * 1.15
        u = d.orthogonal().normalized(); u.rotate(Matrix.Rotation(R.random(), 3, d)); vs = [c - d * .9]
        for k in range(15): t = -1.35 + 2.7 * k / 14; vs.append(c + (d * math.cos(t) + u * math.sin(t)) * (1.15 if k % 2 == 0 else .82))
        m.add(vs, [(0, k, k + 1) for k in range(1, 15)], "palm" if i > 5 else "palm_dry")
    for i in range(6): m.ball((.4 * math.cos(i), .4 * math.sin(i), 8.35), (.17, .17, .17), "black", 8, 6)
    return m
def coconut():
    m = M(); m.tube([(0, 0, 0), (.5, 0, 2.5), (.9, 0, 5), (1.0, 0, 7.4)], .22, "trunk_pale", .6)
    for i in range(12):
        a = i * 2 * pi / 12 + .1; e = .75 if i % 3 else 1.25; L = []; dx, dy = math.cos(a), math.sin(a)
        for q in range(9): t = q / 8; L.append((1.0 + dx * 3.1 * t, dy * 3.1 * t, 7.4 + e * 1.6 * t - 2.9 * t * t))
        for q in range(8):
            w = .62 * math.sin(pi * min(1, (q + 1.2) / 9)) ** .6; p, n = L[q], L[q + 1]
            for sd in (-1, 1): m.add([p, n, (n[0] - dy * w * sd + dx * .25, n[1] + dx * w * sd + dy * .25, n[2] - .3)], [(0, 1, 2)], "palm")
    for i in range(5): m.ball((1.0 + .28 * math.cos(i * 1.26), .28 * math.sin(i * 1.26), 7.15), (.18, .18, .2), "leaf_light" if i % 2 else "clay", 8, 6)
    return m
def banana():
    m = M(); m.cyl((0, 0, 0), (0, 0, 1.9), .16, .11, "leaf_light", 8)
    for i in range(8):
        a = i * 2.4; dx, dy = math.cos(a), math.sin(a); e = 1.5 - .1 * i; P = [(dx * 2 * t, dy * 2 * t, 1.8 + e * t * 1.3 - 1.7 * t * t) for t in [q / 6 for q in range(7)]]
        for q in range(6):
            w0, w1 = [.36 * math.sin(pi * (.08 + .92 * k / 6)) ** .5 if k < 6 else 0 for k in (q, q + 1)]; p, n = P[q], P[q + 1]
            for sd in (-1, 1): m.add([p, n, (n[0] - dy * w1 * sd, n[1] + dx * w1 * sd, n[2] - .1), (p[0] - dy * w0 * sd, p[1] + dx * w0 * sd, p[2] - .1)], [(0, 1, 2, 3)], "leaf_light" if i % 2 else "leaf")
    for k in range(9): m.ball((.3 + .1 * math.cos(k * 2.1), .1 * math.sin(k * 2.1), 1.35 - .05 * k), (.05, .05, .15), "skin_banana", 6, 5)
    return m
def tree(big=1.0):
    m = M(); m.tube([(0, 0, 0), (.1, .05, 1.2), (0, 0, 2.6)], .32 * big, "trunk", .7)
    for a in (.5, 2.6, 4.6): m.tube([(0, 0, 2), (math.cos(a) * .7, math.sin(a) * .7, 2.9), (math.cos(a) * 1.3, math.sin(a) * 1.3, 3.5)], .16 * big, "trunk", .6)
    for i in range(9):
        a = i * 2.4; r = 1.45 if i < 6 else .5; m.ball((r * math.cos(a), r * math.sin(a), 3.7 + (.25 * (i % 3) if i < 6 else 1.1)), (1.25, 1.25, 1.0), ["leaf_a", "leaf_b", "leaf_c"][i % 3], 12, 8)
    return m
def bush():
    m = M()
    for i in range(5): m.ball((.42 * math.cos(i * 1.3), .42 * math.sin(i * 1.3), .32 + .1 * (i % 2)), (.45, .45, .4), ["leaf_a", "leaf_b"][i % 2], 10, 7)
    for i in range(9): m.ball((.72 * math.cos(i * .7), .72 * math.sin(i * .7), .45 + .16 * (i % 3)), (.08, .08, .08), ["pink", "orange", "white"][i % 3], 6, 5)
    return m
def plants():
    mk = dict(palm=sugar_palm().obj("palm_sugar_01", "Trees", (-22, -46, 0)).data, coco=coconut().obj("palm_coconut_01", "Trees", (47.5, 22, 0)).data, ban=banana().obj("banana_01", "Trees", (-20, -22, 0)).data, tree=tree().obj("tree_01", "Trees", (-9, 14, 0), 0, 1.2).data, bush=bush().obj("bush_01", "Trees", (-5, -9.5, 0)).data)
    n = dict(palm=1, coco=1, ban=1, tree=1, bush=1); nm = dict(palm="palm_sugar", coco="palm_coconut", ban="banana", tree="tree", bush="bush")
    def put(kind, x, y, k=1): n[kind] += 1; place(mk[kind], f"{nm[kind]}_{n[kind]:02d}", "Trees", (x, y, 0), R.uniform(0, 6.2), k * R.uniform(.9, 1.12))
    for x, y in [(-29.5, -58), (-30, -36), (-42.2, -22), (-54.2, -50), (-66, -8.6), (-78.5, -36), (-78.5, -64), (-42, -71), (-60, -71.5), (-29.5, -13), (-80, 6), (-64, 18), (-50, 34), (18, -60), (28, -66), (-23, 62), (80, -20), (84, 24), (76, 46), (90, -44)]: put("palm", x, y)
    for x, y in [(46, 30), (45, -30), (44, -44), (43, -12), (70, 14), (71, -14), (73, -34), (30, 18), (26, 9), (-24, -6), (12, -44), (48, 44), (74, 36), (-12, -34)]: put("coco", x, y)
    for x, y in [(-21, -23.5), (-19.5, -19), (-22, -34), (22, 12), (23.4, 13), (15, -45), (-19, 5.5), (-20.5, 6.5), (24, -46), (32, 24)]: put("ban", x, y)
    for x, y, k in [(9, 24, 1.3), (-18, 34, 1.4), (20, 40, 1.4), (-26, 48, 1.3), (27, 58, 1.5), (-40, 12, 1.2), (-46, 26, 1.3), (12, -52, 1.2), (34, -52, 1.3), (38, 12, 1.2), (40, -4.5, 1), (-14, -50, 1.2), (76, 4, 1.3), (82, -8, 1.4), (-58, 44, 1.6), (-76, 34, 1.6), (40, 66, 1.6), (-44, 66, 1.6), (0, 84, 1.7), (-20, 86, 1.6), (22, 88, 1.6), (60, -78, 1.5), (84, 62, 1.7), (-90, -20, 1.6), (-92, 48, 1.7), (20, -84, 1.6), (-16, -86, 1.6), (44, -72, 1.4), (74, 22, 1.2), (72, -24, 1.3), (88, 6, 1.4), (92, -26, 1.5), (76, -46, 1.4), (94, 30, 1.6), (82, 44, 1.3), (98, -50, 1.6), (72, -62, 1.4)]: put("tree", x, y, k)
    for x, y in [(5.4, -10), (-5.2, -30), (5.3, -34), (-5, 11), (5.2, 13), (-4.8, 27), (4.8, 27), (16, 4), (-16, 4.4), (30, 4.2), (-30, 4), (-34, 14), (-34, 27), (8, 36), (-8, 36), (41, 6), (-24, -12), (17, -38), (5.5, -47), (-5.4, -44)]: put("bush", x, y)

# ---------- houses ----------
def house(name, x, y, rz, wall="wood", roof="roof_tile", w=6.4, d=7.2, lift=2.3, porch=True, stuff=0):
    """Khmer house on posts. The front faces its own -y side. People fit underneath and on the porch."""
    m = M(); H = 2.7; f = lift; pd = 2.0 if porch else 0
    for px in (-w / 2 + .2, 0, w / 2 - .2):
        for py in ([-d / 2 - pd + .2] if porch else []) + [-d / 2 + .2, 0, d / 2 - .2]:
            m.cyl((px, py, 0), (px, py, f), .13, .13, "wood_dark", 8); m.box((px, py, .1), (.42, .42, .22), "stone")
    m.box((0, -pd / 2, f + .08), (w + .3, d + pd + .3, .18), "wood_dark"); z = f + .17
    for sx in (-1, 1): m.box((sx * w / 2, 0, z + H / 2), (.12, d, H), wall)
    m.box((0, d / 2, z + H / 2), (w, .12, H), wall)
    dw, dh = 1.15, 2.15; dx = -w * .2                      # wall with a real door hole
    m.box(((-w / 2 + dx - dw / 2) / 2, -d / 2, z + H / 2), (dx - dw / 2 + w / 2, .12, H), wall); m.box(((w / 2 + dx + dw / 2) / 2, -d / 2, z + H / 2), (w / 2 - dx - dw / 2, .12, H), wall); m.box((dx, -d / 2, z + (H + dh) / 2), (dw, .12, H - dh), wall)
    for s in (-1, 1): m.box((dx + s * (dw / 2 + .05), -d / 2 - .04, z + dh / 2), (.12, .18, dh + .1), "white")
    m.box((dx, -d / 2 - .04, z + dh + .06), (dw + .34, .18, .13), "white")
    def window(cx, cy, turn):
        q = Euler((0, 0, turn)); P = lambda a, b, c: tuple(Vector((cx, cy, z)) + (q.to_matrix() @ Vector((a, b, c))))
        m.box(P(0, -.03, 1.45), (1.2, .1, 1.2), "white", q); m.box(P(0, -.07, 1.45), (1.0, .08, 1.0), "window", q); m.box(P(0, -.12, 1.45), (.07, .05, 1.0), "white", q)
        for s in (-1, 1): m.box(P(s * .88, -.1, 1.45), (.58, .07, 1.16), "wood_blue" if wall != "wood_blue" else "wood_yellow", q)
    window(w * .24, -d / 2 - .06, 0); window(-w / 2 - .06, d * .2, -pi / 2); window(-w / 2 - .06, -d * .2, -pi / 2); window(w / 2 + .06, d * .2, pi / 2); window(w / 2 + .06, -d * .2, pi / 2); window(0, d / 2 + .06, pi)
    rh = 2.5 if roof != "thatch" else 2.9
    m.roof(w + 1.6, d + 1.5, rh, z + H - .12, roof, wall, trim="white" if roof != "thatch" else None)
    if roof == "roof_tile":
        for e in (-1, 1): m.tube([(0, e * (d / 2 + .75), z + H + rh - .15), (0, e * (d / 2 + .95), z + H + rh + .25), (0, e * (d / 2 + .85), z + H + rh + .7)], .08, "gold", .3)
    if porch:
        y0 = -d / 2 - pd
        for sx in (-1, 1): m.cyl((sx * (w / 2 - .1), y0 + .15, z), (sx * (w / 2 - .1), y0 + .15, z + 2.15), .08, .08, "wood_dark", 8)
        q = [(-w / 2 - .5, y0 - .5, z + 2.05), (w / 2 + .5, y0 - .5, z + 2.05), (w / 2 + .5, -d / 2 + .05, z + 2.62), (-w / 2 - .5, -d / 2 + .05, z + 2.62)]; tm = "tin_grey" if roof != "thatch" else "thatch"
        m.add(q, [(0, 1, 2, 3)], tm); m.add([(a, b, c - .08) for a, b, c in q], [(3, 2, 1, 0)], "wood_dark"); m.box((0, y0 - .5, z + 2.0), (w + 1, .08, .14), "white")
        rail = [((-w / 2, y0 + .1), (dx - .75, y0 + .1)), ((dx + .75, y0 + .1), (w / 2, y0 + .1)), ((-w / 2, y0 + .1), (-w / 2, -d / 2)), ((w / 2, y0 + .1), (w / 2, -d / 2))]
        for a, b in rail:
            L = math.dist(a, b)
            if L < .15: continue
            m.cyl((*a, z + .85), (*b, z + .85), .05, .05, "white", 6)
            for k in range(int(L / .32) + 1): t = min(1, k * .32 / L); px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; m.box((px, py, z + .42), (.06, .06, .84), "white")
    else: y0 = -d / 2
    n = 9
    for k in range(n): m.box((dx, y0 - .2 - (n - 1 - k) * .27, (k + 1) * z / (n + .3)), (1.25, .3, .08), "wood_pale")
    for s in (-1, 1): m.cyl((dx + s * .62, y0 - .2 - n * .27, .1), (dx + s * .62, y0 - .1, z), .07, .07, "wood_dark", 6)
    # life under the house: bamboo bed, jars, firewood
    if stuff % 2 == 0:
        m.box((w * .18, d * .1, .55), (2.4, 1.6, .1), "straw"); [m.box((w * .18 + a, d * .1 + b, .27), (.1, .1, .5), "wood_dark") for a in (-1.1, 1.1) for b in (-.7, .7)]
    else:
        for k in range(14): m.cyl((-w * .1 + .2 * (k % 5), d * .25, .12 + .2 * (k // 5)), (-w * .1 + .2 * (k % 5), d * .25 + 1.1, .12 + .2 * (k // 5)), .09, .09, "trunk", 6)
    for k in range(2): jar(m, w / 2 + .75, -d / 2 + 1 + k * 1.05)
    o = m.obj(name, "Houses", (x, y, 0), rz)
    dm = M(); dm.box((dw / 2, 0, dh / 2), (dw - .04, .08, dh - .04), "wood_pale"); dm.box((dw / 2, -.05, dh * .72), (dw * .66, .04, dh * .36), "wood_dark"); dm.box((dw / 2, -.05, dh * .27), (dw * .66, .04, dh * .3), "wood_dark"); dm.ball((dw - .16, -.09, dh * .5), (.05, .05, .05), "gold", 8, 6)
    dm.obj(name + "_door", "Movable", (dx - dw / 2, -d / 2 - .02, z), parent=o)
    q = Euler((0, 0, rz)).to_matrix(); W = lambda a, b: (q @ Vector((a, b, 0)))
    p = W(dx + 2.1, y0 - 3.4); spot("spot_" + name, x + p.x, y + p.y, 0, rz); p = W(w * .2, y0 + .9); spot("spot_" + name + "_porch", x + p.x, y + p.y, z, rz)
    p = W(w * .3, y0 + .5); lamp(x + p.x, y + p.y, z + 1.85); yard("yard_" + name, x + W(0, -1.5).x, y + W(0, -1.5).y, *((w + 6, d + 8) if abs(math.cos(rz)) > .5 else (d + 8, w + 6)))
def jar(m, x, y): m.cyl((x, y, 0), (x, y, .5), .28, .46, "clay", 12); m.cyl((x, y, .5), (x, y, .85), .46, .3, "clay", 12); m.cyl((x, y, .85), (x, y, .93), .35, .35, "clay", 12)

def houses():
    E, Wt = -pi / 2, pi / 2       # front faces west / east
    house("house_mae", -13.5, -16, Wt, "wood_teal", "roof_tile", 7, 7.4, stuff=0)
    house("house_02", 13, 12, E, "wood_yellow", "tin_blue", stuff=1); house("house_03", -13.5, -29.5, Wt, "wood_blue", "tin_red", stuff=1)
    house("house_04", 13, -41, E, "wood_green", "roof_tile", stuff=0); house("house_05", -13.5, -43.5, Wt, "wood", "thatch", 5.6, 6.2, 1.9, stuff=1)
    house("house_06", -23, 13.5, 0, "wood_pale", "tin_blue", stuff=0); house("house_07", 24, 23, E, "wood", "roof_tile", stuff=1)
    house("house_08", 13, -55, E, "wood_teal", "tin_grey", 5.8, 6.4, stuff=0); house("house_09", 78, 12, 0, "wood_blue", "roof_tile", stuff=1); house("house_10", 80, -14, pi, "wood_yellow", "tin_red", stuff=0)
    house("house_river", 41.5, -24, 0, "wood_pale", "thatch", 5.6, 6, 1.9, stuff=1)

# ---------- pagoda, school, market, river things ----------
def horn(m, p, e, h=1.5, r=.13): x, y, z = p; m.tube([(x, y, z), (x, y + e * .3, z + h * .2), (x, y + e * .2, z + h * .6), (x, y + e * .55, z + h)], r, "gold", .15)
def pagoda():
    cx, cy = 0, 60; m = M()
    for i, (w, d) in enumerate([(17, 24), (15.4, 22.4), (13.8, 20.8)]): m.box((0, 0, .25 + i * .45), (w, d, .5), "concrete"); m.box((0, 0, .46 + i * .45), (w + .15, d + .15, .1), "gold")
    b = 1.4; m.box((0, 0, b + 2.3), (8.6, 15, 4.6), "yellow_wall"); m.box((0, 0, b + .3), (8.9, 15.3, .6), "red")
    for sx in (-1, 1):
        for k in range(8): y = -9.1 + k * 2.6; m.cyl((sx * 5.9, y, b), (sx * 5.9, y, b + 4.7), .26, .23, "cream", 12); m.cyl((sx * 5.9, y, b + 4.45), (sx * 5.9, y, b + 4.8), .24, .4, "gold", 12); m.cyl((sx * 5.9, y, b), (sx * 5.9, y, b + .3), .38, .3, "gold", 12)
        for k in range(5): y = -5.2 + k * 2.6; m.box((sx * 4.33, y, b + 2.3), (.12, 1.35, 2.3), "gold"); m.box((sx * 4.38, y, b + 2.3), (.12, 1.05, 2.0), "window"); m.box((sx * 4.36, y, b + 3.75), (.14, .8, .5), "gold", (pi / 4, 0, 0))
    for e in (-1, 1):
        for x in (-3.4, -1.3, 1.3, 3.4): m.cyl((x, e * 9.6, b), (x, e * 9.6, b + 4.8), .26, .23, "cream", 12); m.cyl((x, e * 9.6, b + 4.45), (x, e * 9.6, b + 4.8), .24, .4, "gold", 12)
        m.box((0, e * 7.55, b + 1.7), (2.3, .14, 3.4), "gold"); m.box((0, e * 7.62, b + 1.6), (1.8, .12, 3.0), "red"); m.box((0, e * 7.68, b + 1.6), (.08, .06, 3.0), "gold")
        for k in range(4): m.box((0, e * (12.2 + .42 * k), .72 - .22 * k + .18), (4.4, .5, .36), "concrete")
        for x in (-2.6, 2.6): m.tube([(x, e * 11.2, 1.1), (x, e * 12.6, .8), (x, e * 13.7, .5), (x, e * 14.1, 1.1), (x, e * 13.8, 1.8)], .22, "gold", .7); m.ball((x, e * 13.85, 1.9), (.32, .22, .42), "gold", 10, 7)
    for w, d, h, z in [(14.6, 21, 3.6, 4.75), (10.6, 22.2, 3.9, 6.2), (6.6, 23.4, 4.1, 8.0)]:
        m.roof(w, d, h, b + z, "roof_gold", "leaf_gold", .4, .16, trim="roof_green")
        for e in (-1, 1):
            horn(m, (0, e * (d / 2 - .05), b + z + h - .1), e, 1.8)
            for s in (-1, 1): m.tube([(s * w / 2, e * d / 2, b + z - .05), (s * (w / 2 + .3), e * d / 2, b + z), (s * (w / 2 + .5), e * d / 2, b + z + .6)], .12, "gold", .2)
    m.cyl((0, 0, b + 11.7), (0, 0, b + 12.6), 1.1, .8, "gold", 12); m.cyl((0, 0, b + 12.6), (0, 0, b + 14), .6, .3, "gold", 12); m.cyl((0, 0, b + 14), (0, 0, b + 17.5), .25, .02, "gold", 10)
    m.obj("pagoda", "Pagoda", (cx, cy, 0))
    s = M(); s.box((0, 0, .4), (3.4, 3.4, .8), "white"); s.box((0, 0, 1), (2.7, 2.7, .5), "gold"); s.cyl((0, 0, 1.2), (0, 0, 2.2), 1.2, 1.05, "white", 16); s.ball((0, 0, 2.3), (1.1, 1.1, 1.25), "white", 16, 10); s.box((0, 0, 3.6), (.8, .8, .4), "gold"); s.cyl((0, 0, 3.8), (0, 0, 6.4), .4, .03, "gold", 12)
    d = s.obj("stupa_01", "Pagoda", (13.5, 50, 0)).data; [place(d, f"stupa_{i + 2:02d}", "Pagoda", (x, y, 0), 0, k) for i, (x, y, k) in enumerate([(13.5, 57, .8), (14, 63, 1.1), (-14, 70, .9)])]
    w = M()          # low wall round the pagoda, open at the road
    for a, c in [((-20, 38), (-4.2, 38)), ((4.2, 38), (20, 38)), ((-20, 38), (-20, 78)), ((20, 38), (20, 78)), ((-20, 78), (20, 78))]:
        L = math.dist(a, c); n = round(L / 4); hor = a[1] == c[1]; mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
        w.box((mx, my, .55), (L, .25, 1.1) if hor else (.25, L, 1.1), "cream"); w.box((mx, my, 1.15), (L, .42, .14) if hor else (.42, L, .14), "red")
        for k in range(n + 1): t = k / n; px, py = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t; w.box((px, py, .75), (.5, .5, 1.5), "yellow_wall"); w.ball((px, py, 1.72), (.2, .2, .32), "gold", 8, 6)
    w.obj("pagoda_wall", "Pagoda"); g = M()
    for sx in (-1, 1): g.box((sx * 3.7, 0, .3), (1.4, 1.4, .6), "concrete"); g.box((sx * 3.7, 0, 2.7), (.95, .95, 4.6), "yellow_wall"); g.box((sx * 3.7, 0, 4.75), (1.25, 1.25, .25), "gold"); g.box((sx * 3.7, 0, 1.0), (1.15, 1.15, .15), "gold")
    g.box((0, 0, 5.15), (9, 1.1, .6), "red")
    for wd, dp, h, z in [(1.9 + .9, 9.8, 1.5, 5.45), (2.3, 6, 1.5, 6.3)]:
        g2 = M(); g2.roof(wd, dp, h, z, "roof_gold", "leaf_gold", .42, .1, trim="roof_green"); [horn(g2, (0, e * dp / 2, z + h - .1), e, 1.1, .09) for e in (-1, 1)]; q = Matrix.Rotation(pi / 2, 4, "Z"); g.T = q; g.add(g2.v, [], "gold")
        o = len(g.v) - len(g2.v); g.f += [[i + o for i in f] for f in g2.f]; g.m += g2.m; g.sm += g2.sm; g.uv += g2.uv; g.T = Matrix()
    g.cyl((0, 0, 7.7), (0, 0, 9.6), .25, .02, "gold", 10); g.obj("pagoda_gate", "Pagoda", (0, 38, 0)); sign("sign_pagoda", "Pagoda", 4.6, .85, (0, 37.38, 5.15), 0, "red")
    p = M(); p.add([(4.2 * math.cos(a), 3.2 * math.sin(a), .06) for a in (i * 2 * pi / 24 for i in range(24))], [tuple(range(24))], "water")
    for i in range(24): a = i * 2 * pi / 24; p.ball((4.35 * math.cos(a), 3.35 * math.sin(a), .1), (.5, .5, .28), "stone", 8, 5)
    for i in range(11):
        x, y = 3.2 * math.cos(i * 2.4) * (.35 + .06 * i), 2.3 * math.sin(i * 2.4) * (.35 + .06 * i); p.cyl((x, y, .09), (x, y, .12), .42, .42, "leaf_dark", 10)
        if i % 2: [p.ball((x + .11 * math.cos(k * 1.05), y + .11 * math.sin(k * 1.05), .3), (.08, .08, .2), "pink", 6, 5) for k in range(6)]
    p.obj("lotus_pond", "Pagoda", (-13.5, 48, 0)); spot("spot_pagoda_gate", 0, 34); spot("spot_pagoda_steps", 0, 44.5); spot("spot_lotus_pond", -9.5, 44)
    [lamp(x, y, 4.4) for x, y in ((-2.2, 37.6), (2.2, 37.6), (-3.4, 49.6), (3.4, 49.6))]
def school():
    m = M(); L = 20; m.box((0, 0, .25), (L + 1, 9, .5), "concrete"); m.box((0, 1.2, 2.2), (L, 5.6, 3.4), "yellow_wall"); m.box((0, 1.2, .8), (L + .1, 5.7, .6), "wood_blue")
    for k in range(4):
        x = -7.5 + k * 5; m.box((x - 1.3, -1.65, 1.6), (1.25, .12, 2.2), "blue"); m.box((x - 1.3, -1.72, 1.6), (.06, .06, 2.2), "white"); m.box((x + .9, -1.65, 2.0), (1.9, .12, 1.3), "white"); m.box((x + .9, -1.7, 2.0), (1.7, .1, 1.1), "window"); [m.box((x + .9 + a, -1.76, 2.0), (.06, .05, 1.1), "blue") for a in (-.42, 0, .42)]
    for k in range(6): m.box((-L / 2 + .3 + k * (L - .6) / 5, -4.1, 2.2), (.28, .28, 3.5), "white")
    m.T = Matrix.Translation((0, -.4, 0)) @ Matrix.Rotation(pi / 2, 4, "Z"); m.roof(10.4, L + 1.6, 2.6, 3.95, "tin_red", "yellow_wall", .5, trim="white"); m.T = Matrix(); m.obj("school", "School", (-33, 25, 0), 0)
    sign("sign_school", "School", 7, .9, (-33, 20.72, 4.05), 0, "blue"); f = M(); f.box((0, 0, .2), (1.4, 1.4, .4), "concrete"); f.cyl((0, 0, .3), (0, 0, 7.4), .06, .045, "metal", 8); f.ball((0, 0, 7.45), (.1, .1, .1), "gold", 8, 6); f.obj("flagpole", "School", (-33, 14, 0))
    fl = M(); n = 10; pts = [(.05 + 1.95 * i / n, .1 * math.sin(i * .9), z) for z in (0, .32, .98, 1.3) for i in range(n + 1)]
    for r, c in enumerate(["cloth_blue", "cloth_red", "cloth_blue"]): fl.add(pts, [(r * 11 + i, r * 11 + i + 1, (r + 1) * 11 + i + 1, (r + 1) * 11 + i) for i in range(n)], c)
    T = [(.62, .42), (1.38, .42), (1.38, .5), (1.3, .5), (1.3, .68), (1.25, .76), (1.2, .68), (1.2, .56), (1.08, .56), (1.08, .78), (1.0, .92), (.92, .78), (.92, .56), (.8, .56), (.8, .68), (.75, .76), (.7, .68), (.7, .5), (.62, .5)]   # Angkor Wat
    for e in (-1, 1): q = [(x, .1 * math.sin((x - .05) / 1.95 * 9) + e * .025, z) for x, z in T]; fl.add(q, [tuple(range(len(T))) if e < 0 else tuple(reversed(range(len(T))))], "white")
    fl.obj("flag", "Movable", (-33, 14, 5.95)); yard("yard_school", -33, 14, 24, 13); spot("spot_school_yard", -30, 12.5); lamp(-33, 21.2, 3.4)
STALLS = ["fruit", "noodle", "drinks", "fish", "clothes", "cakes"]
def goods(m, kind, z):
    if kind in ("fruit", "cakes"):
        for i in range(4):
            x = -1.15 + i * .77; m.cyl((x, 0, z), (x, 0, z + .16), .26, .34, "straw", 10); c = (["orange", "red", "leaf_light", "skin_banana"] if kind == "fruit" else ["pink", "white", "leaf_light", "rice_husk"])[i]
            for q in range(8): m.ball((x + (.17 * math.cos(q * .9) if q else 0), .17 * math.sin(q * .9) if q else 0, z + (.2 if q else .32)), (.1, .1, .1 if kind == "fruit" else .06), c, 7, 5)
    elif kind == "noodle":
        for x in (-.9, 0): m.cyl((x, 0, z), (x, 0, z + .5), .33, .36, "metal", 14); m.cyl((x, 0, z + .46), (x, 0, z + .51), .31, .31, "orange", 14)
        for q in range(4): m.cyl((.8 + .38 * (q % 2), 0, z + .12 * (q // 2)), (.8 + .38 * (q % 2), 0, z + .12 + .12 * (q // 2)), .09, .17, "white", 10)
    elif kind == "drinks":
        for i, c in enumerate(["orange", "leaf_light", "pink", "clay", "skin_banana", "blue"]): x = -1.2 + i * .48; m.cyl((x, 0, z), (x, 0, z + .32), .1, .13, c, 10); m.cyl((x, 0, z + .32), (x, 0, z + .36), .14, .14, "white", 10); m.cyl((x, 0, z + .3), (x + .05, 0, z + .58), .015, .015, "red", 5)
    elif kind == "fish":
        m.box((0, 0, z + .04), (2.8, .7, .08), "white")
        for i in range(7): x = -1.15 + i * .38; m.ball((x, 0, z + .13), (.1, .27, .07), "metal", 8, 6); m.add([(x, .22, z + .13), (x - .1, .4, z + .13), (x + .1, .4, z + .13)], [(0, 1, 2), (2, 1, 0)], "metal")
    elif kind == "clothes":
        m.cyl((-1.6, .4, 2.15), (1.6, .4, 2.15), .03, .03, "wood_dark", 6)
        for i in range(6): x = -1.3 + i * .52; c = ["cloth_red", "cloth_blue", "cloth_white"][i % 3]; S = [(-.09, .3), (-.24, .22), (-.32, 0), (-.2, -.05), (-.17, .02), (-.17, -.42), (.17, -.42), (.17, .02), (.2, -.05), (.32, 0), (.24, .22), (.09, .3)]; m.add([(x + a, .4, 1.8 + b) for a, b in S], [tuple(range(12))], c)
        for i in range(5): m.box((-1.2 + i * .6, 0, z + .08), (.45, .5, .16), ["pink", "blue", "white", "orange", "green"][i])
def stall(name, x, y, rz, kind, cl, coll="Market"):
    m = M(); [m.cyl((a, b, 0), (a, b, 2.38 if b < 0 else 2.84), .06, .06, "wood_dark", 7) for a in (-1.7, 1.7) for b in (-.7, 1.2)]
    m.box((0, 0, .45), (3.3, .8, .9), "wood_" + cl[1]); m.box((0, 0, .93), (3.5, .95, .07), "wood_pale"); n = 8
    for i in range(n):
        a, b = -2 + 4 * i / n, -2 + 4 * (i + 1) / n; c = cl[0] if i % 2 else "cloth_white"; m.add([(a, -1.35, 2.3), (b, -1.35, 2.3), (b, 1.35, 3.0), (a, 1.35, 3.0)], [(0, 1, 2, 3)], c); m.add([(a, -1.35, 2.3), (b, -1.35, 2.3), (b - .06, -1.37, 2.08), ((a + b) / 2, -1.37, 2.0), (a + .06, -1.37, 2.08)], [(0, 1, 2, 3, 4)], c)
    goods(m, kind, .97); m.obj(name, coll, (x, y, 0), rz); q = Euler((0, 0, rz)).to_matrix() @ Vector((0, -2.6, 0)); spot("spot_" + name, x + q.x, y + q.y, 0, rz); lamp(x, y, 2.35)
def table(name, x, y, coll="Market"):
    m = M(); m.box((0, 0, .72), (1.3, .8, .06), "metal"); [m.cyl((a, b, 0), (a, b, .7), .03, .03, "metal", 6) for a in (-.55, .55) for b in (-.3, .3)]; m.obj(name, coll, (x, y, 0))
    for i, (a, b) in enumerate([(-.4, -.75), (.4, -.75), (-.4, .75), (.4, .75)]):
        c = M(); k = "red" if i % 2 else "blue"; c.box((0, 0, .44), (.36, .36, .05), k); [c.cyl((u * .16, v * .16, 0), (u * .13, v * .13, .43), .025, .025, k, 5) for u in (-1, 1) for v in (-1, 1)]; c.obj(f"{name}_stool_{i + 1}", "Movable", (x + a, y + b, 0))
def market():
    m = M(); m.box((0, 0, .06), (23, 20, .12), "pave"); m.obj("market_floor", "Market", (22, -16.5, 0))
    cl = [("cloth_red", "blue"), ("cloth_blue", "yellow"), ("leaf", "teal"), ("cloth_red", "green"), ("cloth_blue", "pale"), ("leaf", "yellow")]
    for i in range(4): stall(f"stall_{STALLS[i]}", 14.5 + i * 5, -9, 0, STALLS[i], cl[i])
    for i in range(4): stall(["stall_clothes", "stall_cakes", "stall_fruit_2", "stall_drinks_2"][i], 14.5 + i * 5, -24.2, pi, ["clothes", "cakes", "fruit", "drinks"][i], cl[(i + 2) % 6])
    table("table_01", 17.5, -16.8); table("table_02", 22, -16.2); table("table_03", 26.5, -17); spot("spot_market_center", 21, -13.6); spot("spot_market_entrance", 8.5, -16.5, 0, pi / 2)
    u = M(); u.box((0, 0, .75), (1.9, .95, .8), "wood_yellow"); u.box((0, 0, 1.18), (2.1, 1.1, .06), "white"); [u.cyl((a, s * .5, .3), (a, s * .6, .3), .3, .3, "black", 12) for a in (-.6, .6) for s in (-1, 1)]; u.cyl((0, 0, 1.2), (0, 0, 2.7), .04, .04, "metal", 6)
    for k in range(10): a0, a1 = k * pi / 5, (k + 1) * pi / 5; u.add([(0, 0, 3.05), (1.6 * math.cos(a0), 1.6 * math.sin(a0), 2.45), (1.6 * math.cos(a1), 1.6 * math.sin(a1), 2.45)], [(0, 1, 2)], "cloth_red" if k % 2 else "cloth_white")
    [u.cyl((-.7 + .28 * i, 0, 1.2), (-.7 + .28 * i, 0, 1.55), .08, .09, c, 8) for i, c in enumerate(["orange", "pink", "leaf_light", "blue", "skin_banana", "red"])]; u.obj("ice_cart", "Movable", (30.5, -13.4, 0), .4)
    for i, (x, y, c) in enumerate([(12.6, -20.6, "orange"), (13.4, -20.2, "leaf_light"), (12.9, -19.5, "red"), (31.6, -20.5, "rice_husk"), (31, -19.6, "clay"), (20.4, -20.8, "skin_banana"), (24.2, -12.2, "pink")]):
        k = M(); k.cyl((0, 0, 0), (0, 0, .34), .34, .44, "straw", 12); [k.ball((.24 * math.cos(q * .9) if q else 0, .24 * math.sin(q * .9) if q else 0, .38 if q else .5), (.13, .13, .13), c, 8, 6) for q in range(8)]; k.obj(f"basket_{i + 1:02d}", "Movable", (x, y, 0))
    a = M(); [a.box((0, s * 3, 2.1), (.3, .3, 4.2), "wood_dark") for s in (-1, 1)]; a.box((0, 0, 4.1), (.25, 7, .25), "wood_dark"); a.obj("market_arch", "Market", (9.6, -16.5, 0)); sign("sign_market", "Market", 4.6, 1.0, (9.5, -16.5, 3.55), -pi / 2, "red"); sign("sign_market_back", "Market", 4.6, 1.0, (9.72, -16.5, 3.55), pi / 2, "red")
    c = M(); c.box((0, 0, .1), (7, 6, .2), "concrete"); c.box((0, 2.4, 1.7), (6.6, .12, 3), "wood_green"); [c.box((s * 3.25, .9, 1.7), (.12, 3.1, 3), "wood_green") for s in (-1, 1)]; [c.cyl((s * 3.2, -2.6, .2), (s * 3.2, -2.6, 2.9), .07, .07, "wood_dark", 7) for s in (-1, 1)]
    c.box((0, .6, .75), (4.4, .7, 1.1), "wood_yellow"); c.box((0, .6, 1.33), (4.6, .85, .07), "wood_pale"); q = [(-3.8, -3.3, 2.85), (3.8, -3.3, 2.85), (3.8, 2.8, 3.6), (-3.8, 2.8, 3.6)]; c.add(q, [(0, 1, 2, 3)], "tin_blue"); c.add([(a, b, z - .08) for a, b, z in q], [(3, 2, 1, 0)], "wood_dark")
    for i in range(7): c.cyl((-1.8 + i * .6, .6, 1.37), (-1.8 + i * .6, .6, 1.62), .08, .1, ["clay", "white", "orange"][i % 3], 9)
    c.obj("coffee_shop", "Market", (-10.5, 8, 0), pi / 2 * 0); sign("sign_coffee", "Market", 3.6, .75, (-10.5, 4.55, 3.15), 0, "wood_dark"); table("table_04", -12, 5.6); table("table_05", -8.6, 5.7); spot("spot_coffee_shop", -10.3, 3.4); lamp(-10.5, 6.6, 2.7)
def riverside():
    b = M(); x0, x1 = river(0) - 11, river(0) + 11; n = 22
    zf = lambda t: .1 + 1.25 * math.sin(pi * t)
    for i in range(n * 2): t = (i + .5) / (n * 2); b.box((x0 + (x1 - x0) * t, 0, zf(t)), (.47, 4.4, .12), "wood_pale" if i % 3 else "wood", (0, -math.atan(1.25 * pi * math.cos(pi * t) / (x1 - x0)), 0))
    for s in (-1, 1):
        for i in range(12): t = i / 11; x = x0 + (x1 - x0) * t; b.cyl((x, s * 2.1, -1.6), (x, s * 2.1, zf(t) + 1.05), .1, .1, "wood_dark", 7)
        b.tube([(x0 + (x1 - x0) * i / 8, s * 2.1, zf(i / 8) + 1.0) for i in range(9)], .07, "red")
    b.obj("bridge", "River"); spot("spot_bridge", river(0), -.6, 1.4); p = M(); L = 9
    for i in range(18): p.box((i * .5, 0, .25), (.46, 2, .09), "wood_pale")
    for i in range(5): [p.cyl((i * 2.1, s, -1.7), (i * 2.1, s, .7), .09, .09, "wood_dark", 7) for s in (-.95, .95)]
    px = river(-14) - 11; p.obj("pier", "River", (px, -14, 0)); spot("spot_pier", px + 6.5, -14, .3, pi / 2)
    m = M(); n = 12; S = [];
    for i in range(n + 1): t = i / n * 2 - 1; w = .62 * (1 - abs(t) ** 2.6); z = .42 + .5 * abs(t) ** 3; S += [(t * 2.9, -w, z), (t * 2.7, -w * .55, z - .5 + .25 * abs(t)), (t * 2.7, w * .55, z - .5 + .25 * abs(t)), (t * 2.9, w, z)]
    for i in range(n):
        for k in range(3): q = (i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4); m.add(S, [q], "wood"); m.add(S, [tuple(reversed(q))], "wood_dark")
    m.box((-.9, 0, .32), (.3, .95, .06), "wood_pale"); m.box((1, 0, .32), (.3, .95, .06), "wood_pale"); d = m.obj("boat_01", "Movable", (px + 6, -16.6, -.75), .1).data; place(d, "boat_02", "Movable", (river(12) + 1, 13, -.75), 1.4); place(d, "boat_03", "Movable", (river(-32) - 2, -33, -.75), 1.9)

# ---------- things ----------
def cow(c, horns=.25):
    m = M(); m.ball((0, 0, 1.05), (.85, .42, .46), c, 14, 9); m.ball((.55, 0, 1.25), (.36, .32, .36), c, 10, 7); m.tube([(.7, 0, 1.2), (1.0, 0, 1.45), (1.15, 0, 1.55)], .22, c, .9); m.ball((1.28, 0, 1.55), (.34, .19, .2), c, 10, 7); m.ball((1.55, 0, 1.48), (.13, .15, .13), "rice_husk", 8, 6)
    for s in (-1, 1): m.ball((1.38, s * .16, 1.65), (.05, .04, .06), "black", 6, 5); m.ball((1.08, s * .27, 1.62), (.06, .16, .07), c, 7, 5); m.tube([(1.15, s * .1, 1.7), (1.05, s * (.1 + horns), 1.78), (.9, s * (.12 + horns * 1.2), 1.95)], .05, "rice_husk", .3)
    for x in (-.55, .5):
        for s in (-1, 1): m.cyl((x, s * .22, 0), (x, s * .22, .9), .09, .12, c, 8); m.cyl((x, s * .22, 0), (x, s * .22, .12), .1, .1, "black", 8)
    m.tube([(-.82, 0, 1.2), (-1.0, 0, .9), (-1.0, 0, .55)], .035, c); m.ball((-1, 0, .5), (.06, .06, .12), "black", 6, 5); return m
def things():
    d = cow("hide").obj("cow_01", "Movable", (-22, -8.5, 0), .5).data; place(d, "cow_02", "Movable", (-25, -9.5, 0), 2.4); d = cow("buffalo", .42).obj("buffalo_01", "Movable", (-27.3, -52, 0), 1.2).data; place(d, "buffalo_02", "Movable", (-26.6, -47, 0), 2.6)
    h = M(); h.box((0, 0, .5), (.32, .22, .34), "white"); h = M(); h.ball((0, 0, .3), (.24, .15, .17), "white", 9, 7); h.ball((.2, 0, .5), (.09, .08, .1), "white", 7, 5); h.ball((.2, 0, .62), (.07, .02, .05), "red", 6, 5); h.cyl((.28, 0, .5), (.38, 0, .48), .03, .005, "orange", 5); h.ball((-.25, 0, .42), (.12, .06, .14), "white", 7, 5); [h.cyl((0, s * .06, 0), (0, s * .06, .18), .015, .015, "orange", 5) for s in (-1, 1)]
    d = h.obj("chicken_01", "Movable", (-7.4, -20.6, 0), 1).data; [place(d, f"chicken_{i + 2:02d}", "Movable", (x, y, 0), r) for i, (x, y, r) in enumerate([(-8.2, -21.4, 2.6), (-6.6, -21.8, 4), (7.5, 9, 1), (8.2, 8.2, 3), (-7, -33.8, .4)])]
    m = M()              # motorbike
    for x in (-.62, .62):
        m.tube([(x + .29 * math.cos(a), 0, .3 + .29 * math.sin(a)) for a in (i * 2 * pi / 10 for i in range(11))], .06, "black"); m.cyl((x, -.03, .3), (x, .03, .3), .17, .17, "metal", 10)
    m.ball((-.1, 0, .5), (.5, .15, .16), "red", 10, 7); m.ball((.42, 0, .66), (.17, .17, .3), "red", 10, 7); m.box((-.28, 0, .74), (.8, .24, .1), "black"); m.cyl((.62, 0, .32), (.42, 0, 1.0), .035, .035, "metal", 6); m.cyl((.42, -.3, 1.03), (.42, .3, 1.03), .025, .025, "black", 6); m.ball((.52, 0, .92), (.09, .1, .1), "window", 8, 6); m.cyl((-.2, .15, .28), (-.85, .15, .34), .045, .05, "metal", 7)
    d = m.obj("motorbike_01", "Movable", (-6.2, 5.4, 0), 1.9).data; [place(d, f"motorbike_{i + 2:02d}", "Movable", (x, y, 0), r) for i, (x, y, r) in enumerate([(8.2, -12.4, .3), (8.2, -11.2, .3), (7.4, 14.6, 1.4)])]
    c = M(); c.box((0, 0, .85), (2.3, 1.2, .1), "wood"); [c.box((0, s * .6, 1.15), (2.3, .06, .5), "wood_pale") for s in (-1, 1)]; c.tube([(1, 0, .8), (2.4, 0, .75), (3.6, 0, 1.0)], .07, "wood_dark")
    for s in (-1, 1):
        c.tube([(.78 * math.cos(a), s * .8, .78 + .78 * math.sin(a)) for a in (i * 2 * pi / 14 for i in range(15))], .06, "wood_dark"); [c.cyl((0, s * .8, .78), (.76 * math.cos(k * .785), s * .8, .78 + .76 * math.sin(k * .785)), .03, .03, "wood_pale", 5) for k in range(8)]
    c.ball((-.2, 0, 1.25), (.95, .5, .42), "straw", 10, 7); c.obj("ox_cart", "Movable", (-25.5, -20, 0), .5)
    y = M(); y.ball((0, 0, .9), (1.7, 1.7, 1.5), "straw", 14, 9); y.cyl((0, 0, 1.8), (0, 0, 3.3), .9, .05, "straw", 12); y.cyl((0, 0, 3), (0, 0, 3.8), .05, .05, "wood_dark", 6); d = y.obj("haystack_01", "Props", (-26, -28, 0)).data; place(d, "haystack_02", "Props", (-25.5, -61, 0), 0, .85)
    w = M(); [w.cyl((0, 0, z), (0, 0, z + .3), .78 - .02 * i, .78, "stone", 14) for i, z in enumerate((0, .3, .6))]; w.cyl((0, 0, .9), (0, 0, .91), .62, .62, "black", 14); [w.cyl((s * .72, 0, .8), (s * .72, 0, 2.3), .06, .06, "wood_dark", 6) for s in (-1, 1)]; w.cyl((-.8, 0, 2.2), (.8, 0, 2.2), .06, .06, "wood_dark", 6); w.cyl((0, 0, 2.2), (0, 0, 1.4), .015, .015, "straw", 5); w.cyl((0, 0, 1.1), (0, 0, 1.4), .14, .18, "wood", 9); w.obj("well", "Props", (7, 4.8, 0)); spot("spot_well", 5, 5.6)
    t = tree(1.7); t.obj("big_tree", "Trees", (8.6, -4.8, 0), 0, 1.75); b = M(); b.box((0, 0, .46), (2.4, .6, .08), "wood_pale"); [b.box((a, 0, .22), (.12, .5, .44), "stone") for a in (-.9, .9)]; b.obj("bench_01", "Props", (5.6, -5.4, 0), pi / 2); spot("spot_big_tree", 5.2, -7.6); spot("spot_crossroads", 0, -1)
    s = M(); s.cyl((0, 0, 0), (0, 0, 1.3), .1, .1, "gold", 8); s.box((0, 0, 1.35), (.8, .8, .1), "red"); s.box((0, .1, 1.65), (.5, .4, .5), "yellow_wall"); s.roof(.9, .9, .5, 1.9, "roof_gold", "leaf_gold", trim="gold", th=.05); s.tube([(0, 0, 2.35), (0, 0, 2.6), (0, .02, 2.9)], .05, "gold", .2); s.obj("spirit_house", "Props", (-7.3, -10.6, 0), pi / 2)
    p = M(); p.cyl((0, 0, 0), (0, 0, 7), .13, .1, "concrete", 8); p.box((0, 0, 6.5), (1.7, .1, .1), "wood_dark"); [p.cyl((x, 0, 6.55), (x, 0, 6.75), .05, .05, "white", 6) for x in (-.75, 0, .75)]; ys = [-66, -50, -34, -18, -3.6, 12, 28]; d = p.obj("power_pole_01", "Props", (4.3, ys[0], 0)).data; [place(d, f"power_pole_{i + 2:02d}", "Props", (4.3, v, 0)) for i, v in enumerate(ys[1:])]
    w = M(); [w.tube([(4.3 + x, a, 6.75), (4.3 + x, (a + c) / 2, 6.25), (4.3 + x, c, 6.75)], .018, "black", 1, 4) for a, c in zip(ys, ys[1:]) for x in (-.75, 0, .75)]; w.obj("power_lines", "Props"); [lamp(3.5, v, 5.6) for v in ys[1:]]
    f = M()              # bamboo fences beside the yards
    for x, a, c in [(-5.6, -26, -20.6), (-5.6, -40, -33.6), (-5.4, -13.2, -11), (5.9, -39, -36), (5.9, -52, -45), (5.9, 16.5, 23), (-5.9, 14, 24)]:
        n = max(2, int((c - a) / .32)); [f.box((x, a + (c - a) * i / n, .5), (.05, .1, 1.0 + .1 * (i % 2)), "wood_pale") for i in range(n + 1)]; [f.box((x + .05, (a + c) / 2, z), (.05, c - a, .07), "wood_pale") for z in (.35, .8)]
    f.obj("fences", "Props"); k = M(); k.cyl((0, 0, 0), (0, 0, 2), .05, .05, "wood_dark", 6); k.cyl((-.8, 0, 1.5), (.8, 0, 1.5), .04, .04, "wood_dark", 6); k.box((0, 0, 1.25), (.62, .24, .8), "blue"); k.ball((0, 0, 1.95), (.24, .24, .26), "straw", 10, 7); k.cyl((0, 0, 2.05), (0, 0, 2.4), .5, .03, "rice_husk", 12); [k.box((s * .55, 0, 1.48), (.5, .2, .24), "blue") for s in (-1, 1)]; k.obj("scarecrow", "Props", (-42, -43, .1), .7); spot("spot_rice_field", -28.2, -43)

def export():
    for o in bpy.context.scene.objects: o.select_set(False)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_yup=True, export_apply=False, export_lights=False, export_cameras=False, export_animations=False); shrink(GLB)
def shrink(path):
    """Makes the map file much smaller: directions and points are kept as small whole numbers, and paint positions only where there is a picture or a sign.
    Points: each piece says in "extras" q = [size of one step x, y, z, start x, y, z]. unpackMap() in map.js and village.js reads it. Pieces over 60 m stay as they are."""
    import json, struct, numpy as np
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]; A, V, mats = j["accessors"], j["bufferViews"], j.get("materials", []); small, unused, kept = set(), set(), set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            a = p["attributes"]; small.add(a["NORMAL"]) if "NORMAL" in a else None; mt = mats[p["material"]] if "material" in p else {}; uv = a.get("TEXCOORD_0")
            if uv is None: continue
            if "sign" in m["name"] or "baseColorTexture" in mt.get("pbrMetallicRoughness", {}) or re.match(r"water|fall|flow|pool|screen", mt.get("name", "")): kept.add(uv)
            else: unused.add(uv); del a["TEXCOORD_0"]
    points = {}
    for m in j["meshes"]:
        for p in m["primitives"]:
            i = p["attributes"]["POSITION"]; a = A[i]; size = [h - l for l, h in zip(a["min"], a["max"])]
            if max(size) < 60: step = [max(s, 1e-6) / 65534 for s in size]; points[i] = (step, [(l + h) / 2 for l, h in zip(a["min"], a["max"])]); p.setdefault("extras", {})["q"] = [float("%.9g" % v) for v in points[i][0] + points[i][1]]
    unused -= kept; out = bytearray(); views = []
    def put(raw, target=None):
        while len(out) % 4: out.append(0)
        v = dict(buffer=0, byteOffset=len(out), byteLength=len(raw)); v.update({"target": target} if target else {}); out.extend(raw); views.append(v); return len(views) - 1
    img = {i["bufferView"] for i in j.get("images", []) if "bufferView" in i}; raw = lambda k: data[V[k].get("byteOffset", 0):V[k].get("byteOffset", 0) + V[k]["byteLength"]]; order = [i for i in range(len(A)) if i not in unused]; new = {o: k for k, o in enumerate(order)}
    for i in order:
        a = A[i]; r = raw(a["bufferView"]); t = V[a["bufferView"]].get("target")
        if i in small: q = np.frombuffer(r, "<f4").reshape(-1, 3); z = np.zeros((len(q), 4), "i1"); z[:, :3] = np.clip(np.round(q * 127), -127, 127); r = z.tobytes(); a.update(componentType=5120, normalized=True); a.pop("min", None); a.pop("max", None)
        if i in points: q = np.frombuffer(r, "<f4").reshape(-1, 3); r = np.clip(np.round((q - np.array(points[i][1])) / np.array(points[i][0])), -32767, 32767).astype("<i2").tobytes(); a["componentType"] = 5122      # min and max stay in metres, story.py reads them
        a["bufferView"] = put(r, t); a.pop("byteOffset", None)
        if i in small: views[-1]["byteStride"] = 4
    for im in j.get("images", []): im["bufferView"] = put(raw(im["bufferView"]))
    j["accessors"] = [A[i] for i in order]
    for m in j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: new[v] for k, v in p["attributes"].items()}
            if "indices" in p: p["indices"] = new[p["indices"]]
    while len(out) % 4: out.append(0)
    j["bufferViews"] = views; j["buffers"] = [{"byteLength": len(out)}]; e = set(j.get("extensionsUsed", [])) | {"KHR_mesh_quantization"}; j["extensionsUsed"] = sorted(e); j["extensionsRequired"] = sorted(set(j.get("extensionsRequired", [])) | {"KHR_mesh_quantization"}); t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); t += b" " * (-len(t) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(out)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(out), 0x004E4942) + out)

if __name__ == "__main__":
    if os.path.exists(BLEND) and "--force" not in sys.argv: sys.exit("village.blend is already here. Use add_to_village.py to add things.")
    bpy.ops.wm.read_factory_settings(use_empty=True); make_materials()
    for n, c in dict(leaf_a="#4aa548", leaf_b="#3a8f4c", leaf_c="#6ab545").items(): mat(n, c)
    ground(); road("road_main", [(0, -110), (0, -40), (.8, -20), (0, 0), (0, 36)], 6.4); road("road_east", [(-46, 0), (0, 0), (47.5, 0)], 5.4, z=.075); road("road_river", [(69, 0), (110, 0)], 5, z=.075); road("road_school", [(-33, 1), (-33, 9)], 4, z=.06); road("path_pier", [(43.5, 0), (42.6, -8), (46, -14)], 2.6, z=.06); road("path_fields", [(-26.5, 0), (-27.5, -30), (-27, -66)], 2.8, z=.06); yard("yard_pagoda", 0, 57, 38, 38, "pave", .045)
    fields(); houses(); pagoda(); school(); market(); riverside(); things(); plants()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); export()
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH")
    print("VILLAGE objects", len(bpy.context.scene.objects), "triangles", tri, "glb MB", round(os.path.getsize(GLB) / 1e6, 1))
