"""Speaks every line of a job (Kokoro-82M, free, on the processor) and saves exact word times and mouth shapes.
Run:  voice_worker.py LINES.json   ->  [{"out": x.wav, "text", "voice", "speed"}]
Writes x.wav (24 kHz) and x.json {dur, words:[[word,start,end]], vis:[[time, shape]]}. Finished lines are skipped."""
import json, os, sys, time, warnings
warnings.filterwarnings("ignore")
import espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
import wave
import numpy as np
def _leash():        # if the program that started this one is gone, stop too: two of these at once would fill the memory
    import os, threading, time
    def w():
        while os.getppid() != 1: time.sleep(1)
        os._exit(4)
    threading.Thread(target=w, daemon=True).start()
_leash()

SR = 24000
SHAPES = {}
for shape, chars in {"A": "aɑæʌɐAIWQ", "E": "eɛiɪjEᵻ", "O": "oɔOY", "U": "uʊwɹɜɚɝ", "M": "mbp", "F": "fv",
                     "S": "sztdnʃʒʤʧθðlkɡghŋɾʔɫ", "H": "əhᵊ"}.items():
    for c in chars: SHAPES[c] = shape


def save(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -0.98, 0.98) * 32767).astype("<i2").tobytes())


def main(file):
    todo = [j for j in json.load(open(file)) if not (os.path.exists(j["out"]) and os.path.exists(j["out"][:-4] + ".json"))]
    if not todo: return print("voice: nothing to do")
    from kokoro import KModel, KPipeline
    R = "hexgrad/Kokoro-82M"; K = os.environ["KOKORO"]; model = KModel(repo_id=R, config=K + "/config.json", model=K + "/kokoro-v1_0.pth").eval(); pipes = {}
    for n, j in enumerate(todo, 1):
        t0 = time.time(); code = j["voice"][0]
        if code not in pipes: pipes[code] = KPipeline(lang_code=code, model=model, repo_id=R)
        audio, words, vis, at = [], [], [], 0.0
        for r in pipes[code](j["text"], voice=f"{K}/voices/{j['voice']}.pt", speed=j.get("speed", 1.0) / j.get("pitch", 1.0)):
            a = np.array(r.output.audio).astype(np.float32).reshape(-1); d = np.array(r.output.pred_dur).reshape(-1).astype(float)
            scale = len(a) / SR / max(1e-6, d.sum())
            for t in r.tokens or []:
                if t.start_ts is not None and t.end_ts is not None and any(c.isalnum() for c in t.text):
                    words.append([t.text, round(at + t.start_ts, 3), round(at + t.end_ts, 3)])
                elif words and t.text.strip(): words[-1][0] += t.text.strip()
            t = at + d[0] * scale
            for ph, k in zip(r.phonemes, d[1:-1]):
                s = SHAPES.get(ph)
                if s: vis.append([round(t, 3), s])
                elif ph in " .,!?;:—…": vis.append([round(t, 3), "X"])
                t += k * scale
            vis.append([round(t, 3), "X"]); audio.append(a); at += len(a) / SR
        a = np.concatenate(audio); p = j.get("pitch", 1.0)
        if p != 1.0:      # higher or lower voice: spoken slower/faster, then played faster/slower
            a = np.interp(np.arange(0, len(a) - 1, p), np.arange(len(a)), a).astype(np.float32)
            words = [[w, s / p, e / p] for w, s, e in words]; vis = [[t / p, s] for t, s in vis]
        loud = np.where(np.abs(a) > 0.01)[0]
        lo, hi = (max(0, loud[0] - 1200), min(len(a), loud[-1] + 2400)) if len(loud) else (0, len(a))
        a = a[lo:hi]; cut = lo / SR; dur = len(a) / SR
        a = a / max(0.05, np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2) if (np.abs(a) > 0.02).any() else 1)) * 0.13
        clean = lambda t: round(min(dur, max(0, t - cut)), 3)
        save(j["out"] + ".tmp.wav", a)
        json.dump({"dur": round(dur, 3), "words": [[w, clean(s), clean(e)] for w, s, e in words], "vis": [[clean(t), s] for t, s in vis]},
                  open(j["out"][:-4] + ".json", "w"), ensure_ascii=False)
        os.replace(j["out"] + ".tmp.wav", j["out"])
        print(f"[voice {n}/{len(todo)}] {os.path.basename(j['out'])} {dur:.1f}s in {time.time()-t0:.1f}s", flush=True)


main(sys.argv[1])
