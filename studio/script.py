"""Reads a script (or a plain story) and directs it: who stands where, what they do, which camera looks when.

  TITLE: Bless You            MODE: blocky            MUSIC: spooky
  CAST:
    Milo: kid boy, brown side hair, red top, yellow apron, badge MILO
  SCENE: toyshop, night
  Narrator: Milo took the night job.
  Milo (scared, point): What was that?
  [Milo walks to door]  [camera close Milo]  [sound knock]  [pause 1]  [light flicker]  [text RULE 3]
"""
import json, os, re, random, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = json.load(open(os.path.join(ROOT, "library/engine.json")))
PLACES, MOVES, STAY, PROPS = ENGINE["places"], ENGINE["moves"], set(ENGINE["stay"]), ENGINE["props"]
EMOTIONS = "neutral happy excited sad crying angry scared shocked worried confused smug evil sleepy disgusted embarrassed laughing calm suspicious proud dead love dreamy guilty furious hopeful bored panic mischief".split()
EMO_WORDS = {"afraid": "scared", "terrified": "scared", "nervous": "worried", "anxious": "worried", "surprised": "shocked", "mad": "angry", "cheerful": "happy",
             "smiling": "happy", "grinning": "smug", "cold": "suspicious", "tired": "sleepy", "gentle": "calm", "kind": "calm", "soft": "calm", "tears": "crying", "upset": "sad", "wicked": "evil",
             "joyful": "excited", "puzzled": "confused", "shy": "embarrassed", "serious": "suspicious", "whispering": "worried", "whisper": "worried", "shouting": "shocked", "relieved": "calm", "sneaky": "mischief", "in love": "love", "determined": "angry"}
VERBS = {"yawns": "yawn", "coughs": "cough", "scratches head": "headscratch", "taps foot": "tapfoot", "high fives": "highfive", "shakes hands": "handshake", "blows a kiss": "blowkiss", "stirs": "stir", "hammers": "hammer", "digs": "dig", "listens": "listen", "peeks": "peek", "backs away": "backaway", "dodges": "dodge", "counts": "countfingers", "waves": "wave", "points": "point", "nods": "nod", "jumps": "jump", "sits": "sit", "sit down": "sit", "sneezes": "sneeze", "shivers": "shiver", "laughs": "laugh", "cries": "cry", "falls": "fall",
         "faints": "faint", "trips": "trip", "cheers": "cheer", "dances": "dance", "knocks": "knock", "hides": "hide", "thinks": "think", "shrugs": "shrug", "claps": "clap", "bows": "bow", "screams": "scream",
         "gasps": "gasp", "reads": "read", "types": "type", "writes": "write", "eats": "eat", "drinks": "drink", "sweeps": "sweep", "sleeps": "sleep", "gets up": "getup", "stands up": "getup", "stretches": "stretch",
         "looks around": "lookaround", "looks up": "lookup", "looks down": "lookdown", "throws": "throw", "catches": "catch", "kicks": "kick", "punches": "punch", "pushes": "push", "pulls": "pull", "salutes": "salute",
         "spins": "spin", "floats": "float", "climbs": "climb", "swims": "swim", "crouches": "crouch", "kneels": "kneel", "sneaks": "sneak", "freezes": "freeze", "sighs": "sigh", "begs": "beg", "reaches": "reach",
         "facepalms": "facepalm", "shakes head": "shake", "shakes": "shiver", "crosses arms": "crossarms", "hands on hips": "hips", "steers": "steer", "carries": "carry", "stomps": "stomp", "lies down": "lie"}
COLORS = {"red": "#d9443f", "dark red": "#8f2832", "blue": "#3f7fd0", "light blue": "#7fb8e8", "navy": "#27365e", "green": "#3f9f5a", "dark green": "#2f6b4a", "yellow": "#ffcf3a", "orange": "#ff8a3a", "purple": "#7a4fb0",
          "pink": "#ff8ac0", "white": "#f7f4ee", "black": "#23222c", "grey": "#8b90a0", "gray": "#8b90a0", "brown": "#6b4226", "teal": "#2f9f95", "gold": "#e8b93a", "silver": "#c4cad4", "blond": "#e8c060", "blonde": "#e8c060",
          "ginger": "#c8602a", "auburn": "#8a3a24", "cream": "#f2e6c8", "turquoise": "#3fc4c0"}
SKINS = {"pale": "#f8dcc6", "light": "#f2c49b", "tan": "#dba272", "olive": "#c99a6a", "brown skin": "#a56b43", "dark": "#7a4a30", "deep": "#5c3724", "green skin": "#8fd08a", "blue skin": "#8fb8f0"}
STYLES = "short side spiky curly bob long pony buns bun balding".split()
HATS = "cap beanie tophat witch crown chef hood".split()
NARRATORS = {"narrator", "voice", "story", "vo"}


def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "untitled"


def look_from(name, words):
    """'kid girl, long ginger hair, green top, glasses' -> how the character is built and sounds"""
    r = random.Random(zlib.crc32(re.sub(r'\d+$', '', name.lower()).encode())); w = " " + words.lower() + " "
    L = {}; has = lambda *a: any(re.search(rf"\b{x}\b", w) for x in a)
    female = has("girl", "woman", "lady", "mother", "mum", "mom", "sister", "queen", "witch", "grandma", "aunt", "she", "female")
    kid, old, big = has("kid", "boy", "girl", "child", "little", "teen"), has("old", "grandpa", "grandma", "elder", "elderly"), has("big", "large", "huge", "giant", "tall")
    L["skin"] = r.choice(["#f8dcc6", "#f2c49b", "#dba272", "#a56b43", "#7a4a30"]); L["hair"] = r.choice(["#3a2418", "#23222c", "#6b4226", "#c8602a", "#e8c060", "#8a3a24"])
    L["style"] = r.choice(["long", "bob", "pony", "buns", "curly"] if female else ["short", "side", "spiky", "curly"]); L["top"] = r.choice(list(COLORS.values())[:12]); L["pants"] = r.choice(["#2f3f66", "#3a3d4a", "#5a4636", "#2f5a4a"])
    L["eyes"] = r.choice(["#4a3020", "#2f6b8a", "#3f7f4a", "#5a4a7a"]); L["scale"] = .9 if kid else 1.12 if big else 1.0
    if female: L["lashes"] = True
    if old: L["hair"] = "#b9b9c4"
    for part in re.split(r"[,;]", words.lower()):
        part = part.strip(); col = next((COLORS[c] for c in sorted(COLORS, key=len, reverse=True) if re.search(rf"\b{c}\b", part)), None)
        for k, v in SKINS.items():
            if re.search(rf"\b{k}\b", part) and ("skin" in part or part == k): L["skin"] = v
        if "hair" in part or part in STYLES or "bald" in part:
            if col: L["hair"] = col
            for s in STYLES:
                if re.search(rf"\b{s}", part): L["style"] = s
            if part == "bald": L["style"] = "none"
        elif "skin" in part: pass
        elif re.search(r"\b(top|shirt|hoodie|jumper|sweater|jacket|coat|dress|uniform|suit|robe)\b", part):
            if col: L["top"] = col
            if "hoodie" in part: L["hat"] = "hood" if "up" in part else L.get("hat"); L["zip"] = "#ffffff"
            if "suit" in part: L.update(pants=L["top"], shirt="#ffffff", tie2="#b8323a")
            if "jacket" in part or "coat" in part: L["zip"] = "#e8c45a"
            if "striped" in part: L["stripe"] = "#f7f4ee"
        elif re.search(r"\b(pants|trousers|jeans|skirt|shorts)\b", part):
            if col: L["pants"] = col
            if "shorts" in part or "skirt" in part: L["shorts"] = True
        elif "eyes" in part and col: L["eyes"] = col
        elif re.search(r"\b(shoes|boots)\b", part) and col: L["shoes"] = col
        elif "apron" in part: L["apron"] = col or "#f7f4ee"
        elif "scarf" in part: L["scarf"] = col or "#d9443f"
        elif "backpack" in part or part == "bag": L["pack"] = col or "#3f7fd0"
        elif "cape" in part: L["cape"] = col or "#8f2832"
        elif "glasses" in part: L["glasses"] = col or "#1b1420"
        elif "gloves" in part: L["gloves"] = col or "#f7f4ee"
        elif "mustache" in part or "moustache" in part: L["mustache"] = True
        elif "beard" in part: L["beard"] = col or L["hair"]
        elif "freckles" in part: L["freckles"] = True
        elif part.startswith("badge"): L["badge"] = part[5:].strip().upper() or name.upper()
        elif part.startswith("logo"): L["logo"] = part[4:].strip().upper()
        else:
            for h in HATS:
                if re.search(rf"\b{h}\b", part): L["hat"] = h; L["hatcolor"] = col or "#d9443f"
    v = "bf_emma" if female and old else "af_bella" if female and kid else r.choice(["af_sarah", "af_nova", "af_heart", "bf_isabella"]) if female else "bm_lewis" if old else "am_puck" if kid else r.choice(["am_fenrir", "bm_george", "am_echo", "am_liam"])
    pitch = 1.14 if kid and female else 1.17 if kid else .94 if old else .92 if big else 1.0
    for kind, (k, vv, p) in {"monster": ("blob", "am_onyx", .72), "creature": ("blob", "am_onyx", .8), "blob": ("blob", "am_onyx", .8), "ghost": ("ghost", "bm_fable", .9), "robot": ("robot", "am_adam", .9), "streetlight": ("lamp", "bm_fable", .85)}.items():
        if has(kind): L["kind"] = k; v, pitch = vv, p; L["fur"] = L["top"] if k == "blob" else None; L["skin"] = "#aeb8c8" if k == "robot" else L["skin"]
    if L.get("kind") == "ghost": L["top"] = "#dfe9ff"
    if L.get("kind") == "lamp": L["hair"] = "#4a3018"
    if L.get("kind"):           # "monster, dark green" means the whole creature
        own = next((COLORS[c] for part in re.split(r"[,;]", words.lower()) for c in sorted(COLORS, key=len, reverse=True) if part.strip() == c or re.search(rf"\b{c} (?:monster|creature|blob|robot|ghost)\b", part)), None)
        if own: L["top"] = own; L["fur"] = own if L["kind"] == "blob" else None; L["skin"] = own if L["kind"] == "robot" else L["skin"]
    if has("toy", "tiny", "doll"): L["scale"] = .34; L["toy"] = True; pitch = 1.42; L["nonose"] = True
    if has("small"): L["scale"] = L["scale"] * .8
    m = re.search(r"voice[ =:]+([ab][fm]_[a-z]+)(?:\s*[x*@]?\s*([\d.]+))?", words)
    if m: v = m.group(1); pitch = float(m.group(2)) if m.group(2) else pitch
    m = re.search(r"scale[ =:]+([\d.]+)", words)
    if m: L["scale"] = float(m.group(1))
    L = {k: x for k, x in L.items() if x is not None}
    return {"look": L, "voice": v, "pitch": pitch, **({"unseen": True} if re.search(r"\bvoice only\b|\bunseen\b", words, re.I) else {})}


def parse(text):
    """script text -> {title, mode, music, narrator, cast, scenes:[{place, time, opt, items}]}"""
    head = {"title": "Untitled", "mode": "blocky", "music": "", "narrator": "am_michael", "question": "", "style": ""}
    cast, scenes, incast, scene = {}, [], False, None
    lib = json.load(open(os.path.join(ROOT, "library/cast.json"))) if os.path.exists(os.path.join(ROOT, "library/cast.json")) else {}
    for raw in text.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"').splitlines():
        line = raw.strip()
        if not line or line.startswith("#"): continue
        m = re.match(r"^(TITLE|MODE|MUSIC|NARRATOR|QUESTION|STYLE|SOURCE|CHAPTER)\s*:\s*(.*)$", line, re.I)
        if m and not (m.group(1).lower() == "narrator" and not re.match(r"^[ab][fm]_", m.group(2))): head[m.group(1).lower()] = m.group(2).strip(); incast = False; continue
        if re.match(r"^CAST\s*:", line, re.I): incast = True; continue
        m = re.match(r"^SCENE\s*:?\s*(.*)$", line, re.I)
        if m:
            incast = False; bits = [b.strip() for b in m.group(1).split(",")]; opt = {}
            for b in bits[1:]:
                k = re.match(r"^(board|floor|sign|painting|wall|picture|seed|lively)\s*=\s*(.*)$", b)
                if k: opt[k.group(1)] = k.group(2)
            scene = {"place": bits[0] or "livingroom", "time": next((b for b in bits[1:] if re.search(r"day|night|evening|sunset|dawn|dusk|morning|spooky|dark", b)), "day"), "opt": opt, "items": [], "desc": m.group(1)}
            scenes.append(scene); continue
        if incast:
            m = re.match(r"^([^:]+):\s*(.*)$", line)
            if m:
                n, d = m.group(1).strip(), m.group(2)
                cast[n] = lib[n] if d.strip().lower() in ("", "same", "library") and n in lib else {**look_from(n, d), "desc": d}
                continue
        if scene is None: scene = {"place": "livingroom", "time": "day", "opt": {}, "items": [], "desc": ""}; scenes.append(scene)
        parts = re.findall(r"\[([^\]]+)\]", line)
        if line.startswith("[") and parts:
            scene["items"] += [{"do": p.strip()} for p in parts]; continue
        m = re.match(r"^([A-Z][\w .'-]{0,28}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$", line)
        if m:
            scene["items"].append({"who": None if m.group(1).lower() in NARRATORS else m.group(1).strip(), "how": [h.strip().lower() for h in (m.group(2) or "").split(",") if h.strip()], "text": re.sub(r"\s*\[[^\]]*\]\s*", " ", m.group(3)).strip().strip('"')})
            scene["items"] += [{"do": p.strip(), "with": True} for p in re.findall(r"\[([^\]]+)\]", m.group(3))]
        else: scene["items"].append({"who": None, "how": [], "text": line})
    names = {i["who"] for s in scenes for i in s["items"] if i.get("who")}
    for n in names:
        if n not in cast: cast[n] = lib.get(n) or {**look_from(n, ""), "desc": ""}
    return {**head, "cast": cast, "scenes": [s for s in scenes if s["items"]]}


def save_cast(sc):
    f = os.path.join(ROOT, "library/cast.json"); lib = json.load(open(f)) if os.path.exists(f) else {}
    lib.update(sc["cast"]); json.dump(lib, open(f, "w"), indent=1)


def voice_lines(sc, folder):
    """Every spoken line gets its own sound file, named by its content so a changed line is spoken again and others are kept."""
    out = []
    for s in sc["scenes"]:
        for it in s["items"]:
            if "text" not in it: continue
            c = sc["cast"].get(it["who"]) if it["who"] else {"voice": sc["narrator"], "pitch": 1.0}
            how = " ".join(it["how"]); sp = 1.08 if sc["mode"] != "movie" else 1.0
            sp *= 1.1 if re.search(r"excited|shout|panic|fast|angry", how) else .9 if re.search(r"whisper|sad|slow|tired|evil|crying|spooky", how) else 1.0
            say = re.sub(r"\*", "", it["text"])
            j = {"text": say, "voice": c["voice"], "speed": round(sp, 3), "pitch": c.get("pitch", 1.0)}
            j["out"] = os.path.join(folder, "%08x.wav" % zlib.crc32(json.dumps(j, sort_keys=True).encode())); it["wav"] = j["out"]; out.append(j)
    return list({j["out"]: j for j in out}.values())


def _split_shots(t0, t1, words, longest):
    """cut a long line at a natural pause"""
    n = max(1, round((t1 - t0) / longest)); cuts = [t0]
    for i in range(1, n):
        want = t0 + (t1 - t0) * i / n
        ends = [t0 + w[2] + .06 for w in words if re.search(r"[,.;:!?…-]$", w[0])] or [t0 + w[1] for w in words]
        best = min(ends, key=lambda e: abs(e - want)) if ends else want
        if best - cuts[-1] > 1.1 and t1 - best > .9: cuts.append(best)
    return cuts


def direct(sc, fps=30, tall=True):
    """lines with known lengths -> full timeline for the 3D engine, sound and captions"""
    rnd = random.Random(zlib.crc32(sc["title"].encode())); t, scenes, words, sfx = 0.0, [], [], []
    longest = 3.0 if tall else 4.6; side = 1; cards = []
    for si, s in enumerate(sc["scenes"]):
        key = re.sub(r"[^a-z]", "", s["place"].lower()); marks = PLACES.get(key) or next((v for k, v in PLACES.items() if k in key), PLACES["livingroom"])
        start = t; clock = t + (.12 if si == 0 else .22); A, shots, fx, forced = {}, [], [], None; order = []
        def actor(n):
            if n not in A:
                A[n] = {"id": n, "look": sc["cast"][n]["look"], "keys": [], "turns": [], "emo": [], "speech": [], "acts": [], "looks": [], "holds": [], "busy": start, "in": start, "out": 1e9, "pos": None}; order.append(n)
            return A[n]
        def named(txt):
            for n in sorted(sc["cast"], key=len, reverse=True):
                if re.match(rf"^{re.escape(n)}\b", txt, re.I): return n, txt[len(n):].strip()
            return None, txt
        def place_at(a, m, tt, ry=0.0): a["pos"] = m; a["ry"] = ry; a["keys"].append({"t": tt, "mark": m, "ry": ry})
        # who is on stage when the scene opens: everyone in it, except people who enter or appear later
        later = {named(i["do"])[0] for i in s["items"] if "do" in i and re.search(r"\b(enters?|appears?|comes in|runs in|walks in)\b", i["do"])}
        first = []
        for i in s["items"]:
            n = i.get("who") or (named(i["do"])[0] if "do" in i else None)
            if n and n in sc["cast"] and n not in first and n not in later and not sc["cast"][n].get("unseen"): first.append(n)
        for i, x in enumerate(s["items"][:-1]):      # a camera on somebody who only appears a moment later waits for them
            if "do" in x and x["do"].lower().startswith("camera"):
                for j in range(i + 1, min(i + 4, len(s["items"]))):
                    y = s["items"][j]
                    if "do" not in y: break
                    n = named(y["do"])[0]
                    if n in later and re.search(rf"\b{re.escape(n)}\b", x["do"], re.I) and not any(named(z["do"])[0] == n for z in s["items"][:i] if "do" in z):
                        s["items"].insert(j, s["items"].pop(i)); break
        put = {}
        for i in s["items"]:        # [Milo at counter] before anything is said sets the starting place
            if "do" not in i: break
            n, rest = named(i["do"]); m = re.match(r"^(?:is |stands |starts )?(?:at|on|in|by)\s+(?:the )?(\w+)$", rest)
            if n and m: put[n] = m.group(1); i["skip"] = True; first.append(n) if n not in first else None
        spots = {1: ["center"], 2: ["left", "right"], 3: ["left", "center", "right"]}.get(len(first), ["left", "right", "center", "back", "frontleft", "frontright"])
        free = [x for x in spots if x not in put.values()]
        for n in first:
            m = put.get(n) or (free.pop(0) if free else "back"); a = actor(n); m = m if m in marks else "center"
            place_at(a, m, start, 0 if len(first) == 1 else (.55 if marks[m][0] < 0 else -.55 if marks[m][0] > 0 else 0))
        xy = lambda m: (marks.get(m) or marks["center"])[:2]
        def shot(tt, typ, who, other=None, force=False):
            nonlocal side
            who = who if who in A else (order[0] if order else None)
            if shots and tt - shots[-1]["t0"] < .5: shots.pop() if tt <= shots[-1]["t0"] + .05 or force else None
            if shots and tt - shots[-1]["t0"] < .5 and not force: return
            size = lambda n: A[n]["look"].get("scale", 1) * (.62 if A[n]["look"].get("kind") in ("blob", "ghost") else 1) if n in A else 1
            if typ == "ots" and not .6 < size(who) / max(.1, size(other)) < 1.65: typ = "close"        # over the shoulder of a giant you only see the giant
            side = -side; shots.append({"t0": round(tt, 3), "type": typ, "who": who, "other": other, "side": side})
        def addsfx(tt, name, vol=1.0): sfx.append([round(tt, 3), name, vol])
        def onstage(tt): return [n for n in order if A[n]["in"] <= tt < A[n]["out"]]
        def emote(a, e, tt): a["emo"].append({"t": round(tt, 3), "e": e})
        def act(a, name, t0, dur=None, **o):
            dur = dur or MOVES.get(name, 1.4); 
            for x in a["acts"]:
                if x.get("open") and (name in STAY or name in ("getup",)): x["t1"] = min(x["t1"], round(t0 + .15, 3)); x["open"] = False
            stay = name in STAY; a["acts"].append({"name": name, "t0": round(t0, 3), "t1": 1e9 if stay else round(t0 + dur, 3), "hold": stay, "open": stay, **o}); return t0 + (min(dur, .9) if stay else dur)
        def walk(a, m, t0, fast=False, back=False, face=None):
            m = m if m in marks else ("center"); p, q = xy(a["pos"]), xy(m); d = ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5
            for x in a["acts"]:
                if x.get("open"): x["t1"] = round(t0 + .1, 3); x["open"] = False
            T = max(.45, d / (3.4 if fast else 1.55)); a["keys"].append({**a["keys"][-1], "t": round(t0, 3), "mark": a["pos"], "move": False}); 
            ry = face if face is not None else (0.35 if q[0] < -.3 else -.35 if q[0] > .3 else 0.0)
            a["keys"].append({"t": round(t0 + T, 3), "mark": m, "ry": ry, "move": True, **({"back": True} if back else {})}); a["pos"] = m; a["ry"] = ry
            n = max(1, int(d / (.95 if fast else .62)))
            for k in range(n): addsfx(t0 + T * (k + .6) / n, "step_soft" if key in ("forest", "park", "beach", "street") else "step", .5 if fast else .34)
            return t0 + T
        lastline = None; k = 0
        for idx, it in enumerate(s["items"]):
            if it.get("skip"): continue
            if "do" in it:
                d = it["do"]; low = d.lower(); w0 = low.split()[0]; tail = d[len(w0):].strip()
                if it.get("with") and lastline: at = lastline[0] + .1
                else: at = clock
                if w0 in ("pause", "beat", "wait"):
                    if w0 == "wait": clock = max([clock] + [a["busy"] for a in A.values()])
                    else: clock += float((re.findall(r"[\d.]+", low) or ["0.7"])[0])
                    continue
                if w0 in ("camera", "shot", "cut"):
                    bits = tail.replace("to ", "").split(); typ = bits[0].lower() if bits else "wide"; n = named(" ".join(bits[1:]))[0]; o = None
                    rest = " ".join(bits[1:]); oth = [x for x in sc["cast"] if re.search(rf"\b{re.escape(x)}\b", rest) and x != n]; o = oth[0] if oth else None
                    if typ in ("two", "ots", "pov") and not o: o = next((x for x in onstage(at) if x != n), None)
                    forced = (typ, n or (onstage(at) or [None])[0], o); shot(clock, *forced, force=True); continue
                if w0 in ("sound", "sfx"): addsfx(at, tail.lower().replace(" ", "_"), .9); continue
                if w0 in ("light", "lights", "effect", "fx"):
                    m = re.match(r"(\w+)\s*([\d.]+)?", tail); n, L = m.group(1).lower(), float(m.group(2) or 0); n = {"off": "dark", "out": "dark"}.get(n, n)
                    if n == "on": [f.update(t1=at) for f in fx if f["name"] in ("dark", "red", "green", "blue", "purple", "gold") and f["t1"] > at]; addsfx(at, "click", .6); continue
                    fx.append({"name": n, "t0": round(at, 3), "t1": round(at + (L or {"flicker": 1.2, "flash": .35, "shake": .8, "confetti": 3.5, "smoke": 1.6}.get(n, 1e9)), 3)})
                    for q in {"flicker": ["buzz"], "dark": ["click"], "flash": ["thunder"], "shake": ["boom"], "confetti": ["cheer_sting"], "smoke": ["poof"], "rain": [], "red": ["sting"], "green": ["sting"], "purple": ["sting"]}.get(n, []): addsfx(at, q, .7)
                    continue
                if w0 in ("text", "card", "title"): cards.append({"text": tail, "t0": round(at, 3), "t1": round(at + 1.9, 3), "scene": si}); addsfx(at, "pop", .5); continue
                if w0 == "music": s.setdefault("moods", []).append([round(at, 3), tail.lower()]); continue
                if w0 in ("door", "opendoor", "closedoor"):
                    opening = "open" in low; fx.append({"name": "opendoor" if opening else "closedoor", "door": True, "t0": round(at, 3), "t1": 1e9}); addsfx(at, "creak" if opening else "door_slam", .8); continue
                n, rest = named(d)
                if not n: continue
                rest = rest.lower(); a = actor(n); new = not a["keys"]; at = max(at, a["busy"]) if not it.get("with") else at
                m = re.search(r"\b(?:to|at|on|behind|near|by|from|through)\s+(?:the\s+)?(\w+)", rest); dest = m.group(1) if m else None
                fast = bool(re.search(r"\brun|rush|dash|sprint", rest))
                who2 = next((x for x in sc["cast"] if x != n and re.search(rf"\b{re.escape(x.lower())}\b", rest)), None)
                if re.search(r"\benters?\b|comes in|runs in|walks in", rest):
                    src = dest if dest in marks and "from" in rest else ("offleft" if (xy("center")[0] >= 0 and k % 2 == 0) else "offright"); goal = "left" if src == "offleft" else "right"
                    if any(A[x]["pos"] == goal for x in A if x != n and A[x]["pos"]): goal = "center"
                    if "door" in marks and "door" in rest: src = "behinddoor"; fx.append({"name": "opendoor", "door": True, "t0": round(at, 3), "t1": 1e9}); addsfx(at, "creak", .7); goal = "center"
                    a["in"] = at; a["out"] = 1e9
                    if new: place_at(a, src, at)
                    else: a["keys"].append({"t": round(at, 3), "mark": src, "ry": 0}); a["pos"] = src
                    a["busy"] = walk(a, goal, at + .05, fast); 
                    if not forced: shot(at, "full" if tall else "wide", n)
                elif re.search(r"\bappears?\b", rest):
                    a["in"] = at; a["out"] = 1e9; m2 = dest if dest in marks else ("center" if not any(A[x]["pos"] == "center" for x in A if x != n) else "back")
                    if new: place_at(a, m2, at)
                    else: a["keys"].append({"t": round(at, 3), "mark": m2, "ry": 0}); a["pos"] = m2
                    addsfx(at, "poof" if "smoke" in rest else "sting", .7)
                    if "smoke" in rest: fx.append({"name": "smoke", "t0": round(at, 3), "t1": round(at + 1.6, 3), "at": n})
                    if not forced: shot(at, "reveal", n)
                    a["busy"] = at + .5
                elif re.search(r"\b(leaves?|exits?|disappears?|vanish\w*|is gone)\b", rest):
                    if re.search(r"disappear|vanish|gone", rest): a["out"] = round(at, 3); addsfx(at, "poof", .7)
                    else:
                        g = dest if dest in marks else ("offleft" if xy(a["pos"])[0] <= 0 else "offright"); a["busy"] = walk(a, g, at, fast); a["out"] = a["busy"]
                elif re.search(r"\b(walk|run|go|goe|rushe|dashe|sprint|back|step|creep|tiptoe|move)s?\b", rest) and (dest or who2):
                    if who2 and dest not in marks and A.get(who2, {}).get("pos"):
                        p = xy(A[who2]["pos"]); dest = min([mm for mm in ("left", "right", "center", "frontleft", "frontright", "back") if mm in marks and mm != A[who2]["pos"]], key=lambda mm: abs(((xy(mm)[0] - p[0]) ** 2 + (xy(mm)[1] - p[1]) ** 2) ** .5 - 1.0))
                    end = walk(a, dest or "center", at, fast, back="back" in rest.split()[0] or "backwards" in rest)
                    if re.search("creep|tiptoe|sneak", rest): act(a, "sneak", at, end - at); a["acts"][-1].update(t1=round(end, 3), open=False)
                    if not forced and (not shots or at - shots[-1]["t0"] > 1.0): shot(at, "track" if tall else "full", n)
                    a["busy"] = end
                elif re.search(r"\bholds?\b|\btakes?\b|\bpicks? up\b", rest):
                    p = next((x for x in PROPS if x in rest.replace(" ", "")), "box"); [h.update(t1=round(at, 3)) for h in a["holds"] if h["t1"] > at]
                    a["holds"].append({"prop": p, "t0": round(at, 3), "t1": 1e9}); act(a, "holdup" if "up" in rest and "picks" not in rest else {"box": "carry", "gift": "carry", "book": "read", "phone": "phone", "glowphone": "phone", "letter": "read", "paper": "read", "broom": "sweep", "map": "read", "camera": "takephoto", "balls": "juggle", "flower": "smell", "guitar": "guitar", "magnifier": "peek"}.get(p, "hold"), at); addsfx(at, "pop", .3); a["busy"] = at + .5
                elif re.search(r"\b(drops?|puts? (?:down|away))\b", rest):
                    [h.update(t1=round(at, 3)) for h in a["holds"] if h["t1"] > at]; [x.update(t1=round(at + .2, 3), open=False) for x in a["acts"] if x.get("open")]; addsfx(at + .1, "thud", .5)
                elif re.search(r"\b(looks?|turns?|faces?)\b", rest) and (who2 or dest in marks or re.search("camera|away|us\\b", rest)):
                    tgt = who2 or ("camera" if re.search("camera|us\\b", rest) else dest if dest in marks else "back"); a["looks"].append({"t": round(at, 3), "at": tgt})
                    if re.search("turn|face", rest):
                        import math
                        p = xy(a["pos"]); q = xy(A[tgt]["pos"]) if tgt in A and A[tgt]["pos"] else (p[0], p[1] + 3) if tgt == "camera" else xy(tgt); a["turns"].append({"t": round(at, 3), "ry": round(math.atan2(q[0] - p[0], q[1] - p[1]), 3)})
                    a["busy"] = at + .45
                elif re.match(r"^(is|feels|looks|gets)\s+\w+", rest) and (EMO_WORDS.get(rest.split()[1]) or rest.split()[1] in EMOTIONS): emote(a, EMO_WORDS.get(rest.split()[1], rest.split()[1]), at)
                else:
                    mv = next((v for q, v in sorted(VERBS.items(), key=lambda z: -len(z[0])) if re.search(rf"\b{q}\b", rest)), None) or next((q for q in rest.split() if q in MOVES), None)
                    if mv:
                        a["busy"] = act(a, mv, at); 
                        for q in {"knock": [("knock", 0)], "fall": [("thud", .4)], "faint": [("thud", .65)], "trip": [("thud", .4)], "jump": [("boing", .15), ("step", .7)], "clap": [("clap", 0)], "throw": [("whoosh", .4)], "kick": [("whoosh", .2)], "punch": [("punch", .3)], "shock": [("sting_small", 0)], "spin": [("whoosh", 0)], "sit": [("squeak", .2)]}.get(mv, []): addsfx(at + q[1], q[0], .8)
                        if mv in ("sneeze",) : emote(a, "sleepy", at)
                        if not forced and mv in ("fall", "faint", "dance", "jump", "hide", "climb"): shot(at, "full", n)
                    for e in list(EMOTIONS) + list(EMO_WORDS):
                        if re.search(rf"\b{e}\b", rest): emote(a, EMO_WORDS.get(e, e), at); break
                nxt = s["items"][idx + 1] if idx + 1 < len(s["items"]) else None
                if nxt is None or "do" in nxt and nxt["do"].split()[0].lower() in ("camera", "cut"): clock = max(clock, min(a["busy"], clock + 4))
                continue
            # a spoken line
            info = json.load(open(it["wav"][:-4] + ".json")); who = it["who"]; dur = info["dur"]; text = it["text"]
            t0, t1 = clock, clock + dur; how = it["how"]; people = onstage(t0); other = None
            unseen = bool(who and sc["cast"][who].get("unseen"))      # only heard: the camera stays on the people who listen
            if unseen: who = None
            if who:
                a = actor(who)
                if not a["keys"]: place_at(a, "center" if not people else "right", t0); a["in"] = start
                other = next((n for n in reversed([l for l in people if l != who]) if lastline and n == lastline[2]), None) or next((n for n in people if n != who), None)
                emo = next((EMO_WORDS.get(h, h) for h in how if h in EMOTIONS or h in EMO_WORDS), None)
                if not emo: emo = "shocked" if re.search(r"\bwhat\b.*[?!]|!\?|\?!", text.lower()) else "excited" if text.endswith("!") else "confused" if text.endswith("?") else None
                if emo: emote(a, emo, t0 - .12)
                quiet = any(h in ("whisper", "whispering", "quiet") for h in how); loud = any(h in ("shout", "shouting", "scream", "screaming", "yelling") for h in how)
                a["speech"].append({"t0": round(t0, 3), "t1": round(t1, 3), "vis": info["vis"], "loud": .6 if quiet else 1.3 if loud else 1})
                for h in how:
                    mv = VERBS.get(h) or (h if h in MOVES else None) or {"whisper": "whisper", "whispering": "whisper", "shouting": None}.get(h)
                    if mv: act(a, mv, t0 + .05, max(MOVES.get(mv, 1.4), min(dur, 2.4) if mv in ("point", "whisper", "laugh") else 0))
                if not any(l["t"] > t0 - .4 for l in a["looks"]): a["looks"].append({"t": round(t0 - .1, 3), "at": "camera" if "camera" in " ".join(how) or not other else other})
                for n in people:
                    if n != who and not any(x["t"] > t0 - .3 for x in A[n]["looks"]): A[n]["looks"].append({"t": round(t0 + .12, 3), "at": who})
                focus = who
            else:
                focus = next((n for n in people if re.search(rf"\b{re.escape(n)}\b", text)), None) if not unseen or len(people) > 1 else None
                focus = focus or (lastline[2] if lastline and lastline[2] in people else people[0] if people else None)
            # cameras for this line
            cuts = _split_shots(t0, t1, info["words"], longest)
            for ci, c in enumerate(cuts):
                if ci == 0 and forced: continue
                if ci == 0 and idx and not shots: pass
                hs = " ".join(how)
                if not people and not focus: typ, f, o = "wide", None, None
                elif not shots and si == 0: typ, f, o = ("push" if len(people) == 1 else "two"), focus, other or next((n for n in people if n != focus), None)
                elif not shots: typ, f, o = "wide", focus, other
                elif who:
                    pool = (["ots", "close", "medium"] if other else ["close", "medium", "low"])
                    if re.search("shock|scream|panic", hs): pool = ["zoompunch"]
                    elif re.search("scared|terrif", hs): pool = ["dutch", "close"]
                    elif re.search("whisper", hs): pool = ["extreme", "close"]
                    elif re.search("evil|angry|proud", hs): pool = ["low", "push", "hero"]
                    typ = pool[(k + ci) % len(pool)]; f, o = who, other
                    if ci and other and ci == len(cuts) - 1 and k % 3 == 2: typ, f, o = "close", other, who
                elif unseen: typ, f, o = ["medium", "push", "wide", "close", "orbit"][(k + ci) % 5], focus, None
                else:
                    typ = ["push", "orbit", "full", "crane", "medium", "low", "pull", "drop"][(k + ci) % 8]; f, o = focus, None
                    if len(people) > 1 and (k + ci) % 4 == 3: typ, o = "two", next(n for n in people if n != focus)
                if typ == "zoompunch": addsfx(c, "whoosh", .5)
                shot(c, typ, f, o)
            forced = None; k += 1
            words += [{"w": w, "s": round(t0 + a0, 3), "e": round(t0 + b0, 3), "who": it["who"], "line": len(words) and words[-1]["line"] + 1 if i == 0 else None} for i, (w, a0, b0) in enumerate(info["words"])]
            ln = 0
            for w in words:
                if w["line"] is None: w["line"] = ln
                ln = w["line"]
            it["t0"], it["t1"] = round(t0, 3), round(t1, 3); lastline = (t0, t1, who or focus); clock = t1 + (.32 if re.search(r"[?…]$|\.\.\.$", text) else .16)
        end = max([clock] + [min(a["busy"], clock + 2.5) for a in A.values()]) + (.25 if si < len(sc["scenes"]) - 1 else .9)
        end = round(round(end * fps) / fps, 4)
        if not shots: shot(start, "wide", None)
        shots[0]["t0"] = start
        for x, y in zip(shots, shots[1:] + [{"t0": end}]): x["t1"] = y["t0"]
        # a comic icon over people who are shocked or puzzled
        for a in A.values():
            for e in a["emo"]:
                ic = {"shocked": ("!", "#ff5a4a"), "confused": ("?", "#ffd23f")}.get(e["e"])
                if ic and rnd.random() < .7: fx.append({"name": "icon", "icon": ic[0], "color": ic[1], "who": a["id"], "t0": e["t"], "t1": round(e["t"] + 1.1, 3)})
            for x in a["acts"]: x["t1"] = min(x["t1"], round(end + 1, 3)); x.pop("open", None)
            for h in a["holds"]: h["t1"] = min(h["t1"], end + 1)
            a["out"] = min(a["out"], end + 1); [a.pop(q, None) for q in ("busy", "pos", "ry")]
        for f in fx: f["t1"] = min(f["t1"], end + 1)
        scenes.append({"place": s["place"], "time": s["time"], "opt": s["opt"], "t0": round(start, 4), "t1": end, "actors": list(A.values()), "shots": shots, "fx": fx, "cards": [c for c in cards if c["scene"] == si],
                       "moods": s.get("moods", []), **({"hear": [[w["s"], re.sub(r"\W", "", w["w"]).lower()] for w in words if start <= w["s"] < end]} if s["opt"].get("lively") else {}), "fadein": .25 if si else 0, "fadeout": 0 if si < len(sc["scenes"]) - 1 else .35})
        t = end
    return {"title": sc["title"], "mode": sc["mode"], "dur": round(t, 4), "fps": fps, "scenes": scenes, "words": words, "sfx": sorted(sfx),
            "voice": [[i["t0"], i["wav"]] for s in sc["scenes"] for i in s["items"] if "wav" in i], "music": sc["music"]}
