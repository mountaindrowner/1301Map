"""Checks the finished track: every word present, voices above everything else, no overlaps, the silences are silent, how high each voice is."""
import json, re, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from pitch import f0
J = json.load(open("audio/timings.json")); SR = 48000; P = dict(kid=1.32, shadrach=1.30, meshach=1.18, abednego=1.30, king=1.12, herald=1.12, official=1.13)
FIX = {"nebuchadnezzar": "N EH B AH K AH D N EH Z ER", "shadrach": "SH AE D R AE K", "meshach": "M IY SH AE K", "abednego": "AH B EH D N IH G OW", "psst": "P S T", "zithers": "Z IH DH ER Z", "lyres": "L AY ER Z", "oboes": "OW B OW Z", "ah": "AA"}
def heard(l):
    from pocketsphinx import Decoder
    x, _ = sf.read(f"lines/{l['name']}.wav"); x3 = x[::3]; hz = f0(x3)[0]
    x = np.interp(np.arange(0, len(x) - 1, 3 / P[l["who"]]), np.arange(len(x)), x); x = np.pad(x / abs(x).max() * .7, 4000); pcm = (x * 32767).astype(np.int16).tobytes()     # undo the pitch for the listener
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
    prev = 0; hz = {}
    for l in J["lines"]:
        a, b = int(l["start"] * SR), int(l["end"] * SR); n, hit, tot, al, h, p = H[l["n"]]; hz.setdefault(l["who"], []).append(p); sp = tot / (l["end"] - l["start"])
        print(f"{n:<3}{l['who'][:8]:9}{l['start']:6.1f}-{l['end']:<6.1f} gap{l['start'] - prev:4.1f} {sp:3.1f}w/s {p:4.0f}Hz voice{lv(vo[a:b]):6.1f} music{lv(bed[a:b]) - lv(vo[a:b]):6.1f} fx{max(-60, lv(fx[a:b]) - lv(vo[a:b])):6.1f} heard {hit}/{tot} lined up {al}/{tot} | {h[:60]}"); assert l["start"] >= prev; prev = l["end"]
    print({k: round(float(np.median(v))) for k, v in hz.items()})
    E = {l["n"]: l["end"] for l in J["lines"]}; S = {l["n"]: l["start"] for l in J["lines"]}
    from pitch import ld
    for n, w0, w1, rec, s0, s1, b0, b1 in json.load(open("audio/edges.json")):                # is any sound cut off at the start or end?
        x = ld(f"raw/{rec}.mp3"); r = lambda a, b: lv(x[int(max(0, a) * 16000):int(b * 16000) + 1]); m = r(s0, s1); a, b = r(b0 - .04, b0 + .005) - m, r(b1 - .005, b1 + .04) - m
        if a > -22 or b > -22: print(f"   edge of line {n} '{w0} .. {w1}': before {a:.0f} after {b:.0f} dB")
    print("loudest", abs(fin).max(), "biggest jump", abs(np.diff(vo)).max())
    for nm, a, b in (("after 30", E[30] + .9, S[31] - .5), ("after 49", E[49] + .1, S[50] - .1), ("before 24", E[23] + .2, S[24] - .1), ("shot 36", E[35] + .5, S[37] - .2), ("trumpet song", J["trumpet"], S[47] - .2), ("card", J["card"], J["total"])):
        q = fin[int(a * SR):int(b * SR)]; print(f"{nm:13} {b - a:4.1f}s", " ".join("%.0f" % lv(q[i:i + SR // 2]) for i in range(0, len(q) - SR // 4, SR // 2)))
