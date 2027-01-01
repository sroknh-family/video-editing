"""Every shop and every room gets its own architecture, so a viewer knows the place at once, without reading.
Shops: new building in the same spot (same name, same sign). Rooms: own walls, ceiling, windows and floor.
Market stalls: a big shape on the roof. Run once, after 04_life.py."""
exec(open(PARTS).read()); R2.seed(5)
for n, c in dict(f_white="#fbfaf6", f_black="#2b2734", f_grey="#9aa0ad", f_navy="#26345f", f_rose="#ffd3df", f_pink="#ff9dbd", f_mint="#cdeedd", f_green="#1f9d68", f_yellow="#ffd978", f_shutter="#3f8f72", f_peach="#ffc9a3", f_milk="#fff6e6", f_tea="#b5763f", f_orange="#ff8a2b", f_teal="#1fa7a0", f_red="#d8323a", f_steel="#b9c2cf", f_rust="#b96a3c", f_hazard="#ffc91f", f_violet="#4a2f78", f_night="#2a1e4d", f_sky="#a8dcf7", f_far="#7fa9cf", f_far2="#5c86b5", f_cream="#fdeecb", f_terra="#d98757").items():
    if n not in MATS: mat(n, c)
for n, c in dict(wood_slat="#a9683a", wood_deep="#6a3f27", wood_honey="#d79a55").items():
    if n not in MATS: mat(n, c)
BR = "brick" if "brick" in MATS else "f_terra"
W, D, H, F, Z = 5.45, 11, 3.5, -5.5, .15
def quad(m, pts, c): n = len(pts); m.add(pts, [tuple(range(n)), tuple(reversed(range(n)))], c)
def archwin(m, x, y, z, w, h, fr, gl, s=.09):
    """A window with a round top, on a wall that faces south at depth y."""
    m.box((x, y, z + h / 2), (w + 2 * s, .10, h + 2 * s), fr); m.cyl((x, y + .05, z + h), (x, y - .05, z + h), w / 2 + s, w / 2 + s, fr, 22); m.box((x, y - .04, z + h / 2), (w, .06, h), gl); m.cyl((x, y + .02, z + h), (x, y - .07, z + h), w / 2, w / 2, gl, 22); m.box((x, y - .08, z + h / 2 + w / 4), (.05, .05, h + w / 2), fr); m.box((x, y - .08, z + h), (w, .05, .05), fr)
def arch(m, x, y, w, z0, rise, top, wall, trim, t=.26, n=12, alt=None):
    """A wall with an arched opening: from the spring line z0, up to top."""
    P = [(x - w / 2 * math.cos(pi * k / n), z0 + rise * math.sin(pi * k / n)) for k in range(n + 1)]
    for k in range(n):
        (a, za), (b, zb) = P[k], P[k + 1]; quad(m, [(a, y - t / 2, za), (b, y - t / 2, zb), (b, y - t / 2, top), (a, y - t / 2, top)], wall); quad(m, [(a, y - t / 2, za), (b, y - t / 2, zb), (b, y + t / 2, zb), (a, y + t / 2, za)], trim)
        m.tube([(a, y - t / 2 - .02, za), (b, y - t / 2 - .02, zb)], .07, alt if alt and k % 2 else trim, 1, 6)
def checker(m, x0, x1, y0, y1, z, s, a, b):
    for i in range(int((x1 - x0) / s + .5)):
        for j in range(int((y1 - y0) / s + .5)): m.box((x0 + (i + .5) * s, y0 + (j + .5) * s, z), (s * .97, s * .97, .012), a if (i + j) % 2 else b)
def shelf_(m, x, y, w, rows, z0, dz, cols, dep=.36, wood="wood_pale", hi=.3):
    for lv in range(rows): m.box((x, y, z0 + lv * dz), (w, dep, .05), wood); n = int(w / .2); [m.box((x - w / 2 + .1 + i * (w - .1) / n, y - .05, z0 + .03 + lv * dz + hi * [.5, .42, .6][(i + lv) % 3] / 1), (.13, .2, hi * [1, .84, 1.2][(i + lv) % 3]), cols[(i * 3 + lv * 5 + i // 4) % len(cols)]) for i in range(n)]
def shell(m, wall, inner, floor, floors, top=True):
    m.box((0, 0, .08), (W, D, .16), "concrete"); m.box((0, F + 2.3, Z + .005), (W - .1, 4.7, .02), floor); [m.box((s * (W / 2 - .1), 0, H / 2), (.2, D, H), wall) for s in (-1, 1)]; [m.box((s * (W / 2 - .22), F + 2.4, H / 2 + .1), (.05, 4.5, H - .2), inner) for s in (-1, 1)]
    m.box((0, D / 2 - .1, H / 2), (W, .2, H), wall); m.box((0, F + 4.65, H / 2), (W, .15, H), inner); m.box((0, 0, H + .05), (W, D, .2), wall)
    if top and floors > 1: m.box((0, .15, H + (floors - 1) * H / 2 + .1), (W, D - .3, (floors - 1) * H), wall); m.box((0, .15, floors * H + .15), (W + .12, D - .15, .18), "f_white")
def table(m, x, y, top, leg="f_black", r=.42): m.cyl((x, y, Z + .68), (x, y, Z + .73), r, r, top, 16); m.cyl((x, y, Z), (x, y, Z + .68), .04, .04, leg, 6); m.cyl((x, y, Z), (x, y, Z + .03), .24, .24, leg, 12)
def stool_(m, x, y, c, h=.42): m.cyl((x, y, Z + h - .05), (x, y, Z + h), .17, .17, c, 12); [m.cyl((x + a, y + b, Z), (x + a * .7, y + b * .7, Z + h), .022, .022, c, 5) for a in (-.14, .14) for b in (-.14, .14)]

# ---------- one function for each kind of shop. nf = number of floors ----------
def mart(m, nf):          # a bright modern minimart: flat box, colour bands, light strip, fridges
    shell(m, "f_white", "f_white", "f_steel", nf); G = F + .05
    for z, c in ((3.36, "f_orange"), (3.20, "f_teal"), (3.06, "f_white")): m.box((0, G - .9, z), (W + .1, 1.9, .15), c)
    [m.box((x, G - .9, 2.97), (1.5, .16, .04), "lamp") for x in (-1.6, 0, 1.6)]; [m.box((x, G, 1.55), (.09, .12, 2.9), "f_black") for x in (-2.6, -1.2, 1.2, 2.6)]; m.box((0, G, 2.75), (W, .1, .09), "f_black")
    for s in (-1, 1): m.box((s * 1.9, G, .5), (1.35, .07, .7), "f_orange"); m.box((s * 1.9, G - .04, .5), (1.35, .03, .22), "f_teal"); m.box((s * 1.9, G - .02, 2.3), (1.1, .03, .6), PET[3 if s > 0 else 2]); m.cyl((s * 1.9, G - .03, 2.3), (s * 1.9, G - .05, 2.3), .2, .2, "f_white", 16)
    for k in range(4): x = -1.95 + k * 1.3; m.box((x, F + 4.35, 1.45), (1.24, .5, 2.5), "f_steel"); m.box((x, F + 4.1, 1.5), (1.12, .05, 2.25), "screen"); [m.cyl((x - .42 + i * .17, F + 4.03, .5 + lv * .44), (x - .42 + i * .17, F + 4.03, .8 + lv * .44), .055, .055, PET[(i + lv + k) % 6], 7) for i in range(6) for lv in range(5)]
    for s in (-1, 1): shelf_(m, s * 1.35, F + 2.5, 1.5, 3, Z + .12, .36, ["petal_red", "petal_yellow", "petal_blue", "leaf_light", "petal_orange"], hi=.2, wood="f_white")
    m.box((-1.9, F + .95, .65), (1.2, .55, 1.0), "f_teal"); m.box((-1.9, F + .95, 1.17), (1.3, .62, .06), "f_white"); m.box((-1.75, F + .95, 1.36), (.36, .3, .3), "f_black")
    for k in range(1, nf): b = H * k + .1; m.box((0, F + .28, b + 1.9), (W - .7, .1, 1.2), "window"); [m.box((-2 + i, F + .22, b + 1.9), (.06, .08, 1.2), "f_black") for i in range(5)]; m.box((0, F + .2, b + .95), (W + .04, .2, .22), "f_orange" if k % 2 else "f_teal")
def phone(m, nf):         # dark tower with blue light lines, round white gate, giant telephone
    shell(m, "f_navy", "f_white", "f_white", nf); y = F - .1; T = [(-2.35, y, Z), (-2.35, y, 2.5), (-2.2, y, 2.98), (-1.75, y, 3.15), (0, y, 3.15), (1.75, y, 3.15), (2.2, y, 2.98), (2.35, y, 2.5), (2.35, y, Z)]; m.tube(T, .24, "f_white", 1, 10); m.tube([(a * .9, y - .1, min(b * .96, 3)) for a, _, b in T], .045, "screen", 1, 6)
    for x, c in ((-1.45, "petal_blue"), (0, "petal_purple"), (1.45, "petal_orange")): m.box((x, F + 4.5, 1.75), (1.05, .1, 2.0), "f_black"); m.box((x, F + 4.43, 1.75), (.93, .05, 1.8), c); m.cyl((x, F + 4.41, 2.1), (x, F + 4.38, 2.1), .25, .25, "f_white", 18); [m.box((x - .24 + .24 * i, F + 4.39, 1.15), (.17, .03, .17), PET[(i * 2) % 6]) for i in range(3)]
    for s in (-1, 1): m.box((s * 1.35, F + 1.6, .6), (1.5, .75, .9), "f_white"); m.box((s * 1.35, F + 1.6, 1.07), (1.6, .85, .05), "f_black"); [(m.box((s * 1.35 - .5 + i * .34, F + 1.5, 1.25), (.17, .05, .32), "f_black", (-.3, 0, 0)), m.box((s * 1.35 - .5 + i * .34, F + 1.47, 1.25), (.14, .03, .28), "screen", (-.3, 0, 0))) for i in range(4)]; m.box((s * 2.35, F + 2.2, 1.9), (.06, 2.6, .9), "petal_blue" if s > 0 else "petal_pink")
    for s in (-1, 1): m.box((s * 2.5, F + .1, H * (1 + nf) / 2), (.1, .12, H * (nf - 1)), "screen")
    t = 4.95; hh = min(H * nf - t - .1, 4.4); m.box((0, F - .12, t + hh / 2), (hh * .52, .3, hh), "f_black"); m.box((0, F - .29, t + hh / 2), (hh * .46, .05, hh * .86), "screen"); [m.box((-hh * .15 + hh * .15 * (i % 3), F - .33, t + hh * (.75 - .16 * (i // 3))), (hh * .1, .04, hh * .1), PET[i % 6]) for i in range(9)]
def barber(m, nf):        # brick, one big round arch, turning poles, black and white floor
    shell(m, BR, "f_cream", "f_white", nf); checker(m, -2.6, 2.6, F + .05, F + 4.5, Z + .018, .52, "f_black", "f_white"); arch(m, 0, F - .05, 4.3, 1.75, 1.35, 3.5, BR, "f_white", alt="f_red"); [m.box((s * 2.45, F - .05, 1.8), (.62, .3, 3.5), BR) for s in (-1, 1)]
    for s in (-1, 1):
        x, y = s * 2.42, F - .42; m.ball((x, y, 2.35), (.2, .2, .2), "f_steel", 12, 8); m.cyl((x, y, .55), (x, y, .72), .2, .2, "f_steel", 14); m.cyl((x, y, 2.05), (x, y, 2.2), .2, .2, "f_steel", 14); m.cyl((x, y, .7), (x, y, 2.1), .15, .15, "f_white", 14)
        for c, o in (("f_red", 0), ("blue", pi)): m.tube([(x + .155 * math.cos(o + k * .7), y + .155 * math.sin(o + k * .7), .74 + k * .09) for k in range(15)], .045, c, 1, 5)
    for x in (-1.45, 0, 1.45):
        m.cyl((x, F + 4.55, 1.95), (x, F + 4.48, 1.95), .56, .56, "wood_deep", 26); m.cyl((x, F + 4.47, 1.95), (x, F + 4.44, 1.95), .47, .47, "f_sky", 26); [m.ball((x + .52 * math.cos(a), F + 4.42, 1.95 + .52 * math.sin(a)), (.045,) * 3, "lamp", 6, 5) for a in [k * pi / 5 for k in range(10)]]; m.box((x, F + 4.35, 1.2), (1.2, .4, .07), "wood_deep"); [m.cyl((x - .3 + i * .2, F + 4.3, 1.23), (x - .3 + i * .2, F + 4.3, 1.42), .045, .03, PET[i], 7) for i in range(4)]
    for x in (-1.15, 1.15): y = F + 2.6; m.cyl((x, y, Z), (x, y, .32), .32, .26, "f_steel", 16); m.cyl((x, y, .3), (x, y, .6), .07, .07, "f_steel", 8); m.box((x, y, .68), (.66, .62, .18), "f_red"); m.box((x, y + .3, 1.12), (.62, .15, .8), "f_red"); m.ball((x, y + .28, 1.6), (.2, .1, .14), "f_red", 10, 6); [m.box((x + e * .37, y, .92), (.09, .5, .07), "f_steel") for e in (-1, 1)]
    for k in range(1, nf): [archwin(m, x, F + .28, H * k + 1.25, .95, 1.1, "f_white", "window") for x in (-1.6, 0, 1.6)]
    m.cyl((0, F - .05, 5.6), (0, F - .18, 5.6), .82, .82, "f_white", 30); [m.tube([(0, F - .24, 5.62), (e * .22, F - .24, 5.5), (e * .5, F - .24, 5.56), (e * .66, F - .24, 5.82)], .15, "f_black", .25, 9) for e in (-1, 1)]
def tiled(m, z, y0, y1, dz, w, c, trim, curl=.35):
    """A curved tile roof in front of a wall, corners turned up."""
    n = 12
    for i in range(n):
        for j in range(4):
            f = lambda a, b: (-w / 2 + w * a / n, y0 + (y1 - y0) * b / 4, z - dz * (b / 4) ** .7 + curl * (abs(2 * a / n - 1) ** 5) * (b / 4)); quad(m, [f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], c)
        a, b = f(i, 0), f(i, 4); mid = f(i, 2); m.tube([a, mid, b], .05, trim if i in (0,) else c, 1, 5)
    m.tube([(-w / 2 + w * i / n, y1, z - dz + curl * abs(2 * i / n - 1) ** 5) for i in range(n + 1)], .06, trim, 1, 6); return z - dz
def noodle(m, nf):        # old tile roof with turned-up corners, red columns, giant bowl
    shell(m, "f_cream", "wood_slat", "wood_honey", nf); z = tiled(m, 3.45, F + .1, F - 1.7, .45, W + .5, "roof_tile" if "roof_tile" in MATS else "f_terra", "gold")
    for x in (-2.35, 2.35): m.cyl((x, F - 1.45, 0), (x, F - 1.45, z), .15, .13, "f_red", 14); m.cyl((x, F - 1.45, 0), (x, F - 1.45, .3), .22, .2, "gold", 14); m.cyl((x, F - 1.45, z - .25), (x, F - 1.45, z - .1), .19, .19, "gold", 14)
    m.box((0, F - 1.45, z - .05), (4.7, .12, .16), "f_red"); [(m.ball((x, F - 1.45, z - .42), (.19, .19, .2), "lantern_red", 12, 8), m.cyl((x, F - 1.45, z - .24), (x, F - 1.45, z - .2), .1, .1, "gold", 9), m.cyl((x, F - 1.45, z - .64), (x, F - 1.45, z - .6), .1, .1, "gold", 9)) for x in (-1.6, -.8, .8, 1.6)]
    [(m.box((-1.95 + k * .65, F + 4.52, 2.45), (.42, .05, .95), "wood_honey"), m.box((-1.95 + k * .65, F + 4.48, 2.5), (.07, .02, .6), "f_red"), m.box((-1.85 + k * .65, F + 4.48, 2.4), (.04, .02, .4), "f_black")) for k in range(7)]
    m.box((-1.7, F + 1.0, .65), (1.7, .8, 1.0), "f_red"); m.box((-1.7, F + 1.0, 1.17), (1.8, .9, .07), "wood_honey"); [(m.cyl((x, F + 1.0, 1.2), (x, F + 1.0, 1.75), .32, .34, "f_steel", 16), m.ball((x, F + 1.0, 1.75), (.3, .3, .06), c, 14, 5)) for x, c in ((-2.1, "f_tea"), (-1.3, "f_milk"))]; [m.ball((-2.1 + .1 * k, F + .9, 2.0 + .17 * k), (.12 + .03 * k,) * 3, "f_white", 9, 6) for k in range(3)]
    for x, y in ((1.3, F + 1.3), (1.2, F + 3.1), (-.9, F + 3.1)): m.box((x, y, .78), (1.1, .75, .06), "wood_honey"); [m.box((x + a, y + b, .45), (.07, .07, .62), "wood_deep") for a in (-.45, .45) for b in (-.28, .28)]; [m.box((x + a, y, .48), (.34, .7, .06), "wood_deep") for a in (-.85, .85)]; [(m.cyl((x + a, y, .82), (x + a, y, .93), .07, .13, "f_white", 10), m.ball((x + a, y, .93), (.11, .11, .03), "f_hazard", 9, 4)) for a in (-.25, .25)]
    for k in range(1, nf): [(m.box((x, F + .28, H * k + 1.9), (1.35, .1, 1.35), "f_red"), m.box((x, F + .22, H * k + 1.9), (1.15, .08, 1.15), "window"), [m.box((x - .5 + i * .25, F + .17, H * k + 1.9), (.045, .05, 1.15), "f_red") for i in range(5)], [m.box((x, F + .17, H * k + 1.5 + i * .27), (1.15, .05, .045), "f_red") for i in range(4)]) for x in (-1.5, 1.5)]
    tiled(m, H * nf + 1.0, F + 1.2, F - .7, .95, W + .8, "roof_tile" if "roof_tile" in MATS else "f_terra", "gold", .5)
    y = F - .75; m.box((0, F - .3, 4.78), (1.2, 1.2, .1), "wood_deep"); m.cyl((0, y, 4.84), (0, y, 4.96), .34, .3, "f_red", 18); m.cyl((0, y, 4.94), (0, y, 5.55), .36, .85, "f_red", 26); m.cyl((0, y, 5.42), (0, y, 5.58), .84, .89, "f_white", 26); m.ball((0, y, 5.56), (.78, .78, .12), "f_hazard", 20, 6); [m.tube([(.6 * math.cos(a), y + .6 * math.sin(a), 5.62), (.3 * math.cos(a + .9), y + .3 * math.sin(a + .9), 5.72), (.1 * math.cos(a), y, 5.66)], .05, "f_milk", 1, 5) for a in [k * .8 for k in range(8)]]; [m.cyl((.2 + e, y, 5.6), (.95 + e, y + .1, 6.7), .045, .06, "wood_deep", 6) for e in (0, .16)]
def dress(m, x, y, z, c, c2): m.cyl((x, y, z), (x, y, z + .75), .36, .15, c, 14); m.ball((x, y, z + .95), (.19, .12, .26), c2, 12, 8); m.cyl((x, y, z + 1.15), (x, y, z + 1.3), .05, .05, "f_milk", 7); m.ball((x, y, z + 1.42), (.13, .13, .16), "f_milk", 12, 8); m.cyl((x, y, z - .35), (x, y, z), .03, .03, "gold", 6); [m.tube([(x + e * .18, y, z + 1.08), (x + e * .32, y - .03, z + .8), (x + e * .25, y - .1, z + .55)], .04, "f_milk", 1, 6) for e in (-1, 1)]
def clothes(m, nf):       # pink boutique: two show windows with dresses, round awning, gold hanger
    shell(m, "f_rose", "f_milk", "f_rose", nf)
    for s in (-1, 1): m.box((s * 1.95, F + .45, .35), (1.45, 1.1, .5), "f_milk"); m.box((s * 1.95, F - .05, .35), (1.5, .1, .55), "f_pink"); dress(m, s * 1.95, F + .45, 1.0, *(("petal_red", "petal_pink") if s < 0 else ("petal_blue", "f_milk"))); [m.cyl((s * 1.95 + e * .74, F, .1), (s * 1.95 + e * .74, F, 3.1), .05, .05, "gold", 8) for e in (-1, 1)]; m.box((s * 1.95, F + 1.02, 1.8), (1.4, .05, 2.4), "f_pink")
    n = 14
    for i in range(n):
        a, b = -2.75 + 5.5 * i / n, -2.75 + 5.5 * (i + 1) / n; c = "f_pink" if i % 2 else "f_white"; Q = [(F + .05, 3.45), (F - .6, 3.38), (F - 1.1, 3.15), (F - 1.3, 2.85)]
        for (y0, z0), (y1, z1) in zip(Q, Q[1:]): quad(m, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], c)
        m.cyl(((a + b) / 2, F - 1.3, 2.85), ((a + b) / 2, F - 1.31, 2.85), (b - a) / 2, (b - a) / 2, c, 12)
    for s in (-1, 1): m.cyl((s * 2.0, F + 1.6, 2.1), (s * 2.0, F + 4.2, 2.1), .03, .03, "gold", 6); [(m.box((s * 2.0, F + 1.75 + i * .27, 1.6), (.5, .07, .75), PET[(i + s) % 6]), m.box((s * 2.0, F + 1.75 + i * .27, 1.85), (.72, .07, .22), PET[(i + s) % 6])) for i in range(9)]
    m.cyl((0, F + 4.56, 1.6), (0, F + 4.5, 1.6), .95, .95, "gold", 30); m.cyl((0, F + 4.49, 1.6), (0, F + 4.46, 1.6), .86, .86, "f_sky", 30); m.cyl((0, F + 3.2, Z), (0, F + 3.2, .55), .5, .5, "f_pink", 20); m.cyl((0, F + 2.6, 3.2), (0, F + 2.6, 2.9), .02, .02, "gold", 5); [m.ball((.35 * math.cos(a), F + 2.6 + .35 * math.sin(a), 2.8), (.08,) * 3, "lamp", 8, 6) for a in [k * 1.05 for k in range(6)]]
    for k in range(1, nf): [(archwin(m, x, F + .28, H * k + .95, 1.0, 1.3, "f_white", "window"), m.box((x, F - .1, H * k + .8 + (.45 if k == 1 else 0)), (1.5, .6, .1), "f_white"), [m.tube([(x - .65 + i * .22, F - .36, H * k + .85 + (.45 if k == 1 else 0)), (x - .65 + i * .22, F - .46, H * k + 1.05 + (.45 if k == 1 else 0)), (x - .65 + i * .22, F - .36, H * k + 1.35 + (.45 if k == 1 else 0))], .018, "gold", 1, 5) for i in range(7)], m.tube([(x - .7, F - .36, H * k + 1.36 + (.45 if k == 1 else 0)), (x + .7, F - .36, H * k + 1.36 + (.45 if k == 1 else 0))], .035, "gold", 1, 6)) for x in (-1.5, 1.5)]
    y = F - .15; m.tube([(-1.0, y, 5.05), (-.5, y, 5.35), (0, y, 5.62), (.5, y, 5.35), (1.0, y, 5.05)], .065, "gold", 1, 8); m.tube([(-1.0, y, 5.05), (1.0, y, 5.05)], .065, "gold", 1, 8); m.tube([(0, y, 5.62), (0, y, 5.82), (.16, y, 5.92), (.18, y, 6.1), (.02, y, 6.2), (-.15, y, 6.1)], .06, "gold", 1, 8)
def cross(m, x, y, z, s, c, t=.16): m.box((x, y, z), (s, t, s * .34), c); m.box((x, y, z), (s * .34, t, s), c)
def pharmacy(m, nf):      # clean white, green lines, big green crosses, wall of small drawers
    shell(m, "f_white", "f_mint", "f_white", nf); [m.cyl((s * 2.45, F - .1, 0), (s * 2.45, F - .1, 3.4), .26, .26, "f_white", 20) for s in (-1, 1)]; [m.cyl((s * 2.45, F - .1, z), (s * 2.45, F - .1, z + .16), .28, .28, "f_green", 20) for s in (-1, 1) for z in (.3, 2.9)]
    m.box((0, F - .5, 3.32), (W + .1, 1.3, .2), "f_green"); m.box((0, F - .5, 3.2), (W - .1, 1.1, .05), "lamp"); m.box((2.05, F - 1.0, 2.55), (.06, .5, .06), "f_steel"); cross(m, -2.0, F - .95, 2.55, .85, "lantern_green"); cross(m, 2.0, F - .95, 2.55, .85, "lantern_green")
    cross(m, 0, F + 4.5, 2.1, 1.25, "f_green", .1); [m.box((s * 1.75, F + 4.35, 1.75), (1.75, .35, 2.3), "f_white") for s in (-1, 1)]; [m.box((s * 1.75 - .72 + i * .29, F + 4.15, .8 + lv * .3), (.24, .06, .24), ["f_mint", "f_white", "petal_blue", "f_mint", "f_green", "petal_pink"][(i * 2 + lv * 3) % 6]) for s in (-1, 1) for i in range(6) for lv in range(7)]
    m.box((0, F + 2.2, .65), (4.2, .6, 1.0), "f_white"); m.box((0, F + 1.88, .7), (4.0, .04, .6), "f_sky"); [m.box((-1.8 + i * .33, F + 1.84, .58 + .28 * (i % 2)), (.22, .04, .18), PET[i % 6]) for i in range(12)]; m.box((0, F + 2.2, 1.18), (4.4, .72, .07), "f_green"); m.cyl((1.1, F + 2.1, 1.2), (1.1, F + 2.1, 1.5), .1, .1, "f_green", 12); m.cyl((1.1, F + 2.1, 1.5), (1.1, F + 2.1, 1.58), .06, .06, "f_white", 10)
    for k in range(1, nf): b = H * k; [m.box((0, F + .12, b + .75 + i * .3), (W, .24, .07), "f_green" if i % 3 == 0 else "f_white") for i in range(8)]; m.box((0, F + .25, b + 1.8), (W - .6, .08, 1.9), "window")
    cross(m, 0, F - .2, 5.75, 1.6, "lantern_green", .25)
def tea(m, nf):           # milk tea kiosk: dripping milk, round windows, one giant cup
    shell(m, "f_peach", "f_milk", "f_milk", nf); m.box((0, F - .35, 3.3), (W + .2, .9, .28), "f_milk")
    for i in range(15): x = -2.6 + i * .372; L = [.25, .55, .32, .7, .22, .45, .3][i % 7]; m.cyl((x, F - .78, 3.3), (x, F - .78, 3.2 - L), .185, .17, "f_milk", 10); m.ball((x, F - .78, 3.2 - L), (.17, .17, .18), "f_milk", 10, 7)
    m.box((.45, F + .35, .65), (4.3, .7, 1.05), "f_pink"); [m.cyl((-1.5 + i * .55, F - .02, .65), (-1.5 + i * .55, F - .04, .65), .18, .18, "f_milk", 16) for i in range(8)]; m.box((.45, F + .3, 1.2), (4.5, .9, .08), "f_milk"); [(m.cyl((x, F + .2, 1.24), (x, F + .2, 1.58), .09, .13, c, 12), m.cyl((x, F + .2, 1.58), (x, F + .2, 1.62), .14, .14, "f_white", 12), m.cyl((x + .03, F + .2, 1.6), (x + .09, F + .2, 1.85), .02, .02, "petal_red", 5)) for x, c in ((1.35, "f_tea"), (1.75, "petal_pink"), (2.15, "leaf_light"))]
    X, Y = -2.15, F - .75; m.cyl((X, Y, 0), (X, Y, 1.75), .42, .58, "f_tea", 24); m.cyl((X, Y, 1.1), (X, Y, 1.78), .53, .59, "f_milk", 24); [m.ball((X + .46 * math.cos(a) * (1 - .1 * (k % 2)), Y + .46 * math.sin(a), .18 + .17 * (k % 3)), (.085,) * 3, "f_black", 8, 6) for k, a in enumerate([j * .45 - 3 for j in range(14)])]; m.cyl((X, Y, 1.76), (X, Y, 1.86), .64, .64, "f_white", 24); m.ball((X, Y, 1.86), (.56, .56, .3), "f_sky", 20, 8); m.cyl((X + .05, Y, 1.9), (X + .3, Y, 2.85), .075, .075, "petal_red", 10)
    m.box((X, Y - .5, .95), (.42, .1, .42), "f_white"); [m.ball((X + e * .1, Y - .57, 1.0), (.035, .02, .045), "f_black", 7, 5) for e in (-1, 1)]; m.tube([(X - .08, Y - .57, .88), (X, Y - .57, .84), (X + .08, Y - .57, .88)], .018, "f_black", 1, 5)
    [(m.box((-1.45 + k * 1.45, F + 4.5, 2.5), (1.3, .08, .85), "wood_deep"), m.box((-1.45 + k * 1.45, F + 4.45, 2.5), (1.18, .04, .73), ["petal_pink", "f_tea", "leaf_light"][k]), m.cyl((-1.7 + k * 1.45, F + 4.42, 2.3), (-1.7 + k * 1.45, F + 4.42, 2.72), .1, .15, "f_white", 10), [m.box((-1.2 + k * 1.45, F + 4.42, 2.7 - .15 * j), (.5, .02, .05), "f_white") for j in range(4)]) for k in range(3)]; shelf_(m, 0, F + 4.35, 4.3, 3, .55, .5, ["petal_pink", "petal_yellow", "leaf_light", "petal_purple", "f_tea"], hi=.27, wood="f_white")
    for k in range(1, nf): [(m.cyl((x, F + .33, H * k + 1.8), (x, F + .2, H * k + 1.8), .78, .78, "f_milk", 28), m.cyl((x, F + .2, H * k + 1.8), (x, F + .16, H * k + 1.8), .64, .64, "window", 28), m.box((x, F + .14, H * k + 1.8), (1.28, .04, .05), "f_milk"), m.box((x, F + .14, H * k + 1.8), (.05, .04, 1.28), "f_milk")) for x in (-1.5, 1.5)]
def books(m, nf):         # old French house: yellow walls, three arches, green shutters, dark bookcases
    shell(m, "f_yellow", "wood_deep", "wood_slat", nf); [arch(m, x, F - .05, 1.5, 2.15, .75, 3.5, "f_yellow", "f_white", n=10) for x in (-1.7, 0, 1.7)]; [(m.cyl((x, F - .12, 0), (x, F - .12, 2.2), .15, .13, "f_white", 14), m.box((x, F - .12, .12), (.42, .42, .24), "f_white"), m.box((x, F - .12, 2.2), (.4, .4, .14), "f_white"), m.box((x, F - .05, 2.85), (.24, .26, 1.3), "f_yellow")) for x in (-2.52, -.85, .85, 2.52)]
    m.box((0, F - .15, 3.5), (W + .2, .4, .16), "f_white"); cols = ["petal_red", "petal_blue", "f_green", "petal_orange", "f_cream", "petal_purple", "f_tea"]
    for x in (-1.72, 0, 1.72): m.box((x, F + 4.35, 1.75), (1.68, .42, 3.1), "wood_slat"); shelf_(m, x, F + 4.1, 1.5, 6, .32, .48, cols, dep=.3, wood="wood_honey", hi=.3)
    [m.cyl((.55 + e * .2, F + 3.2, Z), (.55 + e * .2, F + 3.85, 2.9), .03, .03, "wood_honey", 6) for e in (-1, 1)]; [m.box((.55, F + 3.2 + .65 * k / 8, .15 + 2.75 * k / 8), (.42, .05, .04), "wood_honey") for k in range(1, 8)]
    for s in (-1, 1): m.box((s * 1.7, F + 1.3, .55), (1.3, .7, .8), "wood_honey"); [m.box((s * 1.7 - .45 + .3 * (i % 4), F + 1.2, .98 + .07 * (i // 4)), (.25, .34, .06), cols[(i * 2 + s) % 7]) for i in range(12)]
    m.cyl((-1.7, F + 1.5, 1.2), (-1.7, F + 1.5, 1.5), .02, .02, "gold", 6); m.cyl((-1.7, F + 1.5, 1.48), (-1.7, F + 1.5, 1.64), .2, .1, "lantern_green", 14)
    for k in range(1, nf): [(archwin(m, x, F + .28, H * k + 1.0, .8, 1.35, "f_white", "window"), [(m.box((x + e * .68, F + .18, H * k + 1.75), (.42, .07, 1.5), "f_shutter"), [m.box((x + e * .68, F + .13, H * k + 1.15 + i * .2), (.34, .05, .05), "f_green") for i in range(7)]) for e in (-1, 1)]) for x in (-1.55, 1.55)]; m.box((0, F + .15, H * k + .25), (W + .1, .3, .14), "f_white")
    t = H * nf + .2; quad(m, [(-2.8, F + .1, t), (2.8, F + .1, t), (0, F + .1, t + 1.3)], "f_yellow"); [m.tube([(e * 2.85, F + .05, t), (0, F + .05, t + 1.35)], .1, "f_white", 1, 6) for e in (-1, 1)]; m.cyl((0, F + .08, t + .5), (0, F, t + .5), .3, .3, "f_white", 20)
def repair(m, nf):        # low tin garage: rolled shutter, yellow and black stripes, tyres, tools
    shell(m, "f_grey", "f_steel", "concrete", 1, False); tin = next((n for n in ("tin_rust", "tin_blue", "tin_green", "tin") if n in MATS), "f_rust")
    for i in range(22): x = -2.7 + i * .257; m.cyl((x, F - 1.5, 3.02), (x, F + .2, 3.5), .07, .07, "f_rust" if i % 5 in (1, 2) else "f_steel", 6)
    [m.cyl((s * 2.5, F - 1.4, 0), (s * 2.5, F - 1.4, 3.05), .06, .06, "f_red", 8) for s in (-1, 1)]; m.cyl((-2.5, F + .1, 2.92), (2.5, F + .1, 2.92), .24, .24, "f_steel", 14); [m.box((0, F + .02, 2.66 - i * .09), (5.1, .06, .07), "f_steel" if i % 2 else "f_grey") for i in range(3)]
    for i in range(13): a = -2.6 + i * .4; c = "f_black" if i % 2 else "f_hazard"; quad(m, [(a, F - 1.56, 2.72), (a + .4, F - 1.56, 2.72), (a + .52, F - 1.56, 3.0), (a + .12, F - 1.56, 3.0)], c); m.box((a + .2, F - .08, Z + .012), (.4, .3, .02), c)
    for x, n in ((-2.15, 4), (2.2, 3), (-1.5, 2)): [(m.cyl((x, F + .3, Z + .02 + k * .24), (x, F + .3, Z + .24 + k * .24), .36, .36, "rubber", 18), m.cyl((x, F + .3, Z + .2 + k * .24), (x, F + .3, Z + .245 + k * .24), .2, .2, "f_steel", 14)) for k in range(n)]
    m.box((0, F + 4.5, 2.0), (4.4, .08, 1.7), "f_hazard")
    for i in range(9): x = -1.9 + i * .47; L = [.5, .35, .62][i % 3]; m.cyl((x, F + 4.42, 1.5), (x, F + 4.42, 1.5 + L), .045, .035, ["f_red", "f_black", "petal_blue"][i % 3], 7); m.cyl((x, F + 4.42, 1.5 + L), (x, F + 4.42, 1.78 + L), .035, .035, "f_steel", 6); m.cyl((x, F + 4.44, 1.84 + L), (x, F + 4.38, 1.84 + L), .09, .09, "f_steel", 10)
    m.box((1.75, F + 3.2, .6), (1.1, .6, .9), "f_red"); [m.box((1.75, F + 2.88, .3 + k * .22), (1.0, .03, .17), "f_steel") for k in range(4)]; m.cyl((-.2, F + 3.0, 3.3), (-.2, F + 3.0, 2.4), .02, .02, "f_black", 5); m.tube([(-.2, F + 3.0, 2.45), (-.05, F + 3, 2.3), (-.2, F + 3, 2.15), (-.35, F + 3, 2.25)], .04, "f_hazard", 1, 6)
    x, y = -.9, F + 2.9; m.box((x, y, .4), (1.7, .6, .1), "f_hazard"); [m.box((x + a, y, .27), (.1, .5, .2), "f_black") for a in (-.6, .6)]; [(m.cyl((x + e * .55, y - .06, .78), (x + e * .55, y + .06, .78), .32, .32, "rubber", 18), m.cyl((x + e * .55, y - .08, .78), (x + e * .55, y + .08, .78), .18, .18, "f_steel", 14)) for e in (-1, 1)]; m.box((x, y, .95), (.6, .26, .34), "f_black"); m.ball((x + .1, y, 1.2), (.34, .16, .15), "petal_blue", 12, 7); m.box((x - .35, y, 1.22), (.5, .22, .09), "f_black"); m.cyl((x + .5, y, .8), (x + .36, y, 1.45), .035, .035, "f_steel", 6); m.cyl((x + .36, y - .3, 1.45), (x + .36, y + .3, 1.45), .025, .025, "f_black", 6)
    m.box((0, F + .3, 4.2), (W, .3, 1.3), "f_grey"); [m.cyl((-2.6 + i * .26, F + .14, 3.6), (-2.6 + i * .26, F + .14, 4.85), .06, .06, "f_rust" if i % 6 == 2 else "f_steel", 6) for i in range(21)]; n = 24
    quad(m, [(-2.9, F + .2, 4.85), (0, F + .2, 6.1), (0, D / 2, 6.1), (-2.9, D / 2, 4.85)], "f_rust"); quad(m, [(2.9, F + .2, 4.85), (0, F + .2, 6.1), (0, D / 2, 6.1), (2.9, D / 2, 4.85)], "f_steel"); quad(m, [(-2.7, F + .3, 4.85), (2.7, F + .3, 4.85), (0, F + .3, 6.0)], "f_grey")
    y = F + .1; r = .45; [m.box((.0 + (r + .09) * math.cos(a), y, 5.35 + (r + .09) * math.sin(a)), (.2, .14, .2), "f_hazard", (0, -a, 0)) for a in [k * pi / 4 for k in range(8)]]; m.cyl((0, y + .08, 5.35), (0, y - .08, 5.35), r, r, "f_hazard", 24); m.cyl((0, y - .08, 5.35), (0, y - .1, 5.35), .18, .18, "f_black", 18)
def coffee(m, nf):        # tall wooden A-frame with a glass triangle, black steel, hanging lamps
    shell(m, "wood_slat", BR, "wood_honey", 1, False); [m.box((s * (1.75 + i * .16), F - .02, 1.75), (.09, .14, 3.5), "wood_honey" if i % 2 else "wood_slat") for s in (-1, 1) for i in range(6)]; m.box((0, F - .5, 3.4), (W + .1, 1.2, .14), "f_black")
    t = 7.9; quad(m, [(-2.6, F + .2, 4.66), (2.6, F + .2, 4.66), (0, F + .2, t)], "window"); [m.tube([(e * 2.95, F - .1, 4.55), (0, F - .1, t + .2)], .14, "f_black", 1, 6) for e in (-1, 1)]; [m.tube([(x, F + .12, 4.66), (x, F + .12, t - abs(x) * 1.25)], .04, "f_black", 1, 5) for x in (-1.6, -.8, 0, .8, 1.6)]; [m.tube([(-(t - z) / 1.25, F + .12, z), ((t - z) / 1.25, F + .12, z)], .04, "f_black", 1, 5) for z in (5.5, 6.4)]
    for e in (-1, 1): quad(m, [(e * 3.0, F - .3, 4.5), (0, F - .3, t + .25), (0, D / 2, t + .25), (e * 3.0, D / 2, 4.5)], "wood_deep")
    m.box((0, F + .2, 4.1), (W, .3, 1.15), "f_black"); m.box((0, F + 3.0, .68), (3.6, .7, 1.1), "wood_slat"); [m.box((-1.7 + i * .2, F + 2.63, .68), (.07, .05, 1.1), "wood_honey") for i in range(18)]; m.box((0, F + 3.0, 1.27), (3.8, .82, .08), "f_black"); m.box((-.9, F + 3.05, 1.57), (.95, .5, .5), "f_steel"); m.box((-.9, F + 3.05, 1.86), (1.0, .55, .08), "f_red"); [m.cyl((-1.15 + i * .25, F + 2.75, 1.31), (-1.15 + i * .25, F + 2.75, 1.42), .05, .07, "f_white", 9) for i in range(3)]; m.cyl((.7, F + 3, 1.3), (.7, F + 3, 1.75), .2, .2, "f_sky", 14); [m.ball((.7 + .09 * math.cos(a), F + 3 + .09 * math.sin(a), 1.4 + .09 * (k % 3)), (.08,) * 3, "f_tea", 7, 5) for k, a in enumerate([j * 1.1 for j in range(8)])]
    m.box((0, F + 4.5, 2.35), (3.4, .07, 1.3), "wood_deep"); m.box((0, F + 4.45, 2.35), (3.2, .04, 1.12), "f_black"); m.cyl((-1.05, F + 4.42, 2.1), (-1.05, F + 4.42, 2.5), .2, .27, "f_milk", 14); m.tube([(-.8, F + 4.41, 2.42), (-.62, F + 4.41, 2.32), (-.84, F + 4.41, 2.16)], .035, "f_milk", 1, 6); [m.box((.5, F + 4.42, 2.72 - .18 * j), (1.5 - .3 * (j % 2), .02, .05), "f_milk") for j in range(5)]
    [(m.cyl((x, F + 1.6, 3.5), (x, F + 1.6, 2.72), .012, .012, "f_black", 4), m.cyl((x, F + 1.6, 2.5), (x, F + 1.6, 2.74), .24, .06, "f_black", 16), m.ball((x, F + 1.6, 2.48), (.1, .1, .1), "lamp", 9, 7)) for x in (-1.5, 0, 1.5)]
    for s in (-1, 1): table(m, s * 1.75, F + 1.1, "wood_honey"); [stool_(m, s * 1.75 + e * .62, F + 1.1, "f_black", .5) for e in (-1, 1)]
SHOPS = dict(mart=mart, phone=phone, barber=barber, noodle=noodle, clothes=clothes, pharmacy=pharmacy, tea=tea, books=books, repair=repair, coffee=coffee)
def box_of(o): P = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(P, Vector()) / 8
DEC = [(o, box_of(o)) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("decor_")]
gone = set()
for o in [o for o in bpy.data.objects if re.match(r"shop_[a-z]+(_\d)?$", o.name) and o.type == "MESH"]:
    kind_ = o.name.split("_")[1]; fl = max(2, round((max(v.co.z for v in o.data.vertices) - 1.2) / 3.5)); m = M(); SHOPS[kind_](m, fl); n = m.obj("tmp_shop", "Town"); o.data = n.data; n.data.name = o.name; bpy.data.objects.remove(n)
    inv = o.matrix_world.inverted()
    for d, c in DEC:   # the old flags and wall lamps of this shop do not fit the new building
        if d.name in gone: continue
        q = inv @ c
        if abs(q.x) < 2.9 and F - 2.6 < q.y < D / 2 and (q.z > 1.2 or q.y > F - .9): gone.add(d.name)
for n in gone: bpy.data.objects.remove(bpy.data.objects[n])

# ---------- market stalls: one big shape on the roof ----------
@kind("icon_fruit")
def _(m): m.ball((-.3, 0, .42), (.42, .36, .42), "petal_red", 16, 10); m.ball((.38, 0, .36), (.36, .32, .36), "petal_orange", 16, 10); m.cyl((-.3, 0, .8), (-.25, 0, 1.0), .03, .03, "wood_deep", 6); m.ball((-.1, 0, .95), (.18, .05, .08), "leaf_light", 9, 5); [m.ball((.0 + .15 * (k % 3) - .1, -.3, .14 + .1 * (k // 3)), (.11,) * 3, "petal_purple", 9, 6) for k in range(6)]
@kind("icon_noodle")
def _(m): m.cyl((0, 0, 0), (0, 0, .5), .3, .68, "f_red", 24); m.cyl((0, 0, .42), (0, 0, .54), .67, .71, "f_white", 24); m.ball((0, 0, .54), (.62, .62, .12), "f_hazard", 18, 6); [m.cyl((.15 + e, 0, .55), (.7 + e, 0, 1.35), .035, .05, "wood_deep", 6) for e in (0, .14)]
@kind("icon_drinks")
def _(m): m.cyl((0, 0, 0), (0, 0, .95), .3, .45, "petal_orange", 22); m.cyl((0, 0, .95), (0, 0, 1.02), .5, .5, "f_white", 22); m.cyl((.05, 0, 1.0), (.25, 0, 1.55), .05, .05, "petal_red", 8); m.cyl((-.42, -.05, .95), (-.42, .03, .95), .28, .28, "petal_yellow", 18)
@kind("icon_fish")
def _(m): m.ball((0, 0, .5), (.75, .22, .38), "petal_blue", 18, 10); quad(m, [(.6, 0, .5), (1.15, 0, .95), (1.02, 0, .5), (1.15, 0, .05)], "petal_blue"); quad(m, [(-.1, 0, .8), (.3, 0, 1.15), (.4, 0, .75)], "petal_blue"); m.ball((-.45, -.17, .6), (.1, .06, .1), "f_white", 10, 7); m.ball((-.47, -.22, .6), (.05, .03, .05), "f_black", 8, 6); [m.tube([(x, -.23, .68), (x + .08, -.24, .5), (x, -.23, .32)], .02, "f_white", 1, 5) for x in (-.12, .1, .3)]
@kind("icon_clothes")
def _(m): m.box((0, 0, .55), (.75, .18, 1.0), "petal_pink"); [quad(m, [(e * .37, -.05, 1.05), (e * .85, -.05, .75), (e * .68, -.05, .5), (e * .37, -.05, .72)], "petal_pink") for e in (-1, 1)]; m.cyl((0, -.1, .55), (0, -.12, .55), .2, .2, "petal_yellow", 16); m.cyl((0, .1, 1.05), (0, -.11, 1.05), .17, .17, "f_white", 14)
@kind("icon_cakes")
def _(m): m.cyl((0, 0, 0), (0, 0, .4), .68, .68, "f_milk", 24); m.cyl((0, 0, .4), (0, 0, .75), .46, .46, "petal_pink", 24); [m.ball((.66 * math.cos(a), .66 * math.sin(a), .4), (.1, .1, .09), "petal_pink", 8, 6) for a in [k * pi / 6 for k in range(12)]]; [m.ball((.44 * math.cos(a), .44 * math.sin(a), .76), (.08, .08, .08), "f_milk", 8, 6) for a in [k * pi / 4 for k in range(8)]]; m.ball((0, 0, .9), (.15, .15, .15), "petal_red", 12, 8)
for s in [o for o in bpy.data.objects if re.match(r"spot_stall_", o.name)]:
    k = s.name.split("_")[2]; q = Euler((0, 0, s.rotation_euler.z)).to_matrix(); near = [o for o in bpy.data.objects if o.name.startswith("stall") and o.type == "MESH"]
    if "icon_" + k not in KIND or not near: continue
    o = min(near, key=lambda o: (box_of(o).xy - s.location.xy).length); c = box_of(o); z = max((o.matrix_world @ Vector(v)).z for v in o.bound_box); hang("icon_" + k, c.x, c.y, z - .05, s.rotation_euler.z, 1.15)

# ---------- rooms ----------
def room(name, i, w, d): return M(), i * 40, d / 2 - .012
def ceiling(name, m): n = m.obj("tmp_ceiling", "Rooms"); o = bpy.data.objects["ceiling_" + name]; o.data = n.data; n.data.name = o.name; bpy.data.objects.remove(n)
def done(m, name, x): m.obj("walls_" + name, "Rooms", (x, 400, 0))
def clear(i, words):
    for o in [o for o in bpy.data.objects if re.match(rf"decor_({words})_?\d*", o.name) and abs(box_of(o).x - i * 40) < 6 and abs(box_of(o).y - 400) < 6]: bpy.data.objects.remove(o)
# rented room: bare bricks, a low tin roof that slopes, wooden beams
m, x, b = room("rent", 0, 5, 4.6); clear(0, "fairylights|clock")
for r in range(17):
    for c in range(18):
        X = -2.5 + c * .3 + .15 * (r % 2)
        if X < 2.5 and math.sin(c * .9 + r * .4) + math.cos(r * .7 - c * .5) > -.2: m.box((X, b, .25 + r * .2), (.28, .03, .175), BR if (c * 3 + r) % 4 else "f_terra")
m.box((0, 2.35, 3.7), (5.4, .2, 1.1), "wall_mint"); m.tube([(-.1, b - .05, 3.1), (-.1, b - .05, 1.5), (.25, b - .05, 1.3)], .018, "f_black", 1, 5); m.box((.3, b - .04, 1.25), (.16, .05, .2), "f_white"); done(m, "rent", x)
m = M(); sl = lambda X: 2.95 + .2 * (X + 2.6)
for k in range(26): X = -2.6 + k * .208; m.cyl((X, 2.3, sl(X)), (X, -2.3, sl(X)), .075, .075, "f_rust" if k % 7 in (2, 3) else "f_steel", 6)
[m.tube([(-2.6, y, sl(-2.6) - .14), (2.6, y, sl(2.6) - .14)], .07, "wood_deep", 1, 6) for y in (1.9, .5, -.9)]; ceiling("rent", m)
# village home: open wooden roof with beams, round columns, carved wood
m, x, b = room("home", 1, 8, 5.6); clear(1, "fairylights"); quad(m, [(-4.2, 2.78, 3.2), (4.2, 2.78, 3.2), (0, 2.78, 5.4)], "wall_wood")
[(m.cyl((X, b - .12, 0), (X, b - .12, 3.25), .13, .12, "wood_deep", 14), m.cyl((X, b - .12, 0), (X, b - .12, .25), .19, .17, "stone", 14), m.cyl((X, b - .12, 3.05), (X, b - .12, 3.2), .18, .18, "gold", 14)) for X in (-1.55, 1.38)]
m.box((0, b - .04, 3.2), (8, .12, .14), "wood_deep"); m.box((0, b - .04, 2.82), (8, .1, .08), "wood_deep"); [(quad(m, [(X - .17, b - .07, 3.0), (X, b - .07, 2.87), (X + .17, b - .07, 3.0), (X, b - .07, 3.13)], "gold"), m.cyl((X + .2, b - .03, 3.0), (X + .2, b - .08, 3.0), .05, .05, "wood_honey", 8)) for X in [-3.8 + k * .4 for k in range(20)]]; [m.box((-3.9 + k * .5, b, 1.4), (.03, .02, 2.8), "wood_deep") for k in range(17)]; done(m, "home", x)
m = M()
for e in (-1, 1): quad(m, [(e * 4.3, 2.9, 3.15), (0, 2.9, 5.45), (0, -2.9, 5.45), (e * 4.3, -2.9, 3.15)], "wood_slat"); [m.tube([(e * 4.2, y, 3.15), (0, y, 5.4)], .09, "wood_deep", 1, 6) for y in (2.3, .9, -.5)]
[(m.box((0, y, 3.32), (8.4, .16, .18), "wood_deep"), m.box((0, y, 4.3), (.14, .14, 2.0), "wood_deep")) for y in (2.3, .9, -.5)]; ceiling("home", m)
# kitchen: blue and white tiles, brick arch over the fire, pans on a rail, beams
m, x, b = room("kitchen", 2, 7, 5); clear(2, "fairylights|clock"); S_ = .26
for c in range(27):
    for r in range(4): m.box((-3.4 + c * S_, b, 1.1 + r * S_), (S_ * .95, .02, S_ * .95), ["f_white", "petal_blue"][(c + r) % 2]) if not (-1.3 < -3.4 + c * S_ < .65 and r > 1) else None
m.box((-1.95, 2.2, 2.95), (1.5, .62, 1.2), BR); m.box((-1.95, 1.9, 2.36), (1.65, .2, .14), "wood_deep"); [m.box((-1.95 + e * .72, 2.2, 1.66), (.14, .6, 1.4), BR) for e in (-1, 1)]; m.tube([(.75, 2.3, 2.05), (2.25, 2.3, 2.05)], .025, "gold", 1, 6); [(m.cyl((.95 + k * .36, 2.27, 2.05), (.95 + k * .36, 2.27, 1.8), .015, .015, "f_black", 4), m.cyl((.95 + k * .36, 2.3, 1.63), (.95 + k * .36, 2.23, 1.63), .15 - .01 * k, .15 - .01 * k, ["f_rust", "f_black", "f_steel", "f_rust"][k], 16)) for k in range(4)]
checker(m, -3.5, 3.5, -2.4, 1.75, .006, .5, "f_terra", "f_cream"); done(m, "kitchen", x)
m = M(); m.box((0, 0, 3.55), (7.4, 5.4, .1), "f_cream"); [m.box((X, 0, 3.4), (.2, 5.2, .22), "wood_deep") for X in (-2.7, -1.35, 0, 1.35, 2.7)]; ceiling("kitchen", m)
# classroom: high old school, green lower wall, row of open windows on top, ceiling fans
m, x, b = room("class", 3, 9.5, 7); clear(3, "fairylights|flags"); m.box((0, b, .5), (9.5, .03, 1.0), "f_shutter"); m.box((0, b - .02, 1.02), (9.5, .06, .07), "f_white"); m.box((0, 3.6, 3.9), (9.9, .2, 1.4), "f_yellow"); m.box((0, b, 3.05), (9.5, .03, .5), "f_yellow")
for k in range(7): X = -3.9 + k * 1.3; m.box((X, 3.47, 3.72), (1.05, .08, .7), "f_white"); m.box((X, 3.42, 3.72), (.92, .04, .58), "f_sky"); [m.box((X, 3.38, 3.5 + j * .15), (.92, .05, .035), "f_shutter") for j in range(4)]
m.cyl((3.35, 3.3, 1.35), (3.35, 3.28, 1.35), .01, .01, "f_white", 5); m.ball((2.6, 2.3, 1.13), (.2, .2, .22), "petal_blue", 14, 9); m.cyl((2.6, 2.3, .8), (2.6, 2.3, .93), .15, .05, "wood_deep", 12); done(m, "class", x)
m = M(); m.box((0, 0, 4.55), (9.9, 7.4, .12), "f_white"); [m.box((X, 0, 4.4), (.22, 7.2, .22), "wood_slat") for X in (-3.6, -1.2, 1.2, 3.6)]
for X in (-1.35, 1.35): m.cyl((X, .9, 4.5), (X, .9, 3.75), .03, .03, "f_black", 6); m.cyl((X, .9, 3.75), (X, .9, 3.62), .14, .14, "f_black", 12); [m.box((X + .55 * math.cos(a), .9 + .55 * math.sin(a), 3.68), (.85, .2, .03), "f_white", (0, 0, a)) for a in (.3, 2.4, 4.5)]
ceiling("class", m)
# office: glass wall with the city behind, pipes and long lamps
m, x, b = room("office", 4, 8.5, 6); clear(4, "curtain.|fairylights|clock|shelf"); m.box((0, b, 1.95), (8.4, .03, 3.2), "f_sky"); R2.seed(9)
for k in range(17): h = U(.9, 2.3); m.box((-4 + k * .5, b - .02, .35 + h / 2), (.46, .02, h), "f_far" if k % 2 else "f_far2"); [m.box((-4.1 + k * .5 + .1 * (j % 3), b - .035, .6 + .22 * (j // 3)), (.05, .01, .1), "f_hazard" if (j * 7 + k) % 4 == 0 else "f_white") for j in range(int(h / .22) * 3 - 3)]
[m.box((-4.2 + k * 1.2, b - .07, 1.95), (.08, .08, 3.3), "f_black") for k in range(8)]; [m.box((0, b - .07, z), (8.5, .08, .08), "f_black") for z in (.35, 2.55, 3.5)]; m.box((0, b - .05, .17), (8.5, .1, .35), "f_grey"); done(m, "office", x)
m = M(); m.box((0, 0, 3.75), (8.9, 6.4, .12), "concrete"); [m.cyl((-4.3, y, 3.45), (4.3, y, 3.45), r, r, "f_steel", 14) for y, r in ((1.9, .2), (2.35, .1))]; [(m.box((X, .6, 3.3), (1.9, .12, .07), "f_black"), m.box((X, .6, 3.25), (1.8, .1, .04), "lamp"), [m.cyl((X + e * .7, .6, 3.3), (X + e * .7, .6, 3.7), .01, .01, "f_black", 4) for e in (-1, 1)]) for X in (-2.2, 0, 2.2)]; ceiling("office", m)
# hospital: white and mint, square light panels, green cross, window to the corridor
m, x, b = room("hospital", 5, 7, 5); clear(5, "clock|poster.|walllantern"); m.box((0, b, 1.75), (7, .02, 3.5), "f_white"); m.box((0, b - .01, .55), (7, .03, 1.1), "f_mint"); m.box((0, b - .02, 1.14), (7, .05, .1), "f_green"); m.box((1.6, b - .03, 1.95), (1.75, .06, 1.5), "f_white"); m.box((1.6, b - .05, 1.95), (1.55, .05, 1.3), "window"); [m.box((1.6, b - .09, 1.4 + k * .16), (1.5, .03, .05), "f_white") for k in range(8)]; m.box((-1.2, b - .06, 1.7), (1.5, .09, .16), "f_steel"); [m.cyl((-1.7 + k * .25, b - .12, 1.7), (-1.7 + k * .25, b - .16, 1.7), .035, .035, PET[k % 6], 8) for k in range(5)]; done(m, "hospital", x)
m = M(); m.box((0, 0, 3.55), (7.4, 5.4, .1), "f_white"); [m.box((-3.3 + k * 1.1, 0, 3.49), (.04, 5.2, .03), "f_grey") for k in range(7)]; [m.box((0, -2.2 + k * 1.1, 3.49), (7.2, .04, .03), "f_grey") for k in range(5)]; [m.box((X, y, 3.49), (1.0, 1.0, .03), "lamp") for X in (-1.65, 1.65) for y in (-.55, 1.65)]; ceiling("hospital", m)
# inside the minimart: colour bands, hanging signs, black and white floor
m, x, b = room("shop", 6, 7.5, 5.4); clear(6, "fairylights|flags|poster."); [m.box((0, b - .02, z), (7.5, .05, .17), c) for z, c in ((3.2, "f_orange"), (3.02, "f_teal"))]; checker(m, -3.75, 3.75, -2.6, 2.1, .006, .47, "f_white", "f_grey"); [(m.box((X, .9, 2.75), (.95, .05, .42), c), m.box((X, .87, 2.75), (.6, .02, .06), "f_white"), m.box((X, .87, 2.64), (.4, .02, .05), "f_white"), [m.cyl((X + e * .4, .9, 2.95), (X + e * .4, .9, 3.5), .008, .008, "f_black", 4) for e in (-1, 1)]) for X, c in ((-1.6, "f_orange"), (0, "f_green"), (1.6, "f_red"))]; done(m, "shop", x)
m = M(); m.box((0, 0, 3.6), (7.9, 5.8, .1), "f_white"); [m.box((X, 0, 3.5), (.2, 4.6, .07), "lamp") for X in (-2.4, -.8, .8, 2.4)]; ceiling("shop", m)
# karaoke: dark violet, neon shapes, stars on a dark ceiling, light lines on the floor
m, x, b = room("karaoke", 7, 7.5, 5); clear(7, "fairylights|clock|poster.|walllantern|calendar|krama_wall|lanterns|rug."); m.box((0, b, 1.9), (7.5, .03, 3.8), "f_night"); [m.box((s * (3.74 - .012), 0, 1.9), (.03, 5, 3.8), "f_violet") for s in (-1, 1)]
def hexa(X, Z_, r, c): m.tube([(X + r * math.cos(k * pi / 3), b - .06, Z_ + r * math.sin(k * pi / 3)) for k in range(7)], .028, c, 1, 6)
[hexa(X, z, r, c) for X, z, r, c in ((-1.85, 2.95, .42, "lantern_pink"), (1.85, 2.95, .42, "lantern_blue"), (-2.5, 2.55, .42, "lantern_blue"), (2.5, 2.55, .42, "lantern_pink"), (-1.1, 3.15, .28, "lantern_gold"), (1.1, 3.15, .28, "lantern_gold"), (0, 3.1, .34, "lantern_pink"))]; [m.box((0, -2.2 + k * .9, .006), (7.4, .05, .014), ["lantern_pink", "lantern_blue"][k % 2]) for k in range(5)]; m.box((0, -.2, .003), (7.5, 4.6, .006), "f_violet"); done(m, "karaoke", x)
m = M(); m.box((0, 0, 3.7), (7.9, 5.4, .1), "f_night"); R2.seed(3); [m.ball((U(-3.4, 3.4), U(-1.5, 2.3), 3.63), (.03,) * 3, "lamp", 5, 4) for _ in range(60)]; [m.tube([(-3.6, y, 3.6), (3.6, y, 3.6)], .035, c, 1, 6) for y, c in ((2.2, "lantern_pink"), (1.2, "lantern_blue"))]; ceiling("karaoke", m)
save_list(); print("SHOPS AND ROOMS", len(gone), "old decorations taken away from the shop fronts")
