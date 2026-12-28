"""Music (composed in code, played with the GeneralUser GS instruments), sound effects (made in code) and the final mix."""
import json, os, random, subprocess, wave, zlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
FONT, SYNTH = os.path.join(ROOT, "vendor/sfx/GeneralUser-GS.sf2"), os.path.join(ROOT, "bin/sfsynth")
rng = lambda s: np.random.default_rng(zlib.crc32(str(s).encode()))
T = lambda d: np.arange(int(d * SR)) / SR


def filt(x, lo=None, hi=None, order=2):
    if lo and hi: s = butter(order, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(order, lo, "high", fs=SR, output="sos")
    else: s = butter(order, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x)


def noise(d, seed=0): return rng(seed).normal(0, .3, int(d * SR))
def dec(d, k): return np.exp(-T(d) * k)
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def norm(x, p=.8): return x / max(1e-6, np.abs(x).max()) * p
def slow(n, rate, seed): k = max(2, int(n / SR * rate) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng(seed).random(k))


def fx(name, d=None, seed=0):
    """one sound effect as mono samples; loops (rain, wind, ...) take a length"""
    n = name.lower().replace(" ", "_"); g = lambda *a: any(x in n for x in a); s = f"{n}{seed}"
    if n.startswith("rain"): x = filt(noise(d or 6, s), 900, 9000) * .5 + filt(noise(d or 6, s + "b"), 200, 700) * .25; return norm(x, .35)
    if g("sandstorm", "storm") and not g("thunder"): q = d or 6; x = filt(noise(q, s), 250, 2600); return norm(x * (.45 + .75 * slow(len(x), 1.3, s)), .6)
    if g("wind"): q = d or 6; x = filt(noise(q, s), 180, 900); return norm(x * (.25 + slow(len(x), .8, s)), .45)
    if g("waves", "sea", "ocean"): q = d or 6; x = filt(noise(q, s), 120, 2200); return norm(x * (.2 + .8 * np.sin(np.pi * T(q) / 4.5)[:len(x)] ** 2), .4)
    if g("fire", "crackl"):
        q = d or 6; x = filt(noise(q, s), 100, 600) * .3; r = rng(s)
        for _ in range(int(q * 14)): i = r.integers(0, len(x) - 900); x[i:i + 700] += filt(r.normal(0, 1, 700), 1500, 9000) * np.exp(-np.arange(700) / 90) * r.random() * 1.4
        return norm(x, .4)
    if g("cricket", "night"): q = d or 6; t = T(q); return .05 * np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * .9 * t) > .1) + .03 * np.sin(2 * np.pi * 5100 * t) * (np.sin(2 * np.pi * 33 * t) > 0) * (np.sin(2 * np.pi * .63 * t + 1) > .3)
    if g("bird"):
        q = d or 5; x = np.zeros(int(q * SR)); r = rng(s)
        for _ in range(int(q * 1.6)): L = .06 + .1 * r.random(); f = 2600 + 1900 * r.random(); y = sweep(np.linspace(f, f * (1 + .4 * (r.random() - .3)), int(L * SR))) * np.hanning(int(L * SR)); i = r.integers(0, len(x) - len(y)); x[i:i + len(y)] += y * .12
        return x
    if g("train", "engine", "rumble", "machine"): q = d or 5; t = T(q); x = filt(noise(q, s), 30, 220) + .3 * np.sin(2 * np.pi * 47 * t) * (.6 + .4 * np.sin(2 * np.pi * 6.5 * t)); return norm(x, .45)
    if g("hum", "roomtone"): q = d or 5; return norm(filt(noise(q, s), 60, 300) + .15 * np.sin(2 * np.pi * 100 * T(q)), .12)
    if g("crowd"): q = d or 4; x = sum(filt(noise(q, s + str(i)), f, f * 1.6) * (.3 + slow(int(q * SR), 5, s + str(i))) for i, f in enumerate((260, 420, 700, 1100))); return norm(x, .35)
    if g("step_soft", "step_snow", "snow_step"): x = filt(noise(.16, s), 350, 3200) * dec(.16, 30); return norm(x, .35)
    if g("step", "foot"): r = rng(s); x = filt(noise(.12, s), 90, 900 + 300 * r.random()) * dec(.12, 48) + np.sin(2 * np.pi * 95 * T(.12)) * dec(.12, 55) * .4; return norm(x, .5)
    if g("whoosh", "swish"): q = .42; t = T(q); x = filt(noise(q, s), 500, 5000) * np.sin(np.pi * t / q) ** 2.4; return norm(x, .55)
    if g("riser"): q = d or 1.8; t = T(q); return norm((filt(noise(q, s), 600, 8000) * .5 + sweep(np.geomspace(110, 880, len(t))) * .35) * (t / q) ** 2.2, .6)
    if g("sting_small"): t = T(.7); return norm(sum(np.sin(2 * np.pi * f * t) for f in (622, 659, 932)) * dec(.7, 7), .38)
    if g("cheer"): return norm(np.concatenate([np.sin(2 * np.pi * f * T(.11)) * dec(.11, 9) for f in (523, 659, 784)] + [sum(np.sin(2 * np.pi * f * T(.7)) for f in (523, 659, 784, 1046)) * .5 * dec(.7, 4)]), .5)
    if g("sting"): t = T(1.6); x = sum(np.sin(2 * np.pi * f * t + 2.2 * np.sin(2 * np.pi * 5.5 * t)) for f in (147, 208, 294, 415, 440)) * dec(1.6, 2.6) + filt(noise(1.6, s), 60, 400) * dec(1.6, 5) * 3; return norm(np.tanh(x * .6), .6)
    if g("thunder"): x = filt(noise(2.6, s), 28, 380) * (dec(2.6, 1.7) * (.4 + slow(int(2.6 * SR), 9, s))); x[:2600] += filt(noise(2600 / SR, s), 900, 7000) * .7 * np.linspace(1, 0, 2600); return norm(np.tanh(x * 3), .8)
    if g("explosion", "boom", "impact"): t = T(1.8); x = sweep(np.maximum(32, 95 * np.exp(-t * 4))) * dec(1.8, 2.6) + filt(noise(1.8, s), 40, 900) * dec(1.8, 5) * 1.6; return norm(np.tanh(x * 1.8), .85)
    if g("gunshot", "crack", "snap"): x = filt(noise(.5, s), 300, 9000) * dec(.5, 26) + sweep(np.maximum(50, 190 * np.exp(-T(.5) * 16))) * dec(.5, 11); return norm(np.tanh(x * 3), .85)
    if g("rock", "rubble", "crumble", "gravel"):
        q = d or 1.6; x = np.zeros(int(q * SR)); r = rng(s)
        for i in range(int(46 * q)): p = int(r.beta(1.2, 2.6) * (len(x) - 3000)); L = r.integers(500, 2800); x[p:p + L] += filt(r.normal(0, 1, L), 120, 700 + 2300 * r.random()) * np.exp(-np.arange(L) / (L / 5)) * r.random()
        return norm(x, .65)
    if g("rail", "singing", "whine"): q = d or 3.5; t = T(q); f = np.linspace(640, 1050, len(t)) * (1 + .006 * np.sin(2 * np.pi * 6 * t)); return norm((sweep(f) + .5 * sweep(f * 2.76) + .3 * sweep(f * 5.4)) * np.sin(np.pi * t / q) ** .7, .22)
    if g("metal", "clang"): t = T(1.3); return norm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((310, 4), (742, 5), (1190, 6), (1933, 8), (2810, 11))) + filt(noise(1.3, s), 2000, 9000) * dec(1.3, 40), .5)
    if g("rope", "creak"):
        q = .8; t = T(q); f = 105 + 75 * np.sin(np.pi * t / q) + 14 * slow(len(t), 13, s); x = np.sign(sweep(f)) * .5; return norm(filt(x, 350, 2600) * np.sin(np.pi * t / q) ** .6 * (.4 + slow(len(t), 26, s)), .34)
    if g("door"): x = filt(noise(.5, s), 50, 700) * dec(.5, 16) * 3 + np.sin(2 * np.pi * 72 * T(.5)) * dec(.5, 13); return norm(np.tanh(x), .75)
    if g("knock"):
        x = np.zeros(int(.8 * SR))
        for i in range(3): y = (filt(noise(.12, s + str(i)), 180, 1500) * 2 + np.sin(2 * np.pi * 210 * T(.12))) * dec(.12, 42); p = int((.0 + i * .2) * SR); x[p:p + len(y)] += y
        return norm(x, .7)
    if g("thud", "fall", "drop"): return norm((np.sin(2 * np.pi * 68 * T(.4)) + filt(noise(.4, s), 60, 500) * 2) * dec(.4, 15), .75)
    if g("punch", "hit"): return norm(np.tanh((filt(noise(.25, s), 100, 2500) * 3 + np.sin(2 * np.pi * 95 * T(.25))) * dec(.25, 24)), .75)
    if g("poof"): return norm(filt(noise(.6, s), 200, 3500) * dec(.6, 8) * np.minimum(1, T(.6) / .02), .5)
    if g("pop"): t = T(.09); return norm(sweep(np.geomspace(420, 1150, len(t))) * np.sin(np.pi * t / .09), .45)
    if g("boing"): t = T(.45); return norm(sweep(230 + 170 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5) + 240 * t) * dec(.45, 6), .4)
    if g("squeak"): t = T(.16); return norm(sweep(np.linspace(900, 1350, len(t))) * np.sin(np.pi * t / .16), .2)
    if g("elevator", "ding", "bell"): t = T(1.6); f = 880 if g("ding", "elev") else 660; return norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for a, m, k in ((1, 1, 3), (.5, 2.76, 5), (.25, 5.4, 9))), .5)
    if g("clock", "tick"): q = d or 3; x = np.zeros(int(q * SR)); y = filt(noise(.03, s), 1500, 6000) * dec(.03, 170); [x.__setitem__(slice(int(i * .5 * SR), int(i * .5 * SR) + len(y)), y * (1 if i % 2 else .7)) for i in range(int(q * 2 - .1))]; return norm(x, .35)
    if g("heart"): x = np.zeros(int((d or 3) * SR)); y = np.sin(2 * np.pi * 52 * T(.18)) * dec(.18, 18); [x.__setitem__(slice(int(p * SR), int(p * SR) + len(y)), y) for b in np.arange(0, (d or 3) - .6, .85) for p in (b, b + .24)]; return norm(x, .8)
    if g("phone", "ring"): t = T(1.4); return norm((np.sin(2 * np.pi * 1150 * t) + np.sin(2 * np.pi * 1420 * t)) * (np.sin(2 * np.pi * 11 * t) > 0) * (t < 1.0), .3)
    if g("beep", "alarm"): t = T(.7); return norm(np.sin(2 * np.pi * 980 * t) * (np.sin(2 * np.pi * 3 * t) > 0), .3)
    if g("glass", "shatter"): r = rng(s); t = T(1.0); return norm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (6 + 16 * r.random())) for f in r.uniform(2300, 8500, 24)) + filt(noise(1, s), 3000, 12000) * dec(1, 22) * 9, .5)
    if g("magic", "sparkle", "chime"): r = rng(s); x = np.zeros(int(1.4 * SR)); [x.__setitem__(slice(p, p + int(.5 * SR)), x[p:p + int(.5 * SR)] + np.sin(2 * np.pi * f * T(.5)) * dec(.5, 9)) for p, f in ((int(i * .07 * SR), 1046 * 2 ** (k / 12)) for i, k in enumerate((0, 4, 7, 12, 16, 19, 24)))]; return norm(x, .35)
    if g("buzz", "electric", "zap"): q = 1.0; t = T(q); return norm(filt(np.sign(np.sin(2 * np.pi * 100 * t)), 300, 4000) * (slow(len(t), 24, s) > .45), .22)
    if g("click", "switch"): x = filt(noise(.05, s), 900, 7000) * dec(.05, 150); return norm(x, .5)
    if g("clap"): x = np.zeros(int(1.5 * SR)); y = filt(noise(.06, s), 700, 5000) * dec(.06, 65); [x.__setitem__(slice(int(i * .31 * SR), int(i * .31 * SR) + len(y)), y) for i in range(4)]; return norm(x, .5)
    if g("whistle"): t = T(1.3); return norm(sweep(1750 + 300 * np.minimum(1, t * 5) + 25 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / 1.3) ** .3, .35)
    if g("laser", "power"): t = T(.6); return norm(sweep(np.geomspace(1600, 180, len(t))) * dec(.6, 5), .4)
    if g("laugh", "giggle"): x = np.concatenate([sweep(np.linspace(f, f * .8, int(.1 * SR))) * np.hanning(int(.1 * SR)) for f in (820, 900, 860, 940, 880, 760)]); return norm(x, .3)
    print("  no sound called", name); return np.zeros(10)


# ---------- music ----------
MOODS = {  # tempo, root note, scale, chords (scale steps), instruments: pad, bass, plucked, tune, second colour; drums 0-3
 "spooky": (96, 50, [0, 2, 3, 5, 7, 8, 11], [0, 5, 3, 4], 48, 43, 45, 70, 8, 1), "funny": (118, 53, [0, 2, 4, 5, 7, 9, 11], [0, 4, 1, 4], 45, 32, 45, 71, 13, 2),
 "tense": (108, 48, [0, 1, 3, 5, 7, 8, 10], [0, 0, 1, 0], 44, 43, 45, 60, 14, 2), "epic": (100, 50, [0, 2, 3, 5, 7, 8, 10], [0, 5, 2, 6], 48, 43, 46, 60, 61, 3),
 "sad": (68, 57, [0, 2, 3, 5, 7, 8, 10], [0, 5, 2, 6], 48, 42, 0, 68, 46, 0), "warm": (78, 55, [0, 2, 4, 5, 7, 9, 11], [0, 4, 5, 3], 48, 42, 46, 73, 0, 0),
 "action": (140, 50, [0, 2, 3, 5, 7, 8, 10], [0, 5, 6, 4], 48, 43, 48, 61, 60, 3), "mystery": (84, 52, [0, 2, 3, 5, 7, 8, 11], [0, 3, 5, 4], 89, 43, 46, 11, 8, 0), "happy": (122, 55, [0, 2, 4, 5, 7, 9, 11], [0, 3, 4, 0], 48, 32, 24, 75, 13, 2),
 "calm": (72, 53, [0, 2, 4, 7, 9], [0, 2, 1, 3], 89, 42, 46, 73, 11, 0)}
ALIAS = {"scary": "spooky", "horror": "spooky", "creepy": "spooky", "comedy": "funny", "silly": "funny", "adventure": "epic", "heroic": "epic", "dramatic": "epic", "romantic": "warm", "hope": "warm", "chase": "action", "fight": "action", "quiet": "calm", "wonder": "mystery", "night": "mystery"}


def mood(m): m = (m or "spooky").lower().strip(); return m if m in MOODS else ALIAS.get(m, next((v for k, v in {**ALIAS, **{x: x for x in MOODS}}.items() if k in m), "mystery"))


def compose(m, dur, seed):
    bpm, root, scale, prog, pad, bass, pluck, tune, col, drums = MOODS[mood(m)]; r = random.Random(f"{m}{seed}"); b = 60 / bpm; ev = []
    note = lambda k, o=0: root + 12 * o + 12 * (k // len(scale)) + scale[k % len(scale)]
    for c, p in enumerate((pad, bass, pluck, tune, col)): ev.append((0, f"p {c} {p} 0")); ev.append((0, f"v {c} {[.55, .75, .62, .6, .42][c]} {[.5, .5, .32, .62, .72][c]}"))
    ev.append((0, "p 9 0 128")); ev.append((0, "v 9 .55 .5"))
    def on(t, c, k, L, v): ev.append((max(0, t), f"n {c} {k} {v:.2f}")); ev.append((min(dur, t + L), f"f {c} {k} 0"))
    motif = [(r.choice([0, 1, 2, 3, 4, 5, 7]), x) for x in r.choice([[0, 1, 1.5, 2, 3], [0, .5, 1, 2.5, 3], [0, 1.5, 2, 3], [0, .75, 1.5, 2, 3, 3.5]])]
    bar, t = 0, 0.0
    while t < dur:
        ch = prog[bar % len(prog)]; tri = [ch, ch + 2, ch + 4]; build = min(1, .55 + .45 * bar / 6); phase = (bar // 4) % 3
        for i, k in enumerate(tri): on(t, 0, note(k, 0 if i else 0), 4 * b * .98, (.34 + .1 * build))
        if m in ("sad", "warm", "epic", "calm", "mystery"): on(t, 0, note(ch + 7, 0), 4 * b, .28)
        if mood(m) in ("action", "tense", "epic") and drums:
            for q in range(8): on(t + q * b / 2, 1, note(ch, -1), b * .36, .62 if q % 4 == 0 else .44)
        elif mood(m) in ("funny", "spooky", "happy"): on(t, 1, note(ch, -1), b * .5, .62); on(t + 2 * b, 1, note(ch + 4, -2), b * .5, .55)
        else: on(t, 1, note(ch, -1), 3.8 * b, .5)
        if bar >= 1 or mood(m) in ("funny", "action"):
            pat = {"funny": [1, 1.5, 3, 3.5], "happy": [1, 1.5, 3, 3.5], "spooky": [.5, 1, 1.5, 2.5, 3, 3.5], "action": [i / 4 for i in range(16)], "tense": [i / 2 for i in range(8)]}.get(mood(m), [i / 2 for i in range(8)])
            for i, q in enumerate(pat): on(t + q * b, 2, note(tri[i % 3] + (7 if i % 4 == 3 else 0), 1 if mood(m) != "action" else 0), b * .42, .4 + .1 * (i % 2 == 0))
        if bar % 4 in (2, 3) and phase != 2 or mood(m) in ("funny", "happy") and bar % 2:
            for k, q in motif:
                if r.random() < .88: on(t + q * b, 3, note(ch + k, 1), b * r.choice([.45, .9, .9]), .5)
        if bar % 2 == 1:
            for i in range(3): on(t + (2 + i * .5) * b, 4, note(tri[i] + 7, 1), b * .9, .3)
        if drums >= 1 and bar % 2 == 0: on(t, 9, 41 if drums != 2 else 36, .3, .4)
        if drums >= 2:
            for q in (0, 2): on(t + q * b, 9, 36, .2, .55)
            for q in (1, 3): on(t + q * b, 9, 37 if mood(m) != "tense" else 42, .2, .36)
            if mood(m) in ("funny", "happy"): [on(t + (q + .5) * b, 9, 70, .1, .3) for q in range(4)]
        if drums == 3:
            for q in (0, .75, 1.5, 2, 3, 3.5): on(t + q * b, 9, 41 if q % 1 else 43, .3, .55 * build)
            if bar % 4 == 0: on(t, 9, 49, 1, .4)
        t += 4 * b; bar += 1
    f = os.path.join(ROOT, "tmp", f"mus_{os.getpid()}_{zlib.crc32(str((m, dur, seed)).encode()):08x}")
    with open(f + ".txt", "w") as h: h.write("\n".join(f"{t:.4f} {e}" for t, e in sorted(ev, key=lambda e: (e[0], "pvfn".index(e[1][0])))) + "\n")
    subprocess.run([SYNTH, FONT, f + ".txt", f + ".f32", f"{dur + 1.5:.2f}"], check=True, capture_output=True)
    x = np.fromfile(f + ".f32", dtype=np.float32).reshape(-1, 2).astype(np.float64); os.remove(f + ".txt"); os.remove(f + ".f32")
    rms = np.sqrt((x ** 2).mean()) or 1; return np.tanh(x / rms * .11)


AMBIENT = {"street": "wind", "park": "birds", "forest": "crickets", "rooftop": "wind", "beach": "waves", "cave": "wind", "space": "hum", "elevator": "hum", "office": "hum", "shop": "hum", "corridor": "hum", "diner": "hum"}


def read_wav(f):
    with wave.open(f) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768; sr = w.getframerate()
    return x if sr == SR else np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)


def mix(tl, out):
    """timeline {dur, voice:[[t,wav]], sfx:[[t,name,vol]], scenes, music, beds:[[t0,t1,name,vol]]} -> loud, clean stereo wav"""
    N = int((tl["dur"]) * SR); v = np.zeros(N); e = np.zeros((N, 2)); mus = np.zeros((N, 2)); bed = np.zeros(N)
    def put(dst, x, t, vol=1.0):
        i = int(t * SR); x = x[:max(0, N - i)]
        if len(x) and i >= 0: dst[i:i + len(x)] += (x * vol if dst.ndim == x.ndim else (x * vol)[:, None])
    for t, f in tl["voice"]: put(v, read_wav(f), t)
    v = filt(v, 75); ir = rng("room").normal(0, 1, int(.5 * SR)) * dec(.5, 13); ir[:int(.008 * SR)] = 0; wet = fftconvolve(v, filt(ir, 300, 5000))[:N]; v = v + wet * (.07 * np.sqrt((v ** 2).mean()) / max(1e-9, np.sqrt((wet ** 2).mean())) ** 1) * 1.6
    for k, (t, name, vol) in enumerate(tl["sfx"]): put(e, fx(name, seed=k % 7), t, vol * .62)
    parts = []
    for s in tl["scenes"]:
        cuts = [[s["t0"], s.get("mood") or tl["music"] or "spooky"]] + [list(x) for x in s.get("moods", [])] + [[s["t1"], None]]
        parts += [[a[0], b[0], a[1]] for a, b in zip(cuts, cuts[1:]) if b[0] - a[0] > .05]
        b = next((x for k, x in AMBIENT.items() if k in s.get("place", "").lower()), None)
        if b == "birds" and "night" in s.get("time", ""): b = "crickets"
        if b: x = fx(b, d=s["t1"] - s["t0"]); n = min(len(x), int(.2 * SR)); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); put(bed, x, s["t0"], .3)
        for f in s.get("fx", []):
            if f["name"] in ("rain",): put(bed, fx("rain", d=min(f["t1"], s["t1"]) - f["t0"]), f["t0"], .55)
    for a, b, n, vol in tl.get("beds", []): x = fx(n, d=b - a); q = min(len(x) // 2, int(.35 * SR)); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); put(bed, x, a, vol)
    merged = []
    for a, b, m in parts:
        if merged and mood(merged[-1][2]) == mood(m): merged[-1][1] = b
        else: merged.append([a, b, m])
    for i, (a, b, m) in enumerate(merged):
        if m == "none": continue
        x = compose(m, b - a + .4, tl["title"] + str(i)); n = int((b - a + .4) * SR); x = x[:n].copy(); q = int(.4 * SR); x[-q:] *= np.linspace(1, 0, q)[:, None]
        if i: x[:q // 2] *= np.linspace(0, 1, q // 2)[:, None]
        put(mus, x, a)
    # music steps back while someone talks
    k = int(.02 * SR); envl = np.sqrt(np.convolve(v[::48] ** 2, np.ones(k // 48 * 8) / (k // 48 * 8), "same")); lv = np.clip(envl / .05, 0, 1); a = .0; g = np.empty_like(lv)
    for i, x in enumerate(lv): a += (x - a) * (.05 if x > a else .0035); g[i] = a
    duck = np.interp(np.arange(N), np.arange(len(g)) * 48, g); mg = (1 - .66 * duck) * tl.get("music_level", .8)
    y = v[:, None] * 1.0 + e * .8 + mus * mg[:, None] + bed[:, None]; q = int(min(.6, tl["dur"] / 4) * SR); y[-q:] *= np.linspace(1, 0, q)[:, None] ** .7
    y = np.tanh(y * 1.15) * .8; tmp = out + ".raw.wav"
    with wave.open(tmp, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.7:level=disabled:attack=3:release=60", "-ar", "48000", "-t", f"{tl['dur']:.4f}", out], capture_output=True, text=True); os.remove(tmp)
    if r.returncode: raise RuntimeError(r.stderr[-500:])


if __name__ == "__main__":
    import sys
    os.makedirs(os.path.join(ROOT, "tests/snd"), exist_ok=True)
    for m in sys.argv[1:]:
        x = compose(m, 12, 1); print(m, x.shape, "rms %.3f peak %.2f" % (np.sqrt((x ** 2).mean()), np.abs(x).max()))
