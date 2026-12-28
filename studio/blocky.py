"""A script becomes a finished 3D blocky Short."""
import json, os, shutil, sys, time
import checks, script, sound, subs
from browser import render
from common import *


def engine_key():
    d = os.path.join(ROOT, "web"); fs = [os.path.join(d, "blocky.js")] + sorted(os.path.join(d, "lib", f) for f in os.listdir(os.path.join(d, "lib")))
    return key([open(f).read() for f in fs])


def make(text, folder, out, W=1080, H=1920):
    """returns {title, seconds, checks, ok, times, shots, words}"""
    job = Job(folder); T0 = time.time(); sc = script.parse(text)
    lines = script.voice_lines(sc, job.path("voice", "x")[:-2]); save(job.path("lines.json"), lines); t0 = time.time()
    if any(not os.path.exists(j["out"]) for j in lines): job.log(run([sys.executable, os.path.join(ROOT, "studio/voice_worker.py"), job.path("lines.json")]).strip()[-1500:])
    job.timed("voices", t0); tl = script.direct(sc, 30, True); save(job.path("timeline.json"), tl); caps = subs.cues(tl["words"], "short")
    t0 = time.time(); wav = job.path("mix.wav"); sound.mix(tl, wav); job.timed("sound", t0)
    parts, ek, fps, todo = [], engine_key(), tl["fps"], []; t0 = time.time()
    for s in tl["scenes"]:
        n = max(1, round((s["t1"] - s["t0"]) / 14)); ed = [round(round((s["t0"] + (s["t1"] - s["t0"]) * i / n) * fps) / fps, 5) for i in range(n + 1)]
        cuts = [round(round(x["t0"] * fps) / fps, 5) for x in s["shots"]]       # a part starts where a shot starts
        ed = sorted({ed[0], ed[-1], *(min(cuts, key=lambda c: abs(c - e)) for e in ed[1:-1])}); ed = [e for e in ed if ed[0] <= e <= ed[-1]]
        for a, b in zip(ed, ed[1:]):
            c = [x for x in caps if x["e"] > a and x["s"] < b]; todo.append((job.path("parts", f"{key(s, a, b, c, ek, W, H)}.mp4"), s, a, b, c))
    for i, (f, s, a, b, c) in enumerate(todo):
        if not os.path.exists(f):
            r = render("blocky.html", {"w": W, "h": H, "fps": fps, "t0": a, "t1": b, "kind": "short", "scene": s, "caps": c}, f, log=job.log)
            job.log(f"part {i + 1} of {len(todo)}: {b - a:.1f} s of video, {r['frames']} pictures in {r['sec']:.0f} s")
        parts.append(f)
    job.timed("drawing", t0); concat(parts, wav, out, tl["dur"]); subs.srt(tl["words"], out[:-4] + ".srt")
    R = checks.check(out, out[:-4] + ".srt", tl["dur"], W, H, fps, tl["words"], caps, wide=[(x["t0"], x["t1"]) for s in tl["scenes"] for x in s["shots"] if x["type"] in ("wide", "two", "top")]); job.timed("everything", T0)
    for r in R: job.log(("PASS " if r[1] else "FAIL ") + r[0] + ": " + r[2])
    return {"title": tl["title"], "seconds": round(tl["dur"], 2), "ok": all(r[1] for r in R), "checks": R, "times": job.d["times"],
            "shots": [round(x["t0"] + min(x["t1"] - x["t0"], 3) * .55, 2) for s in tl["scenes"] for x in s["shots"]], "words": tl["words"]}
