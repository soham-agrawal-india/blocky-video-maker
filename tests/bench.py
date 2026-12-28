"""How long does one picture take, and does the voice match? Used while building."""
import json, os, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/studio")
import browser, script, sound, subs
from common import *
D = R + "/work/bench"; os.makedirs(D + "/voice", exist_ok=True); sc = script.parse(open(R + "/tests/01-bless-you.txt").read()); L = script.voice_lines(sc, D + "/voice"); save(D + "/lines.json", L)
t = time.time(); print(run([sys.executable, R + "/studio/voice_worker.py", D + "/lines.json"])[-900:]); print("voices", round(time.time() - t, 1), flush=True)
tl = script.direct(sc, 30, True); save(D + "/timeline.json", tl); caps = subs.cues(tl["words"], "short"); subs.srt(tl["words"], D + "/x.srt"); t = time.time(); sound.mix(tl, D + "/mix.wav"); print("sound", round(time.time() - t, 1), flush=True)
s = tl["scenes"][1]; a = s["t0"] + 6
for ang, S, n in (("swiftshader", 4, 2), ("swiftshader", 4, 8), ("swiftshader", 0, 8), ("gl-egl", 4, 8), ("vulkan", 4, 8)):
    browser.ANGLE = ang; t = time.time()
    try: r = browser.render("blocky.html", {"w": 1080, "h": 1920, "fps": 30, "t0": a, "t1": a + n / 30, "kind": "short", "scene": s, "caps": caps, "samples": S}, f"{D}/{ang}{S}.mp4", timeout=200); print(ang, S, n, "pictures:", round(r["sec"] / n, 2), "s each, with start", round(time.time() - t, 1), flush=True)
    except Exception as e: print(ang, S, "failed", str(e)[:300], flush=True)
