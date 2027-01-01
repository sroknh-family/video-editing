#!/usr/bin/env python3
"""Saves one finished story to GitHub by itself, only on a computer where this is switched on.

  python3 tools/save_story.py projects/2027-01-02-lost-phone "Add story: lost phone"
  python3 tools/save_story.py --on | --off | --status      (this computer only)
  python3 tools/save_story.py --pack projects/NAME         one file to send to a teammate (story and note)
  python3 tools/save_story.py --open "/path/NAME.story.json"   put a teammate's file in its place

It saves the story folder and the shared story notes, never tools, the kit or videos.
It gets the team's new work first and never forces. If it cannot save, the work stays on this computer."""
import hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ["PROGRESS.md", "docs/STORIES.md"]                       # both people's lines are kept
SHARED = NOTES + ["docs/UNIVERSE.md", "projects/_story-kit/added-places.json", "projects/_village-map/MAP.md"]
BIG = 20 * 1024 * 1024

def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    return r.returncode, (r.stdout + r.stderr).strip()
def names(*a): return [x for x in git(*a)[1].split("\0") if x]
def stop(why): print(f"NOT SAVED to GitHub: {why}\nThe work is safe on this computer. Tell the person, and ask Songha for help."); sys.exit(1)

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
    for v in git("log", "--format=%H", "--", f"projects/{folder.name}/story.json")[1].split():
        code, old = git("show", f"{v}:projects/{folder.name}/story.json")
        try: known.add(mark(json.loads(old)))
        except ValueError: pass
    write(out, json.dumps({"kind": "sroknh-story", "name": folder.name, "mark": mark(story), "grew_from": sorted(known - {mark(story)}), "note": note.read_text(encoding="utf-8"), "story": story}, ensure_ascii=False, indent=1))
    print(f"SEND THIS ONE FILE to the team: {out}")

def unpack(file):
    d = read(file)
    if not isinstance(d, dict) or d.get("kind") != "sroknh-story" or not isinstance(d.get("story"), dict) or not isinstance(d.get("note"), str): stop("this is not a story file made with --pack")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d-[a-z0-9-]+", str(d.get("name"))): stop("the story name in the file is wrong")
    folder = ROOT / "projects" / d["name"]; f = folder / "story.json"
    code, out = git("fetch", "origin", "main")
    if code: stop("GitHub did not answer, so I cannot see the newest version. " + out[-300:])
    if git("merge-base", "--is-ancestor", "origin/main", "HEAD")[0]:
        code, out = git("merge", "--ff-only", "origin/main")
        if code: stop("the team's new work does not fit with unsaved work here. " + out[-300:])
    if f.exists():
        here = mark(read(f))
        if here == mark(d["story"]): print("The story here is already the same.")
        elif here not in d.get("grew_from", []): stop(f"someone else changed {d['name']} too. Nothing was replaced. Show the person both versions and let them choose")
    write(f, json.dumps(d["story"], ensure_ascii=False, indent=2) + "\n"); write(folder / "note.md", d["note"])
    print(f"OPENED: projects/{d['name']} (story.json and note.md)" + ("\nThis story has new places. Run: python3 tools/story.py add-places projects/" + d["name"] if d["story"].get("new_places") else ""))

def main(a):
    if len(a) == 2 and a[0] == "--open": return unpack(a[1])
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
    if git("branch", "--show-current")[1] != "main": stop("this folder is not on the main branch")
    if (ROOT / ".git/MERGE_HEAD").exists(): stop("an earlier join with the team's work is not finished")
    mine = lambda f: f.startswith("projects/2") or f in SHARED

    files = names("ls-files", "-z", "--modified", "--others", "--deleted", "--exclude-standard", "--", story, *SHARED) + names("diff", "--cached", "--name-only", "-z", "--", story, *SHARED)
    files = sorted(set(files))
    for f in files:
        if not (ROOT / f).exists(): stop(f"{f} was deleted. Ask before deleting something for the whole team")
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
        with tempfile.TemporaryDirectory() as d:
            rules = Path(d) / "attributes"; rules.write_text("".join(f"{n} merge=union\n" for n in NOTES), encoding="utf-8")
            code, out = git("-c", f"core.attributesFile={rules.as_posix()}", "merge", "--no-edit", "origin/main")
        if code:
            git("merge", "--abort"); stop("a teammate changed the same part. " + out[-300:])
        code, out = git("push", "origin", "HEAD:main")
        if not code: print("SAVED to GitHub. The team can get it now: " + (", ".join(files) or "nothing new")); return
        if "fetch first" not in out and "non-fast-forward" not in out: break
    stop("GitHub said no. Check the login and the Write permission. " + out[-300:])

if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1:])
