#!/usr/bin/env python3
"""One story in, one finished video out.

    python3 tools/story.py list                     every place, person, face, pose, action and sound
    python3 tools/story.py places                   built-in places, grown places, and free buildings/land left
    python3 tools/story.py new DATE-NAME            make an empty story to fill in
    python3 tools/story.py check  projects/NAME     look for mistakes in story.json (a few seconds)
    python3 tools/story.py add-places projects/NAME save new_places from story.json to the map (no Blender)
    python3 tools/story.py preview-place NAME       day, sunset and night picture of a place
    python3 tools/story.py remove-place NAME        remove a grown place from the map
    python3 tools/story.py look   projects/NAME     voices, music and still pictures: projects/NAME/look.jpg
    python3 tools/story.py make   projects/NAME     the finished video with music: output/NAME.mp4
    python3 tools/story.py make-waiting             on the strong computer: makes every story that teammates left waiting

"make" does everything, also the checks. It never replaces a video: a changed story becomes NAME-v2.mp4.
Add --light on a normal laptop: softer picture, less work. It is switched on by itself below 20 GB of memory.
A computer without the voice tools cannot finish a video. There, "make" only checks the story and marks it WAITING
for the strong computer. Nothing is uploaded by this tool.
How to write story.json: projects/_story-kit/README.md
"""
import hashlib, json, math, os, re, struct, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; KIT = ROOT / "projects/_story-kit"; MAP = ROOT / "projects/_village-map/assets/village.glb"
ADDED = KIT / "added-places.json"; MAP_MD = ROOT / "projects/_village-map/MAP.md"
_PY = "Scripts/python.exe" if os.name == "nt" else "bin/python"
VOX, ASR = ROOT / f"tools/voxcpm/{_PY}", ROOT / f"tools/khmer-asr/{_PY}"
# On Windows the 3D map needs over 3 minutes to open in the video maker, which gives up after 45 seconds by default
SLOW_START = {f"PRODUCER_{k}_TIMEOUT_MS": "600000" for k in ("PLAYER_READY", "RENDER_READY", "PAGE_NAVIGATION", "PAGE_UNRESPONSIVE")} if os.name == "nt" else {}
TIMES, MUSIC, STYLES = ["day", "golden", "sunset", "night"], ["fun", "festive", "comedy", "calm", "sad", "tense", "none"], ["2d"]      # people are always 2D: Songha's rule, 1 January 2027
SHOTS = ["wide", "two", "medium", "close", "over", "low", "top", "fly", "front", "air", "chase", "orbit", "side", "away", "bwf_main", "bwf_follow", "bwf_back", "bwf_side", "bwf_hand", "bwf_net", "bwf_reverse", "bwf_beauty"]      # bwf_: television cameras of the badminton hall, only with "match"
RIDES = ["bike_old", "bike_city", "bike_pink", "moto_dream", "moto_scooter", "remork", "tuktuk_khmer", "oxcart"]
PLACE_KINDS, ZONES, HOURS = ["shop", "stall", "home", "open"], ["town", "village"], ["day", "sunset", "night"]
BUILDING_SETS = {"small_shop", "small_house", "loklak_stall", "streetshop_kitchen"}
EMPTY_SHOPS = ["spot_shop_phone_2", "spot_shop_clothes_2", "spot_shop_mart_2", "spot_shop_mart_3", "spot_shop_barber_2", "spot_shop_repair_2", "spot_shop_pharmacy_2"]
EMPTY_NIGHT_STALLS = [f"spot_night_stall_{i}" for i in range(1, 5)]      # the other 33 stalls of the big night market are taken
EMPTY_VILLAGE_STALLS = ["spot_stall_clothes", "spot_stall_fruit_2", "spot_stall_drinks_2"]
EMPTY_HOMES = [f"spot_house_{i:02d}" for i in range(2, 11)]
COURTS = ("badminton_court", "badminton_rent")      # two people stand on the two sides of the net here
TOWN_PLOTS = [(206, -116, 0), (220, -116, 0), (272, -116, 0), (288, -116, 0), (100, 116, 180), (150, 116, 180), (172, 116, 180), (188, 116, 180)]
VILLAGE_PLOTS = [(-42, -52, 0), (-58, -68, 0), (-34, -84, 0), (-50, -84, 0), (-66, -84, 0), (-74, 104, 0), (14, 118, 180), (30, 118, 180)]
ACTS = ["walk_in", "run_in", "walk_out", "run_out", "come_close", "step_back", "sit", "stand", "jump", "nod", "shake", "laugh", "tremble", "dance", "steav", "cook", "spill", "splatted", "bow", "spin", "hide", "faint", "fall", "love", "dizzy", "sing", "confused", "idea"]
SFX = ["whoosh", "pop", "boom", "ding", "clang", "scratch", "crickets", "gong", "cheer", "phone", "knock", "drum", "boing", "sizzle", "splat", "record", "wah"]
TONE = {"happy": "happy, smiling", "grin": "cheeky, grinning", "laugh": "laughing out loud", "shock": "shocked, high and sudden", "angry": "angry, scolding in a funny way", "rage": "furious, shouting in a funny way", "worry": "worried, nervous", "smug": "proud, showing off", "bored": "flat, tired, deadpan", "dead": "flat, lifeless, deadpan", "sad": "sad, slow and quiet", "soft": "warm, gentle", "gloom": "very sad, almost crying", "cry": "crying", "sob": "crying hard, broken voice", "tears": "quietly crying", "hurt": "in pain", "pout": "sulking, annoyed", "serious": "serious, firm"}

def names(file, block, form=r"(?:^|[,{]\s|\s\s)(\w+): \{"):
    s = (KIT / file).read_text(encoding="utf-8"); s = s[s.index(block):]; return re.findall(form, s[:s.index("\n};")])
def added_places():
    return json.loads(ADDED.read_text(encoding="utf-8")) if ADDED.exists() else {}
def save_added_places(data):
    ADDED.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
def builtin_places(): return names("places.js", "export const PLACES")
def builtin_spots(): return set(re.findall(r'spot:\s*"([^"]+)"', (KIT / "places.js").read_text(encoding="utf-8")))
def doing_names(): return names("world.js", "export const DOING")
def catalog():
    p = (KIT / "people2d.js").read_text(encoding="utf-8"); props = p[p.index("export const PROPS"):]; props = re.findall(r"^  (\w+)\(c", props[:props.index("\n};")], re.M)
    people = [n for n in json.loads((ROOT / "voices/cast.json").read_text(encoding="utf-8")) if n != "nar"]
    pl = builtin_places(); pl += [k for k in added_places() if k not in pl]
    return dict(places=pl, people=people, faces=[f for f in names("people2d.js", "export const FACE")], poses=names("people2d.js", "export const POSE", r"(\w+): \{ L:"), hold=sorted(set(props)), do=ACTS, shot=SHOTS, sfx=SFX, time=TIMES, music=MUSIC, parts=parts(), sets=sets())
def parts():
    """Every thing on the map that a story can put in a scene, read from the map itself."""
    with open(MAP, "rb") as f: f.read(12); n = struct.unpack("<I", f.read(4))[0]; f.read(4); nodes = json.loads(f.read(n))["nodes"]
    return sorted({re.sub(r"_\d+$", "", re.sub(r"^decor_", "", n["name"])) for n in nodes if re.match(r"decor_(?!pavilion_|gate_lantern)|tuktuk_|motorbike|bicycle|boat|ox_cart|cow|chicken|buffalo|football$|ice_cart", n.get("name", ""))} - {"flags", "lanterns", "lights", "mast"})
def sets():
    return re.findall(r"^  (\w+): \{ about:", (KIT / "sets.js").read_text(encoding="utf-8"), re.M)
def memory():
    try: return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except (ValueError, AttributeError, OSError): return 8
def rooms():
    return set(re.findall(r"(\w+): \{[^}]*room: true", (KIT / "places.js").read_text(encoding="utf-8"))) | {k for k, v in added_places().items() if v.get("room")}
def stop(msg): raise SystemExit("\n" + msg)
def run(*a, **k):
    cmd = [shutil.which(str(a[0])) or str(a[0])] + [str(x) for x in a[1:]]
    k.setdefault("encoding", "utf-8"); k.setdefault("errors", "replace")
    r = subprocess.run(cmd, cwd=ROOT, text=True, **k)
    if r.returncode: stop(f"This step failed: {' '.join(str(x) for x in a[:3])}\n{(r.stderr or '')[-1500:] if k.get('capture_output') else ''}")
    return r

# ---------- growing map without Blender: empty buildings first, then free flat land ----------
_GLB_CACHE = None
def glb_layout():
    """Reads spot names and XZ obstacle boxes from village.glb once (~15 ms), so new places never pile on anything."""
    global _GLB_CACHE
    if _GLB_CACHE is not None: return _GLB_CACHE
    with open(MAP, "rb") as f: f.read(12); n = struct.unpack("<I", f.read(4))[0]; f.read(4); g = json.loads(f.read(n))
    acc, meshes, nodes = g["accessors"], g["meshes"], g["nodes"]
    spots = {nd["name"] for nd in nodes if nd.get("name", "").startswith("spot_")}
    skip = ("ground", "hills", "river_water", "beast_", "walls_", "power_", "night_lights", "sky", "gravity_rods", "fences", "pave_")
    def qrot(q, v):
        x, y, z, w = q; vx, vy, vz = v
        tx = 2 * (y * vz - z * vy); ty = 2 * (z * vx - x * vz); tz = 2 * (x * vy - y * vx)
        return (vx + w * tx + (y * tz - z * ty), vy + w * ty + (z * tx - x * tz), vz + w * tz + (x * ty - y * tx))
    boxes = []
    for nd in nodes:
        nm = nd.get("name", "")
        if "mesh" not in nd or nm.startswith(skip): continue
        t, q, s = nd.get("translation", [0, 0, 0]), nd.get("rotation", [0, 0, 0, 1]), nd.get("scale", [1, 1, 1])
        xs, zs = [], []
        for prim in meshes[nd["mesh"]]["primitives"]:
            a = acc[prim["attributes"]["POSITION"]]
            if "min" not in a: continue
            lo, hi = a["min"], a["max"]
            for cx in (lo[0], hi[0]):
                for cy in (lo[1], hi[1]):
                    for cz in (lo[2], hi[2]):
                        rx, _, rz = qrot(q, (cx * s[0], cy * s[1], cz * s[2]))
                        xs.append(t[0] + rx); zs.append(t[2] + rz)
        if xs and min(xs) < 435 and max(xs) > -170 and min(zs) < 170 and max(zs) > -190:
            boxes.append((min(xs), max(xs), min(zs), max(zs)))
    boxes.append((124, 168, -154, -108))      # the badminton hall (badminton.js, not in village.glb)
    _GLB_CACHE = (spots, boxes); return _GLB_CACHE

def is_clear_plot(cx, cz, boxes, taken_pts, pad=6.5):
    if not (-136 <= cx <= 406 and -130 <= cz <= 130): return False
    if cz < -102 and cx < 82: return False      # mountain slope north of village
    if abs(cx - (58 + 5 * math.sin(-cz / 26.0))) < 18: return False      # river
    if any(math.hypot(cx - tx, cz - tz) < 14.0 for tx, tz in taken_pts): return False
    for x0, x1, z0, z1 in boxes:
        if math.hypot(max(x0 - cx, 0, cx - x1), max(z0 - cz, 0, cz - z1)) < pad: return False
    return True

def allocate_place(name, spec, existing):
    """Picks an empty building or verified clear flat land for a new place. Never overlaps roads, river or buildings."""
    if name in existing:
        old = existing[name]
        return {k: old[k] for k in ("spot", "at", "yaw", "pad") if k in old}
    glb_spots, boxes = glb_layout()
    taken_spots = builtin_spots() | {v["spot"] for v in existing.values() if v.get("spot")}
    taken_pts = [(v["at"][0], v["at"][2]) for v in existing.values() if v.get("at")]
    kind = spec.get("kind") or ("shop" if spec.get("sign") else "open")
    zone = spec.get("zone") or ("town" if kind in ("shop", "stall") else "village")
    if spec.get("land") != "open":
        pool = EMPTY_SHOPS if (kind == "shop" and zone != "village") else (EMPTY_VILLAGE_STALLS if zone == "village" else EMPTY_NIGHT_STALLS) if kind == "stall" else EMPTY_HOMES if kind == "home" else []
        for sp in pool:
            if sp in glb_spots and sp not in taken_spots: return {"spot": sp}
    preferred = (TOWN_PLOTS + VILLAGE_PLOTS) if zone == "town" else (VILLAGE_PLOTS + TOWN_PLOTS)
    for cx, cz, yaw in preferred:
        if is_clear_plot(cx, cz, boxes, taken_pts): return {"at": [float(cx), 0.0, float(cz)], "yaw": yaw, "pad": kind in ("shop", "stall")}
    xs = range(116, 404, 14) if zone == "town" else list(range(-128, 38, 14)) + list(range(116, 404, 14))
    for cz in range(-124, 128, 14):
        for cx in xs:
            if is_clear_plot(cx, cz, boxes, taken_pts): return {"at": [float(cx), 0.0, float(cz)], "yaw": 180 if cz > 90 else 0, "pad": kind in ("shop", "stall")}
    stop(f"No free flat land left for \"{name}\". Remove unused places or expand the map in Blender.")

def unfold_local(entries, local_sets, at=(0.0, 0.0), turn=0.0, size=1.0, inherited=None, deep=0):
    """Expands story-local 'sets' into built-in parts/sets so added-places.json stays self-contained."""
    if deep > 6: stop("A set inside new_places refers to itself")
    inherited = inherited or {}; out = []
    def turn_xz(x, z, deg): a = math.radians(deg); return (x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a))
    for q in entries or []:
        nm = q.get("set") or q.get("part")
        if nm in local_sets:
            # expand row/circle/grid if present on the local set reference
            if q.get("row"): n, g = q["row"]; copies = [((i - (n - 1) / 2) * g, 0, 0) for i in range(n)]
            elif q.get("circle"): n, r = q["circle"]; copies = [(r * math.sin(i / n * 2 * math.pi), r * math.cos(i / n * 2 * math.pi), i / n * 360 + 180) for i in range(n)]
            elif q.get("grid"): c, r, g = q["grid"]; copies = [((i - (c - 1) / 2) * g, (j - (r - 1) / 2) * g, 0) for j in range(r) for i in range(c)]
            else: copies = [(0, 0, 0)]
            S = local_sets[nm]
            for cx, cz, ct in copies:
                own = q.get("turn", 0); rx, rz = turn_xz(cx, cz, own); a = q.get("at") or [0, 0]
                x, z = turn_xz((a[0] + rx) * size, (a[1] + rz) * size, turn)
                inh = {k: q[k] for k in ("up", "hang", "light") if k in q}
                if q.get("color") and S.get("color") is not False: inh["color"] = q["color"]
                out.extend(unfold_local(S.get("parts", []), local_sets, (at[0] + x, at[1] + z), turn + own + ct, size * q.get("size", 1), {**inherited, **inh}, deep + 1))
        else:
            a = q.get("at") or [0, 0]; x, z = turn_xz(a[0] * size, a[1] * size, turn)
            item = {**inherited, **q, "at": [round(at[0] + x, 3), round(at[1] + z, 3)]}
            if turn: item["turn"] = round(item.get("turn", 0) + turn, 2)
            if size != 1: item["size"] = round(item.get("size", 1) * size, 3)
            out.append(item)
    return out

def normalize_sign(val):
    if val is None: return None
    if isinstance(val, str): return [val, "#a32433", "#ffe08a"]
    if isinstance(val, list) and len(val) == 3 and all(isinstance(x, str) and x for x in val): return val
    return None

def update_map_md(added):
    """Keeps the 'Grown places' table at the bottom of projects/_village-map/MAP.md in sync with added-places.json."""
    if not MAP_MD.exists(): return
    marker = "\n## Grown places (added without Blender)\n"
    text = MAP_MD.read_text(encoding="utf-8")
    base = text.split(marker)[0].rstrip() + "\n"
    if not added:
        MAP_MD.write_text(base, encoding="utf-8"); return
    lines = [marker.lstrip("\n"), "Added from stories via `projects/_story-kit/added-places.json` (no Blender needed). Every story and `tools/walk.py` has them.\n", "| Place | Sign | Location | People | About |", "|---|---|---|---|---|"]
    for nm, d in added.items():
        sign = d["sign"][0] if d.get("sign") else "—"
        loc = d["spot"] if d.get("spot") else f"open land ({d['at'][0]:.0f}, {d['at'][2]:.0f})"
        ppl = ", ".join(f"{w} ({'/'.join(s.keys())})" for w, s in (d.get("people") or {}).items()) or "—"
        lines.append(f"| `{nm}` | {sign} | `{loc}` | {ppl} | {d.get('about', '')} |")
    MAP_MD.write_text(base + "\n" + "\n".join(lines) + "\n", encoding="utf-8")

def preview_place(name, out_path=None):
    """Renders a quick Day + Sunset + Night still picture of any place (no voice tools or Blender needed)."""
    if name not in catalog()["places"]: stop(f"There is no place called \"{name}\"")
    added = added_places(); info = added.get(name, {})
    ppl = list((info.get("people") or {}).keys())
    cast_day = [{"who": ppl[0], "at": [-0.55, 0.0], "face": "happy"}, {"who": ppl[1] if len(ppl) > 1 else ("lina" if ppl[0] != "lina" else "songha"), "at": [0.65, 0.05], "face": "grin"}] if ppl else [{"who": "songha", "at": [-0.55, 0.0], "face": "happy"}, {"who": "lina", "at": [0.65, 0.05], "face": "happy"}]
    if name in COURTS: cast_day = [{**{k: v for k, v in c.items() if k != "at"}, "hold": "racket"} for c in cast_day]      # one player on each side of the net
    story = {
        "title": "", "end": "", "style": "2d", "music": "none", "length": 12.0, "endAt": 11.8,
        "scenes": [
            {"place": name, "time": t, "start": i * 4.0, "end": (i + 1) * 4.0, "travel": 0, "extras": 0, "cast": cast_day,
             "beats": [{"n": i, "start": i * 4.0, "end": (i + 1) * 4.0, "shot": "wide"}]}
            for i, t in enumerate(("day", "sunset", "night"))
        ]
    }
    dest = Path(out_path) if out_path else KIT / f"pictures/place-{name}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    def link(src, dst):
        try: os.symlink(src, dst)
        except OSError:
            if src.is_dir(): shutil.copytree(src, dst, dirs_exist_ok=True)
            else: shutil.copy2(src, dst)
    with tempfile.TemporaryDirectory(prefix="place_preview_") as td:
        site = Path(td) / "site"; stills = Path(td) / "stills"; (site / "assets").mkdir(parents=True)
        for f in list(KIT.glob("*.js")) + [KIT / "overlay.css", ADDED]:
            if f.exists(): link(f, site / f.name)
        for f in (KIT / "assets").iterdir(): link(f, site / "assets" / f.name)
        link(MAP, site / "assets/village.glb")
        (site / "story.js").write_text("window.STORY=" + json.dumps(story, ensure_ascii=False) + ";\n", encoding="utf-8")
        (site / "index.html").write_text((KIT / "page.html").read_text(encoding="utf-8").replace("LENGTH", "12.0"), encoding="utf-8")
        r = subprocess.run(["node", str(KIT / "shots.mjs"), str(stills), "3.2", "5.2", "9.2", "--root", str(site), "--scale", "0.55"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode: stop(f"Could not render preview for \"{name}\":\n{(r.stdout + r.stderr)[-1200:]}")
        run("ffmpeg", "-y", "-v", "error", "-i", stills / "t003.20.jpg", "-i", stills / "t005.20.jpg", "-i", stills / "t009.20.jpg", "-filter_complex", "[0][1][2]hstack=inputs=3", "-frames:v", "1", "-q:v", "2", dest)
    return dest

def install_places(project, S, preview=False):
    """Saves S['new_places'] into projects/_story-kit/added-places.json, updates MAP.md, and optionally previews."""
    newp = S.get("new_places") or {}
    if not newp: return []
    existing = added_places(); changed = []
    for nm, spec in newp.items():
        loc = allocate_place(nm, spec, existing)
        kind = spec.get("kind") or ("shop" if spec.get("sign") else "open")
        zone = spec.get("zone") or ("town" if kind in ("shop", "stall") else "village")
        unfolded = unfold_local(spec.get("parts", []), S.get("sets") or {})
        entry = {"about": spec.get("about") or nm.replace("_", " "), "kind": kind, "zone": zone, **loc}
        if spec.get("sign"): entry["sign"] = normalize_sign(spec["sign"])
        if spec.get("time"): entry["time"] = spec["time"]
        elif kind == "stall" and zone != "village": entry["time"] = "night"
        if "far" in spec: entry["far"] = spec["far"]
        else: entry["far"] = 8.0 if kind == "stall" else 8.8
        if "extras" in spec: entry["extras"] = spec["extras"]
        else: entry["extras"] = 0 if kind == "home" else 2
        if "pad" in spec: entry["pad"] = bool(spec["pad"])
        if unfolded: entry["parts"] = unfolded
        if spec.get("people"): entry["people"] = spec["people"]
        entry["from"] = project.name
        existing[nm] = entry; changed.append((nm, entry))
    save_added_places(existing); update_map_md(existing)
    for nm, entry in changed:
        where = entry.get("spot") or f"open land ({entry['at'][0]:.0f}, {entry['at'][2]:.0f})"
        print(f"Map grew: added \"{nm}\" at {where}")
        if preview:
            pic = preview_place(nm)
            print(f"  Day/sunset/night picture: {pic.relative_to(ROOT)}")
    return [nm for nm, _ in changed]

def remove_place(name):
    existing = added_places()
    if name not in existing: stop(f"There is no grown place called \"{name}\" in added-places.json")
    del existing[name]; save_added_places(existing); update_map_md(existing)
    pic = KIT / f"pictures/place-{name}.jpg"
    if pic.exists(): pic.unlink()
    print(f"Removed grown place \"{name}\" from the map.")

def read(project):
    """Reads story.json, fills in what is missing, and explains every mistake in plain words."""
    f = project / "story.json"; C = catalog(); bad = []; inside = rooms(); existing = added_places(); built = set(builtin_places()); doings = doing_names()
    if not f.exists(): stop(f"There is no story.json in {project}. Start with: python3 tools/story.py new DATE-NAME")
    try: S = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e: stop(f"story.json has a typing mistake on line {e.lineno}: {e.msg}")
    def want(v, allowed, where, what):
        if v is not None and v not in allowed: bad.append(f"{where}: {what} \"{v}\" does not exist. Use one of: {', '.join(allowed)}")
    for k in ("title", "end"):
        if not S.get(k): bad.append(f"\"{k}\" is missing (Khmer words for the {'start' if k == 'title' else 'last'} screen)")
    S.setdefault("style", "2d"); S.setdefault("music", "fun"); want(S["style"], STYLES, "story", "style"); want(S["music"], MUSIC, "story", "music")
    if not S.get("scenes"): bad.append("There are no scenes")
    if S.get("song") and not (ROOT / S["song"].get("file", "?")).is_file(): bad.append(f"the song file is not on this computer: {S['song'].get('file')}. Songs are not saved on GitHub")
    for n, d in S.get("sets", {}).items():
        for q in d.get("parts", []): want(q.get("part") or q.get("set"), C["parts"] + C["sets"] + list(S["sets"]), f"set {n}", "part or set")
    newp = S.get("new_places") or {}; warns = []
    if not isinstance(newp, dict): bad.append("\"new_places\" must be an object mapping place names to place details"); newp = {}
    booked = {(who_p, hr): pl_nm for pl_nm, pl_d in existing.items() if pl_nm not in newp for who_p, sc_p in (pl_d.get("people") or {}).items() for hr in sc_p}
    for nm, spec in newp.items():
        w = f"new_places.{nm}"
        if not re.match(r"^[a-z][a-z0-9_]{1,30}$", nm): bad.append(f"{w}: place name must be lowercase letters, numbers, and underscores (2-31 chars)")
        if nm in built: bad.append(f"{w}: \"{nm}\" is already a built-in place on the map. Use it directly instead of redefining it")
        elif nm in existing and existing[nm].get("from") != project.name: bad.append(f"{w}: \"{nm}\" is already on the map (added by {existing[nm].get('from')}). Use it directly in \"place\", or choose a new name")
        if not isinstance(spec, dict): bad.append(f"{w}: must be an object"); continue
        kind = spec.get("kind") or ("shop" if spec.get("sign") else "open"); want(kind, PLACE_KINDS, w, "kind"); want(spec.get("zone"), ZONES, w, "zone"); want(spec.get("time"), TIMES, w, "time")
        if spec.get("land") not in (None, "open"): bad.append(f"{w}: \"land\" can only be \"open\"")
        if kind == "shop" and not spec.get("sign"): bad.append(f"{w}: a shop needs a Khmer \"sign\" (e.g. \"កាហ្វេដូង\" or [\"កាហ្វេដូង\", \"#5b3424\", \"#fff1d0\"])")
        if spec.get("sign") is not None and not normalize_sign(spec.get("sign")): bad.append(f"{w}: \"sign\" must be a Khmer string or [text, bgColor, textColor]")
        if kind in ("shop", "stall", "home") and not spec.get("people"): bad.append(f"{w}: a {kind} needs \"people\" who live or work there (e.g. {{\"barista\": {{\"night\": \"serve\"}}}})")
        for q in spec.get("parts", []):
            want(q.get("part") or q.get("set"), C["parts"] + C["sets"] + list(S.get("sets", {})), w, "part or set")
            if not (isinstance(q.get("at"), list) and len(q["at"]) == 2): bad.append(f"{w}: part \"{q.get('part') or q.get('set')}\" needs \"at\": [right, back], in metres")
            elif kind in ("shop", "stall") and q["at"][1] > 1.2: bad.append(f"{w}: part \"{q.get('part') or q.get('set')}\" at z={q['at'][1]} sticks out into the road (keep z <= 1.2)")
        for who_p, sched in (spec.get("people") or {}).items():
            want(who_p, C["people"], w, "person")
            if not isinstance(sched, dict): bad.append(f"{w}: people.{who_p} must map day/sunset/night to an activity"); continue
            for hr, act_p in sched.items():
                want(hr, HOURS, f"{w}.people.{who_p}", "time of day"); want(act_p, doings, f"{w}.people.{who_p}", "activity")
                if (who_p, hr) in booked: bad.append(f"{w}: \"{who_p}\" already works at grown place \"{booked[(who_p, hr)]}\" during {hr}. Choose another person or hour")
                else: booked[(who_p, hr)] = nm
    allowed_places = C["places"] + [k for k in newp if k not in C["places"]]
    for i, sc in enumerate(S.get("scenes", []), 1):
        w = f"scene {i}"; want(sc.get("place"), allowed_places, w, "place"); want(sc.get("time"), TIMES, w, "time"); want(sc.get("music"), MUSIC, w, "music"); want(sc.get("sky"), ["fireworks"], w, "sky"); want(sc.get("ride") if sc.get("ride") is not True else None, RIDES, w, "ride")
        if not sc.get("place"): bad.append(f"{w}: \"place\" is missing")
        pl = sc.get("place"); def_time = (newp.get(pl) or existing.get(pl) or {}).get("time") or ("night" if str(pl).startswith(("night_market", "karaoke", "loklak")) else "golden" if str(pl).startswith("country_") else "day")
        sc.setdefault("time", def_time); sc["room"] = pl in inside
        sc["cast"] = [{"who": c} if isinstance(c, str) else c for c in sc.get("cast", [])]; who = [c.get("who") for c in sc["cast"]]
        if not who: bad.append(f"{w}: \"cast\" is empty")
        if len(who) > 6: bad.append(f"{w}: 6 people at most. Use \"extras\" for a crowd")
        if len(set(who)) < len(who): bad.append(f"{w}: the same person is in \"cast\" twice")
        for c in sc["cast"]: want(c.get("who"), C["people"], w, "person"); want(c.get("face"), C["faces"], w, "face"); want(c.get("pose"), C["poses"], w, "pose"); want(c.get("hold"), C["hold"], w, "thing to hold"); want(c.get("holdL"), C["hold"], w, "thing to hold"); want(c.get("enter"), ["walk", "run"], w, "enter")
        for q in sc.get("props", []):
            pn = q.get("part") or q.get("set")
            want(pn, C["parts"] + C["sets"] + list(S.get("sets", {})), w, "part or set")
            if not (isinstance(q.get("at"), list) and len(q["at"]) == 2): bad.append(f"{w}: part \"{pn}\" needs \"at\": [right, back], in metres, for example [1.8, -1]")
            if pn in BUILDING_SETS: warns.append(f"{w}: \"{pn}\" is a whole building/shop in props. Per AGENTS.md, add permanent shops/homes via \"new_places\" so the map grows for every video")
        if sc.get("ride"):
            seats = 4 if sc["ride"] in ("remork", "tuktuk_khmer", "oxcart") else 2
            if len(who) > seats: bad.append(f"{w}: only {seats} people fit on \"{sc['ride'] if sc['ride'] is not True else 'bike_old'}\"")
        if not sc.get("beats"): bad.append(f"{w}: \"beats\" is empty")
        for j, b in enumerate(sc.get("beats", []), 1):
            v = f"{w}, beat {j}"; want(b.get("who"), who + ["nar"], v, "person in this scene"); want(b.get("face"), C["faces"], v, "face"); want(b.get("pose"), C["poses"], v, "pose"); want(b.get("hold"), C["hold"], v, "thing to hold"); want(b.get("holdL"), C["hold"], v, "thing to hold"); want(b.get("shot"), SHOTS, v, "shot"); want(b.get("sfx"), SFX, v, "sound"); want(b.get("to"), who + ["camera"], v, "person")
            if b.get("say") and not b.get("who"): bad.append(f"{v}: who says this?")
            if re.search(r"[0-9០-៩A-Za-z]", b.get("say", "")): bad.append(f"{v}: write numbers and English as Khmer words in \"say\" (the voice reads it). Put the short form in \"text\"")
            if len(b.get("say", "")) > 170: bad.append(f"{v}: this line is long. Split it into two beats")
            b["react"] = {k: {"face": r} if isinstance(r, str) else r for k, r in (b.get("react") or {}).items()}; d = b.get("do"); b["acts"] = {b.get("who") or (who[0] if who else None): d} if isinstance(d, str) else dict(d or {})
            for k, r in b["react"].items():
                want(k, who, v, "person in this scene"); want(r.get("face"), C["faces"], v, "face"); want(r.get("pose"), C["poses"], v, "pose"); want(r.get("hold"), C["hold"], v, "thing to hold"); want(r.get("holdL"), C["hold"], v, "thing to hold")
                if r.get("do"): b["acts"][k] = r["do"]
            if (b.get("rally") or b.get("replay") or str(b.get("shot")).startswith("bwf_")) and not sc.get("match"): bad.append(f"{v}: \"rally\", \"replay\" and the bwf_ cameras need \"match\": true on the scene")
            if b.get("winner"): want(b["winner"], who[:4] if len(who) > 3 else who[:2], v, "player")
            if b.get("replay") and not any(q.get("rally") for q in sc["beats"][:j - 1]): bad.append(f"{v}: a replay needs a \"rally\" before it")
            for k, a in b["acts"].items(): want(k, who, v, "person in this scene"); want(a, ACTS, v, "action")
            for k in (b.get("move") or {}): want(k, who, v, "person in this scene")
            for k in (b.get("runTo") or {}): want(k, who, v, "person in this scene")
    for i, sc in enumerate(S.get("scenes", []), 1):      # Songha, 2 January 2027: "don't make character standing and talk like that"
        talk = [b for b in sc.get("beats", []) if b.get("say") and b.get("who") != "nar"]; busy = sum(bool(b.get("rally") or b.get("move") or b.get("runTo") or b.get("acts") or b.get("hold")) for b in sc.get("beats", []))
        if len(talk) >= 3 and not (sc.get("ride") or sc.get("walk") or sc.get("still")) and busy * 2 < len(sc["beats"]): warns.append(f"scene {i}: people mostly stand and talk. Give them something to do: \"walk\": true on the scene, or \"move\", \"runTo\", \"do\" or \"hold\" on more beats")
        if sc.get("match") and (sc.get("place") != "badminton_court" or len(sc["cast"]) < 2): bad.append(f"scene {i}: \"match\" works at \"badminton_court\" with two or more people")
        if sc.get("place") in COURTS and not sc.get("match") and len(sc["cast"]) > 1 and any(isinstance(c, dict) and (c.get("at") or c.get("from")) for c in sc["cast"]): warns.append(f"scene {i}: on a badminton court players stand on opposite sides of the net, facing each other. Leave out \"at\" and \"from\", or use \"match\"")
        if sc.get("walk") and sc.get("ride"): bad.append(f"scene {i}: use \"walk\" or \"ride\", not both")
    if bad: stop("story.json needs fixing:\n - " + "\n - ".join(bad))
    if warns: S["_warns"] = warns
    return S

def voices(project, S):
    """Two takes of every line; the one that is heard most clearly wins. Unclear lines get two more. Takes are kept, so only changed lines are spoken again."""
    cast = json.loads((ROOT / "voices/cast.json").read_text(encoding="utf-8")); takes = project / "drafts/takes"; takes.mkdir(parents=True, exist_ok=True); lines = []
    for b in (b for sc in S["scenes"] for b in sc["beats"] if b.get("say")):
        v = cast[b["who"]]; style = b.get("voice") or ", ".join(filter(None, (v["style"], TONE.get(b.get("face"))))); lines.append((b, f"voices/{v['voice']}.wav", style, hashlib.sha1(f"{v['voice']}|{style}|{b['say']}".encode()).hexdigest()[:10]))
    jobs = lambda L, seeds: [dict(ref=r, style=s, text=b["say"], out=str(takes / f"{h}-{k}.wav"), seed=k * 100 + 7) for b, r, s, h in L for k in seeds]
    notes = lambda h: sorted((json.loads(n.read_text(encoding="utf-8"))["far"], n.with_suffix(".wav").name) for n in takes.glob(f"{h}-*.json"))
    f = project / "build/jobs.json"
    for seeds, need in (((1, 2), lambda h: len(list(takes.glob(f"{h}-*.json"))) < 1), ((3, 4), lambda h: not notes(h) or notes(h)[0][0] > .22)):
        todo = jobs([l for l in lines if need(l[3])], seeds)
        if todo: print(f"Speaking {len(todo)} takes..."); f.write_text(json.dumps(todo, ensure_ascii=False), encoding="utf-8"); run(VOX, KIT / "voice.py", f, capture_output=True); run(ASR, KIT / "listen.py", f, capture_output=True)
    weak = []
    for b, _, _, h in lines:
        n = notes(h)
        if not n: stop(f"The voice made no sound for: {b['say']}")
        b["take"] = f"drafts/takes/{n[0][1]}"
        if n[0][0] > .30: weak.append(b.get("text") or b["say"])
    return weak

def build(project, S):
    if S.get("new_places"): install_places(project, S, preview=True)
    B = project / "build"; (B / "assets").mkdir(parents=True, exist_ok=True)
    for n in [f.name for f in sorted(KIT.glob("*.js"))] + ["overlay.css"]: shutil.copy2(KIT / n, B / n)
    if ADDED.exists(): shutil.copy2(ADDED, B / "added-places.json")
    shutil.copytree(KIT / "assets", B / "assets", dirs_exist_ok=True); shutil.copy2(MAP, B / "assets/village.glb")
    weak = voices(project, S); (B / "story.json").write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Making the music and sounds..."); out = run(VOX, KIT / "sound.py", project, capture_output=True).stdout; length = out.split()[-1]
    (B / "index.html").write_text((KIT / "page.html").read_text(encoding="utf-8").replace("LENGTH", length), encoding="utf-8")
    return float(length), json.loads((B / "story.js").read_text(encoding="utf-8")[len("window.STORY="):-2]), weak

def sheet(files, out, cols=6, w=300): run("ffmpeg", "-y", "-v", "error", *sum((["-i", f] for f in files), []), "-filter_complex", "".join(f"[{i}]scale={w}:-2,setsar=1[v{i}];" for i in range(len(files))) + "".join(f"[v{i}]" for i in range(len(files))) + (f"xstack=inputs={len(files)}:fill=black:layout=" + "|".join(f"{i % cols * w}_{i // cols * round(w * 16 / 9 / 2) * 2}" for i in range(len(files))) if len(files) > 1 else "null"), "-frames:v", "1", "-q:v", "3", out)
def moments(T): return [.3] + [round(min(b["start"] + max(.25, (b["end"] - b["start"]) * .6), T["length"] - .2), 2) for sc in T["scenes"] for b in sc["beats"]] + [round(T["endAt"] + 1.9, 2)]

def look(project, T):
    tmp = project / "build/stills"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True); ts = moments(T); print(f"Taking {len(ts)} still pictures...")
    procs = [subprocess.Popen(["node", str(KIT / "shots.mjs"), str(tmp), *map(str, ts[k::4]), "--root", str(project / "build"), "--scale", ".4"], stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace") for k in range(min(4, len(ts)))]; log = [p.communicate()[0] for p in procs]
    if any(p.returncode for p in procs): stop("The pictures could not be made:\n" + "\n".join(log)[-1500:])
    sheet(sorted(tmp.glob("*.jpg")), project / "look.jpg"); return project / "look.jpg"

def checks(video, T, project):
    """The checks that AGENTS.md asks for. Returns problems in plain words."""
    bad = []; j = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video, capture_output=True).stdout); v = next((s for s in j["streams"] if s["codec_type"] == "video"), {}); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None); sec = float(j["format"]["duration"])
    if (v.get("width"), v.get("height"), v.get("r_frame_rate"), v.get("codec_name")) != (1080, 1920, "30/1", "h264"): bad.append("the picture is not 1080x1920, 30 fps, H.264")
    if not a: bad.append("there is no sound")
    if abs(sec - T["length"]) > .3: bad.append(f"the length is {sec:.1f}s, not {T['length']}s")
    err = subprocess.run(["ffmpeg", "-i", str(video), "-vf", "blackdetect=d=0.5:pix_th=0.05,scale=64:-2,signalstats,metadata=print:key=lavfi.signalstats.YLOW", "-af", "silencedetect=n=-45dB:d=1,ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    black = [float(x) for x in re.findall(r"black_start:([\d.]+)", err)]; quiet = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]; loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    white = sorted({round(float(t), 1) for t, y in re.findall(r"pts_time:([\d.]+)[^\n]*\n[^\n]*YLOW=([\d.]+)", err) if float(y) > 225})
    if white: bad.append(f"white flash at {white}s. Make the video again")
    if [x for x in black if x < sec - 1]: bad.append(f"black picture at {black}s")
    if [x for x in quiet if x < sec - 2]: bad.append(f"silence at {quiet}s")
    if not -17 < loud < -11: bad.append(f"loudness is {loud} LUFS, it should be near -14")
    tmp = project / "build/final"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(); ts = moments(T)
    for i, t in enumerate(ts): run("ffmpeg", "-y", "-v", "error", "-ss", t, "-i", video, "-frames:v", "1", "-vf", "scale=432:-1", tmp / f"{i:03}.jpg")
    sheet(sorted(tmp.glob("*.jpg")), project / "look.jpg"); return bad, f"{sec:.0f} seconds, 1080x1920, {loud} LUFS"

def target(project, S):
    date = re.match(r"\d{4}-\d\d-\d\d", project.name); slug = re.sub(r"[^a-z0-9]+", "-", (S.get("title_en") or project.name[11:] if date else project.name).lower()).strip("-"); base = f"{date.group() if date else time.strftime('%Y-%m-%d')}-{slug}"; out = ROOT / "output"; f = out / f"{base}.mp4"; n = 2
    while f.exists(): f = out / f"{base}-v{n}.mp4"; n += 1
    return f

def waiting(): return sorted(f.parent for f in (ROOT / "projects").glob("*/WAITING"))
def show_places():
    built = builtin_places(); added = added_places(); glb_spots, boxes = glb_layout()
    taken = builtin_spots() | {v["spot"] for v in added.values() if v.get("spot")}
    taken_pts = [(v["at"][0], v["at"][2]) for v in added.values() if v.get("at")]
    free_shops = [s for s in EMPTY_SHOPS if s in glb_spots and s not in taken]
    free_stalls = [s for s in EMPTY_NIGHT_STALLS + EMPTY_VILLAGE_STALLS if s in glb_spots and s not in taken]
    free_homes = [s for s in EMPTY_HOMES if s in glb_spots and s not in taken]
    free_town = [(x, z) for x, z, _ in TOWN_PLOTS if is_clear_plot(x, z, boxes, taken_pts)]
    free_vill = [(x, z) for x, z, _ in VILLAGE_PLOTS if is_clear_plot(x, z, boxes, taken_pts)]
    print(f"Built-in places: {len(built)}\nGrown places (added-places.json): {len(added)}")
    for nm, d in added.items():
        loc = d.get("spot") or f"open ({d['at'][0]:.0f}, {d['at'][2]:.0f})"
        sign = f" «{d['sign'][0]}»" if d.get("sign") else ""
        print(f"  - {nm}{sign} [{d.get('kind', 'open')}] at {loc}")
    print(f"\nFree buildings ready: {len(free_shops)} shops, {len(free_stalls)} stalls, {len(free_homes)} houses")
    print(f"Curated free open land plots ready: {len(free_town)} town roadside, {len(free_vill)} village (+ automatic grid)")

def main(a):
    light = "--light" in a or memory() < 20; a = [x for x in a if x != "--light"]
    if a[:1] == ["make-waiting"]:
        if not VOX.exists() or not ASR.exists(): stop("This computer has no voice tools. Use the strong computer")
        todo = waiting(); print(f"{len(todo)} waiting: {', '.join(p.name for p in todo) or 'nothing to do'}"); failed = []
        for p in todo:
            if subprocess.run([sys.executable, __file__, "make", str(p)]).returncode: failed.append(p.name)
        return stop("Not finished: " + ", ".join(failed)) if failed else None
    if a[:1] == ["list"]: return print("\n\n".join(f"{k.upper()}\n{', '.join(v)}" for k, v in catalog().items()))
    if a[:1] == ["places"]: return show_places()
    if len(a) in (2, 3) and a[0] == "preview-place":
        pic = preview_place(a[1], a[2] if len(a) == 3 else None)
        return print("Picture saved:", pic)
    if len(a) == 2 and a[0] == "remove-place": return remove_place(a[1])
    if len(a) != 2 or a[0] not in ("new", "check", "add-places", "look", "make"): stop(__doc__)
    if a[0] == "new":
        p = ROOT / "projects" / Path(a[1]).name
        if not re.match(r"\d{4}-\d\d-\d\d-[a-z0-9-]+$", p.name): stop("Name it like 2027-01-05-lost-phone (date, then short English words)")
        if p.exists(): stop(f"{p.name} already exists. Choose another name")
        p.mkdir(); shutil.copy2(KIT / "story-example.json", p / "story.json"); return print(f"Now write the story in projects/{p.name}/story.json")
    project = Path(a[1]).resolve()
    if ROOT / "projects" not in project.parents or project.name.startswith("_"): stop("Give a story folder inside projects/")
    S = read(project); print(f"The story is correct: {len(S['scenes'])} scenes, {sum(len(s['beats']) for s in S['scenes'])} beats")
    for msg in S.pop("_warns", []): print("NOTE:", msg)
    if a[0] == "check":
        if S.get("new_places"):
            sim = dict(added_places())
            for nm, spec in S["new_places"].items():
                loc = allocate_place(nm, spec, sim)
                where = loc.get("spot") or f"open land ({loc['at'][0]:.0f}, {loc['at'][2]:.0f})"
                print(f"  new_place \"{nm}\" -> will use {where}")
                sim[nm] = loc
            print(f"Next: python3 tools/story.py add-places {project.relative_to(ROOT)}  (then inspect the day/sunset/night picture before look/make)")
        else:
            print(f"Next: python3 tools/story.py look {project.relative_to(ROOT)}  (or make)")
        return
    if a[0] == "add-places":
        if not S.get("new_places"): return print("This story has no new_places.")
        install_places(project, S, preview=True)
        print(f"Next: look at the day/sunset/night picture(s), then run: python3 tools/story.py look {project.relative_to(ROOT)}")
        return
    if not VOX.exists() or not ASR.exists():
        (project / "WAITING").write_text("Checked. Waiting for the strong computer: python3 tools/story.py make-waiting\n", encoding="utf-8"); return print(f"WAITING: the story is ready, but this computer has no voice tools. Save projects/{project.name}/ to GitHub. The strong computer then makes the video.")
    S["light"] = light; print("Light mode" if light else "Full quality"); t0 = time.time(); (project / "build").mkdir(exist_ok=True); length, T, weak = build(project, S); print(f"Length {length:.0f} seconds"); print("Pictures to look at:", look(project, T))
    if weak: print("Ask someone to listen to these lines, the voice may be unclear:\n - " + "\n - ".join(weak))
    if a[0] == "look": return
    print("Making the video (this is the long part)..."); raw = project / "build/raw.mp4"
    run("npx", "hyperframes", "render", project / "build", "-q", "high", "--max-bitrate", "12M", *(["-w", "1" if memory() < 12 else "2"] if S["light"] else []), "-o", raw, env={**SLOW_START, **os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "PYTHONIOENCODING": "utf-8"}, capture_output=True)
    out = target(project, S); done = project / "build/done.mp4"; run("ffmpeg", "-y", "-v", "error", "-i", raw, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", done)
    bad, facts = checks(done, T, project)
    if bad: stop("The video is NOT ready. It stays in the project's build folder. Problems:\n - " + "\n - ".join(bad))
    shutil.move(done, out); (project / "WAITING").unlink(missing_ok=True); shutil.rmtree(project / "build"); print(f"\nREADY: output/{out.name}\n{facts}, made in {(time.time() - t0) / 60:.0f} minutes\nLook at {project.relative_to(ROOT)}/look.jpg before you give it to anyone.")

if __name__ == "__main__":
    for o in (sys.stdout, sys.stderr): o.reconfigure(encoding="utf-8", errors="replace")  # Windows cannot print Khmer otherwise
    main(sys.argv[1:])
