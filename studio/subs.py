"""Captions for Shorts, and the .srt file."""
import re
import captions as old
COLORS = ["#ffd640", "#6ed2ff", "#ff96be", "#96f096", "#ffaa5a"]


def cues(words, kind):
    ws = [dict(w) for w in words if re.search(r"\w", w["w"])]
    if not ws: return []
    out = old.short_cues(ws) if kind == "short" else old.film_cues(ws); names = list(dict.fromkeys(c["who"] for c in out if c.get("who")))
    if kind == "short":         # nobody can read a caption that flashes by: join it with the next one, or hold it a little longer
        L = []
        for c in out:
            p = L[-1] if L else None
            if p and p["e"] - p["s"] < .42 and p.get("who") == c.get("who") and c["s"] - p["e"] < .35 and len(p["text"]) + len(c["text"]) < 27: p["text"] += " " + c["text"]; p["e"] = c["e"]
            else: L.append(dict(c))
        for a, b in zip(L, L[1:] + [None]): a["e"] = max(a["e"], min(a["s"] + .7, b["s"] if b else 1e9))
        out = L
    for c in out:
        c["s"], c["e"] = round(c["s"], 3), round(c["e"], 3)
        if c.get("who"): c["color"] = COLORS[names.index(c["who"]) % len(COLORS)]
    return out


def srt(words, file): old.write_srt(old.film_cues([{**w, 'who': re.sub(r'\s*\d+$', '', w['who']) if w.get('who') else None} for w in words if re.search(r"\w", w["w"])]), file)
