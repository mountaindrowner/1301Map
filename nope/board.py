"""One good still of every shot, at the moment that tells it best -> out/board/<shot>.jpg (540 wide)"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = "/home/user/1301Map/nope"; C = [c[0] for c in json.load(open(H + "/out/cuts.json"))]; AT = {"2": .8, "3": .45, "4": .6, "7": .7, "11b": .75, "11c": .25, "13b": .92, "14": .5, "20b": .35, "21": .55, "22": .45, "23": .4, "32b": .45, "35": .47, "38": .93, "44b": .55, "44c": .5, "61a": .55, "61b": .55, "61c": .55, "61d": .55, "56b": .7, "69": .55, "50b": .7, "60c": .6, "48b": .8, "46": .5, "67b": .8, "29": .85, "55c": .8, "34": .3, "66a": .6}
os.makedirs(H + "/out/board", exist_ok=True); W = sys.argv[1].split(",") if len(sys.argv) > 1 else [c for c in C if not os.path.exists(f"{H}/out/board/{c}.jpg")]
def f(c): q = AT.get(c, .5); r = subprocess.run(["/opt/tse/blender/blender", "-b", "--python", H + "/draw.py", "--", "scene7", c, str(q), "540", "8", "1"], capture_output=True, text=True); p = f"{H}/out/look/{c}_{q}.jpg"; ok = "FAILED" not in r.stdout + r.stderr; ok and os.replace(p, f"{H}/out/board/{c}.jpg"); return c, ok
with ThreadPoolExecutor(4) as ex: bad = [c for c, ok in ex.map(f, W) if not ok]
print("stills", len(W), "failed", bad)
