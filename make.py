"""Makes the next Short.   python make.py next | python make.py test 01   Everything for the Release lands in out/."""
import json, os, re, shutil, subprocess, sys, time, traceback
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ROOT, "studio")); OUT = os.path.join(ROOT, "out"); DONE = os.path.join(ROOT, "done.json")
FIXES = [(r"certificate|resolve host|timed out|connection|curl|HTTP Error|50\d", "A download or the internet at GitHub had a problem. Nothing to repair: press Run workflow again later."),
         (r"No space left", "The machine ran out of space. Press Run workflow again. If it repeats, ask Claude to look at the setup step."),
         (r"browser|render page|WebGL|sign of life", "The 3D drawing stopped. Press Run workflow again. If it repeats for the same script, ask Claude to simplify that script (fewer people or effects)."),
         (r"Camera never blocked", "Something stands in front of the camera. Ask Claude to change the [camera ...] line or the places of the people at the time written above."),
         (r"No frozen|No blank", "The picture stands still or is empty for too long. Ask Claude to add a movement or shorten the [pause] at the time written above."),
         (r"Script length", "Ask Claude to add or remove a few spoken lines so that the Short is 45 to 60 seconds long."),
         (r"KeyError|unknown|IndexError|ValueError|script", "The script probably uses a word the maker does not know. Ask Claude to compare it with README.md and an older script.")]


def load(f, d):
    try: return json.load(open(f))
    except (OSError, ValueError): return d
def save(f, x):
    with open(f, "w") as h: json.dump(x, h, indent=1, ensure_ascii=False); h.write("\n")
def meta(text): return {k.lower(): v.strip() for k, v in re.findall(r"^#\s*(TITLE|DESCRIPTION|TAGS)\s*:\s*(.+)$", text, re.M | re.I)}
def scripts(d="scripts"): p = os.path.join(ROOT, d); return sorted(f for f in (os.listdir(p) if os.path.isdir(p) else []) if f.endswith(".txt"))
def slug(f): return re.sub(r"^\d+-|\.txt$", "", f)


def releases():
    r = subprocess.run(["gh", "release", "list", "--limit", "200", "--json", "tagName,isDraft"], capture_output=True, text=True)
    if r.returncode: raise RuntimeError("GitHub did not give the list of Releases: " + r.stderr[-300:])
    return {x["tagName"] for x in json.loads(r.stdout) if not x["isDraft"]}


def pick():
    """the next script that has no Release yet; a script that failed in two runs is skipped until its 'failed' entry is removed"""
    d = load(DONE, {}); done, failed = d.get("done", {}), d.get("failed", {}); have = releases()
    left = [f for f in scripts() if f not in done and "short-" + slug(f) not in have and failed.get(f, 0) < 2]
    return (left[0] if left else None), len(left)


def one(f, work):
    import blocky
    text = open(os.path.join(ROOT, "scripts", f)).read(); m = meta(text); name = slug(os.path.basename(f)); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    r = blocky.make(text, os.path.join(work, name), os.path.join(OUT, name + ".mp4"))
    good = 44 <= r["seconds"] <= 60; r["checks"].append(["Script length", good, f"{r['seconds']} seconds, wanted 45 to 60"]); r["ok"] &= good; words = r.pop("words"); shots = r.pop("shots")
    # 12 sample pictures: spread over the shots
    pics = sorted({shots[round(i * (len(shots) - 1) / 11)] for i in range(12)}); extra = [round(r["seconds"] * (i + .5) / 12, 2) for i in range(12)]
    while len(pics) < 12: pics = sorted(pics + [next(t for t in extra if t not in pics)])
    for i, t in enumerate(pics): subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", os.path.join(OUT, name + ".mp4"), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3", os.path.join(OUT, f"frame-{i + 1:02d}.jpg")], check=True)
    r.update(script=f, title=m.get("title") or r["title"], description=m.get("description", ""), tags=m.get("tags", ""), made=time.strftime("%Y-%m-%d"), frames_at=pics); save(os.path.join(OUT, "checks.json"), r)
    save(os.path.join(work, name + "-words.json"), words); return r


def notes(r):
    line = "\n".join(f"| {'✅' if ok else '❌'} | {n} | {d} |" for n, ok, d in r["checks"])
    return f"**Title**\n\n```\n{r['title']}\n```\n\n**Description**\n\n```\n{r['description']}\n```\n\n**Tags**\n\n```\n{r['tags']}\n```\n\n**Checks**\n\n| | Check | Result |\n|---|---|---|\n{line}\n\nLength: {r['seconds']} seconds. Time to make: {r['times']['everything'] / 60:.1f} minutes.\n"


def main():
    mode = sys.argv[1]; work = os.path.join(ROOT, "work"); os.makedirs(work, exist_ok=True); res = {"status": "", "left": 0}
    if mode == "test": f = next(x for x in scripts() + ["../tests/" + y for y in scripts("tests")] + ["../extra/" + y for y in scripts("extra")] if sys.argv[2].lower() in (os.path.basename(x)[:2], slug(os.path.basename(x))))
    else:
        f, n = pick(); res["left"] = n
        if not f: save(os.path.join(ROOT, "result.json"), {**res, "status": "empty"}); return print("no unused script is left")
    print("script:", f, flush=True); err = ""; save(os.path.join(ROOT, "result.json"), {**res, "status": "started", "script": f})
    for n in (1, 2):            # one retry
        try:
            r = one(f, work)
            if r["ok"]: break
            err = "\n".join(f"{a}: {c}" for a, ok, c in r["checks"] if not ok)
        except Exception as e: traceback.print_exc(); err = f"{type(e).__name__}: {str(e)[-900:]}"
        print(f"try {n} failed: {err}", flush=True)
    else:
        fix = next((b for a, b in FIXES if re.search(a, err, re.I)), "Ask Claude to read the log of this run and the script.")
        save(os.path.join(ROOT, "result.json"), {**res, "status": "failed", "script": f, "error": err, "fix": fix}); sys.exit(1)
    open(os.path.join(OUT, "notes.md"), "w").write(notes(r)); print(notes(r))
    save(os.path.join(ROOT, "result.json"), {**res, "status": "made", "script": f, "tag": "short-" + slug(os.path.basename(f)), "title": r["title"], "seconds": r["seconds"], "minutes": round(r["times"]["everything"] / 60, 1)})


if __name__ == "__main__": main()
