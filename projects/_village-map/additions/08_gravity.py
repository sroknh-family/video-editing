# Everything obeys gravity: a thing that hung in the air gets a cord, a post or a bracket to the nearest real thing.
import re, time
T0 = time.time()
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
AIR=re.compile(r"cloud|bird|butter|balloon|smoke|spot|yard|kite|lotus|boat|water|mountain_|sky|sun|petal|_door|star|line|wire|flagrope|room_floor|ceiling")
V=[];P=[];own=[];info=[]
for o in bpy.data.objects:
    if o.type!="MESH" or not len(o.data.vertices): continue
    MW=o.matrix_world; b=len(V); vs=[MW@v.co for v in o.data.vertices]; root=o.parent or o; k=len(info)
    V+=vs; P+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]; own+=[root.name]*len(o.data.polygons); info.append((o,vs))
tr=BVHTree.FromPolygons(V,P); print("TREE",len(P),round(time.time()-T0))
def buried(me,p):
    q=p+Vector((0,0,.004))
    for _ in range(6):
        h,n,i,ds=tr.ray_cast(q,Vector((0,0,1)),1.6)
        if h is None: return False
        if own[i]!=me: return n.z>.25
        q=h+Vector((0,0,.003))
    return False
def touch(me,p,d):
    q=p-d*.12
    for _ in range(6):
        h,n,i,ds=tr.ray_cast(q,d,.18)
        if h is None: return False
        if own[i]!=me: return True
        q=h+d*.003
    return False

D = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]; dn = Vector((0, 0, -1)); up = -dn; done = {}; rods = M()
def first(me, p, d, far):
    q = p + d * .002
    for _ in range(8):
        h, n, i, ds = tr.ray_cast(q, d, far)
        if h is None: return None
        if own[i] != me: return h
        q = h + d * .003
for o, vs in info:
    if AIR.search(o.name) or (o.users_collection and o.users_collection[0].name == "Ground"): continue
    lo = min(v.z for v in vs); hi = max(v.z for v in vs); me = (o.parent or o).name; s = sorted(vs, key=lambda v: v.z)
    if lo < .06 and hi > -.3 and vs[0].y < 100: continue
    if any(buried(me, v) for v in s[:6]) or any(touch(me, v, dn) for v in s[:8]) or any(touch(me, v, up) for v in s[-8:]) or any(touch(me, v, d) for v in vs[::max(1, len(vs) // 24)] for d in D): continue
    hang = re.search("bulb|hangplant|lantern", o.name); best = None; c = sum(vs, Vector()) / len(vs)
    for d in ([up] if hang else [dn, up] + D):
        e = max(v.dot(d) for v in vs); E = [v for v in vs if v.dot(d) > e - .04]; a = sum(E, Vector()) / len(E); w = max((v - u).length for v in E[:40] for u in E[:40]); ax = max(((v - u) for v in E[:40] for u in E[:40]), key=lambda q: q.length) if w > .9 and abs(d.z) > .5 else None
        ends = [a + ax * .36, a - ax * .36] if ax else [a]; H_ = [first(me, q, d, 5) for q in ends]
        if all(H_) and (best is None or (H_[0] - ends[0]).length < best[0]): best = ((H_[0] - ends[0]).length, list(zip(ends, H_)))
    if best is None and hang: best = (1.6, [(Vector((c.x, c.y, hi)), Vector((c.x, c.y, hi + (1.6 if c.y > 390 else .0))))]); kind = "room" if c.y > 390 else "OPEN AIR"
    else: kind = "ok"
    if kind == "OPEN AIR" and "bulb" in o.name:      # a lamp in the open gets its own post
        h = first(me, Vector((c.x, c.y, lo)), dn, 14)
        if h: best = ((Vector((c.x, c.y, lo)) - h).length, [(Vector((c.x, c.y, lo)), h)]); kind = "post"; hang = None
    if best is None or kind == "OPEN AIR": print("STILL", o.name, [round(x, 1) for x in c]); continue
    for a, b in best[1]: d = (b - a).normalized(); rods.cyl(tuple(a - d * .05), tuple(b + d * .03), .014 if hang else .035, .014 if hang else .035, "black" if hang else "wood_dark", 6)
    k = re.sub(r"_\d+$", "", o.name); done[k] = done.get(k, 0) + 1
rods.obj("gravity_rods", "Lamps"); save_list() if "save_list" in globals() else None; print("GRAVITY", done)
