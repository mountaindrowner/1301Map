"""Original music for the story, built from scratch (no samples): bouncy and warm at dinner, low and quiet for the
sneaking, silent on "It was mine!", soft for the talk, then warm again from "So I sat down!".  -> audio/music.wav"""
import json
import os
import sys
import wave
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.realpath(__file__))
TM = json.load(open(os.path.join(HERE, "timings.json")))
w, D = [t[0] for t in TM["times"]], TM["duration"]
out = np.zeros(int((D + 4) * SR))
rs = np.random.RandomState(3)


def note(f, d, a=.004, harm=(1, .3, .1), dec=4.0):
    t = np.arange(int(d * SR)) / SR
    return sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm)) * np.minimum(1, t / a) * np.exp(-t * dec / d) * np.minimum(1, (d - t) / .02)


def pad(f, d):
    t = np.arange(int(d * SR)) / SR
    e = np.minimum(1, t / .35) * np.minimum(1, (d - t) / .5)
    return sum(np.sin(2 * np.pi * f * m * t + p) * g for m, p, g in ((1, 0, 1), (1.004, 1, .8), (2, 2, .22), (3, .5, .06))) * e


def put(x, t, g):
    i = int(t * SR)
    n = min(len(x), len(out) - i)
    if n > 0 and i >= 0:
        out[i:i + n] += x[:n] * g


C, G, Am, F, Em = [130.8, 164.8, 196.0], [98.0, 123.5, 146.8], [110.0, 130.8, 164.8], [87.3, 110.0, 130.8], [82.4, 98.0, 123.5]


def groove(t0, t1, bpm, chords, full=1.0):
    """Uke-like strums, marimba tune, round bass, soft kick, shaker and claps."""
    b, k = 60 / bpm, 0
    tune = [[2, 0, 1, 2, 1, None, 0, 1], [2, None, 1, 0, 1, 2, None, 0]]
    while t0 + k * b < t1 - .05:
        ch, t = chords[(k // 4) % len(chords)], t0 + k * b
        if k % 2 == 0:
            put(note(ch[0], b * 1.7, .006, (1, .45, .12), 3), t, .55)
            x = np.arange(int(.16 * SR)) / SR
            put(np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-x * 40)) / SR) * np.exp(-x * 22), t, .55 * full)
        elif full > .5:
            c = rs.randn(int(.09 * SR)); c = np.diff(c, prepend=0) * np.exp(-np.arange(len(c)) / SR * 45)
            put(c, t, .07)
        for q, f in enumerate(ch):                                      # off-beat strum
            put(note(f * 2, .32, .003, (1, .5, .25, .1), 6), t + b / 2 + .012 * q, .17)
        for h in (0, 1):
            j = tune[(k // 8) % 2][(k * 2 + h) % 8]
            if j is not None:
                put(note(ch[j] * 4, .38, .002, (1, .1, .22), 6), t + h * b / 2, .24)
            s = rs.randn(int(.045 * SR)); s = np.diff(s, prepend=0) * np.exp(-np.arange(len(s)) / SR * 90)
            put(s, t + h * b / 2, .035 * full)
        k += 1
    return t0 + k * b


groove(0, w[72] + .35, 116, [C, G, Am, F])
for i, ch in enumerate([Am, F]):                                        # the sneaking: low hum and slow plucks
    t = w[73] - .1 + i * 1.75
    for f in ch:
        put(pad(f, 1.95), t, .16)
    for q in range(4):
        put(note(ch[(0, 2, 1, 2)[q]] * 2, .5, .003, (1, .2), 5), t + q * .4375, .22)
for i, ch in enumerate([C, F, Am, F, G]):                                # the talk: warm and soft, under the pastor
    t, d = w[97] - .1 + i * 1.17, 1.6
    for f in ch:
        put(pad(f * 2, d), t, .075)
    put(note(ch[0], 1.2, .01, (1, .4), 3), t, .3)
for q, f in enumerate((523.3, 659.3, 784.0, 1046.5)):                    # lift into "So I sat down!"
    put(note(f, .5, .002, (1, .1, .2), 5), w[112] - .36 + q * .09, .2)
end = D - 1.5
last = groove(w[112], end, 120, [C, F, G, C, F, G], 1.0)
for q, f in enumerate((130.8, 196.0, 261.6, 329.6, 392.0, 523.3)):       # last warm chord
    put(note(f, 2.4, .004, (1, .3, .1), 4), last + .03 * q, .32)
x = out[:int(D * SR)]
x[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))
x = x / np.abs(x).max() * .8
f = wave.open(sys.argv[1], "w")
f.setnchannels(1), f.setsampwidth(2), f.setframerate(SR)
f.writeframes((x * 32767).astype(np.int16).tobytes())
