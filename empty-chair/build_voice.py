"""Assemble the narration:  python build_voice.py <pastor: jon|paul|jamar> <out_dir>
Writes vo_<pastor>.wav (48 kHz) and timings_<pastor>.json (every caption word, seconds)."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "raw"))
import words as W  # noqa: E402

SR, PITCH, QUIET = 48000, 1.4, 0.93    # Adam: sped up 1.4x with the pitch rising too; sneaking part a touch slower
# (recording, phrase, pause after in seconds)
PLAN = ([("A", 0, .16), ("A", 1, .30), ("D", 0, .30), ("D", 1, .34), ("D", 2, .28), ("D", 3, .34), ("D", 4, .14),
         ("A", 7, .14), ("A", 8, .22), ("A", 9, .34), ("A", 10, .16), ("A", 11, .16), ("A", 12, .62)]
        + [("B", 0, .16), ("B", 1, .70), ("E1", 2, .75), ("E1", 3, .08), ("E1", 4, .40), ("E1", 5, .14),
           ("P", 0, .22), ("P", 1, .20), ("P", 2, .50), ("E1", 7, .55), ("E1", 8, 1.10), ("C", 2, .22), ("C", 3, 3.2)])


def load(path, filt):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", filt, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def loud(x):
    return np.sqrt((x[np.abs(x) > .02] ** 2).mean())


def build(who, out):
    up = "aresample=48000,asetrate=%d,aresample=48000" % (SR * PITCH)
    words = dict(A=W.A, B=W.B, C=W.C, D=W.D, E1=W.E1, P=W.PASTOR[who])
    speed = dict(A=PITCH, B=PITCH * QUIET, C=PITCH, D=PITCH, E1=PITCH, P=1.0)
    audio = {k: load("%s/raw/%s.mp3" % (HERE, k), up + (",atempo=%.3f" % QUIET if k == "B" else "")) for k in "A B C D E1".split()}
    audio["P"] = load("%s/raw/pastor_%s.mp3" % (HERE, who), "highpass=f=60")
    ref = loud(audio["A"])
    for k, g in (("B", .9), ("C", 1.0), ("D", 1.0), ("E1", 1.12), ("P", 1.0)):
        audio[k] *= g * ref / loud(audio[k])
    parts, times, t = [], [], 0.0
    for src, i, gap in PLAN:
        ph, f = words[src], speed[src]
        a, b = ph[i][0][1] / f, ph[i][-1][2] / f
        before = ph[i - 1][-1][2] / f if i else 0.0
        after = ph[i + 1][0][1] / f if i + 1 < len(ph) else 1e9
        a2, b2 = max(a - .05, (a + before) / 2, 0), min(b + .07, (b + after) / 2, len(audio[src]) / SR)
        times += [(w, t + s / f - a2, t + e / f - a2) for w, s, e in ph[i]]
        seg = audio[src][int(a2 * SR):int(b2 * SR)].copy()
        n = int(.008 * SR)
        seg[:n] *= np.linspace(0, 1, n)
        seg[-n:] *= np.linspace(1, 0, n)
        parts += [seg, np.zeros(int(gap * SR), np.float32)]
        t += (len(seg) + int(gap * SR)) / SR
    a = np.concatenate(parts)
    a = np.tanh(a * 1.1 / np.percentile(np.abs(a), 99.9)) * .85        # catch the shouted peaks gently
    sf.write(os.path.join(out, "vo_%s.wav" % who), a, SR)
    json.dump({"words": [w for w, _, _ in times], "times": [[round(s, 3), round(e, 3)] for _, s, e in times],
               "duration": round(len(a) / SR, 3)}, open(os.path.join(out, "timings_%s.json" % who), "w"), indent=0)
    return times, len(a) / SR


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    tm, d = build(sys.argv[1], sys.argv[2])
    print(sys.argv[1], "%.1f s, %d words, %s" % (d, len(tm), "order ok" if all(x[1] <= y[1] for x, y in zip(tm, tm[1:])) else "ORDER BAD"))
