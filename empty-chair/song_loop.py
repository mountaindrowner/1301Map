"""Turn a short clip of the chosen song into a seamless loop as long as the video:
python song_loop.py <clip.mov>  -> clips/empty_chair/audio/music.flac  (finish.py uses it instead of the built music)
The clip holds 30 and a half notes of a 32-note pattern; notes 31-32 are filled in with notes 25-26 (same bar, same pitch)."""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import stft

import story

SR = 48000
AUD = os.path.join(story.ENG, "bounce", "clips", "empty_chair", "audio")
D = story.TM["duration"] + .3
tmp = os.path.join(AUD, "_song.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-vn", "-ac", "2", "-ar", str(SR), tmp], check=True)
x, _ = sf.read(tmp)
os.remove(tmp)
m = x.mean(1)

_, _, Z = stft(m, SR, nperseg=1024, noverlap=1024 - 48)              # note starts, to the millisecond
fl = np.maximum(0, np.diff(np.log1p(200 * abs(Z)), axis=1)).sum(0)
fl = np.convolve(fl, np.ones(9) / 9, "same")
score = lambda p, o: np.mean([fl[int(round((o + k * p) * 1000))] for k in range(30)])
P, O = max(((p, o) for p in np.arange(.3255, .3276, .0001) for o in np.arange(.02, .07, .001)), key=lambda q: score(*q))


def best(a, b, n=int(.12 * SR), w=int(.004 * SR)):
    """Shift b a little so the waveforms at a and b line up."""
    ref = m[a:a + n]
    return max(range(b - w, b + w), key=lambda j: np.dot(ref, m[j:j + n]) / (np.linalg.norm(m[j:j + n]) + 1e-9))


def join(a, b, n):
    """a then b, sharing n samples (equal power)."""
    r = np.linspace(0, np.pi / 2, n)[:, None]
    return np.concatenate([a[:-n], a[-n:] * np.cos(r) + b[:n] * np.sin(r), b[n:]])


at = lambda k: int(round((O + k * P) * SR))
pre, X = int(.012 * SR), int(.020 * SR)                             # joins sit just before a note starts
n31 = at(30) - pre
src = best(at(30) + int(.03 * SR), at(24) + int(.03 * SR)) - int(.03 * SR) - pre
full = join(x[:n31 + X], x[src:src + int(2 * P * SR) + X], X)        # ends one join-length past the last note
start = max(0, at(0) - pre)
L = int(round(32 * P * SR))
piece = full[start:start + L + X]
out = piece
while len(out) < D * SR:
    out = join(out, piece, X)
out = out[:int(D * SR)]
f = int(.9 * SR)
end = int(story.TM["duration"] * SR)
out[end - f:end] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
out[end:] = 0
out *= .5 / abs(out).max()
sf.write(os.path.join(AUD, "music.flac"), out, SR)
print("beat %.4f s, first note %.3f s, loop %.3f s, repeats %.2f times" % (P, O, L / SR, story.TM["duration"] * SR / L))
