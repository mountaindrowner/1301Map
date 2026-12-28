"""Does every "bow" rhyme with "cow"? Two independent tests on each recording: sound match against both sayings, and mouth openness (F1, in Hz) of the vowel.
python check_bow.py   -> reads raw/samples.json and raw/s_*.mp3"""
import json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
W = json.load(open("raw/samples.json"))
if len(sys.argv) > 1:                                               # python check_bow.py kA_a kC_a ...  -> recordings from raw/words.json
    A = json.load(open("raw/words.json")); W = {k: [w for w in A[k] if not re.search(r"[\[\]]", w[0]) and w[0] not in ("to",) or w[0] == "to" and k[1] != "D"] for k in sys.argv[1:]}
END = {"bow": "", "bows": " Z", "bowing": " IH NG", "bau": ""}


def key(w): return "bow" if "ba" in w and "/" in w else re.sub(r"[^a-z']", "", w.lower())


def f1(x, sr=16000):
    x = np.append(x[0], x[1:] - .95 * x[:-1])[::2]; sr //= 2         # up to 4 kHz is enough
    x = x * np.hamming(len(x)); n = 10
    r = np.correlate(x, x, "full")[len(x) - 1:len(x) + n]
    R = np.array([[r[abs(i - j)] for j in range(n)] for i in range(n)]) + np.eye(n) * r[0] * 1e-6
    z = np.roots(np.r_[1, -np.linalg.solve(R, r[1:n + 1])]); z = z[z.imag > 0]
    f = np.angle(z) * sr / 2 / np.pi; b = -np.log(abs(z)) * sr / np.pi
    f = sorted(f[(b < 400) & (f > 220)]); return f[0] if len(f) else np.nan


def one(k):
    from pocketsphinx import Decoder
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", ("raw/%s.mp3" if len(sys.argv) > 1 else "raw/s_%s.mp3") % k, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16)
    out = []
    for i, (w, a, b) in enumerate(W[k]):
        t = key(w)
        if t not in END:
            continue
        lo, hi = max(0, i - 2), min(len(W[k]) - 1, i + 2)
        ws = [key(q[0]) for q in W[k][lo:hi + 1]]
        cut = x[int(max(0, W[k][lo][1] - .08) * 16000):int((W[k][hi][2] + .1) * 16000)]
        s = {}
        for v, p in (("cow", "B AW"), ("toe", "B OW")):
            d = Decoder(loglevel="FATAL"); d.add_word("bowx", p + END[t], True)
            d.set_align_text(" ".join("bowx" if q in END else q for q in ws)); d.start_utt(); d.process_raw(cut.tobytes(), full_utt=True); d.end_utt()
            seg = list(d.seg()); s[v] = sum(np.log(max(q.ascore, 1e-300)) for q in seg)
            if v == "cow":
                g = next((q for q in seg if q.word == "bowx"), None)
        F = [f1(x[int(c * 16000):int((c + .03) * 16000)].astype(float)) for c in np.arange(a + .03, a + (b - a) * .65, .01)]
        out.append((w, "sound match cow-toe %+.0f" % (s["cow"] - s["toe"]), "F1 %s" % " ".join("%.0f" % f for f in F[::2])))
    return k, out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as e:
        for k, o in e.map(one, W):
            for q in o:
                print("%-14s" % k, *q)
