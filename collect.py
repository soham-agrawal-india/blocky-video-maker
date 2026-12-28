"""After "Make many Shorts": puts all finished Shorts of one batch in one Release.   python collect.py TAG "Title" """
import json, os, sys
from make import ROOT, load, slug, scripts
from publish import issue, sh
TAG, TITLE = sys.argv[1:3]; IN = os.path.join(ROOT, "in"); text, files, missing = [], [], []
for f in scripts("extra"):
    n = slug(f); d = os.path.join(IN, "files-" + n); c = load(os.path.join(d, "out", "checks.json"), None)
    if not c or not c.get("ok"): missing.append(n); continue
    os.replace(os.path.join(d, "out", "checks.json"), os.path.join(d, "out", n + "-checks.json"))
    files += [os.path.join(d, "out", n + x) for x in (".mp4", ".srt", "-checks.json")]
    text.append(f"## {n}.mp4\n\n**Title:** {c['title']}\n\n**Description:** {c['description']}\n\n**Tags:** {c['tags']}\n\nLength: {c['seconds']} seconds. All checks passed.\n")
if files:
    open(os.path.join(ROOT, "many.md"), "w").write("\n".join(text))
    sh("gh", "release", "create", TAG, *files, "--target", "main", "--title", TITLE, "--notes-file", "many.md"); print(sh("gh", "release", "view", TAG, "--json", "url,assets", "--jq", '.url,(.assets|length)'))
if missing: issue("Some Shorts of a batch are missing", "Not made: " + ", ".join(missing) + "\n\n**Likely fix:** open the run in the Actions tab, read the red job, and ask Claude to repair that script in the `extra` folder. Then run it again with a new name."); print("missing:", missing)
