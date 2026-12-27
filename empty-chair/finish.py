"""Color, captions, end card, sound and video file:  python finish.py preview|final [sound: only redo the audio]  -> clips/empty_chair/out.mp4"""
import glob
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import end_card  # noqa: E402
import foley  # noqa: E402
import grade  # noqa: E402
import post  # noqa: E402

tag = sys.argv[1]
CLIP, SRC, FPS = os.path.join(story.ENG, "bounce", "clips", "empty_chair"), os.path.join(HERE, "out", tag), story.FPS
DST = os.path.join(SRC, "done")
post.STYLES["word"].update(base=.715, cap=40.0 / 540)          # bigger than the engine's, and below the faces
CARD = story.STARTS[12]
GRADE = .3                                                     # a touch of the engine's color boost; all of it turns skin neon
TM = story.TM
KEEP = {"I", "Kevin", "Crossroads", "Youth"}


def caps():
    """One word at a time; a word too quick to read alone (under .19 s) shares the screen with the next one."""
    out, W, hold = [], TM["words"], None
    for k, raw in enumerate(W):
        t0 = TM["times"][k][0]
        if t0 >= CARD - .01:
            break
        t1 = min(TM["times"][k + 1][0], TM["times"][k][1] + .45)
        x = raw.strip('".,;:')
        x = x if x.strip("!?") in KEEP or x.startswith("I'") else x.lower()
        x = "MINE!" if x == "mine!" else x
        if hold:
            t0, x = hold[0], hold[1] + " " + x
        nxt = W[k + 1].strip('".,;:!?') if k + 1 < len(W) else ""
        ends = raw.rstrip('"')[-1] in ".,!?"
        if t1 - t0 < .19 and not ends and len(x) + 1 + len(nxt) <= 13:
            hold = (t0, x)
        else:
            out.append([t0, t1, x, "word"])
            hold = None
    return out


CAPS = caps()


def one(job):
    src, n, size = job
    dst = os.path.join(DST, "%04d.png" % n)
    t = (n - 1) / FPS
    if src is None:
        end_card.frame(t - CARD, *size).save(dst, compress_level=1)
        return
    im = cv2.imread(src)[..., ::-1].astype(np.float32) / 255
    im = Image.fromarray((np.clip(im + GRADE * (grade.grade(im, grade.PRESETS["vivid"]) - im), 0, 1) * 255 + .5).astype(np.uint8)).convert("RGBA")
    live = [c for c in CAPS if c[0] <= t + 1e-6 < c[1]]
    if live:
        post._draw_caps(im, live, t, FPS)
    im.convert("RGB").save(dst, compress_level=1)


def sound(frames):
    own = [f for f in glob.glob(CLIP + "/audio/music.*") if not f.endswith("music.wav")]
    if not own:                                                     # a track you add yourself wins over the built one
        subprocess.run([sys.executable, HERE + "/music.py", CLIP + "/audio/music.wav"], check=True)
    subprocess.run([sys.executable, os.path.join(story.ENG, "audio_tools", "mix.py"), "%.3f" % TM["duration"]], cwd=CLIP, check=True,
                   env=dict(os.environ, MUSIC_DB="14" if own else "17"))
    out = os.path.join(CLIP, "out.mp4" if tag == "final" else "preview.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", DST + "/%04d.png", "-i", CLIP + "/audio/final_audio.wav",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17" if tag == "final" else "20", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-t", "%.3f" % (frames / FPS), out], check=True)
    print("done ->", out, frames, "frames")


def main():
    os.makedirs(DST, exist_ok=True)
    jobs, sfx, prev, size = [], [], None, None
    for i, (name, t0, t1, st, _) in enumerate(story.SEGMENTS):
        f0, f1 = story.frames_of(t0, t1)
        seg = os.path.join(SRC, "seg%d" % i)
        if i < len(story.BUILD):
            fs = sorted(glob.glob(seg + "/frames/*.png"))
            assert len(fs) == f1 - f0, "part %d has %d of %d frames" % (i, len(fs), f1 - f0)
            size = size or Image.open(fs[0]).size
            jobs += [(f, f0 + k + 1, size) for k, f in enumerate(fs)]
            bake = json.load(open(seg + "/bake.json"))
            sfx += foley.segment(bake, f0 / FPS, st, prev)[0]
            sfx += [[round(f0 / FPS + e["t"], 3), e["name"], e.get("gain", 1), e.get("dur")] for e in bake.get("effects", []) if e["kind"] == "sfx"]
        else:
            jobs += [(None, n + 1, size) for n in range(f0, f1)]
            sfx += [[CARD + .02, "sparkle", .45, None]]
        prev = st
    json.dump(sorted(sfx), open(CLIP + "/sfx.json", "w"))
    json.dump([], open(CLIP + "/amb.json", "w"))
    json.dump([[round(c[0], 2), round(c[1], 2), c[2]] for c in CAPS], open(SRC + "/captions.json", "w"))
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(one, jobs, chunksize=12))
    sound(len(jobs))


if __name__ == "__main__":
    sound(len(glob.glob(DST + "/*.png"))) if "sound" in sys.argv else main()
