"""Adds new things to the village without rebuilding it. Everything already there stays as it is.

  Blender -b village.blend --python add_to_village.py -- additions/NAME.py

The additions file is short Python. It can use the same tools as build_village.py: M(), house(),
stall(), table(), tree(), spot(), lamp(), sign(), road(), yard(), place()... and get("name") for things already there.
Example:  house("house_11", -40, 40, 0, "wood_green", "thatch"); get("ox_cart").location.x += 2
The old map is kept in drafts/ first. Then village.blend and assets/village.glb are saved.
"""
import bpy, os, runpy, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_village as B

def get(name):
    if name not in bpy.data.objects: sys.exit(f"The village has nothing called {name}")
    return bpy.data.objects[name]
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not args or not bpy.data.filepath: sys.exit(__doc__)
for m in bpy.data.materials: B.MATS[m.name], B.SIZE[m.name] = m, m.get("size", 1.0)
for c in bpy.context.scene.collection.children: B.COLL[c.name] = c
B.lamp.__defaults__ = ([sum(o.name.startswith("lamp_") for o in bpy.data.objects)],)
before = set(o.name for o in bpy.data.objects)
runpy.run_path(os.path.abspath(args[0]), init_globals={**{k: v for k, v in vars(B).items() if not k.startswith("__")}, "get": get, "PARTS": os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts.py"), "B_tiles": B.tiles, "B_planks": B.planks, "WARES2": ["red", "orange", "leaf_light", "blue", "pink", "skin_banana"]})
new = sorted(set(o.name for o in bpy.data.objects) - before); clash = [n for n in new if n[-4:-3] == "." and n[-3:].isdigit()]
if clash: sys.exit(f"These names are already used, nothing was saved: {clash}")
os.makedirs(os.path.join(HERE, "drafts"), exist_ok=True); shutil.copy2(B.BLEND, os.path.join(HERE, "drafts", time.strftime("village-before-%Y%m%d-%H%M%S.blend")))
bpy.ops.wm.save_as_mainfile(filepath=B.BLEND, compress=True); B.export(); print("ADDED", len(new), new)
