"""One captioned picture per shot, to look at: python peek.py [board|final] out/peek <shots or all> [moments .6]"""
import sys, os, subprocess
from finish import *
def main_():
    m, sel, at = sys.argv[1], sys.argv[2], [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else ".6").split("+")]; d = OUT + "/peek"; os.makedirs(d, exist_ok=True); jobs = []
    for n, a, b in CUTS:
        if sel == "all" or n in sel.split(","):
            for q in at: f = min(b - 1, int(a + q * (b - a))); jobs.append((f"{OUT}/board/{n}.jpg" if m == "board" else f"{OUT}/final/{f:05d}.jpg", f, 1, f"{d}/{n}_{q}.jpg"))
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, jobs))
    P = 30
    for k in range(0, len(jobs), P): subprocess.run([sys.executable, "/tmp/claude-0/s/757967628669/scratchpad/grid.py", f"{OUT}/p{k // P}.jpg", "560", "10"] + [j[3] for j in jobs[k:k + P]])
if __name__ == "__main__": main_()
