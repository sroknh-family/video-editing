#!/usr/bin/env python3
"""One story in, one finished video out.

    python3 tools/story.py list                     every place, person, face, pose, action and sound
    python3 tools/story.py new DATE-NAME            make an empty story to fill in
    python3 tools/story.py check  projects/NAME     look for mistakes in story.json (a few seconds)
    python3 tools/story.py look   projects/NAME     voices, music and still pictures: projects/NAME/look.jpg
    python3 tools/story.py make   projects/NAME     the finished video with music: output/NAME.mp4
    python3 tools/story.py make-waiting             on the strong computer: makes every story that teammates left waiting

"make" does everything, also the checks. It never replaces a video: a changed story becomes NAME-v2.mp4.
Add --light on a normal laptop: softer picture, less work. It is switched on by itself below 20 GB of memory.
A computer without the voice tools cannot finish a video. There, "make" only checks the story and marks it WAITING
for the strong computer. Nothing is uploaded by this tool.
How to write story.json: projects/_story-kit/README.md
"""
import hashlib, json, os, re, struct, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; KIT = ROOT / "projects/_story-kit"; MAP = ROOT / "projects/_village-map/assets/village.glb"
VOX, ASR = ROOT / "tools/voxcpm/bin/python", ROOT / "tools/khmer-asr/bin/python"
TIMES, MUSIC, STYLES = ["day", "sunset", "night"], ["fun", "festive", "comedy", "calm", "sad", "tense", "none"], ["2d", "3d"]
SHOTS = ["wide", "two", "medium", "close", "over", "low", "top", "fly", "front", "air"]
RIDES = ["bike_old", "bike_city", "bike_pink", "moto_dream", "moto_scooter"]
ACTS = ["walk_in", "run_in", "walk_out", "run_out", "come_close", "step_back", "sit", "stand", "jump", "nod", "shake", "laugh", "tremble", "dance", "steav", "cook", "spill", "splatted", "bow", "spin", "hide", "faint", "fall", "love", "dizzy", "sing", "confused", "idea"]
SFX = ["whoosh", "pop", "boom", "ding", "clang", "scratch", "crickets", "gong", "cheer", "phone", "knock", "drum", "boing", "sizzle", "splat", "record", "wah"]
TONE = {"happy": "happy, smiling", "grin": "cheeky, grinning", "laugh": "laughing out loud", "shock": "shocked, high and sudden", "angry": "angry, scolding in a funny way", "rage": "furious, shouting in a funny way", "worry": "worried, nervous", "smug": "proud, showing off", "bored": "flat, tired, deadpan", "dead": "flat, lifeless, deadpan", "sad": "sad, slow and quiet", "soft": "warm, gentle", "gloom": "very sad, almost crying", "cry": "crying", "sob": "crying hard, broken voice", "tears": "quietly crying", "hurt": "in pain", "pout": "sulking, annoyed", "serious": "serious, firm"}

def names(file, block, form=r"(?:^|[,{]\s|\s\s)(\w+): \{"):
    s = (KIT / file).read_text(encoding="utf-8"); s = s[s.index(block):]; return re.findall(form, s[:s.index("\n};")])
def catalog():
    p = (KIT / "people2d.js").read_text(encoding="utf-8"); props = p[p.index("export const PROPS"):]; props = re.findall(r"^  (\w+)\(c", props[:props.index("\n};")], re.M)
    people = [n for n in json.loads((ROOT / "voices/cast.json").read_text(encoding="utf-8")) if n != "nar"]
    return dict(places=names("places.js", "export const PLACES"), people=people, faces=[f for f in names("people2d.js", "export const FACE")], poses=names("people2d.js", "export const POSE", r"(\w+): \{ L:"), hold=sorted(set(props)), do=ACTS, shot=SHOTS, sfx=SFX, time=TIMES, music=MUSIC, parts=parts(), sets=sets())
def parts():
    """Every thing on the map that a story can put in a scene, read from the map itself."""
    with open(MAP, "rb") as f: f.read(12); n = struct.unpack("<I", f.read(4))[0]; f.read(4); nodes = json.loads(f.read(n))["nodes"]
    return sorted({re.sub(r"_\d+$", "", re.sub(r"^decor_", "", n["name"])) for n in nodes if re.match(r"decor_(?!pavilion_|gate_lantern)|tuktuk_|motorbike|bicycle|boat|ox_cart|cow|chicken|buffalo|football$|ice_cart", n.get("name", ""))} - {"flags", "lanterns", "lights", "mast"})
def sets():
    return re.findall(r"^  (\w+): \{ about:", (KIT / "sets.js").read_text(encoding="utf-8"), re.M)
def memory():
    try: return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except (ValueError, AttributeError, OSError): return 8
def rooms(): return set(re.findall(r"(\w+): \{[^}]*room: true", (KIT / "places.js").read_text(encoding="utf-8")))
def stop(msg): raise SystemExit("\n" + msg)
def run(*a, **k):
    r = subprocess.run([str(x) for x in a], cwd=ROOT, text=True, **k)
    if r.returncode: stop(f"This step failed: {' '.join(str(x) for x in a[:3])}\n{(r.stderr or '')[-1500:] if k.get('capture_output') else ''}")
    return r

def read(project):
    """Reads story.json, fills in what is missing, and explains every mistake in plain words."""
    f = project / "story.json"; C = catalog(); bad = []; inside = rooms()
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
    for i, sc in enumerate(S.get("scenes", []), 1):
        w = f"scene {i}"; want(sc.get("place"), C["places"], w, "place"); want(sc.get("time"), TIMES, w, "time"); want(sc.get("music"), MUSIC, w, "music"); want(sc.get("sky"), ["fireworks"], w, "sky"); want(sc.get("ride") if sc.get("ride") is not True else None, RIDES, w, "ride")
        if not sc.get("place"): bad.append(f"{w}: \"place\" is missing")
        sc.setdefault("time", "night" if str(sc.get("place")).startswith(("night_market", "karaoke")) else "day"); sc["room"] = sc.get("place") in inside
        sc["cast"] = [{"who": c} if isinstance(c, str) else c for c in sc.get("cast", [])]; who = [c.get("who") for c in sc["cast"]]
        if not who: bad.append(f"{w}: \"cast\" is empty")
        if len(who) > 6: bad.append(f"{w}: 6 people at most. Use \"extras\" for a crowd")
        if len(set(who)) < len(who): bad.append(f"{w}: the same person is in \"cast\" twice")
        for c in sc["cast"]: want(c.get("who"), C["people"], w, "person"); want(c.get("face"), C["faces"], w, "face"); want(c.get("pose"), C["poses"], w, "pose"); want(c.get("hold"), C["hold"], w, "thing to hold"); want(c.get("holdL"), C["hold"], w, "thing to hold"); want(c.get("enter"), ["walk", "run"], w, "enter")
        for q in sc.get("props", []):
            want(q.get("part") or q.get("set"), C["parts"] + C["sets"] + list(S.get("sets", {})), w, "part or set")
            if not (isinstance(q.get("at"), list) and len(q["at"]) == 2): bad.append(f"{w}: part \"{q.get('part')}\" needs \"at\": [right, back], in metres, for example [1.8, -1]")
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
            for k, a in b["acts"].items(): want(k, who, v, "person in this scene"); want(a, ACTS, v, "action")
            for k in (b.get("move") or {}): want(k, who, v, "person in this scene")
            for k in (b.get("runTo") or {}): want(k, who, v, "person in this scene")
    if bad: stop("story.json needs fixing:\n - " + "\n - ".join(bad))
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
    B = project / "build"; (B / "assets").mkdir(parents=True, exist_ok=True)
    for n in [f.name for f in sorted(KIT.glob("*.js"))] + ["overlay.css"]: shutil.copy2(KIT / n, B / n)
    shutil.copytree(KIT / "assets", B / "assets", dirs_exist_ok=True); shutil.copy2(MAP, B / "assets/village.glb")
    weak = voices(project, S); (B / "story.json").write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Making the music and sounds..."); out = run(VOX, KIT / "sound.py", project, capture_output=True).stdout; length = out.split()[-1]
    (B / "index.html").write_text((KIT / "page.html").read_text(encoding="utf-8").replace("LENGTH", length), encoding="utf-8")
    return float(length), json.loads((B / "story.js").read_text(encoding="utf-8")[len("window.STORY="):-2]), weak

def sheet(files, out, cols=6, w=300): run("ffmpeg", "-y", "-v", "error", *sum((["-i", f] for f in files), []), "-filter_complex", "".join(f"[{i}]scale={w}:-2,setsar=1[v{i}];" for i in range(len(files))) + "".join(f"[v{i}]" for i in range(len(files))) + (f"xstack=inputs={len(files)}:fill=black:layout=" + "|".join(f"{i % cols * w}_{i // cols * round(w * 16 / 9 / 2) * 2}" for i in range(len(files))) if len(files) > 1 else "null"), "-frames:v", "1", "-q:v", "3", out)
def moments(T): return [.3] + [round(min(b["start"] + max(.25, (b["end"] - b["start"]) * .6), T["length"] - .2), 2) for sc in T["scenes"] for b in sc["beats"]] + [round(T["endAt"] + 1.9, 2)]

def look(project, T):
    tmp = project / "build/stills"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True); ts = moments(T); print(f"Taking {len(ts)} still pictures...")
    procs = [subprocess.Popen(["node", str(KIT / "shots.mjs"), str(tmp), *map(str, ts[k::4]), "--root", str(project / "build"), "--scale", ".4"], stdout=subprocess.PIPE, text=True) for k in range(min(4, len(ts)))]; log = [p.communicate()[0] for p in procs]
    if any(p.returncode for p in procs): stop("The pictures could not be made:\n" + "\n".join(log)[-1500:])
    sheet(sorted(tmp.glob("*.jpg")), project / "look.jpg"); return project / "look.jpg"

def checks(video, T, project):
    """The checks that AGENTS.md asks for. Returns problems in plain words."""
    bad = []; j = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video, capture_output=True).stdout); v = next((s for s in j["streams"] if s["codec_type"] == "video"), {}); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None); sec = float(j["format"]["duration"])
    if (v.get("width"), v.get("height"), v.get("r_frame_rate"), v.get("codec_name")) != (1080, 1920, "30/1", "h264"): bad.append("the picture is not 1080x1920, 30 fps, H.264")
    if not a: bad.append("there is no sound")
    if abs(sec - T["length"]) > .3: bad.append(f"the length is {sec:.1f}s, not {T['length']}s")
    err = subprocess.run(["ffmpeg", "-i", str(video), "-vf", "blackdetect=d=0.5:pix_th=0.05,scale=64:-2,signalstats,metadata=print:key=lavfi.signalstats.YLOW", "-af", "silencedetect=n=-45dB:d=1,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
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
def main(a):
    light = "--light" in a or memory() < 20; a = [x for x in a if x != "--light"]
    if a[:1] == ["make-waiting"]:
        if not VOX.exists() or not ASR.exists(): stop("This computer has no voice tools. Use the strong computer")
        todo = waiting(); print(f"{len(todo)} waiting: {', '.join(p.name for p in todo) or 'nothing to do'}"); failed = []
        for p in todo:
            if subprocess.run([sys.executable, __file__, "make", str(p)]).returncode: failed.append(p.name)
        return stop("Not finished: " + ", ".join(failed)) if failed else None
    if a[:1] == ["list"]: return print("\n\n".join(f"{k.upper()}\n{', '.join(v)}" for k, v in catalog().items()))
    if len(a) != 2 or a[0] not in ("new", "check", "look", "make"): stop(__doc__)
    if a[0] == "new":
        p = ROOT / "projects" / Path(a[1]).name
        if not re.match(r"\d{4}-\d\d-\d\d-[a-z0-9-]+$", p.name): stop("Name it like 2027-01-05-lost-phone (date, then short English words)")
        if p.exists(): stop(f"{p.name} already exists. Choose another name")
        p.mkdir(); shutil.copy2(KIT / "story-example.json", p / "story.json"); return print(f"Now write the story in projects/{p.name}/story.json")
    project = Path(a[1]).resolve()
    if ROOT / "projects" not in project.parents or project.name.startswith("_"): stop("Give a story folder inside projects/")
    S = read(project); print(f"The story is correct: {len(S['scenes'])} scenes, {sum(len(s['beats']) for s in S['scenes'])} beats")
    if a[0] == "check": return
    if not VOX.exists() or not ASR.exists():
        (project / "WAITING").write_text("Checked. Waiting for the strong computer: python3 tools/story.py make-waiting\n", encoding="utf-8"); return print(f"WAITING: the story is ready, but this computer has no voice tools. Save projects/{project.name}/ to GitHub. The strong computer then makes the video.")
    S["light"] = light; print("Light mode" if light else "Full quality"); t0 = time.time(); (project / "build").mkdir(exist_ok=True); length, T, weak = build(project, S); print(f"Length {length:.0f} seconds"); print("Pictures to look at:", look(project, T))
    if weak: print("Ask someone to listen to these lines, the voice may be unclear:\n - " + "\n - ".join(weak))
    if a[0] == "look": return
    print("Making the video (this is the long part)..."); raw = project / "build/raw.mp4"
    run("npx", "hyperframes", "render", project / "build", "-q", "high", "--max-bitrate", "12M", *(["-w", "1" if memory() < 12 else "2"] if S["light"] else []), "-o", raw, env={**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1"}, capture_output=True)
    out = target(project, S); done = project / "build/done.mp4"; run("ffmpeg", "-y", "-v", "error", "-i", raw, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", done)
    bad, facts = checks(done, T, project)
    if bad: stop("The video is NOT ready. It stays in the project's build folder. Problems:\n - " + "\n - ".join(bad))
    shutil.move(done, out); (project / "WAITING").unlink(missing_ok=True); shutil.rmtree(project / "build"); print(f"\nREADY: output/{out.name}\n{facts}, made in {(time.time() - t0) / 60:.0f} minutes\nLook at {project.relative_to(ROOT)}/look.jpg before you give it to anyone.")

if __name__ == "__main__": main(sys.argv[1:])
