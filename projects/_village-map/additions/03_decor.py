"""Decoration for the whole map, made only from the parts in parts.py: round every house, road, shop,
market stall, pagoda and pond. Run once with add_to_village.py, after 01_town.py and 02_rooms.py."""
exec(open(PARTS).read())
# ---------- round every village house ----------
for o in [o for o in bpy.data.objects if re.match(r"house_(mae|river|\d\d)$", o.name)]:
    rz = o.rotation_euler.z; q = Euler((0, 0, rz)).to_matrix(); P = lambda a, b: ((o.location + q @ Vector((a, b, 0))).x, (o.location + q @ Vector((a, b, 0))).y)
    def at(k, a, b, r=0, s=1, rad=.3, **kw): x, y = P(a, b); return put(k, x, y, rz + r, s, rad, **kw)
    seed = len(o.name) + sum(map(ord, o.name)); R2.seed(seed)
    for a in (-3.1, -2.45, .5, 1.1, 1.75, 2.4, 3.1): at(PK(POTS), a, -6.35 + U(-.1, .1), 0, U(.85, 1.2), .2)
    for a in (-4.4, 4.4):
        for b in (-5, -3.2, -1.4, .4, 2.2): at(PK(["pot3", "pot4", "flowers0", "flowers2", "flowers4", "planter"]), a, b, pi / 2, 1, .25)
    for a in [-6.6, -4.55, -2.5, 3.3, 5.35]: at("fenceflower" if seed % 2 else "fence", a, -7.3, 0, 1, .2)
    at("laundry", -6.0, .5, pi / 2, 1, .6); at("teabed", 1.6, -.2, 0, 1, .5) if not seed % 2 else at("hammock", 1.3, -1.6, 0, 1, .6); at("garden", 6.3, 1.2, pi / 2, 1, .9); at("stove", -2.2, -1.4, 0, 1, .3); at("firewood", -2.3, 1.8, 0, 1, .5); at("buckets", 3.9, -3.9, U(0, 6)); at("shoes", -.3, -5.95, 0, 1, .15); at("broom", 2.9, -5.3, U(0, 6), 1, .15); at("drying", -5.7, -4.6, pi / 2, 1, .7); at("sacks", 2.5, 1.9, 0, 1, .4)
    at("spirit", 5.9, -5.7, 0, 1, .4); at("birdcage", -4.1, -6.4, 0, 1, .15); at(PK(["dog", "dog2", "cat", "cat2"]), U(-2.5, 3), -6.9, U(-1, 1), 1.1, .25); at("ducks", -6.9, -2.6, U(0, 6), 1, .5) if seed % 3 == 0 else at("cartwheel", 3.6, 3.95, 0, 1, .3); at("crates", 4.8, -2.3, pi / 2, 1, .5); at("trough", -6.2, 3.6, pi / 2)
    z = 2.3 + 2.05 if "05" not in o.name and "river" not in o.name else 1.9 + 2.05; f = lambda a, b, c: (*P(a, b), c); w = 3.6 if "05" not in o.name else 3.2; rope(f(-w, -6.1, z), f(w, -6.1, z), "lanterns" if seed % 2 else "flags", .25, .9 if seed % 2 else None)
R2.seed(5)

# ---------- main road, east road, market, school, pagoda ----------
for y in range(-50, 31, 9):
    for e in (-1, 1): put("lanternpost", e * 4.2, y + (2 if e > 0 else 0), 0 if e < 0 else pi, 1, .25) or put("flagpole", e * 4.6, y + 1.2, 0, 1, .2)
for i, y in enumerate(range(-46, 31, 11)):
    a, b = (-4.8, y), (4.8, y)
    for x, yy in (a, b): mast(x, yy, 4.6)
    rope((*a, 4.5), (*b, 4.5), "flags" if i % 2 else "lanterns", .7)
for x in range(10, 52, 8):
    for e in (-1, 1): put("lanternpost", x, e * 3.9, pi / 2 * e, 1, .25)
    if x % 16 == 10: mast(x, -4.3, 4.6); mast(x, 4.3, 4.6); rope((x, -4.3, 4.5), (x, 4.3, 4.5), "flags", .6)
for x, y, r in ((4.6, 4.4, .3), (-4.6, -4.6, 2.9), (5, -19, 0), (-5, 29, .4), (50, 4.6, .5)): put("signpost", x, y, r, 1, .3)
M0 = (21, -13.6)
for i, (x, y) in enumerate([(11, -5.5), (31, -5.5), (11, -21.5), (31, -21.5)]): mast(x, y, 5)
for a, b, w in (((11, -5.5), (31, -21.5), "lanterns"), ((31, -5.5), (11, -21.5), "lanterns"), ((11, -5.5), (31, -5.5), "flags"), ((11, -21.5), (31, -21.5), "flags"), ((11, -5.5), (11, -21.5), "flags"), ((31, -5.5), (31, -21.5), "flags")): rope((*a, 4.9), (*b, 4.9), w, .8)
for _ in range(260): put(PK(["fruitbaskets", "crates", "sacks", "bananas", "icebox", "pot0", "pot2", "buckets", "fruitbaskets"]), U(9, 33), U(-25, -3.5), PK([0, pi / 2, pi, E]), U(.9, 1.1), .6, clear=2.3) if sum(COUNT.get(k, 0) for k in ("crates", "fruitbaskets", "icebox", "bananas")) < 75 else None
for x, y in ((9.5, -9), (33, -12), (26, -24.5)): put("parasol", x, y, 0, 1, .5)
for o in [o for o in bpy.data.objects if re.match(r"stall_\w+$", o.name) and o.type == "MESH"]:
    q = Euler((0, 0, o.rotation_euler.z)).to_matrix()
    for a, b, k in ((-1.9, -1.0, "fruitbaskets"), (1.9, -1.0, "crates"), (-2.0, .3, "sacks"), (2.0, .4, "icebox")): p = o.location + q @ Vector((a, b, 0)); put(k, p.x, p.y, o.rotation_euler.z, .95, .3)
for i in range(9): put(PK(["planter", "pot0", "pot1", "pot2"]), -38 + i * 2, 15.2 - .2, 0, 1, .3)
for x in (-37, -33, -27, -23): put("flagpole", x, 9.5, 0, 1, .2)
mast(-39, 9, 5); mast(-21, 9, 5); rope((-39, 9, 4.9), (-21, 9, 4.9), "flags", .8)
for y in range(36, 46, 3):
    for e in (-1, 1): put(PK(["pot2", "pot5", "planter"]), e * 3.6, y, pi / 2, 1.1, .3); put("flagpole", e * 5.2, y + 1.4, 0, 1.1, .2)
for e in (-1, 1): mast(e * 6, 35.5, 5.4); mast(e * 6, 43.5, 5.4); rope((e * 6, 35.5, 5.3), (e * 6, 43.5, 5.3), "flags", .6)
rope((-6, 35.5, 5.3), (6, 35.5, 5.3), "lanterns", .6); rope((-6, 43.5, 5.3), (6, 43.5, 5.3), "flags", .7)
# the big tree, the well, the coffee shop, the pier and the bridge
for k in range(14): a = k * 2 * pi / 14; put(PK(["flowers0", "flowers1", "flowers3", "flowers5", "rocks"]), 5.2 + 3.9 * math.cos(a), -7.6 + 6 + 3.9 * math.sin(a), 0, 1, .2)
for a, b in (("spot_coffee_shop", 3.2), ("spot_well", 2.4), ("spot_big_tree", 2.6)):
    s = get(a); q = Euler((0, 0, s.rotation_euler.z)).to_matrix()
    for i, dx in enumerate((-4.2, -3.3, -2.6, 2.6, 3.3, 4.2)): p = s.location + q @ Vector((dx, b + .3 * (i % 2), 0)); put(PK(POTS + ["aboard"]), p.x, p.y, 0, 1, .2)
for e in (-1, 1): rope((52, e * 1.9 - .6, 3.4), (64, e * 1.9 - .6, 3.4), "lanterns", .5); [mast(x, e * 1.9 - .6, 3.5) for x in (51.9, 64.1)]
# gardens and wild flowers over the grass
n = 0
for _ in range(5200):
    x, y = U(-48, 92), U(-62, 46); z, on = top(x, y)
    if z is None or not on.startswith("ground") or on.startswith("ground_far") or abs(x - 58 - 5 * math.sin(y / 26)) < 11 or abs(x) < 3.6 or not free(x, y, .15, .9): continue
    put(PK(["tuft0", "tuft1", "tuft2", "tuft0", "tuft1", "flowers0", "flowers1", "flowers2", "flowers4", "flowers5", "rocks"]), x, y, U(0, 6.3), U(.8, 1.4), .12, z, True); n += 1
    if n > 1250: break

# ---------- town ----------
for s in [o for o in bpy.data.objects if re.match(r"spot_shop_", o.name)]:
    rz = s.rotation_euler.z; q = Euler((0, 0, rz)).to_matrix(); R2.seed(s.name); P = lambda a, b: ((s.location + q @ Vector((a, b, 0))).x, (s.location + q @ Vector((a, b, 0))).y); k = s.name
    for a, b, t in ((-2.3, 2.6, PK(POTS)), (2.35, 2.6, PK(POTS)), (-1.9, 2.75, "pot0"), (2.3, 1.7, "aboard"), (-2.3, 1.5, PK(["bin", "icebox", "vending", "planter", "pot4"])), (-2.5, .4, PK(["pot3", "pot6"])), (1.8, 2.85, {"books": "newsrack", "mart": "crates", "noodle": "buckets", "tea": "icebox", "coffee": "planter"}.get(k.split("_")[2], "pot1"))): put(t, *P(a, b), rz, 1, .2, clear=1.5)
    rope((*P(-2.5, 1.55), 2.72), (*P(2.5, 1.55), 2.72), "lanterns" if len(k) % 2 else "flags", .12, .7 if len(k) % 2 else .36)
for x in range(118, 288, 14):
    if 152 < x < 170 or 224 < x < 242: continue
    mast(x, -6.6, 6.2); mast(x, 6.6, 6.2); rope((x, -6.6, 6.1), (x, 6.6, 6.1), ["flags", "lanterns"][x // 14 % 2], .9)
for n, r, kinds in (("spot_cafe_town", 5.5, ["coffeetable", "planter", "pot4", "aboard", "pot1"]), ("spot_cafe_terrace", 5, ["coffeetable", "planter", "pot2"]), ("spot_park", 9, ["flowers0", "flowers2", "flowers4", "planter", "rocks", "cat", "dog"]), ("spot_playground", 9, ["flowers1", "flowers5", "pot1", "buckets"]), ("spot_university_yard", 12, ["planter", "pot3", "pot5", "newsrack", "flowers3"]), ("spot_university_gate", 8, ["planter", "pot3", "flagpole"]), ("spot_hospital", 9, ["planter", "pot3", "pot5", "bin"]), ("spot_bus_station", 9, ["newsrack", "vending", "bin", "planter", "icebox", "cone"]), ("spot_petrol_station", 8, ["cone", "vending", "bin", "planter"]), ("spot_riverside", 9, ["planter", "pot2", "parasol", "coffeetable", "bin", "icebox"]), ("spot_rooms_for_rent", 7, ["pot0", "pot1", "laundry", "buckets", "pot6", "cat2", "bin"]), ("spot_wedding_gate", 8, ["planter", "pot2", "flagpole", "lanternpost"]), ("spot_night_market_gate", 7, ["pot1", "planter", "icebox", "parasol", "lanternpost"]), ("spot_night_market", 10, ["fruitbaskets", "crates", "icebox", "pot2", "parasol"]), ("spot_football", 14, ["cone", "icebox", "buckets"])):
    s = get(n); got = 0; q = Euler((0, 0, s.rotation_euler.z)).to_matrix()
    for _ in range(260):
        v = Vector((U(-r, r), U(1.5, r), 0)) if _ % 5 else Vector((PK([-1, 1]) * U(2.4, r), U(-3, 2), 0)); p = s.location + q @ v
        if put(kinds[got % len(kinds)], p.x, p.y, s.rotation_euler.z + PK([0, 0, pi / 2]), 1, .55, clear=2.0): got += 1
        if got > r * 2.2: break
nm = get("spot_night_market").location
for i in range(4): a, b = (nm.x - 18, nm.y - 10 + i * 7, 4.6), (nm.x + 18, nm.y - 10 + i * 7, 4.6); mast(*a[:2], 4.8); mast(*b[:2], 4.8); rope(a, b, "lanterns", 1.0)
n = 0
for _ in range(2600):
    x, y = U(70, 292), U(-100, 100); z, on = top(x, y)
    if z is None or not on.startswith(("ground_town", "ground", "yard_park", "football")) or "far" in on or "football" in on or not free(x, y, .15, 1.0): continue
    put(PK(["tuft0", "tuft1", "tuft2", "flowers0", "flowers1", "flowers3", "rocks"]), x, y, U(0, 6.3), U(.9, 1.5), .12, z, True); n += 1
    if n > 750: break
print("DECOR", sum(COUNT.values()), "strings", nS[0], dict(sorted(COUNT.items())))
