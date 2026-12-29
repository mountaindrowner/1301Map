"""blender -b --python try_actor.py -- <who> <out.jpg>: one look at a character while building it."""
import sys, time
sys.path.insert(0, "/home/user/1301Map/nope")
from actors import *
who, out = sys.argv[sys.argv.index("--") + 1:][:2]; reset(); light("day"); C = Cam(30); mesh([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], mat("#9ccf6a", .9))
if who == "worm":
    for i, (x, kw) in enumerate(((1.05, dict(open_=.7, wide=.7, smile=.5, brow=(.3, .1, 0), gx=.1, turn=-12)), (-1.05, dict(flex=1., open_=.0, smile=.8, brow=(0, .8, 0), lid=.15, stretch=1.05, turn=15)))): Worm().set((x, 0, 0), 0, 1.0 + i, k=i, **kw)
    C.look((0, 11.5, 2.2), (0, 0, 1.7))
elif who == "storm": Storm().set((0, 0, 6), 0, 1., hands=((-2.6, 1., -1), (1.5, 1.7, 1.05)), open_=.6, wide=.6, smile=.7, brow=(.4, .1, 0)); C.look((0, 20, 6), (0, 0, 5.8))
elif who == "fish": Fish().set((0, 0, 3.6), (0, 0, 14), 1., mouth=0., smile=.6, fins=(0, 1.)); C.look((0, 21, 4), (0, 0, 3.6))
elif who == "fish2": Fish().set((0, 0, 3.6), (0, 0, 24), 1., mouth=1., fins=(.3, .3), brow=(.5, 0)); C.look((0, 21, 5), (0, 0, 3.6))
elif who == "plant": Plant().set((0, 0, 0), 0, 1., salute=1., open_=.4, wide=.8); C.look((0, 20, 5), (0, 0, 4.4))
elif who == "cow": Cow().set((0, 0, 0), -28, 1., nod=.5, open_=0.); C.look((0, 16, 3.4), (0, 0, 2.3))
setup(540, 960, 8); bpy.context.scene.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print("DREW", who, round(time.time() - t, 1))
