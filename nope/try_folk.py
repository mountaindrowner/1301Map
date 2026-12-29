"""Costume pictures:  blender -b --python try_folk.py -- <who[,who]> <out.jpg> [sack] : front, side, back, kneeling (or a row of people)."""
import sys, time; sys.path.insert(0, "/home/user/1301Map/nope")
from people import *
a = sys.argv[sys.argv.index("--") + 1:]; names = a[0].split(","); sack = "sack" in a; reset(); light("day"); C = Cam(24); mesh([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], mat("#cdb98e", .9))
KN = dict(hip=1.49, fk=(0, 90, 0, 90), pitch=4., nod=14., las=28, ras=28, lat=24, rat=24, le=80, re=80, lar=8, rar=8, mood="sad")
rows = [(names[0], 0, {}), (names[0], 90, dict(mood="happy")), (names[0], 180, {}), (names[0], 0, KN)] if len(names) == 1 else [(n, 12 * (len(names) / 2 - i), {}) for i, n in enumerate(names)]
W = 3.3 if len(names) == 1 else 2.9; done = []
for i, (n, yaw, q) in enumerate(rows):
    x = (len(rows) - 1) / 2 * W - i * W; q = dict(q); w = WHO[n]["size"]
    F = Folk(n, lambda t, x=x, yaw=yaw, q=q: dict(dict(x=x, y=0, yaw=yaw, lar=7, rar=7), **q), still(x, 0, yaw, w), k=i * 1.7, tag="_%d" % i, sack=sack or (n == "kingbare" and "robe" not in a), head=1.35 if n == "baby" else 1.).bake(24, 2); F.show(1, 1 / 24)
d = 27 * len(rows) / 4 * W / 3.3; C.look((0, d, 4.4), (0, 0, 2.75)); setup(1500, 860, 10, threads=2); bpy.context.scene.render.filepath = a[1]; t = time.time(); bpy.ops.render.render(write_still=True); print("DREW", a[0], round(time.time() - t, 1))
