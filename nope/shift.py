"""Moves pictures that are still good to their new numbers after the timings changed (hard links, nothing is redrawn).
python shift.py <old cuts.json>   shots whose length changed, or that are gone, are left out"""
import json, os, sys
O = "out/"; a = {n: (x, y) for n, x, y in json.load(open(sys.argv[1]))}; b = {n: (x, y) for n, x, y in json.load(open(O + "cuts.json"))}
for d in ("final", "done_final"):
    old = O + d + "_old"; assert not os.path.exists(old), old; os.rename(O + d, old); os.makedirs(O + d); k = 0
    for n, (x, y) in a.items():
        if n in b and b[n][1] - b[n][0] == y - x:
            for f in range(x, y):
                if os.path.exists(f"{old}/{f:05d}.jpg"): os.link(f"{old}/{f:05d}.jpg", f"{O}{d}/{f - x + b[n][0]:05d}.jpg"); k += 1
    print(d, "kept", k, "of", len(os.listdir(old)))
