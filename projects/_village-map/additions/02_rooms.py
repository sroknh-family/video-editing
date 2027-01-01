"""Rooms to use indoors. They stand far north of the map (y = 400) in a row. The open side faces south,
where the camera stands. Each has spot_room_NAME in the middle of the free floor."""
for n, c in dict(wall_cream="#f6ead2", wall_mint="#bfe0d0", wall_sky="#bcd9ee", wall_rose="#f0c9c4", wall_lilac="#cbb9e0", wall_wood="#b57a4e", board="#2f6b52", screen="#7ec8f2", sheet="#f8f6ff", dark2="#2e2a3a").items(): mat(n, c)
mat("floor_wood", "#b9774a", B_planks("#b9774a"), 2.2); mat("floor_tile", "#d9cdbb", B_tiles("#d9cdbb"), 3.0)
Y = 400
def shell(name, i, w, d, wall, floor="floor_tile", H=3.3, windows=()):
    x = i * 40; m = M(); m.box((0, 0, -.1), (w + .4, d + .4, .2), floor); m.box((0, d / 2 + .1, H / 2), (w + .4, .2, H), wall); [m.box((s * (w / 2 + .1), 0, H / 2), (.2, d, H), wall) for s in (-1, 1)]
    m.box((0, d / 2 - .03, .1), (w, .06, .2), "white"); [m.box((s * (w / 2 - .03), 0, .1), (.06, d, .2), "white") for s in (-1, 1)]
    for a, z, ww, hh in windows: m.box((a, d / 2 - .03, z), (ww + .25, .1, hh + .25), "white"); m.box((a, d / 2 - .06, z), (ww, .1, hh), "window"); m.box((a, d / 2 - .1, z), (.06, .08, hh), "white"); m.box((a, d / 2 - .1, z), (ww, .08, .06), "white"); m.box((a, d / 2 - .16, z - hh / 2 - .15), (ww + .4, .25, .06), "white")
    spot(f"spot_room_{name}", x, Y - .3, 0); c = M(); c.box((0, 0, H + .1), (w + .4, d + .4, .2), "white"); c.obj(f"ceiling_{name}", "Rooms", (x, Y, 0)); return m, x
def chair(m, x, y, c="wood", back=1, z=0): m.box((x, y, z + .45), (.44, .44, .06), c); [m.cyl((x + a, y + b, z), (x + a, y + b, z + .44), .025, .025, "dark2", 5) for a in (-.18, .18) for b in (-.18, .18)]; (m.box((x, y + back * .2, z + .8), (.44, .05, .6), c) if back else None)
def desk(m, x, y, w=1.3, d=.6, top="wood_pale", h=.74): m.box((x, y, h), (w, d, .06), top); [m.box((x + a * (w / 2 - .05), y, h / 2), (.06, d - .05, h), "dark2") for a in (-1, 1)]
def plant(m, x, y, s=1): m.cyl((x, y, 0), (x, y, .45 * s), .2 * s, .26 * s, "clay", 12); [m.ball((x + .22 * s * math.cos(k * 1.3), y + .22 * s * math.sin(k * 1.3), (.75 + .14 * (k % 3)) * s), (.14 * s, .14 * s, .34 * s), "leaf" if k % 2 else "leaf_light", 8, 6) for k in range(7)]
def laptop(m, x, y, z): m.box((x, y, z + .015), (.38, .26, .03), "metal"); m.box((x, y + .15, z + .15), (.38, .03, .26), "dark2", (-.25, 0, 0)); m.box((x, y + .13, z + .15), (.34, .02, .22), "screen", (-.25, 0, 0))
def fan(m, x, y): m.cyl((x, y, 0), (x, y, .06), .2, .2, "white", 14); m.cyl((x, y, 0), (x, y, 1.0), .03, .03, "white", 6); m.cyl((x, y - .03, 1.1), (x, y + .07, 1.1), .25, .25, "shop_sky", 18); m.cyl((x, y - .06, 1.1), (x, y - .03, 1.1), .07, .07, "blue", 10)
def frame(m, x, y, z, w, h, c): m.box((x, y, z), (w, .05, h), "gold"); m.box((x, y - .03, z), (w - .12, .04, h - .12), c)
# rented room: small, a mattress on the floor, everything close together
m, x = shell("rent", 0, 5, 4.6, "wall_mint", windows=[(1.1, 1.8, 1.2, 1.1)]); d = 2.3
m.box((-1.4, 1.2, .12), (1.7, 2.1, .2), "sheet"); m.box((-1.4, .8, .26), (1.72, 1.3, .1), "cloth_blue"); m.box((-1.4, 1.95, .32), (.9, .4, .16), "pink"); fan(m, -.2, 1.7)
m.box((1.9, 1.6, .75), (.9, .6, 1.5), "wood_pale"); [m.box((1.9, 1.28, .4 + k * .5), (.8, .04, .42), "wood") for k in range(3)]; m.cyl((1.9, 1.6, 1.5), (1.9, 1.6, 1.78), .17, .19, "white", 14); m.ball((1.9, 1.6, 1.8), (.18, .18, .07), "red", 12, 6)
m.cyl((-2.4, 2.0, 2.3), (.3, 2.0, 2.3), .015, .015, "dark2", 5); [m.box((-2.0 + k * .42, 2.0, 1.95), (.34, .03, .62), ["white", "orange", "blue", "red", "white"][k]) for k in range(5)]
m.box((.75, 1.9, .3), (.7, .4, .6), "red"); m.box((.75, 1.67, .3), (.06, .03, .5), "dark2"); [m.cyl((.3 + k * .2, 2.05, 0), (.3 + k * .2, 2.05, .2), .08, .1, "orange", 10) for k in range(2)]; m.box((2.1, .5, .35), (.6, .6, .7), "white"); m.obj("room_rent", "Rooms", (x, Y, 0)); lamp(x, Y, 3.0)
# family house in the village
m, x = shell("home", 1, 8, 5.6, "wall_wood", "floor_wood", windows=[(-2.6, 1.8, 1.3, 1.2), (2.6, 1.8, 1.3, 1.2)])
m.box((-2.5, 1.5, .42), (2.6, 1.7, .12), "wood"); [m.box((-2.5 + a, 1.5 + b, .2), (.14, .14, .4), "wood_dark") for a in (-1.2, 1.2) for b in (-.7, .7)]; m.box((-2.5, 1.5, .5), (2.3, 1.5, .03), "straw"); [m.box((-2.5 + k * .46, 1.5, .52), (.1, 1.5, .01), "red") for k in range(-2, 3)]
m.box((.2, 2.5, .35), (1.9, .5, .7), "wood_dark"); m.box((.2, 2.5, 1.15), (1.3, .12, .8), "dark2"); m.box((.2, 2.43, 1.15), (1.2, .03, .7), "screen"); [frame(m, -.5 + k * .7, 2.72, 2.35, .55, .7, ["shop_sky", "shop_rose", "shop_lemon"][k]) for k in range(3)]; fan(m, 1.7, 2.3); m.box((3.4, 1.9, .9), (.9, 1.3, 1.8), "wood_dark"); [m.box((2.93, 1.9, .5 + k * .8), (.04, 1.1, .6), "glass") for k in range(2)]; jar(m, -3.6, .2); m.obj("room_home", "Rooms", (x, Y, 0)); lamp(x, Y, 3.0)
# kitchen
m, x = shell("kitchen", 2, 7, 5, "wall_cream", windows=[(-.3, 1.9, 1.6, 1.0)]); m.box((-.6, 2.1, .45), (4.8, .7, .9), "wood_teal"); m.box((-.6, 2.1, .93), (4.9, .78, .07), "white"); m.box((-2.2, 2.1, 1.02), (.9, .55, .1), "dark2"); m.cyl((-2.4, 2.1, 1.08), (-2.4, 2.1, 1.25), .16, .3, "dark2", 16); m.cyl((-1.9, 2.1, 1.08), (-1.9, 2.1, 1.35), .2, .2, "metal", 14); m.box((.5, 2.1, .99), (.8, .5, .06), "metal"); [m.cyl((1.3 + k * .16, 2.2, .97), (1.3 + k * .16, 2.2, 1.25), .05, .06, ["red", "clay", "leaf_light", "orange"][k], 9) for k in range(4)]
m.box((2.7, 2.0, .95), (.9, .8, 1.9), "white"); m.box((2.7, 1.58, 1.15), (.86, .03, .04), "metal"); m.box((2.4, 1.56, 1.45), (.04, .04, .4), "metal"); [m.box((-2.6 + k * .55, 2.38, 2.3), (.06, .1, .5), "metal") for k in range(3)]; m.box((2.0, 2.4, 2.5), (1.4, .2, .08), "wood"); [m.cyl((1.6 + k * .3, 2.35, 2.54), (1.6 + k * .3, 2.35, 2.7), .1, .12, "white", 10) for k in range(3)]; m.obj("room_kitchen", "Rooms", (x, Y, 0)); lamp(x, Y, 3.0)
t = M(); desk(t, 0, 0, 1.7, .9, "wood_pale"); [t.cyl((a, .1, .77), (a, .1, .87), .12, .2, c, 12) for a, c in ((-.5, "white"), (0, "orange"), (.45, "leaf_light"))]; t.obj("kitchen_table", "Movable", (x + 1.9, Y + .3, 0))
# classroom
m, x = shell("class", 3, 9.5, 7, "wall_cream", windows=[(-3.9, 1.9, 1.2, 1.2), (3.9, 1.9, 1.2, 1.2)]); m.box((0, 3.4, 1.85), (5, .08, 1.7), "wood_dark"); m.box((0, 3.35, 1.85), (4.8, .06, 1.5), "board"); m.box((0, 3.25, 1.02), (4.8, .16, .05), "wood"); [m.box((-1.8 + .5 * k, 3.31, 2.3), (.34, .02, .05), "white") for k in range(7)]; [m.box((-1.8 + .6 * k, 3.31, 2.0), (.4, .02, .04), "white") for k in range(4)]
m.box((0, 2.9, .08), (6, 1.1, .16), "wood"); desk(m, 2.9, 2.3, 1.5, .7, "wood"); [m.box((2.5, 2.3, .8 + k * .06), (.3, .4, .05), ["red", "blue", "green"][k]) for k in range(3)]
for r in range(2):
    for c in (-3.1, 3.1): desk(m, c, .2 - r * 1.8, 1.8, .5, "wood_pale"); m.box((c, -.35 - r * 1.8, .42), (1.7, .3, .06), "wood"); [m.box((c + a, -.35 - r * 1.8, .2), (.06, .26, .4), "dark2") for a in (-.75, .75)]; m.box((c - .3, .2 - r * 1.8, .8), (.3, .22, .03), "white"); m.box((c + .4, .2 - r * 1.8, .8), (.3, .22, .04), "red")
m.obj("room_class", "Rooms", (x, Y, 0)); lamp(x, Y + 1, 3.0)
# office
m, x = shell("office", 4, 8.5, 6, "wall_sky", windows=[(-2.2, 1.9, 2.4, 1.4), (1.6, 1.9, 2.4, 1.4)])
for c in (-2.4, 2.4): desk(m, c, 1.5, 2.2, .8, "white"); laptop(m, c - .3, 1.45, .77); m.box((c + .55, 1.65, 1.1), (.6, .05, .4), "dark2"); m.box((c + .55, 1.62, 1.1), (.55, .03, .34), "screen"); m.cyl((c + .9, 1.3, .77), (c + .9, 1.3, .9), .04, .05, "orange", 9); chair(m, c, 2.15, "orange")
m.box((3.9, .2, 1.0), (.5, 1.6, 2.0), "white"); [m.box((3.63, -.4 + .2 * k, .5 + .5 * (k % 3)), (.06, .14, .34), WARES2[k % 6]) for k in range(8)]; plant(m, -3.8, 2.4, 1.2); plant(m, 0, 2.5, 1.1); m.obj("room_office", "Rooms", (x, Y, 0)); lamp(x - 2, Y, 3.0); lamp(x + 2, Y, 3.0)
# hospital room
m, x = shell("hospital", 5, 7, 5, "wall_sky", windows=[(1.6, 1.9, 1.5, 1.3)]); m.box((-1.2, 1.1, .5), (1.1, 2.2, .16), "metal"); m.box((-1.2, 1.1, .64), (1.05, 2.1, .16), "sheet"); m.box((-1.2, .65, .74), (1.1, 1.2, .1), "shop_mint"); m.box((-1.2, 1.9, .8), (.75, .4, .16), "sheet"); m.box((-1.2, 2.25, .85), (1.15, .08, .9), "metal"); [m.cyl((-1.2 + a, 1.1 + b, 0), (-1.2 + a, 1.1 + b, .45), .035, .035, "metal", 6) for a in (-.45, .45) for b in (-.95, .95)]
m.cyl((-2.1, 1.9, 0), (-2.1, 1.9, 2.1), .025, .025, "metal", 6); m.box((-2.1, 1.9, 1.95), (.2, .08, .32), "glass"); m.box((.1, 2.0, .4), (.5, .5, .8), "white"); m.cyl((.1, 2.0, .8), (.1, 2.0, 1.0), .08, .1, "glass", 10); [m.add([(-3.2 + .25 * k, 2.2 + .1 * (k % 2), .4), (-2.95 + .25 * k, 2.2 + .1 * ((k + 1) % 2), .4), (-2.95 + .25 * k, 2.2 + .1 * ((k + 1) % 2), 2.6), (-3.2 + .25 * k, 2.2 + .1 * (k % 2), 2.6)], [(0, 1, 2, 3), (3, 2, 1, 0)], "teal") for k in range(3)]; m.box((.1, 2.44, 2.1), (.5, .04, .16), "teal"); m.box((.1, 2.44, 2.1), (.16, .05, .5), "teal"); m.obj("room_hospital", "Rooms", (x, Y, 0)); lamp(x, Y, 3.0)
# shop inside
m, x = shell("shop", 6, 7.5, 5.4, "wall_rose")
for lv in range(5):
    for a, w in ((-2.1, 3.0), (1.7, 3.4)):
        m.box((a, 2.4, .35 + lv * .5), (w, .45, .05), "white"); [m.box((a - w / 2 + .2 + k * .29, 2.35, .52 + lv * .5), (.22, .28, [.3, .24, .34][(k + lv) % 3]), WARES2[(k * 5 + lv * 3) % 6]) for k in range(int((w - .2) / .29))]
m.box((2.2, .9, .5), (2.2, .6, 1.0), "wood_pale"); m.box((2.2, .9, 1.03), (2.3, .7, .06), "white"); m.box((2.7, .9, 1.25), (.4, .35, .36), "dark2"); [m.cyl((1.3 + k * .2, .85, 1.06), (1.3 + k * .2, .85, 1.3), .07, .07, c, 10) for k, c in enumerate(["red", "orange", "leaf_light"])]; m.box((-3.3, .3, .95), (.7, 1.3, 1.9), "red"); m.box((-2.93, .3, 1.05), (.04, 1.1, 1.5), "glass"); m.obj("room_shop", "Rooms", (x, Y, 0)); lamp(x, Y, 3.0)
# karaoke room
m, x = shell("karaoke", 7, 7.5, 5, "wall_lilac", "floor_wood"); m.box((0, 2.35, 1.75), (2.8, .1, 1.6), "dark2"); m.box((0, 2.29, 1.75), (2.65, .04, 1.45), "screen"); [m.box((s * 2.1, 2.1, .8), (.6, .5, 1.6), "dark2") for s in (-1, 1)]; [m.cyl((s * 2.1, 1.83, z), (s * 2.1, 1.84, z), .2, .2, "metal", 14) for s in (-1, 1) for z in (.5, 1.1)]
for s in (-1, 1): m.box((s * 3.1, -.1, .28), (.9, 2.8, .4), "red"); m.box((s * 3.5, -.1, .7), (.25, 2.8, .9), "red")
[m.cyl((-3 + k, 2.38, 3.0), (-3 + k, 2.2, 3.0), .12, .12, ["lamp", "pink", "skin_banana"][k % 3], 10) for k in range(7)]; m.ball((0, 0, 2.9), (.28, .28, .28), "metal", 14, 10); m.obj("room_karaoke", "Rooms", (x, Y, 0)); lamp(x, Y, 2.5)
