#!/usr/bin/env python3
"""Saves one finished story to GitHub by itself, only on a computer where this is switched on.

  python3 tools/save_story.py projects/2027-01-02-lost-phone "Add story: lost phone"
  python3 tools/save_story.py --on | --off | --status      (this computer only)
  python3 tools/save_story.py --get                        the team's newest work, unsaved work here stays
  python3 tools/save_story.py --pack projects/NAME         one file to send to a teammate (story and note)
  python3 tools/save_story.py --pack-all                   no GitHub login? one file with ALL work from this computer, also tools
  python3 tools/save_story.py --open "/path/NAME.story.json"   put a teammate's file in its place

It saves the story folder and the shared story notes, never tools, the kit or videos.
It gets the team's new work first and never forces. If two people changed the same thing it fixes that alone:
notes keep both people's lines, a story changed in the same lines becomes two stories (NAME and NAME-b), and new
places move to free land. Files it had to set aside are in .git/sroknh-backup/. If it cannot save, the work stays here."""
import base64, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ["PROGRESS.md", "docs/STORIES.md", "docs/UNIVERSE.md"]    # both people's lines are kept
PLACES, MAP_MD = "projects/_story-kit/added-places.json", "projects/_village-map/MAP.md"
SHARED = NOTES + [PLACES, MAP_MD]
BIG = 20 * 1024 * 1024

def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    return r.returncode, (r.stdout + r.stderr).strip()
def names(*a): return [x for x in git(*a)[1].split("\0") if x]
def stop(why): print(f"NOT SAVED to GitHub: {why}\nThe work is safe on this computer. Tell the person, and ask Songha for help."); sys.exit(1)

def raw(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True); return r.stdout if r.returncode == 0 else None
def lf(b): return b if b is None or b"\0" in b else b.replace(b"\r\n", b"\n")
def put(path, data): f = ROOT / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)
def good(data):
    try: return isinstance(json.loads(data.decode("utf-8-sig")), dict)
    except (ValueError, AttributeError): return False
def is_story(f): return re.fullmatch(r"projects/2[^/]+/story\.json", f)
def is_note(f): return f in NOTES or re.fullmatch(r"projects/2[^/]+/note\.md", f)
def free_name(name):
    for c in "bcdefghijklmnopqrstuvwxyz":
        if not (ROOT / "projects" / f"{name}-{c}").exists(): return f"{name}-{c}"
    stop(f"there are too many versions of {name}")

def tidy(b): return (json.dumps(json.loads(b.decode("utf-8-sig")), ensure_ascii=False, indent=2) + "\n").encode() if good(b) else b
def versions(f, where="HEAD"):
    """Marks of every saved version of a story."""
    found = set()
    for v in git("log", "--format=%H", where, "--", f)[1].split():
        b = raw("show", f"{v}:{f}")
        if good(b): found.add(mark(json.loads(b.decode("utf-8-sig"))))
    return found

def join(f, base, mine, theirs):
    """Both people's changes in one file, or None if they changed the same lines."""
    if is_story(f):                                              # same spacing first, so only real changes count
        base, mine, theirs = (tidy(b) for b in (base, mine, theirs))
        if mine != theirs and good(mine) and good(theirs):
            sent = ROOT / f.replace("story.json", f"drafts/{f.split('/')[1]}.story.json"); sent = read(sent) if sent.exists() else {}
            if mark(json.loads(mine)) in versions(f, "origin/main"): return theirs                      # a teammate went on from this one
            if mark(json.loads(theirs)) in [sent.get("mark"), *sent.get("grew_from", [])]: return mine  # this one went on from the team's
    if mine == theirs: return mine
    if any(b is not None and b"\0" in b for b in (base, mine, theirs)): return None
    with tempfile.TemporaryDirectory() as d:
        ps = []
        for n, b in (("mine", mine), ("base", base or b""), ("theirs", theirs)): q = Path(d) / n; q.write_bytes(b); ps.append(str(q))
        r = subprocess.run(["git", "merge-file", "-p", *(["--union"] if is_note(f) else []), *ps], capture_output=True)
    if r.returncode != 0 or (f.endswith(".json") and not good(r.stdout)): return None
    return r.stdout

def join_places(mine, theirs, said):
    """New places of both people. Two places never share one building or one piece of land."""
    sys.path.insert(0, str(ROOT / "tools")); import story as kit
    mine, out = json.loads(mine or b"{}"), json.loads(theirs or b"{}")
    for name, d in mine.items():
        if name in out and (out[name] == d or out[name].get("from") == d.get("from")): continue
        new = name
        while new in out: new += "_b"
        if new != name:                                          # two different places with one name: mine gets a new one, also in its story
            f = ROOT / "projects" / str(d.get("from")) / "story.json"
            if f.exists():
                S = json.loads(f.read_text(encoding="utf-8"))
                for sc in S.get("scenes", []):
                    if sc.get("place") == name: sc["place"] = new
                if name in (S.get("new_places") or {}): S["new_places"][new] = S["new_places"].pop(name)
                write(f, json.dumps(S, ensure_ascii=False, indent=2) + "\n"); git("add", "--", f.relative_to(ROOT).as_posix())
            said.append(f"FIXED: two places were called {name}. One is now {new}")
        spots = {v.get("spot") or tuple(v.get("at", [])) for v in out.values()}
        if (d.get("spot") or tuple(d.get("at", []))) in spots:
            d = {k: v for k, v in d.items() if k not in ("spot", "at", "yaw", "pad")}; d.update(kit.allocate_place(new, d, out))
            said.append(f"FIXED: {new} moved to a free place on the map")
        for who, hours in (d.get("people") or {}).items():
            for o, v in out.items():
                same = set(hours) & set((v.get("people") or {}).get(who, {}))
                if same: said.append(f"TO DO for the AI: {who} works at {o} and {new} at the same time ({', '.join(sorted(same))}). Choose another person for {new} in projects/{d.get('from')}/story.json, run add-places on it, check it and save again")
        out[new] = d
    kit.save_added_places(out); kit.update_map_md(out)

def settle(f, base, mine, theirs, keep, said):
    """One file that both people changed. Nothing is lost: what does not fit goes beside it or into the backup."""
    if theirs is None: put(f, mine); return
    if mine is None: put(f, theirs); return
    both = join(f, base, mine, theirs)
    if both is not None: put(f, both); return
    put(f, theirs)
    if is_story(f):
        name = f.split("/")[1]; new = free_name(name); put(f"projects/{new}/story.json", mine)
        note = ROOT / "projects" / name / "note.md"
        put(f"projects/{new}/note.md", (note.read_bytes() if note.exists() else b"") + f"\nThis is a second version of {name}: two people changed the same lines.\n".encode())
        said.append(f"KEPT BOTH: projects/{name} is the team's version, projects/{new} is the version from this computer")
    elif f not in (PLACES, MAP_MD):
        put(keep.relative_to(ROOT).as_posix() + "/" + f, mine)
        said.append(f"TO DO for the AI: {f} now has the team's version. Add the change from {keep.relative_to(ROOT).as_posix()}/{f} again, by hand, and test it")

def sync():
    """Joins the team's newest work (already fetched) with the work here, saved and unsaved."""
    said = []
    if git("merge-base", "--is-ancestor", "origin/main", "HEAD")[0] == 0: return said
    head = git("rev-parse", "HEAD")[1]; base = git("merge-base", "HEAD", "origin/main")[1]
    keep = ROOT / ".git/sroknh-backup" / time.strftime("%Y-%m-%d-%H%M%S"); git("reset", "-q")
    incoming = set(names("diff", "--name-only", "-z", base, "origin/main"))
    here = set(names("ls-files", "-z", "--modified", "--others", "--exclude-standard")) & incoming
    unsaved = {f: (ROOT / f).read_bytes() if (ROOT / f).is_file() else None for f in here}
    for f, data in unsaved.items():
        if data is not None: put((keep / "unsaved" / f).relative_to(ROOT).as_posix(), data)
    try:
        for f in unsaved:
            if raw("cat-file", "-e", f"HEAD:{f}") is None: (ROOT / f).unlink(missing_ok=True)
            else: git("checkout", "HEAD", "--", f)
        if git("merge-base", "--is-ancestor", "HEAD", "origin/main")[0] == 0:
            code, out = git("merge", "--ff-only", "origin/main")
            if code: raise RuntimeError(out)
        else:
            code, out = git("merge", "--no-commit", "--no-ff", "origin/main")
            if not (ROOT / ".git/MERGE_HEAD").exists(): raise RuntimeError(out)
            mine = set(names("diff", "--name-only", "-z", base, head)); both = mine & incoming
            order = sorted(both, key=lambda f: f in (PLACES, MAP_MD))
            for f in order:                                      # notes first, then stories, so a second version gets the right note
                if f not in (PLACES, MAP_MD): settle(f, *(lf(raw("show", f"{c}:{f}")) for c in (base, head, "origin/main")), keep, said)
            if MAP_MD in both: settle(MAP_MD, *(lf(raw("show", f"{c}:{MAP_MD}")) for c in (base, head, "origin/main")), keep, said)
            if PLACES in both: join_places(raw("show", f"{head}:{PLACES}"), raw("show", f"origin/main:{PLACES}"), said)
            git("add", "--", *order, *([PLACES, MAP_MD] if PLACES in both else []), *[x.relative_to(ROOT).as_posix() for m in said if m.startswith("KEPT BOTH") for x in (ROOT / re.findall(r"projects/[^ ]+", m)[1]).iterdir()])
            code, out = git("commit", "--no-edit")
            if code: raise RuntimeError(out)
        for f, data in sorted(unsaved.items()):
            if data is None: continue
            now = (ROOT / f).read_bytes() if (ROOT / f).exists() else None
            if f == PLACES: join_places(data, now, said)
            else: settle(f, lf(raw("show", f"{head}:{f}")), lf(data), lf(now), keep, said)
    except (Exception, SystemExit) as e:
        if (ROOT / ".git/MERGE_HEAD").exists(): git("merge", "--abort")
        for f, data in unsaved.items():
            if data is not None: put(f, data)
        stop(f"the team's work could not be joined, so everything here is as it was. {e}")
    return said

def get():
    code, out = git("fetch", "origin", "main")
    if code: stop("GitHub did not answer. " + out[-300:])
    new = git("log", "--format=- %s (%an)", "--no-merges", "HEAD..origin/main")[1]; said = sync()
    print("\n".join((["NEWEST VERSION is here. New from the team:", new] if new else ["NEWEST VERSION is already here."]) + said))

def mark(story): return hashlib.sha256(json.dumps(story, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
def read(f):
    try: return json.loads(Path(f).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e: stop(f"{f} cannot be read: {e}")
def write(f, text): f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding="utf-8", newline="\n")

def pack(folder):
    """One file with the story, the note and the marks of the versions it grew from, so the other side can replace those safely."""
    story = read(folder / "story.json"); note = folder / "note.md"; out = folder / "drafts" / f"{folder.name}.story.json"
    if not note.exists(): stop("write note.md first, so the next person knows what to do")
    known = set(read(out).get("grew_from", [])) | {read(out)["mark"]} if out.exists() else set()
    known |= versions(f"projects/{folder.name}/story.json")
    write(out, json.dumps({"kind": "sroknh-story", "name": folder.name, "mark": mark(story), "grew_from": sorted(known - {mark(story)}), "note": note.read_text(encoding="utf-8"), "waiting": (folder / "WAITING").exists(), "story": story}, ensure_ascii=False, indent=1))
    print(f"SEND THIS ONE FILE to the team: {out}")

SECRET = re.compile(rb"gh[pousr]_[A-Za-z0-9]{20}|github_pat_|sk-[A-Za-z0-9_-]{20}|AIza[A-Za-z0-9_-]{30}|PRIVATE KEY-----")
def pack_all():
    """Everything here that is not on GitHub, for a computer that cannot push."""
    git("fetch", "origin", "main"); base = git("merge-base", "HEAD", "origin/main")[1]
    changed = sorted(set(names("diff", "--name-only", "-z", base)) | set(names("ls-files", "-z", "--others", "--exclude-standard"))); files, left = {}, []
    for f in changed:
        q = ROOT / f
        if not q.is_file(): left.append(f"{f} (deleted here)"); continue
        b = lf(q.read_bytes())
        if len(b) > BIG or SECRET.search(b) or not allowed(f): left.append(f"{f} (too big, private, or not for sharing)"); continue
        if b != lf(raw("show", f"{base}:{f}")): files[f] = base64.b64encode(b).decode()
    if not files: print("Nothing to send: all work is already on GitHub."); return
    out = ROOT / "projects/_handover/drafts" / time.strftime("%Y-%m-%d-%H%M%S.work.json")
    write(out, json.dumps({"kind": "sroknh-work", "base": base, "files": files}, indent=1))
    print("\n".join([f"SEND THIS ONE FILE to Songha: {out}", "Inside: " + ", ".join(files)] + (["NOT inside: " + ", ".join(left)] if left else [])))

def allowed(f):
    parts = Path(f).parts
    return bool(parts) and "\\" not in f and ":" not in f and not Path(f).is_absolute() and ".." not in parts and parts[0].lower() not in (".git", ".claude", "input", "references", "output") and not parts[-1].lower().startswith(".env") and (ROOT / f).resolve().is_relative_to(ROOT)

def unpack_all(d):
    code, out = git("fetch", "origin", "main")
    if code: stop("GitHub did not answer. " + out[-300:])
    try: files = {f: base64.b64decode(b, validate=True) for f, b in d["files"].items()}; base = re.fullmatch(r"[0-9a-f]{40}", d["base"])[0]
    except (KeyError, TypeError, ValueError, AttributeError): stop("this work file is broken")
    wrong = [f for f in files if not allowed(f)]
    if wrong: stop("this file wants to write where it must not: " + ", ".join(wrong[:5]))
    said = sync(); keep = ROOT / ".git/sroknh-backup" / time.strftime("%Y-%m-%d-%H%M%S-work")
    for f, theirs in sorted(files.items()):
        q = ROOT / f; now = q.read_bytes() if q.is_file() else None
        if f == PLACES: join_places(theirs, now, said)
        elif f != MAP_MD: settle(f, lf(raw("show", f"{base}:{f}")), theirs, lf(now), keep, said)
    print("\n".join(["OPENED, NOT SAVED to GitHub: " + ", ".join(files), *said, "Read every change with git diff and test it before Songha says push."]))

def unpack(file):
    d = read(file)
    if isinstance(d, dict) and d.get("kind") == "sroknh-work": return unpack_all(d)
    if not isinstance(d, dict) or d.get("kind") != "sroknh-story" or not isinstance(d.get("story"), dict) or not isinstance(d.get("note"), str): stop("this is not a story file made with --pack")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d-[a-z0-9-]+", str(d.get("name"))): stop("the story name in the file is wrong")
    code, out = git("fetch", "origin", "main")
    if code: stop("GitHub did not answer, so I cannot see the newest version. " + out[-300:])
    said = sync(); name = d["name"]; sent = mark(d["story"])
    for g in [name] + [f"{name}-{c}" for c in "bcdefghijklmnopqrstuvwxyz"]:   # the version this file grew from, or a free name
        f = ROOT / "projects" / g / "story.json"
        if not f.exists():
            if g != name: said.append(f"KEPT BOTH: someone else changed {name} too, so this version is now {g}")
            break
        here = mark(read(f))
        if here == sent: said.append("The story here is already the same."); break
        if here in d.get("grew_from", []): break
    folder = f.parent
    write(f, json.dumps(d["story"], ensure_ascii=False, indent=2) + "\n"); write(folder / "note.md", d["note"])
    if d.get("waiting") is True: write(folder / "WAITING", "Checked. Waiting for the strong computer: python3 tools/story.py make-waiting\n"); said.append("WAITING: the video must still be made on the strong computer")
    print("\n".join([f"OPENED: projects/{folder.name} (story.json and note.md)", *said] + ([f"This story has new places. Run: python3 tools/story.py add-places projects/{folder.name}"] if d["story"].get("new_places") else [])))

def ready():
    if git("branch", "--show-current")[1] != "main": stop("this folder is not on the main branch")
    if (ROOT / ".git/MERGE_HEAD").exists() or (ROOT / ".git/rebase-merge").exists(): stop("an earlier join with the team's work is not finished")

def main(a):
    if a == ["--pack-all"]: return pack_all()
    if a == ["--get"]: ready(); return get()
    if len(a) == 2 and a[0] == "--open": ready(); return unpack(a[1])
    if len(a) == 2 and a[0] == "--pack":
        folder = (ROOT / a[1]).resolve()
        if folder.parent != ROOT / "projects" or not (folder / "story.json").exists(): stop(f"{a[1]} has no story.json")
        return pack(folder)
    if a in (["--on"], ["--off"]):
        code, out = git("config", "--local", "sroknh.autosave", "true" if a[0] == "--on" else "false")
        if code: stop(out)
    on = git("config", "--local", "--get", "sroknh.autosave")[1] == "true"
    if len(a) == 1 and a[0].startswith("--"): print(f"Automatic saving is {'ON' if on else 'OFF'} on this computer."); return
    if len(a) != 2: print(__doc__); sys.exit(2)
    if not on: print("Automatic saving is OFF on this computer. Save only when the person asks."); return
    folder = (ROOT / a[0]).resolve()
    if folder.parent != ROOT / "projects" or folder.name.startswith("_") or not folder.is_dir(): stop(f"{a[0]} is not a story folder in projects/")
    story = folder.relative_to(ROOT).as_posix()
    ready(); said = []
    mine = lambda f: f.startswith("projects/2") or f in SHARED

    files = names("ls-files", "-z", "--modified", "--others", "--deleted", "--exclude-standard", "--", story, *SHARED) + names("diff", "--cached", "--name-only", "-z", "--", story, *SHARED)
    files = sorted({f for f in files if (ROOT / f).exists()})     # a deleted file stays on GitHub
    for f in files:
        if (ROOT / f).stat().st_size > BIG: stop(f"{f} is too big for GitHub")
    if files:
        code, out = git("add", "--", *files)
        if code: stop(out)
        code, out = git("commit", "-m", a[1], "--", *files)      # only these files
        if code: stop(out)

    for _ in range(3):                                           # again if a teammate saved at the same moment
        code, out = git("fetch", "origin", "main")
        if code: stop("GitHub did not answer. " + out[-300:])
        other = [f for f in names("diff", "--name-only", "-z", "origin/main...HEAD") if not mine(f)]
        if other: stop("there are saved changes that are not a story: " + ", ".join(other[:5]))
        said += sync()
        code, out = git("push", "origin", "HEAD:main")
        if not code: print("\n".join(["SAVED to GitHub. The team can get it now: " + (", ".join(files) or "nothing new"), *said])); return
        if "fetch first" not in out and "non-fast-forward" not in out: break
    stop("GitHub said no. Check the login and the Write permission. " + out[-300:])

if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1:])
