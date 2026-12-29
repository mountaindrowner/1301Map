"""Draws the final pictures (1080x1920), scene by scene, four at a time. Skips pictures that already exist.
  python render.py [scenes like 1,2] [--shots 5a,6] """
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.realpath(__file__)); C = json.load(open(H + "/out/cuts.json")); SC = {1: (1, 9), 2: (10, 18), 3: (19, 34), 4: (35, 44), 5: (45, 53), 6: (54, 66), 7: (67, 70)}; num = lambda n: int("".join(q for q in n if q.isdigit())); D = H + "/out/final"; os.makedirs(D, exist_ok=True)
SAMPLES = os.environ.get("SAMPLES", "4")
def jobs(sel):
    out = []
    for n, a, b in C:
        if sel(n):
            for k in range(a, b, 36):
                if any(not os.path.exists(f"{D}/{f:05d}.jpg") for f in range(k, min(b, k + 36))): out.append((n, k, min(b, k + 36)))
    return out
def go(j):
    n, a, b = j
    for _ in range(3):
        r = subprocess.run(["/opt/tse/blender/blender", "-b", "--python", H + "/draw.py", "--", f"scene{min(7, next(s for s, (x, y) in SC.items() if x <= num(n) <= y))}", f"{n}@{a}-{b}", "all", "1080", SAMPLES, "1"], capture_output=True, text=True)
        if all(os.path.exists(f"{D}/{f:05d}.jpg") for f in range(a, b)): return
    print("PROBLEM", n, a, b, (r.stdout + r.stderr)[-600:], flush=True)
if __name__ == "__main__":
    args = sys.argv[1:]; t0 = time.time()
    if "--shots" in args: S = args[args.index("--shots") + 1].split(","); todo = [jobs(lambda n: n in S)]
    else: todo = [jobs(lambda n, s=s: SC[s][0] <= num(n) <= SC[s][1]) for s in (map(int, args[0].split(",")) if args else range(1, 8))]
    for j in todo:
        with ThreadPoolExecutor(4) as ex: list(ex.map(go, j))
        print("scene done", j[0][0] if j else "-", "->", j[-1][0] if j else "-", "%.0f min" % ((time.time() - t0) / 60), flush=True)
