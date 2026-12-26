"""Assemble the narration:  python build_voice.py <lady: carol|d1|d2|d3> <out_dir>
Writes vo_<lady>.wav (48 kHz) and timings_<lady>.json (every caption word, seconds)."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "raw"))
import words as W  # noqa: E402

SR, PITCH = 48000, 1.4                 # Adam: sped up 1.4x with the pitch rising too
SLOW = 0.93                            # quiet section: a touch slower, same raised pitch
LADY = {"carol": [(0, 1.80), (2.08, 2.80), (3.18, 4.80)], "d1": [(0, 2.06), (2.28, 3.07), (3.14, 4.70)],
        "d2": [(.03, 1.90), (2.02, 2.75), (2.83, 4.25)], "d3": [(.03, 2.02), (2.24, 3.10), (3.22, 4.65)]}
LADY_WORDS = [("Since before you moved in, kid.", [0, .325, .685, .871, 1.207, 1.416, 1.846]),
              ("Sit down.", [0, .291, .79]), ("Your fries are getting cold.", [0, .255, .662, .778, 1.056, 1.73])]
# (recording, phrase index, pause after in seconds, tempo)
PLAN = ([("A", i, g, 1.0) for i, g in enumerate([.16, .30, .30, .34, .30, .34, .14, .14, .22, .34, .16, .16, .62])]
        + [("B", 0, .16, SLOW), ("B", 1, .75, SLOW), ("B", 2, 1.25, SLOW), ("B", 3, .22, SLOW), ("B", 4, .55, SLOW),
           ("B", 5, .18, SLOW), ("L", 0, .22, 1), ("L", 1, .20, 1), ("L", 2, .60, 1)]
        + [("C", 0, .70, 1.0), ("C", 1, 1.35, 1.0), ("C", 2, .22, 1.0), ("C", 3, 3.2, 1.0)])


def load(path, filt):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", filt, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def build(lady, out):
    up = "aresample=48000,asetrate=%d,aresample=48000" % (SR * PITCH)
    audio = {"A": load(HERE + "/raw/A.mp3", up), "C": load(HERE + "/raw/C.mp3", up),
             "B": load(HERE + "/raw/B.mp3", up + ",atempo=%.3f" % SLOW),
             "L": load(HERE + "/raw/lady_%s.mp3" % lady, "highpass=f=70")}
    rms = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean())
    audio["L"] *= .95 * rms(audio["B"]) / rms(audio["L"])
    parts, times, t = [], [], 0.0
    for src, i, gap, tempo in PLAN:
        if src == "L":
            a, b = LADY[lady][i]
            txt, marks = LADY_WORDS[i]
            k = (b - a) / marks[-1]
            ws = [(w, t + marks[j] * k, t + marks[j + 1] * k) for j, w in enumerate(txt.split())]
        else:
            ph, f = getattr(W, src)[i], PITCH * tempo
            before = getattr(W, src)[i - 1][-1][2] / f if i else 0.0
            nxt = getattr(W, src)[i + 1][0][1] / f if i + 1 < len(getattr(W, src)) else 1e9
            a, b = ph[0][1] / f, ph[-1][2] / f
            lead = min(.05, max(0, (a - before) * .5))
            a2, b2 = a - lead, min(b + .07, (b + nxt) / 2, len(audio[src]) / SR)
            ws = [(w, t + s / f - a2, t + e / f - a2) for w, s, e in ph]
            a, b = a2, b2
        seg = audio[src][int(a * SR):int(b * SR)].copy()
        n = int(.008 * SR)
        seg[:n] *= np.linspace(0, 1, n)
        seg[-n:] *= np.linspace(1, 0, n)
        parts += [seg, np.zeros(int(gap * SR), np.float32)]
        times += ws
        t += (len(seg) + int(gap * SR)) / SR
    a = np.concatenate(parts)
    a *= .89 / np.abs(a).max()
    sf.write(os.path.join(out, "vo_%s.wav" % lady), a, SR)
    json.dump({"words": [w for w, _, _ in times], "times": [[round(s, 3), round(e, 3)] for _, s, e in times],
               "duration": round(len(a) / SR, 3)}, open(os.path.join(out, "timings_%s.json" % lady), "w"), indent=0)
    return times, len(a) / SR


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    tm, d = build(sys.argv[1], sys.argv[2])
    print(sys.argv[1], "%.1f s, %d words" % (d, len(tm)))
