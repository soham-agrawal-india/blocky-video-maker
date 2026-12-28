"""Automatic checks of a finished video. Returns [[name, ok, detail]]."""
import json, os, re, subprocess
from common import run


def probe(f): return json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f]))



def flat_parts(video, tall, least=.03):
    """moments when a bright picture has almost no detail: the camera is inside or right against something"""
    import numpy as np
    w, h = (54, 96) if tall else (96, 54)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=5,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)[:, 3:int(h * .52)].astype(np.int16)
    e = (np.abs(np.diff(a, axis=2)).max(3) > 14).mean((1, 2)); lit = a.mean((1, 2, 3)) > 40; out = []; n = 0
    for i, b in enumerate(list((e < least) & lit) + [False]):
        if b: n += 1
        else:
            if n >= 3: out.append(((i - n) / 5, n / 5))
            n = 0
    return out


def check(video, srt, total, W, H, fps, words=None, cues=None, black_ok=1.2, wide=()):
    # wide: moments of wide shots. They may show much empty sky, so only a picture with almost nothing in it is wrong there
    R = []; add = lambda n, ok, d="": R.append([n, bool(ok), str(d)])
    p = probe(video); v = next(s for s in p["streams"] if s["codec_type"] == "video"); a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    dv, da = float(v["duration"]), float(a["duration"]) if a else 0
    add("Picture size and speed", v["width"] == W and v["height"] == H and abs(eval(v["avg_frame_rate"]) - fps) < .05, f"{v['width']}x{v['height']} at {eval(v['avg_frame_rate']):.2f} pictures a second, {v['codec_name']}")
    add("Sound length matches picture", a and abs(dv - da) < .12 and abs(dv - total) < .2, f"picture {dv:.2f}s, sound {da:.2f}s, planned {total:.2f}s")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vf", "scale=270:-2,blackdetect=d=0.4:pix_th=0.06:pic_th=0.985,freezedetect=n=-62dB:d=1.2", "-af", "ebur128=peak=true,silencedetect=n=-50dB:d=2.5", "-f", "null", "-"], capture_output=True, text=True).stderr
    bl = [(float(x), float(y)) for x, y in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]; bad = [b for b in bl if b[1] - b[0] > black_ok and b[1] < dv - .1]
    add("No blank pictures", not bad, "none" if not bad else "blank at " + ", ".join(f"{x:.1f}-{y:.1f}s" for x, y in bad[:6]))
    fr = [(float(x), float(y)) for x, y in zip(re.findall(r"freeze_start: ([\d.]+)", r), re.findall(r"freeze_duration: ([\d.]+)", r))]
    add("No frozen pictures", not fr, "none" if not fr else "frozen at " + ", ".join(f"{x:.1f}s for {y:.1f}s" for x, y in fr[:6]))
    if W < H:
        inw = lambda f: any(a <= f[0] + f[1] / 2 <= b for a, b in wide); fl = [f for f in flat_parts(video, True) if not inw(f)] + [f for f in flat_parts(video, True, .006) if inw(f)]; add("Camera never blocked", not fl, "none" if not fl else "nearly empty picture at " + ", ".join(f"{x:.1f}s for {y:.1f}s" for x, y in fl[:6]))
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r); L = float(I[-1]) if I else -99
    add("Loudness for YouTube", -17.5 < L < -11.5 and (not pk or float(pk[-1]) <= 0), f"{L} LUFS, highest peak {pk[-1] if pk else '?'} dB")
    si = re.findall(r"silence_duration: ([\d.]+)", r); add("No long silence", not si, "none" if not si else f"{len(si)} silent parts, longest {max(map(float, si)):.1f}s")
    if srt:
        txt = open(srt, encoding="utf-8").read(); ts = [[int(x) for x in re.split("[:,]", q)] for q in re.findall(r"\d\d:\d\d:\d\d,\d{3}", txt)]; s = [q[0] * 3600 + q[1] * 60 + q[2] + q[3] / 1000 for q in ts]
        add("Caption file", len(s) > 1 and s == sorted(s) and s[-1] <= dv + .3, f"{len(s)//2} captions, last ends {s[-1] if s else 0:.1f}s")
        if words:
            n = lambda t: re.sub(r"[^a-z0-9]", "", t.lower()); want = "".join(n(w["w"]) for w in words); body = "\n".join(l for l in txt.splitlines() if l and not l.isdigit() and "-->" not in l); body = re.sub(r"^[A-Z][A-Z0-9 .'-]*: ", "", body, flags=re.M)
            add("Every spoken word is captioned", n(body) == want, f"{len(words)} words")
    if cues: add("Captions stay long enough to read", sum(c["e"] - c["s"] < .18 for c in cues) <= len(cues) * .06, f"{len(cues)} on screen, shortest {min(c['e'] - c['s'] for c in cues):.2f}s")
    with open(video, "rb") as f: head = f.read(400000)
    add("File ready for the web", os.path.getsize(video) > 200000 and b"moov" in head, f"{os.path.getsize(video)/1e6:.1f} MB")
    return R
