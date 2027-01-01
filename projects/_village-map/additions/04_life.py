"""More life, made only from the parts in parts.py: rooms, balconies, walls, the river. Run once, after 03_decor.py."""
exec(open(PARTS).read()); R2.seed(77)
# ---------- rooms: name, width, depth, windows (x, z, width) ----------
ROOMS = [("rent", 0, 5, 4.6, [(1.1, 1.8, 1.2)]), ("home", 1, 8, 5.6, [(-2.6, 1.8, 1.3), (2.6, 1.8, 1.3)]), ("kitchen", 2, 7, 5, [(-.3, 1.9, 1.6)]), ("class", 3, 9.5, 7, [(-3.9, 1.9, 1.2), (3.9, 1.9, 1.2)]), ("office", 4, 8.5, 6, [(-2.2, 1.9, 2.4), (1.6, 1.9, 2.4)]), ("hospital", 5, 7, 5, [(1.6, 1.9, 1.5)]), ("shop", 6, 7.5, 5.4, []), ("karaoke", 7, 7.5, 5, [])]
for name, i, w, d, win in ROOMS:
    X, Y = i * 40, 400; back = Y + d / 2 - .02; L, Rt = X - w / 2 + .02, X + w / 2 - .02
    m = M(); m.box((0, -d / 2 - 2.7, -.1), (w + 4, 5, .2), "floor_wood" if name in ("home", "karaoke") else "floor_tile"); m.obj("room_floor_" + name, "Rooms", (X, Y, 0))
    for x, z, ww in win: hang(f"curtain{i % 4}", X + x, back - .16, z + .78, 0, (ww + .5) / 2)
    if name not in ("kitchen", "hospital", "shop"): hang(f"rug{i % 4}", X, Y - .55, .002, 0, 1)
    if name != "hospital": [hang("fairylights", X + e * w * .25, back - .03, 3.12, 0, w / 6.1) for e in (-1, 1)]
    hang("clock", X + {"rent": -.1, "home": 1.65, "kitchen": 1.35, "class": 2.95, "office": -.25, "hospital": .2, "shop": -.1, "karaoke": 1.75}[name], back, {"home": 2.5, "class": 2.9}.get(name, 2.75), 0, 1)
    for s, x, r in ((-1, L, Wt), (1, Rt, E)):
        hang(f"poster{(i + (s > 0)) % 4}", x, Y + .1, 1.9, r, 1); hang("walllantern", x, Y - .9, 2.3, r, 1); hang("calendar" if s < 0 else "krama_wall", x, Y + 1.0, 1.95, r, 1) if name != "hospital" else None
        hang(["pot4", "pot6", "pot3", "pot7"][(i + s) % 4], x - s * .4, Y - d / 2 + .75, 0, 0, 1.15)
    hang("hangplant", X - w / 2 + .55, Y + .2, 2.6, 0, 1.1); hang("hangplant", X + w / 2 - .55, Y - .5, 2.6, 0, 1.1)
H = lambda i: i * 40
hang("shelf", H(0) - .15, 402.27, 2.35, 0, .7); hang("cushions", H(0) - 2.0, 399.6, 0, .3, .9); hang("toys", H(1) + 3.1, 399.4, 0, 0, 1); hang("cushions", H(1) - 3.2, 399.5, 0, 0, 1); hang("floorlamp", H(1) + 2.55, 402.3, 0); hang("cat", H(1) + 1.75, 400.9, 0, .5, 1); hang("hangplant", H(2) + 1.3, 401.9, 2.2)
hang("bananas", H(2) - 2.9, 400.3, 0); hang("fruitbaskets", H(2) - 2.75, 399.3, 0, 0, .8); hang("shelf", H(2) - 2.45, 402.47, 2.05, 0, .8); hang("shelf", H(4) - 3.65, 402.97, 1.9, 0, .8); hang("floorlamp", H(4) + 3.4, 402.4, 0); hang("planter", H(4) + .1, 402.55, 0, 0, .8); hang("toys", H(5) + 2.9, 399.6, 0); hang("pot1", H(5) + .1, 402.0, .8, 0, .6); hang("crates", H(6) - 2.3, 399.9, 0, .2, .9); hang("starlamp", H(7) - 3.1, 402.3, 2.3); hang("starlamp", H(7) + 3.1, 402.3, 2.3); hang("floorlamp", H(7) - 3.2, 401.9, 0); [hang(f"poster{k}", H(3) + x, 403.46, 1.3, 0, .8) for k, x in enumerate((-4.3, -3.5, 3.5, 4.3))]
rope((H(7) - 3.6, 400.4, 3.2), (H(7) + 3.6, 400.4, 3.2), "lanterns", .25, .8); rope((H(6) - 3.6, 400.6, 3.2), (H(6) + 3.6, 400.6, 3.2), "flags", .25); rope((H(3) - 4.6, 401.6, 3.2), (H(3) + 4.6, 401.6, 3.2), "flags", .3)
# ---------- shop houses: every balcony, every wall ----------
for s in [o for o in bpy.data.objects if re.match(r"spot_shop_", o.name)]:
    o = bpy.data.objects[s.name[5:]]; rz = s.rotation_euler.z; q = Euler((0, 0, rz)).to_matrix(); f = -5.5; R2.seed(o.name); P = lambda a, b: ((o.location + q @ Vector((a, b, 0))).x, (o.location + q @ Vector((a, b, 0))).y)
    for k in range(1, round((max(v.co.z for v in o.data.vertices) - 1.5) / 3.5)):
        b = 3.5 * k + .12; u = PK([0, 1, 2])
        for e in (-1, 1) if k > 1 else ():  # not on the first floor: the shop sign is there
            hang("balconyplants", *P(e * 1.45, f - .12), b + .78, rz, .95) if (u + e) % 3 else hang("balconylaundry", *P(e * 1.3, f + .3), b + 1.95, rz, 1)
        hang(PK(["pot4", "pot6", "birdcage", "pot3"]), *P(.35, f + .5), b + .08, rz, .8)
        if k == 1: [hang("starlamp" if u else "walllantern", *P(e * 2.3, f - .02), b + 2.3, rz, 1) for e in (-1, 1)]
    for e in (-1, 1): hang(f"poster{PK([0, 1, 2, 3])}", *P(e * 2.47, f - .02), 1.9, rz, .42); hang("walllantern", *P(e * 2.55, f - .02), 2.75, rz, .8)
    hang("clock", *P(0, f + 4.5), 2.95, rz, .9); hang("hangplant", *P(-2.0, f + .6), 2.35, rz, .9); hang("hangplant", *P(2.0, f + .6), 2.35, rz, .9)
# ---------- village houses: walls and porches ----------
for o in [o for o in bpy.data.objects if re.match(r"house_(mae|\d\d)$", o.name) and "05" not in o.name]:
    rz = o.rotation_euler.z; q = Euler((0, 0, rz)).to_matrix(); P = lambda a, b: ((o.location + q @ Vector((a, b, 0))).x, (o.location + q @ Vector((a, b, 0))).y)
    for a, t in ((2.7, "pot1"), (-2.9, "pot4"), (1.2, "pot2"), (.3, "pot0")): hang(t, *P(a, -4.9), 2.36, rz, .8)
    hang("hangplant", *P(2.9, -5.5), 3.75, rz, 1); hang("hangplant", *P(-2.9, -5.5), 3.75, rz, 1); hang("birdcage", *P(3.0, -4.3), 2.36, rz, .8); hang("starlamp", *P(0, -5.75), 4.0, rz, 1)
# ---------- the river ----------
rv = lambda y: 58 + 5 * math.sin(y / 26); wz = -.6
for y in range(-118, 84, 7):
    for e in (-1, 1):
        if R2.random() < .8 and abs(y) > 4: hang("lotuspads", rv(y) + e * U(5.4, 6.6), y + U(-2, 2), wz, U(0, 6), U(.8, 1.3))
for k, (y, e, t) in enumerate([(-22, 2.5, "festivalboat"), (-9.5, 3.2, "roofboat"), (11, -2.2, "festivalboat"), (21, 2, "roofboat"), (33, -1, "festivalboat"), (-38, -2, "roofboat"), (-52, 2, "festivalboat"), (-70, -2.5, "festivalboat"), (-77, 2.2, "roofboat"), (-86, -3, "festivalboat"), (-93, 1.5, "roofboat"), (-102, -2, "festivalboat"), (48, 1, "roofboat")]): hang(t, rv(y) + e, y, wz, pi / 2 + .12 * math.sin(k * 2.1), 1)
for y in (-28, -5.5, 17, 27, -64, -97): hang("fishnet", rv(y) - 6.6, y, wz, .4)
for y in range(-112, -58, 9): mast(77.9, y, 4.4); rope((77.9, y, 4.3), (77.9, y + 9, 4.3), "lanterns", .5)
# ---------- a welcome gate at the south end of the village ----------
for e in (-1, 1): mast(e * 4.4, -60, 5.6); mast(e * 4.0, -60, 5.2); [put("planter", e * 5.2, -60 + k * 1.2, pi / 2) for k in (-1, 0, 1)]
rope((-4.4, -60, 5.5), (4.4, -60, 5.5), "lanterns", .5); rope((-4.4, -60, 4.6), (4.4, -60, 4.6), "flags", .4)
save_list(); print("LIFE", {k: v for k, v in sorted(COUNT.items())})
