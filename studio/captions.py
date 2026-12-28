"""Caption phrase rules and the .srt writer. Word times come from the voice itself."""
import re


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower().replace("’", "'"))


def _cue(ws):
    return {"text": " ".join(o["w"] for o in ws), "s": ws[0]["s"], "e": ws[-1]["e"], "who": ws[0]["who"]}


WEAK = set("a an the of to in on at by for with from and or but as his her its their my your that who which was were is are be had has not no then when".split())


def short_cues(words, max_words=4, max_chars=22):
    """2-4 words at a time. Each phrase is cut as evenly as possible, so no lone last word
    and no cut right after a small word."""
    phrases, cur = [], []
    for o in words:
        if cur and (cur[-1]["line"] != o["line"] or cur[-1]["who"] != o["who"] or re.search(r"[.!?…:;,—][\"”’']*$", cur[-1]["w"])):
            phrases.append(cur); cur = []
        cur.append(o)
    if cur:
        phrases.append(cur)
    i = 1
    while i < len(phrases):                  # a one-word phrase joins its neighbour if the line is the same
        p, q = phrases[i - 1], phrases[i]
        if min(len(p), len(q)) == 1 and len(p) + len(q) <= max_words and p[-1]["line"] == q[0]["line"] and p[-1]["who"] == q[0]["who"] \
                and not re.search(r"[.!?][\"”]*$", p[-1]["w"]) and len(" ".join(x["w"] for x in p + q)) <= max_chars + 4:
            phrases[i - 1:i + 1] = [p + q]
        else:
            i += 1
    out = []
    for p in phrases:
        n = len(p); best = [0.0] + [1e9] * n; back = [0] * (n + 1)
        for j in range(1, n + 1):
            for k in range(max(0, j - max_words), j):
                chars = len(" ".join(o["w"] for o in p[k:j])); c = {1: 6, 2: 1, 3: 0, 4: 1}[j - k]
                c += 20 if chars > max_chars and j - k > 1 else 0
                last = norm(p[j - 1]["w"])
                if j < n and last in WEAK:
                    c += 4 if last in ("not", "no", "never") else 2
                if best[k] + c < best[j]:
                    best[j], back[j] = best[k] + c, k
        cut, j = [], n
        while j:
            cut.append(p[back[j]:j]); j = back[j]
        out += cut[::-1]
    return _hold([_cue(g) for g in out], 0.6)


def film_cues(words, max_chars=84, max_sec=6.0):
    """One cue per sentence; long sentences split into even parts, at a comma when one is near."""
    def size(g): return len(" ".join(o["w"] for o in g))

    def split(g):
        if len(g) < 2 or (size(g) <= max_chars and g[-1]["e"] - g[0]["s"] <= max_sec):
            return [g]
        half = size(g) / 2
        def cost(i):
            comma = re.search(r"[,;:—][\"”]*$", g[i - 1]["w"])
            return abs(size(g[:i]) - half) - (half * 0.5 if comma else 0)
        i = min(range(1, len(g)), key=cost)
        return split(g[:i]) + split(g[i:])
    groups, cur = [], []
    for o in words:
        if cur and (re.search(r"[.!?…][\"”’']*$", cur[-1]["w"]) and size(cur) > 14 or o["s"] - cur[-1]["e"] > 0.9
                    or o["who"] != cur[-1]["who"]):
            groups.append(cur); cur = []
        cur.append(o)
    if cur:
        groups.append(cur)
    return _hold([_cue(p) for g in groups for p in split(g)], 0.8)


def _hold(cues, extra):
    """Keep each caption up through short pauses, never past the next one."""
    for i, c in enumerate(cues):
        nxt = cues[i + 1]["s"] if i + 1 < len(cues) else c["e"] + extra
        c["e"] = max(c["s"] + 0.05, min(nxt, c["e"] + extra))
    return cues


def write_srt(cues, file):
    def ts(t):
        ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    cues = [dict(c) for c in cues]
    for c, nxt in zip(cues, cues[1:]):
        c["e"] = min(c["e"], nxt["s"])       # never overlap, even where chapters meet
    with open(file, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            who = f"{c['who'].upper()}: " if c.get("who") else ""
            f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{who}{c['text']}\n\n")
