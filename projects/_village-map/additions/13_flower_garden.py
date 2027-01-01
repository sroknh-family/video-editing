"""Flower garden west of the village: rows of tulips, a lotus lake with a wooden walkway and a small pavilion. Also real nagas at the steps of the pagoda.
Run once, after 12_new_year.py."""
import re, bmesh
exec(open(PARTS).read()); R2.seed(1313); save_list()
n_ = [700]
def part(k, x, y, rz=0, z=0, s=1): n_[0] += 1; return place(KIND[k], f"decor_{k}_{n_[0]}", "Decor", (x, y, z), rz, s)
# ---------- pagoda: the simple tubes at the steps become nagas with a long body ----------
me = get("pagoda").data; b = bmesh.new(); b.from_mesh(me); old = [v for v in b.verts if 2.2 < abs(v.co.x) < 3.2 and 10.8 < abs(v.co.y) < 14.8 and v.co.z < 2.6 and abs(abs(v.co.x) - 2.6) < .36]; print("NAGA old", len(old), "of", len(b.verts)); bmesh.ops.delete(b, geom=old, context="VERTS"); b.to_mesh(me); b.free()
for e, y0 in ((-1, 60), (1, 60)):
    for x in (-2.85, 2.85):
        part("naga", x, y0 + e * 14.6, 0 if e < 0 else pi, .02, 1.0); m = M(); nagabody(m, [(x, y0 + e * (12.96 - .5 * k), .99 + (.02, .1, .32, .56, .72, .78, .78)[k]) for k in range(7)], .2); m.box((x, y0 + e * 12.4, .42), (.34, 1.3, .84), "ivory"); m.box((x, y0 + e * 12.4, .86), (.42, 1.4, .06), "gold"); m.ball((x, y0 + e * 9.9, 1.77), (.24, .24, .24), "naga_gold", 12, 8); m.obj(f"pagoda_naga_body_{n_[0]}", "Pagoda")
for o in bpy.data.objects:
    if re.match(r"decor_(pot|planter)", o.name) and 2.5 < abs(o.location.x) < 4.2 and 44 < o.location.y < 46.5: o.location.x *= 1.33
# ---------- lake ----------
CX, CY, A, B_ = -106, -46, 17, 12; G = .12; sup = lambda a, k=1: (CX + A * k * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), CY + B_ * k * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)))
w = M(); w.add([(*sup(i * 2 * pi / 48), G) for i in range(48)], [tuple(range(48))], "water_lake"); w.obj("garden_lake", "River")
m = M(); [m.ball((*sup(i * 2 * pi / 96, 1.012), .08), (U(.5, .75), U(.45, .65), U(.2, .32)), ("stone", "rock")[i % 2] if "rock" in MATS else "stone", 7, 5) for i in range(96) if not abs(sup(i * 2 * pi / 96)[0] - CX) < 1.5 or sup(i * 2 * pi / 96)[1] > CY]; m.obj("garden_lake_edge", "River")
free = lambda x, y, r: abs(x - CX) > 1.5 + r * .55 and not (abs(x - CX) < 4.1 + r * .7 and abs(y + 44) < 4.1 + r * .7) or y > -39 + r
j = 0
for gy in range(7):
    for gx in range(11):
        x, y = CX - 15.5 + gx * 3.1 + U(-.5, .5), CY - 10 + gy * 3.3 + U(-.5, .5)
        if ((x - CX) / (A - 1.6)) ** 2 + ((y - CY) / (B_ - 1.5)) ** 2 > 1 or not free(x, y, 1.2): continue
        near = y < -50 or abs(x - CX) < 7; part("lotus_bed" if near or j % 3 == 0 else "lotuspads", x, y, U(0, 6), G, U(.95, 1.2)); j += 1
for s in (-1, 1): [part("lotuspads", CX + s * 2.1, -57.2 + k * 2.3, k, G, .8) for k in range(4)]; [part("lotus_open", CX + s * 1.75, -56.2 + k * 2.3, k * 2, G, 1.1) for k in range(3)]
# ---------- walkway and pavilion ----------
T = .5; m = M(); [m.box((CX, -60.2 + i * .3, T - .04), (2.3, .28, .08), ("wood_pale", "wood")[i % 4 == 1]) for i in range(42)]; [m.box((CX + s * 1.05, -54, T - .16), (.14, 12.6, .16), "wood_dark") for s in (-1, 1)]; m.box((CX, -60.55, .2), (2.3, .4, .4), "wood_dark")
for s in (-1, 1):
    for k in range(7): y = -60 + k * 2; m.cyl((CX + s * 1.12, y, -.1), (CX + s * 1.12, y, T + .85), .06, .06, "wood_dark", 8); lotus(m, CX + s * 1.12, y, T + .84, .11, .6, PINK_L, False)
    for z in (.45, .78): m.cyl((CX + s * 1.12, -60, T + z), (CX + s * 1.12, -48, T + z), .03, .03, "wood", 6)
PY = -44; m.box((CX, PY, T - .05), (8, 8, .14), "wood_dark"); [m.box((CX - 3.9 + i * .3, PY, T + .04), (.28, 8, .05), ("wood", "wood_pale")[i % 3 == 0]) for i in range(27)]; [m.cyl((CX + a, PY + b, -.1), (CX + a, PY + b, T), .14, .14, "stone", 9) for a in (-3.6, 0, 3.6) for b in (-3.6, 0, 3.6)]
for a in (-3.3, 3.3):
    for b in (-3.3, 3.3): m.cyl((CX + a, PY + b, T), (CX + a, PY + b, T + 3.5), .16, .14, "lacquer", 12); [m.cyl((CX + a, PY + b, T + z), (CX + a, PY + b, T + z + .12), .22, .22, "gold", 12) for z in (.04, .5, 3.0, 3.3)]
for s in (-1, 1): m.box((CX + s * 3.3, PY, T + .8), (.1, 6.4, .1), "gold"); m.box((CX + s * 3.3, PY, T + .42), (.06, 6.4, .06), "gold"); [m.cyl((CX + s * 3.3, PY - 3 + k * .5, T), (CX + s * 3.3, PY - 3 + k * .5, T + .78), .03, .03, "ivory", 6) for k in range(13)]; m.box((CX, PY + s * 3.3, T + 3.55), (7.2, .2, .22), "gold"); m.box((CX + s * 3.3, PY, T + 3.55), (.2, 7.2, .22), "gold")
m.box((CX, PY + 3.3, T + .8), (6.4, .1, .1), "gold"); [m.cyl((CX - 3 + k * .5, PY + 3.3, T), (CX - 3 + k * .5, PY + 3.3, T + .78), .03, .03, "ivory", 6) for k in range(13)]; khroof(m, CX, PY, T + 3.65, 9.2, 9.2, 2.6, "roof_gold"); khroof(m, CX, PY, T + 4.9, 6, 9.8, 2.3, "roof_gold"); m.cyl((CX, PY, T + 7), (CX, PY, T + 9.3), .2, .01, "gold", 10); m.obj("garden_pavilion", "River")
for a in (-1.7, 1.7): part("lantern_long" if "lantern_long" in KIND else "lantern_round", CX + a, PY - 3.2, 0, T + 2.4, .9); part("tulip_pot", CX + a * 1.6, PY - 3.0, 0, T + .07, 1.2); part("vase_lotus", CX + a * .9, PY + 2.7, 0, T + .07, 1.5)
part("lotus_open", CX - 2.0, PY - 4.9, 1, G, 1.5); part("lotus_open", CX + 2.1, PY - 4.8, 3, G, 1.5); [lamp(CX + a, PY - 2.6, T + 3.1) for a in (-2, 2)]; [spot(f"lamp_9{k}", CX + a, y, z) for k, (a, y, z) in enumerate(((0, -58, 3.4), (-1.6, -86.2, 2.4), (1.6, -86.2, 2.4), (0, -69.2, 2.6)))]
# ---------- tulips in rows of one colour ----------
COL = ["red", "yellow", "pink", "white", "orange", "lilac"]; m = M(); m.box((CX, -74.5, .03), (2.3, 29.5, .06), "pave"); m.obj("garden_path", "Roads"); road("garden_road", [(CX, -88.5), (-98, -93), (-80, -95), (-60, -95)], 3.0, "dirt", .05)
for r in range(9):
    y = -84 + r * 1.5; c = COL[r % 6]
    for k in range(7):
        for s in (-1, 1): part(f"tulip_row_{c}", CX + s * (2.3 + 2 * k), y, 0 if (k + r) % 2 else pi, .01, 1)
for x, y, rz in ((-3.4, -62.6, 0), (3.4, -62.6, 0)): part("bench_wood", CX + x, y, rz)
for s in (-1, 1): part("tulip_pot", CX + s * 1.5, -69.9, 0, 0, 1.5); part("tulip_pot", CX + s * 1.5, -62.0, 0, 0, 1.5); part("tulips", CX + s * 1.6, -61, 0, 0, 1.3); part("lanternpost", CX + s * 1.6, -86.2, 0)
part("flower_arch", CX, -69.2, 0, .05, 1.15)
for i, (x, y, k, s) in enumerate(((-126, -40, "golden", 1.4), (-85.5, -42, "flame", 1.35), (-126, -56, "shade", 1.3), (-85, -58, "golden", 1.3), (-118, -30.5, "round", 1.4), (-94, -30, "golden", 1.5), (-106, -29, "flame", 1.5), (-124.5, -70, "round", 1.2), (-87.4, -74, "shade", 1.1), (-125, -84, "flame", 1.2), (-87, -86, "golden", 1.15))): place(KIND["tree_" + k], f"tree_8{i:02d}", "Plants", (x, y, 0), i * 1.7, s)
for n, x, y, z in (("flower_garden", CX, -77, .06), ("tulip_field", -99.5, -77.25, .02), ("lotus_lake", CX, -55, T), ("lotus_pavilion", CX, -47.0, T + .07)): spot("spot_" + n, x, y, z)
OUT = [o.name for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith(tuple(str(k) for k in range(701, n_[0] + 1))) and re.match(r"tree_|palm|bush|banana|decor_|house", o.name) and not re.match("tree_8", o.name) and -124 < o.location.x < -88 and -89 < o.location.y < -33]; print("IN THE WAY", OUT)
for n in OUT:
    if n.startswith("decor_"): bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
for d in [d for d in bpy.data.meshes if d.users == 0]: bpy.data.meshes.remove(d)
print("GARDEN FACES", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
# ---------- the old pond beside the pagoda gets the same detailed lotus ----------
o = bpy.data.objects["lotus_pond"]; import bmesh; b = bmesh.new(); b.from_mesh(o.data); bad = {i for i, q in enumerate(o.data.materials) if q and q.name.split(".")[0] in ("pink", "leaf_dark")}; bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in bad], context="FACES"); b.to_mesh(o.data); b.free()
for k, (x, y, s_) in enumerate(((-15.6, 48.4, .8), (-13.2, 49.4, .75), (-11.4, 47.6, .7), (-13.6, 46.9, .7))): part("lotus_bed", x, y, k * 1.3, .06, s_)
