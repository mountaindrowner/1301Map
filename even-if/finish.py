"""Color, captions, end card, sound and video file (1080x1920):
  python finish.py storyboard   the stills in out/board/ with a slow push-in   -> out/even-if-storyboard.mp4
  python finish.py final        the drawn shots in out/final/<shot>/frames     -> out/even-if-final.mp4
  python finish.py shot <id>    one drawn shot with its own sound, to look at  -> out/check/<id>.mp4"""
import functools
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import shots  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "town-story-engine", "bounce", "tools"))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
sys.path.insert(0, HERE)                                           # first-spot has an end card too: ours must win
import end_card  # noqa: E402
assert os.path.dirname(os.path.realpath(end_card.__file__)) == HERE
import grade  # noqa: E402
import post  # noqa: E402

cv2.setNumThreads(1)                                               # four workers already use the four processors
TM, W, H, FPS = shots.TM, 1080, 1920, 24
OUT, WAV, CARD = os.path.join(HERE, "out"), os.path.join(HERE, "audio", "final_audio.wav"), round(TM["card"] * FPS)
GRADE = .3
KEEP = {"I", "Nebuchadnezzar", "King", "Shadrach", "Meshach", "Abednego", "Soup", "Guy", "Your", "Majesty", "God"}
COLOR = dict(kid=(255, 255, 255), herald=(255, 178, 120), shadrach=(140, 200, 255), meshach=(186, 236, 120), abednego=(255, 150, 140), king=(222, 176, 255), official=(255, 222, 150))
# base = how far down the picture the captions sit: phone apps cover the bottom fifth, and no face reaches this low
for who, col in COLOR.items():
    post.STYLES["w_" + who] = dict(post.STYLES["word"], cap=68 / 1080, base=.76, stroke=9.5 / 1080, color=col)


def caps():
    """One word at a time; a word too quick to read alone shares the screen with the next one."""
    out = []
    for l in TM["lines"]:
        ws, hold, style = l["text"].split(), None, "w_" + l["who"]
        assert len(ws) == len(l["words"]), l["text"]
        for k, (raw, (_, t0, t1)) in enumerate(zip(ws, l["words"])):
            nx = l["words"][k + 1][1] if k + 1 < len(ws) else t1 + .4
            t1 = min(nx, t1 + .4)
            x = raw.strip('".,;:“”')
            core = x.strip("!?").replace("’", "'").split("'")[0]
            x = x if core in KEEP else x.lower()
            if hold:
                t0, x = hold[0], hold[1] + " " + x
            ends, nxt = raw.rstrip('"”')[-1] in ".,!?", ws[k + 1] if k + 1 < len(ws) else ""
            if t1 - t0 < .24 and not ends and nxt and len(x) + 1 + len(nxt) <= 14:
                hold = (t0, x)
            else:
                out.append([t0, t1, x, style])
                hold = None
    return out


CAPS = caps()


@functools.lru_cache(2)
def colored(src):
    """The picture with its light color grade, done once at its own size (a still is used for many frames)."""
    im = cv2.imread(src)[..., ::-1].astype(np.float32) / 255
    return (np.clip(im + GRADE * (grade.grade(im, grade.PRESETS["vivid"]) - im), 0, 1) * 255 + .5).astype(np.uint8)


def one(job):
    src, n, zoom, dst = job                                        # n = frame of the whole video, from 0
    t = n / FPS
    if src is None:
        end_card.frame((n - CARD) / FPS, W, H).save(dst, quality=97, subsampling=0)
        return
    im = colored(src)
    h, w = im.shape[:2]
    if zoom > 1:
        s = W / w * zoom
        im = cv2.warpAffine(im, np.float32([[s, 0, W / 2 - s * w / 2], [0, s, H / 2 - s * h / 2]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    elif w != W:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    if w != W:
        im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -.35, 0)
    im = Image.fromarray(im).convert("RGBA")
    live = [c for c in CAPS if c[0] <= t + 1e-6 < c[1]]
    if live:
        post._draw_caps(im, live, t, FPS)
    im.convert("RGB").save(dst, quality=97, subsampling=0)


def encode(d, out, t0, frames):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", d + "/%05d.jpg", "-ss", "%.4f" % t0, "-i", WAV, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-g", "48", "-c:a", "aac", "-b:a", "320k", "-aac_tns", "0", "-aac_pns", "0", "-movflags", "+faststart", "-t", "%.4f" % (frames / FPS), out], check=True)
    print("done ->", out, frames, "frames")


def main(tag, only=None):
    d = os.path.join(OUT, "done_" + (only or tag))
    shutil.rmtree(d, ignore_errors=True)                           # only ever holds frames this script made
    os.makedirs(d)
    jobs = []
    for k, fn in shots.SHOTS.items():
        if only and k != only:
            continue
        S = fn()
        f0 = round(S.t0 * FPS)
        if tag == "storyboard":
            P = S.picks
            cut = [0] + [round(((a + b) / 2 - S.t0) * FPS) for a, b in zip(P, P[1:])] + [S.N]
            for i in range(len(P)):
                jobs += [(OUT + "/board/%s_%d.png" % (k, i), f0 + q, 1.002 + .010 * (q - cut[i]) / 24) for q in range(cut[i], cut[i + 1])]
        else:
            fs = sorted(glob.glob(os.path.join(OUT, "final", k, "frames", "*.png")))
            assert len(fs) == S.N, "%s has %d of %d frames" % (k, len(fs), S.N)
            jobs += [(f, f0 + q, 1) for q, f in enumerate(fs)]
    if not only:
        jobs += [(None, n, 1) for n in range(CARD, round(TM["total"] * FPS))]
    first = jobs[0][1]
    assert [j[1] for j in jobs] == list(range(first, first + len(jobs))), "gap between shots"
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(one, [(s, n, z, d + "/%05d.jpg" % (n - first)) for s, n, z in jobs], chunksize=24))
    out = os.path.join(OUT, "check", only + ".mp4") if only else os.path.join(OUT, "even-if-%s.mp4" % tag)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    encode(d, out, first / FPS, len(jobs))


if __name__ == "__main__":
    main("final", sys.argv[2]) if sys.argv[1] == "shot" else main(sys.argv[1])
