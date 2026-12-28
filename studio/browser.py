"""Renders a scene in a headless browser with its own empty profile and returns the finished file.
The browser draws in software (no graphics card needed) and hands over raw pictures; ffmpeg turns them into H.264."""
import glob, http.server, json, mimetypes, os, shutil, subprocess, tempfile, threading, time, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or "google-chrome"
ANGLE = os.environ.get("ANGLE", "swiftshader")


class Hung(RuntimeError): pass


def render(page, job, out, timeout=3600, progress=None, log=print, extra=()):
    """a browser that hangs or dies is started again, up to three times"""
    for n in range(3):
        try: return _render(page, job, out, timeout, progress, log, extra)
        except Hung as e:
            log(f"  browser: {e}, starting it again"); time.sleep(2)
            if n == 2: raise


def _sweep():
    """browsers left behind by a crash of this program (only those: own note, own profile folder, no parent any more)"""
    for f in glob.glob(os.path.join(ROOT, "tmp", "browser-*")):
        pid = f.rsplit("-", 1)[1]; prof = open(f).read(); r = subprocess.run(["ps", "-o", "ppid=,command=", "-p", pid], capture_output=True, text=True).stdout.strip()
        if r and not (r.split()[0] == "1" and prof in r): continue
        if r:
            try: os.kill(int(pid), 9)
            except OSError: pass
        if os.path.basename(prof).startswith("studio-browser-"): shutil.rmtree(prof, ignore_errors=True)
        os.remove(f)


def _render(page, job, out, timeout, progress, log, extra):
    """page: file in web/, job: JSON the page can fetch at /job.json, out: file to write.
    Files are served from the project (/...) and, by absolute path, from /abs/... when listed in job['files_root']."""
    os.makedirs(os.path.join(ROOT, "tmp"), exist_ok=True); _sweep(); roots = [os.path.realpath(r) for r in [ROOT] + job.get("files_root", [])]
    state = {"done": None, "error": None, "beat": time.time(), "ff": None}
    body = json.dumps(job).encode()

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def send(self, code, data=b"", kind="text/plain"):
            self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(data)

        def do_GET(self):
            state["beat"] = time.time()
            path = urllib.parse.unquote(self.path.split("?")[0])
            if path == "/job.json": return self.send(200, body, "application/json")
            f = path[4:] if path.startswith("/abs/") else os.path.join(ROOT, path.lstrip("/"))
            f = os.path.realpath(f)
            if not any(f == r or f.startswith(r + os.sep) for r in roots) or not os.path.isfile(f): return self.send(404)
            kind = "text/javascript" if f.endswith((".js", ".mjs")) else mimetypes.guess_type(f)[0] or "application/octet-stream"
            self.send(200, open(f, "rb").read(), kind)

        def do_POST(self):
            q = urllib.parse.urlparse(self.path); n = int(self.headers.get("Content-Length", 0)); state["beat"] = time.time()
            data = self.rfile.read(n)
            if q.path == "/frame":
                if state["ff"] is None: state["ff"] = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{job['w']}x{job['h']}", "-r", str(job["fps"]), "-i", "-",
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", str(2 * job["fps"]), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-f", "mp4", out + ".part"], stdin=subprocess.PIPE)
                state["ff"].stdin.write(data)
            elif q.path == "/framesdone":
                state["ff"].stdin.close()
                if state["ff"].wait(): state["error"] = "ffmpeg could not write the video"
            elif q.path == "/file":     # extra stills: only a bare name, next to the output
                name = os.path.basename(urllib.parse.parse_qs(q.query)["name"][0])
                with open(os.path.join(os.path.dirname(out), name), "wb") as f: f.write(data)
            elif q.path == "/progress":
                try:
                    if progress: progress(json.loads(data))
                except Exception as e: state["halt"] = e       # Stop was pressed: this is only a helper thread, so hand it to the loop below
            elif q.path == "/error": state["error"] = data.decode()[:4000]
            elif q.path == "/log": log("  browser:", data.decode()[:1500])
            elif q.path == "/done": state["done"] = json.loads(data or b"{}")
            self.send(200)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    prof = tempfile.mkdtemp(prefix="studio-browser-")
    p = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={prof}", "--no-first-run", "--no-default-browser-check", f"--use-angle={ANGLE}", "--enable-unsafe-swiftshader", "--no-sandbox", "--disable-dev-shm-usage",
                          "--enable-gpu", "--ignore-gpu-blocklist", "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
                          "--disable-extensions", "--disable-sync", "--disable-component-update", "--disable-background-networking", "--mute-audio",
                          "--password-store=basic", "--use-mock-keychain", *extra, f"http://127.0.0.1:{srv.server_port}/web/{page}"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    mine = os.path.join(ROOT, "tmp", f"browser-{p.pid}"); open(mine, "w").write(prof); t0 = time.time()
    try:
        while state["done"] is None and state["error"] is None:
            time.sleep(0.05)
            if state.get("halt"): break
            if p.poll() is not None: raise Hung(f"browser stopped early (code {p.returncode})")
            if time.time() - state["beat"] > 300: raise Hung("no sign of life for 5 minutes")
            if time.time() - t0 > timeout: raise RuntimeError("render took too long")
        if state.get("halt"): raise state["halt"]
        if state["error"]: raise RuntimeError("render page: " + state["error"])
        if os.path.exists(out + ".part"): os.replace(out + ".part", out)
        return state["done"]
    finally:
        if state["ff"] and state["ff"].poll() is None: state["ff"].kill()
        p.terminate()
        try: p.wait(10)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
        if os.path.exists(mine): os.remove(mine)
        srv.shutdown(); srv.server_close(); shutil.rmtree(prof, ignore_errors=True)
