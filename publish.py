"""After make.py: publishes the Release, writes down what is done, and opens an issue when something went wrong."""
import json, os, re, subprocess, sys, time
from make import DONE, OUT, ROOT, load, save, scripts
LOW = 6; RUN = f"{os.environ.get('GITHUB_SERVER_URL', '')}/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
TODAY = time.strftime("%Y-%m-%d"); PLANNED = os.environ.get("GITHUB_EVENT_NAME") == "schedule"


def sh(*a, tries=3):
    for n in range(tries):
        r = subprocess.run(a, capture_output=True, text=True, cwd=ROOT)
        if r.returncode == 0: return r.stdout
        print(" ".join(a[:3]), "failed:", r.stderr[-400:], flush=True); time.sleep(8 * (n + 1))
    raise RuntimeError(f"{' '.join(a[:3])}: {r.stderr[-400:]}")


def remember(change, message):
    """change done.json on the newest version of main; this commit also shows GitHub that the repo is alive, so the timetable is not paused"""
    sh("git", "config", "user.name", "github-actions[bot]"); sh("git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    for n in range(4):
        sh("git", "fetch", "-q", "origin", "main"); sh("git", "checkout", "-q", "-f", "-B", "main", "origin/main")
        d = load(DONE, {}); d.setdefault("done", {}); d.setdefault("failed", {}); d["last_run"] = time.strftime("%Y-%m-%d %H:%M")
        if PLANNED: d["last_planned"] = TODAY
        change(d); save(DONE, d); sh("git", "add", "done.json"); sh("git", "commit", "-q", "-m", message)
        if subprocess.run(["git", "push", "-q", "origin", "main"], cwd=ROOT).returncode == 0: return
        time.sleep(5 * (n + 1))
    raise RuntimeError("done.json could not be saved")


def issue(title, body):
    """one open issue for each kind of problem; the next time only a comment is added"""
    old = [x for x in json.loads(sh("gh", "issue", "list", "--state", "open", "--limit", "100", "--json", "number,title")) if x["title"] == title]
    if old: sh("gh", "issue", "comment", str(old[0]["number"]), "--body", body)
    else: sh("gh", "issue", "create", "--title", title, "--body", body)


def main():
    r = load(os.path.join(ROOT, "result.json"), {}); st = r.get("status"); f = r.get("script", ""); print(r)
    if st == "made":
        files = sorted(os.path.join(OUT, x) for x in os.listdir(OUT) if x != "notes.md"); have = subprocess.run(["gh", "release", "view", r["tag"]], capture_output=True, cwd=ROOT).returncode == 0
        if not have: sh("gh", "release", "create", r["tag"], *files, "--target", "main", "--title", r["title"], "--notes-file", os.path.join(OUT, "notes.md"))
        x = json.loads(sh("gh", "release", "view", r["tag"], "--json", "isDraft,assets,url"))
        if x["isDraft"] or len(x["assets"]) < len(files): sh("gh", "release", "upload", r["tag"], *files, "--clobber"); sh("gh", "release", "edit", r["tag"], "--draft=false")
        print("published:", x["url"])
        def change(d): d["done"][f] = {"release": r["tag"], "title": r["title"], "date": TODAY, "seconds": r["seconds"]}; d["failed"].pop(f, None)
        remember(change, f"Made: {r['title']}")
        d = load(DONE, {}); left = [s for s in scripts() if s not in d["done"] and d["failed"].get(s, 0) < 2]; print(len(left), "scripts left")
        if len(left) <= LOW: issue("Few scripts left", f"{len(left)} unused scripts are left. That is enough for about {len(left) / 2:.0f} weeks.\n\nHow to add more: see **Add new scripts** in FIX_FROM_SCHOOL.md.")
        return
    if st == "empty":
        remember(lambda d: None, "Nothing to make: no unused script is left")
        return issue("No scripts left", "There is no unused script, so no Short was made.\n\n**Likely fix:** add new scripts to the `scripts` folder. See **Add new scripts** in FIX_FROM_SCHOOL.md.")
    if st == "failed": err, fix = r["error"], r["fix"]
    elif st == "started": err, fix = "The run stopped in the middle of making the Short (too slow, out of memory, or cancelled).", "Press Run workflow again. If it repeats for the same script, ask Claude to make that script simpler."
    else: err, fix = "The tools could not be downloaded or installed, so no Short was started.", "Usually a short internet problem at GitHub. Press Run workflow again later. If it repeats, ask Claude to read the step 'Get the tools ready' in the log."
    n = [0]
    def change(d):
        if f in scripts(): d["failed"][f] = n[0] = d["failed"].get(f, 0) + 1
        if PLANNED: d["last_planned"] = ""          # the second chance later today may try again
    remember(change, f"Failed: {f or 'setup'}")
    more = "" if not f else "\n\nThis script failed in two runs, so it is skipped from now on. After repairing it, remove its line under `failed` in `done.json`." if n[0] >= 2 else "\n\nThe next run tries this script once more."
    issue(f"Short not made: {f}" if f else "Short not made: setup problem", f"**What went wrong**\n\n```\n{err}\n```\n\n**Likely fix**\n\n{fix}{more}\n\nLog: {RUN}"); sys.exit(1)


if __name__ == "__main__": main()
