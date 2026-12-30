"""Color, captions, verse, sound and video file (1080x1920).
  python finish.py board          stills in out/board/  -> ../nope-storyboard.mp4 (in this folder's out/)
  python finish.py final          out/final/%05d.jpg    -> out/nope-final.mp4
  python finish.py clip a b name  pictures a..b of out/final (or out/test) with their own sound -> checks/name.mp4"""
import functools, json, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.realpath(__file__)); T = os.path.join(os.path.dirname(HERE), "town-story-engine"); sys.path.insert(0, os.path.join(T, "bounce", "tools"))
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import grade, post
cv2.setNumThreads(1)
TM = json.load(open(os.path.join(HERE, "audio", "timings.json"))); W, H, FPS = 1080, 1920, 24; NF = round(TM["total"] * FPS); OUT, WAV = os.path.join(HERE, "out"), os.path.join(HERE, "audio", "final_audio.wav"); CUTS = json.load(open(os.path.join(OUT, "cuts.json")))
COLOR = dict(worm=(255, 255, 255), jonah=(150, 212, 255), storm=(205, 216, 236), fish=(140, 226, 240), plant=(186, 240, 130), captain=(255, 190, 130), sailor=(255, 190, 130), king=(226, 184, 255), cow=(255, 200, 208), onit=(255, 220, 40), nope=(255, 78, 66))
BASE = .655
for k, c in COLOR.items(): post.STYLES["n_" + k] = dict(post.STYLES["word"], cap=(92 if k in ("onit", "nope") else 70) / 1080, base=BASE, stroke=(12 if k in ("onit", "nope") else 9.5) / 1080, color=c, wrap=.84)
post.STYLES["verse"] = dict(post.STYLES["word"], cap=36 / 1080, base=.112, pitch=62 / 1920, stroke=3.0 / 1080, color=(255, 222, 140), wrap=.92, pop=False)
VERSE = "You are a loving and merciful God,\nalways patient, always kind.\nJonah 4:2 (GNT)"
clean = lambda w: w.strip('"“”').rstrip(",").rstrip()
def nodot(x): return x if x.endswith("...") else x.rstrip(".")


def caps():
    """One to three words at a time, following the voice."""
    out = []
    for l in TM["lines"]:
        if l["n"] in (79, 80, 81): continue                    # said together with line 82: one caption is enough
        ws, k = l["words"], 0
        while k < len(ws):
            w = ws[k][0]; two = " ".join(clean(q[0]).lower().strip(".!") for q in ws[k:k + 2])
            if two == "on it": n, txt, st = 2, "ON IT!" if "..." not in w and not (l["n"] == 44) else "ON IT.", "onit"
            elif clean(w).lower().strip(".") == "nope": n, txt, st = 1, "NOPE.", "nope"
            else:
                n, st = 1, l["who"]
                while k + n < len(ws) and n < 3 and ws[k + n - 1][0].rstrip('"')[-1] not in ".,!?" and len(" ".join(q[0] for q in ws[k:k + n + 1])) <= 15 and " ".join(clean(q[0]).lower().strip(".!") for q in ws[k + n:k + n + 2]) != "on it" and (ws[k + n - 1][2] - ws[k][1] < .62 or ws[k + n][2] - ws[k + n][1] < .16): n += 1
                txt = " ".join(nodot(clean(q[0])) for q in ws[k:k + n])
            t0, t1 = ws[k][1], ws[k + n - 1][2]; nx = ws[k + n][1] if k + n < len(ws) else t1 + .45; e = min([nx, t1 + .45] + ([] if st in ("onit", "nope") else [f / FPS for _, f, _ in CUTS if f / FPS > t1 + .06])); out.append([t0, e, txt, "n_" + st]); k += n
    return out
CAPS = caps(); L = {l["n"]: l for l in TM["lines"]}; V0, V1 = next(a for n, a, b in CUTS if n == "65a") / FPS, next(b for n, a, b in CUTS if n == "66b") / FPS


def look(im):
    """Light color, a soft glow on the bright parts and a touch of sharpness."""
    f = im[..., ::-1].astype(np.float32) / 255; f = f + .24 * (grade.grade(f, grade.PRESETS["vivid"]) - f); s = cv2.resize(f, (W // 6, H // 6), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(np.clip(s - .78, 0, 1), (0, 0), 9); f = np.clip(f + .42 * cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR), 0, 1); f = np.clip(f * 1.28 - cv2.GaussianBlur(f, (0, 0), 1.5) * .28, 0, 1); return (f * 255 + .5).astype(np.uint8)


@functools.lru_cache(2)
def looked(src): return look(cv2.resize(cv2.imread(src), (W, H), interpolation=cv2.INTER_CUBIC))


def one(job):
    src, n, zoom, dst = job; t = n / FPS; im = looked(src)
    if zoom != 1: im = cv2.warpAffine(im, np.float32([[zoom, 0, W / 2 - zoom * W / 2], [0, zoom, H / 2 - zoom * H / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    im = Image.fromarray(im).convert("RGBA"); live = [c for c in CAPS if c[0] <= t + 1e-6 < c[1]]
    if V0 <= t < V1:
        a = min(1, max(0, (t - V0 - .35) / .6))
        if a > 0: v = Image.new("RGBA", im.size, (0, 0, 0, 0)); post._draw_caps(v, [(0, 1e9, VERSE, "verse")], t, FPS); v.putalpha(v.getchannel("A").point(lambda q: int(q * a))); im.alpha_composite(v)
    if live: post._draw_caps(im, live, t, FPS)
    im.convert("RGB").save(dst, quality=96, subsampling=0)


def encode(d, out, n0, n, crf=17):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(n0), "-i", d + "/%05d.jpg", "-ss", "%.4f" % (n0 / FPS), "-i", WAV, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-g", "48", "-c:a", "aac", "-b:a", "256k", "-aac_tns", "0", "-aac_pns", "0", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-movflags", "+faststart", "-t", "%.4f" % (n / FPS), out], check=True); print("done ->", out, n, "pictures")


def main():
    m = sys.argv[1]
    if m == "caps": [print("%.2f" % c[0], c[2], c[3][2:]) for c in CAPS]; return
    d = os.path.join(OUT, "done_" + m); os.makedirs(d, exist_ok=True); a, b = 0, NF
    if m == "clip": a, b = int(sys.argv[2]), int(sys.argv[3])
    jobs = []
    for name, f0, f1 in CUTS:
        for n in range(max(a, f0), min(b, f1)):
            dst = os.path.join(d, "%05d.jpg" % n); src = os.path.join(OUT, "board", name + ".jpg") if m == "board" else os.path.join(OUT, "final", "%05d.jpg" % n)
            if not os.path.exists(src): print("no picture", src); continue
            if m == "board" or not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src): jobs.append((src, n, 1 + .035 * (n - f0) / max(24, f1 - f0) if m == "board" else 1, dst))
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, jobs, chunksize=8))
    if m == "clip": os.makedirs(os.path.join(HERE, "checks"), exist_ok=True)
    encode(d, dict(board=os.path.join(OUT, "nope-storyboard.mp4"), final=os.path.join(OUT, "nope-final.mp4")).get(m) or os.path.join(HERE, "checks", sys.argv[4] + ".mp4"), a, b - a, 23 if m == "board" else 17)
if __name__ == "__main__": main()
