"""Small helpers shared by the other files."""
import json, os, shutil, subprocess, sys, time, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "tmp"), exist_ok=True)


def key(*a): return "%08x" % zlib.crc32(json.dumps(a, sort_keys=True).encode())
def load(f, d=None):
    try: return json.load(open(f))
    except (OSError, ValueError): return d
def save(f, x):
    t = f"{f}.{os.getpid()}.tmp"
    with open(t, "w") as h: json.dump(x, h, indent=1, ensure_ascii=False)
    os.replace(t, f)


def run(cmd, **k):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **k)
    if r.returncode: raise RuntimeError(f"{os.path.basename(str(cmd[0]))} failed: {(r.stderr or r.stdout)[-900:]}")
    return r.stdout


class Job:
    """One folder per video. Every finished step leaves a file there, so a second try goes on where the first one stopped."""
    def __init__(s, folder): s.dir = os.path.abspath(folder); os.makedirs(s.dir, exist_ok=True); s.d = {"times": {}}
    def path(s, *a):
        p = os.path.join(s.dir, *a); os.makedirs(os.path.dirname(p), exist_ok=True); return p
    def log(s, *a):
        line = time.strftime("%H:%M:%S ") + " ".join(map(str, a)); print(line, flush=True)
        with open(s.path("log.txt"), "a") as h: h.write(line + "\n")
    def timed(s, name, t0): s.d["times"][name] = round(time.time() - t0, 1); s.log(f"{name}: {s.d['times'][name]} seconds")


def concat(parts, audio, out, total):
    lst = out + ".list.txt"
    with open(lst, "w") as h: h.write("".join(f"file '{p}'\n" for p in parts))
    tmp = out + ".part.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.4f}", "-movflags", "+faststart", tmp])
    os.replace(tmp, out); os.remove(lst)
