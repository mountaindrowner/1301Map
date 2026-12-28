"""Color, captions, end card, sound and video file (1920x1080):
  python finish.py storyboard   the stills in out/board/ with a slow push-in   -> out/first-spot-storyboard.mp4
  python finish.py final        the drawn parts in out/final/<part>/frames     -> out/first-spot-final.mp4
  python finish.py nocard       like final, without the ending screen          -> out/first-spot-nocard.mp4
  python finish.py part <name>  one part with its own sound, to look at        -> out/check/<name>.mp4"""
import functools
import glob
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story  # noqa: E402
sys.path.insert(0, os.path.join(story.ENG, "bounce", "tools"))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import board  # noqa: E402
import end_card  # noqa: E402
import grade  # noqa: E402
import post  # noqa: E402

cv2.setNumThreads(1)                                               # four workers already use the four processors
W, H, FPS, CARD = 1920, 1080, 24, story.CARD
OUT = os.path.join(HERE, "out")
WAV = os.path.join(HERE, "audio", "final_audio.wav")
GRADE = .3
KEEP = {"I", "Milo", "Ruby", "God", "Monday", "Tuesday", "Wednesday", "Pastor", "Mark", "First", "Spot", "Bible", "HUSS"}
COLOR = dict(milo=(255, 255, 255), ruby=(255, 226, 92), controller=(150, 214, 255), trophy=(255, 190, 60), sandwich=(166, 236, 110), giant=(255, 150, 80), giant_milo=(255, 150, 80))
for who, col in COLOR.items():
    post.STYLES["w_" + who] = dict(post.STYLES["word"], cap=66 / 1920, base=.905, stroke=8.5 / 1920, color=col)


def script_words():
    """The captions use the wording of the script, not the shouting capitals the voices were given."""
    p = os.path.join(HERE, "captions.json")
    if not os.path.exists(p):
        tab = {}
        for l in open(os.path.join(os.path.dirname(HERE), "reference", "first-spot-instructions.md")):
            m = re.match(r"\| (\d+) \| (.+?) \| (.+?) \|", l)
            if m:
                tab[m[1]] = m[3].split()
        json.dump(tab, open(p, "w"), indent=0)
    return json.load(open(p))


def caps():
    """One word at a time; a word too quick to read alone shares the screen with the next one."""
    out, tab = [], script_words()
    for l in story.TM["lines"]:
        who = l["who"].lower().replace(" ", "_")
        style = "w_" + (who if who in COLOR else "milo")
        if l["n"] == 54:
            continue
        ws = tab.get(str(l["n"])) or [w[0] for w in l["words"]]
        hold = None
        for k, (raw, (_, t0, t1)) in enumerate(zip(ws, l["words"])):
            nx = l["words"][k + 1][1] if k + 1 < len(ws) else t1 + .4
            t1 = min(nx, t1 + .4)
            x = raw.strip('".,;:“”')
            core = x.strip("!?")
            x = x if core in KEEP or core.startswith(("I'", "God")) or core.isupper() else x.lower()
            if hold:
                t0, x = hold[0], hold[1] + " " + x
            ends = raw.rstrip('"”')[-1] in ".,!?"
            nxt = ws[k + 1] if k + 1 < len(ws) else ""
            if t1 - t0 < .24 and not ends and nxt and len(x) + 1 + len(nxt) <= 15:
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
    src, n, zoom, dst = job
    t = (n - 1) / FPS
    if src is None:
        end_card.frame(t - CARD, W, H).save(dst, quality=97, subsampling=0)
        return
    im = colored(src)
    h, w = im.shape[:2]
    if zoom > 1:                                                   # slow push-in for the stills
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


def encode(d, out, t0, frames, wav=WAV):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", d + "/%05d.jpg", "-ss", "%.4f" % t0, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-g", "48", "-c:a", "aac", "-b:a", "320k", "-aac_tns", "0", "-aac_pns", "0", "-movflags", "+faststart", "-t", "%.4f" % (frames / FPS), out], check=True)
    print("done ->", out, frames, "frames")


def main(tag, only=None):
    d = os.path.join(OUT, "done_" + (only or tag))
    os.makedirs(d, exist_ok=True)
    jobs, first = [], None
    for i, (name, t0, t1, _, _) in enumerate(story.PARTS):
        if only and name != only:
            continue
        f0, f1 = story.frames_of(t0, t1)
        first = f0 if first is None else first
        if tag == "storyboard":
            P = board.plan(name)
            for (a, show), b in zip(P, [p[0] for p in P[1:]] + [f1 - f0 + 1]):
                src = os.path.join(OUT, "board", "_" + name, "frames", "%04d.png" % show)
                jobs += [(src, f0 + q, 1.002 + .012 * (q - a) / 24) for q in range(a, b)]
        else:
            fs = sorted(glob.glob(os.path.join(OUT, "final", name, "frames", "*.png")))
            assert len(fs) == f1 - f0, "%s has %d of %d frames" % (name, len(fs), f1 - f0)
            jobs += [(f, f0 + k + 1, 1) for k, f in enumerate(fs)]
    if not only and tag != "nocard":
        jobs += [(None, n + 1, 1) for n in range(story.frames_of(CARD, 0)[0], int(round(story.TM["total"] * FPS)))]
    assert [j[1] for j in jobs] == list(range(first + 1, first + 1 + len(jobs))), "gap between parts"
    jobs = [(s, n, z, d + "/%05d.jpg" % (n - first)) for s, n, z in jobs]
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(one, jobs, chunksize=24))
    os.makedirs(OUT + "/check", exist_ok=True)
    encode(d, OUT + ("/check/%s.mp4" % only if only else "/first-spot-%s.mp4" % tag), first / FPS, len(jobs), os.path.join(HERE, "audio", "nocard", "final_audio.wav") if tag == "nocard" else WAV)


if __name__ == "__main__":
    main("final", sys.argv[2]) if sys.argv[1] == "part" else main(sys.argv[1])
