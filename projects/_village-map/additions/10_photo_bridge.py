"""The photo bridge over the village river, in place of the small old bridge. 37 m long, something to photograph from every side:
naga gates, umbrella sky, flower heart balcony, golden pavilion, swing in a flower ring, flower tunnel, lit arches, and a photo deck on the water.
Run once, after 09_parts_store.py."""
exec(open(PARTS).read()); R2.seed(1010); save_list()
def gone(*names):
    for n in names:
        for o in [o for o in bpy.data.objects if re.fullmatch(n, o.name)]: bpy.data.objects.remove(o, do_unlink=True)
gone("bridge", "decor_lanterns_06[36]", "decor_mast_06[4578]", "decor_mast_0(39|40)", "decor_flags_041", "decor_lanternpost_027", "decor_fishnet_002"); t = get("tree_12"); t.location.x -= 4.5; t.location.y -= 5.2
X0, X1, A, B_, TOP, W = 36.0, 73.0, 46.5, 62.5, 1.94, 2.5      # start, end, flat part from A to B_, height, half width
def h(x): u = (x - X0) / (A - X0) if x < A else (X1 - x) / (X1 - B_) if x > B_ else 1; u = max(0, min(1, u)); return .13 + (TOP - .13) * u * u * (3 - 2 * u)
def slope(x): return math.atan((h(x + .05) - h(x - .05)) / .1)
CX, HX, SX = 55.3, 49.9, 60.7      # pavilion, heart balcony (north), swing balcony (south)
n_ = [0]
def part(k, x, y, rz=0, z=None, s=1, tilt=0):
    COUNT[k] = COUNT.get(k, 0) + 1; o = place(KIND[k], f"decor_{k}_{COUNT[k]:03d}", "Decor", (x, y, h(x) if z is None else z), rz, s)
    if tilt: o.rotation_euler = (Euler((0, -tilt, 0)).to_matrix() @ Euler((0, 0, rz)).to_matrix()).to_euler()
    return o
# ---------- deck, arches, piers ----------
m = M(); N_ = 78
for i in range(N_):
    x = X0 + (i + .5) * (X1 - X0) / N_; a = (0, -slope(x), 0); m.box((x, 0, h(x) - .06), (.485, 2 * W, .12), ("wood_pale", "wood_pale", "wood")[i % 3], a)
    for e in (-1, 1): m.box((x, e * (W - .32), h(x) + .004), (.49, .16, .012), "lacquer", a); m.box((x, e * W, h(x) - .12), (.50, .18, .34), "ivory", a); m.box((x, e * (W + .1), h(x) - .05), (.50, .04, .08), "gold", a)
for x in (A + .9, HX + 2.2, SX - 1.9, B_ - .6):      # lotus pictures in the floor
    m.cyl((x, 0, h(x)), (x, 0, h(x) + .012), .72, .72, "ivory", 20); [m.ball((x + .42 * math.cos(k * pi / 4), .42 * math.sin(k * pi / 4), h(x) + .012), (.2 if k % 2 else .17, .2 if k % 2 else .17, .012), "petal_pink" if k % 2 else "petal_rose", 8, 4) for k in range(8)]; m.cyl((x, 0, h(x) + .01), (x, 0, h(x) + .03), .17, .17, "petal_yellow", 12)
PIER = [46.6, 51.9, 58.7, 64.0, 69.0]
def side(xa, xb, base, rise):      # a stone side with an arch under it, on both sides of the bridge
    n = 14; L = xb - xa - .7
    for e in (-1, 1):
        y = e * (W - .06); pts = [(xa + .35 + L * i / n, base + rise * math.sin(pi * i / n) ** .62) for i in range(n + 1)]
        for (a, za), (b, zb) in zip(pts, pts[1:]):
            m.add([(a, y, za), (b, y, zb), (b, y, h(b) - .2), (a, y, h(a) - .2)], [(0, 1, 2, 3), (3, 2, 1, 0)], "ivory"); m.add([(a, y, za), (b, y, zb), (b, 0, zb), (a, 0, za)], [(0, 1, 2, 3), (3, 2, 1, 0)], "ivory")
            m.cyl((a, y + e * .05, za), (b, y + e * .05, zb), .07, .07, "lacquer", 6)
        for i in range(1, n): a, za = pts[i]; m.ball((a, y + e * .13, za + .12), (.055, .055, .055), "lantern_gold", 6, 4)
        c = (xa + xb) / 2; zt = (base + rise + h(c) - .25) / 2 + .06; m.ball((c, y + e * .03, zt), (.16, .05, .13), "gold", 8, 5)
for a, b in zip(PIER, PIER[1:]): base = -.45; side(a, b, base, min(h(a), h(b), h((a + b) / 2)) - .48 - base)
for x in PIER:
    m.box((x, 0, -1.0), (.9, 2 * W + .5, 1.5), "stone"); m.box((x, 0, -.22), (1.02, 2 * W + .7, .14), "gold"); m.box((x, 0, (h(x) - .3) / 2), (.7, 2 * W - .05, h(x) - .1), "ivory")
    for e in (-1, 1): m.cyl((x, e * (W + .12), -1.7), (x, e * (W + .12), h(x) - .1), .22, .17, "ivory", 10); m.cyl((x, e * (W + .12), h(x) - .22), (x, e * (W + .12), h(x) - .04), .26, .26, "gold", 10)
for a, b in ((X0, PIER[0]), (PIER[-1], X1)):      # the solid ends on land
    for i in range(12): p, q = a + (b - a) * i / 12, a + (b - a) * (i + 1) / 12; [m.add([(p, e * (W - .06), -.5), (q, e * (W - .06), -.5), (q, e * (W - .06), h(q) - .1), (p, e * (W - .06), h(p) - .1)], [(0, 1, 2, 3), (3, 2, 1, 0)], "ivory") for e in (-1, 1)]
# ---------- two round balconies and the wider middle ----------
def balcony(x, e, r=2.15):
    y0 = e * (W - .1); n = 14; P = [(x + r * math.cos(k * pi / n), y0 + e * r * math.sin(k * pi / n)) for k in range(n + 1)]; z = TOP; base = len(P); o = [(p, q, z) for p, q in P]; u = [(p, q, z - .26) for p, q in P]
    f = tuple(range(base)) if e > 0 else tuple(reversed(range(base))); m.add(o, [f], "wood_pale"); m.add(u, [tuple(reversed(f))], "wood"); m.add([(p, q, z + .004) for p, q in [(x + (r - .28) * math.cos(k * pi / n), y0 + e * (r - .28) * math.sin(k * pi / n)) for k in range(n + 1)]], [f], "petal_pink" if e > 0 else "petal_lilac")
    for k in range(n): m.cyl((*P[k], z - .13), (*P[k + 1], z - .13), .15, .15, "ivory", 7); m.cyl((*P[k], z - .02), (*P[k + 1], z - .02), .05, .05, "gold", 6)
    m.cyl((x, e * (W + .75), -1.7), (x, e * (W + .75), z - .9), .34, .3, "ivory", 12); m.cyl((x, e * (W + .75), z - .9), (x, e * (W + .75), z - .24), .3, 1.15, "ivory", 14); m.cyl((x, e * (W + .75), -.5), (x, e * (W + .75), -.34), .42, .42, "gold", 12)
    g = M(); Q = P[:5] if e else P
    for S_ in (P[:6], P[9:]):      # the railing leaves the picture free behind the heart or the ring
        for (a, b), (c, d) in zip(S_, S_[1:]): g.cyl((a, b, z + 1.0), (c, d, z + 1.0), .055, .055, "lacquer", 7); g.cyl((a, b, z + .2), (c, d, z + .2), .04, .04, "lacquer", 6); [g.cyl((a + (c - a) * t, b + (d - b) * t, z + .2), (a + (c - a) * t, b + (d - b) * t, z + .98), .025, .025, "ivory", 5) for t in (.33, .67)]
        for a, b in S_[::1]: g.cyl((a, b, z), (a, b, z + 1.08), .05, .05, "ivory", 7); g.ball((a, b, z + 1.13), (.075, .075, .085), "gold", 7, 5)
    n_[0] += 1; g.obj(f"bridge_rail_round_{n_[0]}", "River")
balcony(HX, 1); balcony(SX, -1)
PW = 3.35; m.box((CX, 0, TOP - .09), (5.3, 2 * PW, .178), "wood_pale"); [m.box((CX, e * PW, TOP - .12), (5.4, .2, .34), "ivory") for e in (-1, 1)]; [m.box((CX, e * (PW + .1), TOP - .04), (5.4, .05, .09), "gold") for e in (-1, 1)]
for e in (-1, 1): [(m.cyl((CX + a, e * (PW - .2), -1.7), (CX + a, e * (PW - .2), TOP - .2), .24, .2, "ivory", 10), m.cyl((CX + a, e * (PW - .2), TOP - .5), (CX + a, e * (PW - .2), TOP - .28), .3, .3, "gold", 10)) for a in (-2.3, 2.3)]
m.cyl((CX, 0, TOP), (CX, 0, TOP + .012), 1.75, 1.75, "lacquer", 28); m.cyl((CX, 0, TOP + .01), (CX, 0, TOP + .018), 1.55, 1.55, "ivory", 28); [m.ball((CX + .95 * math.cos(k * pi / 6), .95 * math.sin(k * pi / 6), TOP + .016), (.3, .3, .01), ("petal_pink", "petal_yellow")[k % 2], 9, 4) for k in range(12)]; m.cyl((CX, 0, TOP + .015), (CX, 0, TOP + .03), .5, .5, "petal_yellow", 18)
m.obj("bridge", "River")
# ---------- the golden pavilion ----------
p = M(); z = TOP; H_ = 3.5; q = 2.3
for a in (-q, q):
    for b in (-PW + .22, PW - .22):
        p.box((CX + a, b, z + .2), (.5, .5, .4), "ivory"); p.box((CX + a, b, z + .43), (.56, .56, .07), "gold"); p.cyl((CX + a, b, z + .45), (CX + a, b, z + H_), .17, .14, "lacquer", 12); [p.cyl((CX + a, b, z + k), (CX + a, b, z + k + .09), .2, .2, "gold", 12) for k in (1.1, 2.3, 3.25)]
        for e in (-1, 1): p.tube([(CX + a, b, z + 2.75), (CX + a - math.copysign(.35, a), b, z + 3.05), (CX + a - math.copysign(.85, a), b, z + 3.4)], .07, "gold", .6, 6)
for b in (-PW + .22, PW - .22): p.box((CX, b, z + H_), (2 * q + .7, .26, .26), "gold")
for a in (-q, q): p.box((CX + a, 0, z + H_), (.26, 2 * PW, .26), "gold")
p.box((CX, 0, z + H_ + .1), (2 * q, 2 * PW - .5, .06), "ivory")
for w, d, hh, zz in ((6.9, 8.3, 1.5, 3.55), (5.2, 6.3, 1.45, 4.35), (3.5, 4.3, 1.35, 5.15)):      # three roofs, each with four faces shown
    p.at(CX, 0, z); p.roof(w, d, hh, zz, "roof_tile", "gold", trim="gold"); p.at(CX, 0, z, pi / 2); p.roof(d * .8, w * 1.06, hh, zz + .02, "roof_tile", "gold", trim="gold"); p.at(CX, 0, z)
    for e in (-1, 1): horn(p, (0, e * (d / 2 - .1), zz + hh - .08), e, .75, .08)
    p.at(CX, 0, z, pi / 2); [horn(p, (0, e * (w * .53 - .1), zz + hh - .08), e, .7, .08) for e in (-1, 1)]; p.at()
for k, (r, a) in enumerate(((.8, 6.25), (.6, 6.65), (.42, 7.05), (.28, 7.4))): p.cyl((CX, 0, z + a), (CX, 0, z + a + .42), r, r * .66, "gold", 12)
p.cyl((CX, 0, z + 7.8), (CX, 0, z + 9.3), .14, .01, "gold", 8); p.obj("bridge_pavilion", "River")
for a, b in ((0, 0), (-1.5, -1.9), (1.5, -1.9), (-1.5, 1.9), (1.5, 1.9)): L = .55 if a else .8; g = M(); g.cyl((0, 0, 0), (0, 0, -L), .014, .014, "gold", 5); g.ball((0, 0, -L - .24), (.24, .24, .27), "lantern_gold" if not a else PK(["lantern_red", "lantern_pink"]), 12, 8); g.cyl((0, 0, -L - .5), (0, 0, -L - .85), .03, .06, "petal_yellow", 6); g.obj(f"decor_pavilion_lantern_{int(a * 2 + b * 10):+d}", "Decor", (CX + a, b, z + H_ + .05))
def light(x, y, zz): k = 1 + sum(o.name.startswith("lamp_") and o.type == "EMPTY" for o in bpy.data.objects); spot(f"lamp_{k + 100:03d}", x, y, zz, coll="Lamps")      # only light: the lantern is already there
light(CX, 0, z + 2.4)
# ---------- gates with the name, nagas at the feet ----------
for gx, e in ((X0 + .9, -1), (X1 - .9, 1)):
    g = M(); zz = h(gx)
    for s in (-1, 1): g.box((gx, s * 2.75, .45), (.8, .8, .95), "ivory"); g.box((gx, s * 2.75, .95), (.9, .9, .1), "gold"); g.cyl((gx, s * 2.75, .95), (gx, s * 2.75, 4.0), .24, .2, "lacquer", 12); [g.cyl((gx, s * 2.75, a), (gx, s * 2.75, a + .12), .28, .28, "gold", 12) for a in (1.5, 2.6, 3.7)]; g.tube([(gx, s * 2.6, 3.0), (gx, s * 2.2, 3.35), (gx, s * 1.6, 3.75)], .08, "gold", .5, 6)
    g.box((gx, 0, 4.0), (.45, 6.5, .3), "gold"); g.box((gx, 0, 4.2), (.6, 6.9, .1), "lacquer")
    for w, d, hh, a in ((2.0, 7.6, .8, 4.25), (1.5, 5.0, .8, 4.85), (1.1, 2.6, .8, 5.45)): g.at(gx, 0, 0); g.roof(w, d, hh, a, "roof_tile", "gold", trim="gold"); [horn(g, (0, k * (d / 2 - .1), a + hh - .08), k, .65, .08) for k in (-1, 1)]; g.at()
    g.cyl((gx, 0, 6.15), (gx, 0, 7.3), .2, .01, "gold", 9); g.obj("bridge_gate_west" if e < 0 else "bridge_gate_east", "River")
    sign("sign_bridge" if e < 0 else "sign_bridge_back", "River", 2.9, .72, (gx + e * .32, 0, 3.62), e * pi / 2, "lacquer")
    for s in (-1, 1): part("naga", gx + e * .9, s * 3.15, e * pi / 2, 0, 1.12)
    light(gx + e * 2.3, 0, 3.0)
    for s in (-1, 1): g2 = M(); g2.cyl((0, 0, 0), (0, 0, -.3), .012, .012, "gold", 5); g2.ball((0, 0, -.5), (.19, .19, .22), "lantern_red", 11, 7); g2.cyl((0, 0, -.72), (0, 0, -.98), .025, .05, "petal_yellow", 6); g2.obj(f"decor_gate_lantern_{int(gx)}_{s + 1}", "Decor", (gx, s * 1.95, 3.86))
# ---------- railing with flower boxes, lotus lamps ----------
def skip(x, e): return CX - 2.7 < x < CX + 2.7 or (e > 0 and abs(x - HX) < 2.0) or (e < 0 and abs(x - SX) < 2.0)
for e in (-1, 1):
    x = X0 + 2.6; i = 0
    while x < X1 - 1.7:
        if not skip(x, e):
            n_[0] += 1; me = KIND["rail_bridge"]
            if abs(h(x + 1) - h(x - 1)) > .01:      # on the slope the rails follow the deck, but every post stands straight up
                me = me.copy()
                for v in me.vertices: v.co.z += h(x + v.co.x) - h(x)
            place(me, f"bridge_rail_{n_[0]:03d}", "River", (x, e * (W - .05), h(x)), 0)
            part(f"rail_flowers{(i + (e > 0)) % 3}", x, e * (W + .02), 0 if e < 0 else pi, h(x) - .02, 1)
        x += 2.0; i += 1
    for a in (-1.55, 0, 1.55): n_[0] += 1; place(KIND["rail_bridge"], f"bridge_rail_{n_[0]:03d}", "River", (CX + a, e * (PW - .08), TOP), 0, (.72, 1, .9)) if a else None; part("rail_flowers0", CX + a, e * (PW - .02), 0 if e < 0 else pi, TOP - .06, .92) if a else None
for x, e in ((A + .4, 1), (A + .4, -1), (HX + 2.45, -1), (SX - 2.45, 1), (B_ + .3, 1), (B_ + .3, -1)): part("lamp_lotus", x, e * (W - .34), 0)
for x in (A + .4, B_ + .3): light(x, 0, TOP + 2.5)
# ---------- umbrella sky over the west side ----------
for j in range(6):
    x = 39.0 + j * 1.55; H = h(x) + 3.55; g = M()
    for e in (-1, 1): g.cyl((x, e * 2.42, h(x)), (x, e * 2.42, H + .12), .055, .045, "ivory", 8); g.ball((x, e * 2.42, H + .18), (.09, .09, .11), "gold", 8, 5)
    g.cyl((x, -2.42, H), (x, 2.42, H), .018, .018, "gold", 5); g.obj(f"bridge_mast_{j}", "River")
    for k in range(3): y = (-1.45, 0, 1.45)[k]; part(f"sky_umbrella{(j * 2 + k * 3 + j // 2) % 6}", x, y, U(0, 3), H - .62 * 1.06, 1.06)
    if j < 5: xn = x + 1.55; [part(f"sky_umbrella{(j + k * 2 + 1) % 6}", x + .78, (-.74, .74)[k], U(0, 3), (H + h(xn) + 3.55) / 2 - .62 - .06, 1.0) for k in range(2)]; w_ = M(); [w_.cyl((x, y, H), (xn, y, h(xn) + 3.55), .012, .012, "gold", 4) for y in (-.74, .74)]; w_.obj(f"bridge_wire_{j}", "River")
light(42.2, 0, h(42.2) + 1.7)
# ---------- flower tunnel over the east side ----------
for j in range(5): x = 64.0 + j * 1.6; part(f"flower_tunnel{j % 2}", x, 0, pi / 2, h(x) - .02)
light(66.4, 0, h(66.4) + 1.9)
# ---------- heart and swing ----------
part("heart_flowers", HX, W + 1.6, 0, TOP, 1.0); part("swing_ring", SX, -W - 1.35, pi, TOP, 1.0); light(HX, W - .9, TOP + 3.3); light(SX, -W + .9, TOP + 3.3)
# ---------- flowers on the land beside the ends, lotus in the water ----------
for a, b, s_ in ((37.6, 46, 1), (37.6, 42.6, -1), (69.6, 72.2, 1), (69.6, 72.2, -1)):
    x = a
    while x < b: z_, on = top(x, s_ * 3.15); part(PK(["flowers0", "flowers1", "flowers4", "flowers3", "pot0", "pot2", "flowers2"]), x, s_ * U(2.95, 3.5), U(0, 6), z_ or 0, U(1.1, 1.5)); x += .62
for x, y, k in ((53.3, 6.2, 1.1), (62.6, 8.2, 1), (52.6, -5.6, 1.1), (57.6, -5.6, .9), (57.9, 5.0, .9), (64.2, -4.6, .9)): part("lotuspads", x, y, U(0, 6), -.56, k)
for i, (x, y) in enumerate([(51.5, 4.9), (55.0, 5.3), (60.2, 4.4), (54.0, -4.9), (56.8, -7.3), (61.5, -6.0), (52.0, -8.0), (59.0, 6.9)]): part("lantern_lotus", x, y, i, -.56, 1.5)
# ---------- photo deck at the pier: the whole bridge is behind you ----------
d = M(); PX, PY = 54.2, -14.0; pier = get("pier")
for v in pier.data.vertices:      # the old pier posts do not poke through the new deck
    if pier.location.x + v.co.x > 51.8 and v.co.z > .2: v.co.z = .2
for i in range(10): d.box((PX - 2.25 + i * .5, PY, .27), (.47, 4.0, .1), ("wood_pale", "wood")[i % 3 == 2])
for a in (-2.3, 2.3): d.box((PX + a, PY, .24), (.1, 4.1, .18), "ivory"); [d.cyl((PX + a * .95, PY + b, -1.7), (PX + a * .95, PY + b, .3), .1, .1, "wood_dark", 8) for b in (-1.8, 0, 1.8)]
for b in (-2.02, 2.02): d.box((PX, PY + b, .24), (4.7, .1, .18), "wood_dark")
d.obj("bridge_photo_deck", "River"); [part("lamp_lotus", PX + a, PY + 1.7, 0, .32, .9) for a in (-2.0, 2.0)]; [part(k, PX + a, PY + 1.72, 0, .32, 1) for a, k in ((-1.45, "pot0"), (1.45, "pot2"))]; light(PX, PY + 1.5, 2.6)
place(KIND["rail_bridge"], "decor_rail_bridge_001", "Decor", (900, 1010, 0))      # one for stories to copy, far away like in 09_parts_store.py
# ---------- places for stories ----------
s = get("spot_bridge"); s.location = (51.9, 0, TOP)
for n, x, y, z_ in (("spot_bridge_gate", 33.6, 0, .09), ("spot_bridge_umbrellas", 46.9, 0, TOP), ("spot_bridge_flowers", 62.6, 0, TOP), ("spot_bridge_heart", HX, W + .55, TOP), ("spot_bridge_swing", SX, -W - .25, TOP), ("spot_bridge_view", 53.9, -14.3, .32)): spot(n, x, y, z_)
print("BRIDGE", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("bridge") or re.match("decor_(naga|sky|flower_tunnel|heart_fl|swing|rail_fl)", o.name))))
