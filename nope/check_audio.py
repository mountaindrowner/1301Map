"""Checks the finished track: words, loudness of each voice, music level, gaps, quiet shots."""
import json, re, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from pitch import f0
J = json.load(open("audio/timings.json")); SR = 48000; P = dict(worm=1.30)
FIX = {"nineveh": "N IH N AH V AH", "jonah": "JH OW N AH"}
def heard(l):
    from pocketsphinx import Decoder
    x, _ = sf.read(f"lines/{l['name']}.wav"); hz = f0(x[::3])[0]
    if l["who"] == "cow": return l["n"], 1, 1, 1, "", hz
    x = np.interp(np.arange(0, len(x) - 1, 3 / P.get(l["who"], 1)), np.arange(len(x)), x); x = np.pad(x / abs(x).max() * .7, 4000); pcm = (x * 32767).astype(np.int16).tobytes()
    t = [w for w in (re.sub(r"[^a-z']", "", w.lower()) for w in l["text"].replace("-", " ").split()) if w]
    d = Decoder(loglevel="FATAL")
    for w, p in FIX.items(): d.add_word(w, p, False) if d.lookup_word(w) is None else 0
    d.start_utt(); d.process_raw(pcm, full_utt=True); d.end_utt(); h = d.hyp(); h = h.hypstr if h else ""; hw = h.split(); hit = sum(w in hw for w in t)
    try:
        d.set_align_text(" ".join(t)); d.start_utt(); d.process_raw(pcm, full_utt=True); d.end_utt(); al = len([s for s in d.seg() if s.word[0] not in "<[("]) if d.hyp() else 0
    except Exception as e: al = str(e)[:30]
    return l["n"], hit, len(t), al, h, hz
if __name__ == "__main__":
    vo, bed, fx, amb = (sf.read(f"audio/{k}.wav")[0] for k in ("vo", "bed", "fx", "amb")); bed = bed.mean(1); fin = sf.read("audio/final_audio.wav")[0].mean(1); lv = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
    with ProcessPoolExecutor(4) as e: H = {r[0]: r for r in e.map(heard, J["lines"])}
    prev, hz, ll = 0, {}, {}
    for l in J["lines"]:
        a, b = int(l["start"] * SR), int(l["end"] * SR); n, hit, tot, al, h, p = H[l["n"]]; hz.setdefault(l["who"], []).append(p); x = vo[a:b]; e = np.array([np.sqrt((x[i:i + 960] ** 2).mean()) for i in range(0, max(1, len(x) - 959), 960)]); v = 20 * np.log10(np.sqrt((e[e > e.max() * .12] ** 2).mean())); ll[n] = v
        print(f"{n:<3}{l['who'][:8]:9}{l['start']:6.1f}-{l['end']:<6.1f} gap{l['start'] - prev:4.1f} {tot / (l['end'] - l['start']):3.1f}w/s {p:4.0f}Hz voice{v:6.1f} music{lv(bed[a:b]) - v:6.1f} fx{max(-60, lv(fx[a:b]) - v):6.1f} heard {hit}/{tot} lined up {al}/{tot} | {h[:60]}"); assert l["start"] >= prev; prev = l["end"]
    print({k: round(float(np.median(v))) for k, v in hz.items()}, "voice levels", round(min(ll.values()), 1), "to", round(max(ll.values()), 1))
    E = {l["n"]: l["end"] for l in J["lines"]}; S = {l["n"]: l["start"] for l in J["lines"]}
    for a, b in ((S[41] - .5, S[43]), (S[64] - .4, S[67] - .3)): print("sound effects in the quiet part (dB):", round(20 * np.log10(np.abs(fx[int(a * SR):int(b * SR)]).max() + 1e-6)))
    print("loudest", abs(fin).max())
