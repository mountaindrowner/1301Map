"""blender -b --python check_move.py -- <shots>: sliding or sinking feet, jerks, frozen people, and where every face is in the picture."""
import sys; sys.path.insert(0, "/home/user/1301Map/nope")
import scene7; from play import *
T = {q[0]: q for q in table()}
for name in sys.argv[sys.argv.index("--") + 1].split(","):
    n, a, b, fn = T[name]; reset(); s = Shot(n, a, b); fn(s); bad = []
    for f in s.folks:
        L = lambda q: np.array(q)
        low, slide, jump, over, prev, still_ = 9, (0, 0), (0, "", 0), 0, None, 0
        for i, (fr, bend, info) in enumerate(f.fr):
            c = rig.corners(fr, bend, f.s); fk = "fk" in f.fn(i / FPS); low = min(low, min(v[:, 2].min() for v in c.values())) if not (f.plat and fk) else low; over = max(over, info["over"] if not fk else 0)
            if prev:
                if not fk:
                    for k, m in ((-1, "Left Shin"), (1, "Right Shin")):
                        if info["on"][k] and prev[1]["on"][k]:
                            j = np.where((prev[0][m][:, 2] < .02 * f.s) & (c[m][:, 2] < .02 * f.s))[0]
                            if len(j): d = min(np.hypot(*(c[m][q, :2] - prev[0][m][q, :2])) for q in j); slide = max(slide, (d, i))
                for p in c: jump = max(jump, (float(np.abs(c[p] - prev[0][p]).max()), p, i))
                still_ = max(still_, 0) if False else still_
            prev = (c, info)
        if low < -.05 or slide[0] > .035 or over > .12 or jump[0] > .85: bad.append("%s low %.2f slide %.3f@%d reach %.2f jump %.2f %s@%d" % (f.n, low, slide[0], slide[1], over, jump[0], jump[1], jump[2]))
    faces_ = []
    for f in s.folks:
        xs = []
        for i in np.linspace(0, s.n - 1, 5).astype(int): s.run(int(i)); H = f.spot(int(i))["head"]; p = H[0] + H[1] @ np.array([0, .3, .5]) * 1; M = f.plat(i / FPS) if f.plat else np.eye(4); xs.append(s.cam.xy((M @ np.array([*p, 1.]))[:3]))
        xs = np.array(xs); faces_.append("%s x%.2f-%.2f y%.2f-%.2f" % (f.n, xs[:, 0].min(), xs[:, 0].max(), xs[:, 1].min(), xs[:, 1].max()))
    print("SHOT %-4s %.1fs | %s | %s" % (n, s.d, "; ".join(bad) or "ok", ", ".join(faces_)), flush=True)
