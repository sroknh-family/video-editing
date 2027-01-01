"""Glowing Khmer patterns: lamps along the roofs of the pagoda, the palace, the garden pavilion and the bridge gates, light boats of the Water Festival on the
river, light nagas at the festival gate. Run once, after 14_animals.py."""
import re
from mathutils import Vector
exec(open(PARTS).read()); R2.seed(1515); save_list(); n_ = [1500]
def part(k, x, y, rz=0, z=0, s=1): n_[0] += 1; return place(KIND[k], f"decor_{k}_{n_[0]}", "Decor", (x, y, z), rz, s)
# ---------- lamps along the roofs ----------
m = M(); Y0, b = 60, 1.4
for w, d, h, z in [(14.6, 21, 3.6, 4.75), (10.6, 22.2, 3.9, 6.2), (6.6, 23.4, 4.1, 8.0)]:
    for e in (-1, 1): y = Y0 + e * (d / 2 + .12); outline(m, [(-w / 2, y, b + z + .1), (0, y, b + z + h + .1), (w / 2, y, b + z + .1)]); outline(m, [(e * w / 2, Y0 - d / 2, b + z + .05), (e * w / 2, Y0 + d / 2, b + z + .05)], "neon_milk", .8)
for e in (-1, 1): outline(m, [(e * 8.5, 48, .62), (e * 8.5, 72, .62)], "neon_amber", .9, .05)
m.obj("pagoda_lights", "Pagoda")
m = M(); [outline(m, [(-106 - 4.6, -44 + e * 4.6, 4.2), (-106 + 4.6, -44 + e * 4.6, 4.2)], "neon_gold", .45, .05) for e in (-1, 1)]; [outline(m, [(-106 + e * 4.6, -48.6, 4.2), (-106 + e * 4.6, -39.4, 4.2)], "neon_gold", .45, .05) for e in (-1, 1)]; m.obj("garden_lights", "River")
# palace: lamps along every long straight edge at the top of its walls
def box_of(o): c = [o.matrix_world @ Vector(v) for v in o.bound_box]; return [(min(v[i] for v in c), max(v[i] for v in c)) for i in range(3)]
pal = [o for o in bpy.data.objects if o.type == "MESH" and re.match(r"palace", o.name)]; print("PALACE", [(o.name, [[round(q, 1) for q in r] for r in box_of(o)]) for o in pal][:14])
# ---------- light boats ----------
W_ = -.56; river = lambda y: 58 + 5 * math.sin(y / 26)
for y, s, rz in ((-9, .62, 1.57), (-27, .75, 1.35), (17, .7, 1.75)): part("prateep", river(y) + 2.6, y, rz + pi, W_ - .1, s)
# ---------- festival square, garden, stage ----------
for e in (-1, 1): part("naga_light", -88 + e * 5.4, 17.2, 0, .05, 1.35); part("star_khmer", -88 + e * 4.2, 30, 0, .05, 1); part("star_khmer", -106 + e * 2.6, -62.4, 0, 0, .8); part("star_khmer", e * 5.0, 41.6, 0, .05, .9)
for i, k in enumerate(("kbach_panel", "kbach_crown", "naga_light", "prateep", "star_khmer")): place(KIND[k], f"decor_{k}_900", "Decor", (1030 + i * 14, 60, 0), 0, 1)
for d in [d for d in bpy.data.meshes if d.users == 0]: bpy.data.meshes.remove(d)
print("LIGHTS", len(KIND))
