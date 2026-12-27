"""Test pictures: PAGE=cast|bosses|street|room|field python look_test.py  -> out/looks/<page>_N.png"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import puppets  # noqa: E402
from puppets import anim, Puppet, ENG  # noqa: E402
import act as A  # noqa: E402
import propinfo_first_spot  # noqa: E402

propinfo_first_spot.register()
PAGES = dict(
    cast=("fs_street", [dict(tx=12, ty=6, tz=3, dist=16, el=5, fov=40), dict(tx=9, ty=6, tz=4.6, dist=5.5, el=3, fov=40), dict(tx=5.2, ty=6, tz=4.6, dist=5.5, el=3, fov=40), dict(tx=1.6, ty=6, tz=3.6, dist=8, el=3, fov=40)]),
    bosses=("fs_street", [dict(tx=0, ty=14, tz=4, dist=30, el=6, fov=42), dict(tx=0, ty=14, tz=2, dist=13, el=8, fov=40, _toys=1)]),
    street=("fs_street", [dict(tx=0, ty=0, tz=6, dist=34, el=8, fov=50), dict(tx=0, ty=9, tz=5, dist=34, az=68, el=9, fov=50), dict(tx=0, ty=10, tz=5, dist=30, az=180, el=6, fov=50), dict(tx=8, ty=1, tz=2, dist=8, az=15, el=16, fov=40)]),
    room=("fs_room", [dict(tx=5, ty=-5, tz=4.5, dist=17, el=6, fov=50), dict(tx=-11, ty=-4, tz=4.5, dist=15, el=8, fov=50), dict(tx=-27, ty=-6, tz=4.5, dist=14, el=5, fov=50)]),
    field=("fs_field", [dict(tx=0, ty=0, tz=5, dist=26, el=7, fov=50)]))


class Seg:
    T0 = 0.0
    t = staticmethod(lambda v: v)


def build():
    page = os.environ["PAGE"]
    st, cams = PAGES[page]
    S = anim.Scene("look", duration=len(cams) / 24, set_name=st)
    if page == "cast":
        for i, (av, f) in enumerate((("fs_party", "joy"), ("fs_robe", "tired"), ("fs_giant", "smug"), ("fs_milo", "happy_a"), ("fs_ruby", "happy"), ("grandma", "happy"), ("mia", "tearysoft"))):
            a = S.actor("a%d" % i, avatar=av, x=20 - 3.6 * i, y=6, yaw=0)
            a.face(0, f)
        for i, (d, x, z) in enumerate((("dog", -5, .75), ("squirrel", -8, .5))):
            S.props.append(Puppet(Seg, d, x, 7, yaw=-30, size=z).bake(24, S.duration))
        S.cuts = []
    if page == "bosses":
        for i, p in enumerate(("boss_controller", "boss_trophy", "boss_sandwich", "giant_donut", "giant_phone", "giant_clock")):
            q = Puppet(Seg, p, 17 - 6.8 * i, 9, size=1)
            S.props.append(q.bake(24, S.duration))
        a = S.actor("m", avatar="fs_milo", x=-1, y=13, yaw=0)
        for i, p in enumerate(("toy_controller", "toy_trophy", "toy_sandwich", "first_spot", "cake", "cake_left", "breakfast", "spelling_test", "bible", "mailbox")):
            S.props.append(dict(kind="lib", prop=p, name=p, pos=(9 - 2.1 * i, 17, 1.5 if p == "spelling_test" else .1), yaw=0, size=(1, 1, 1)))
    if page == "street":
        for x in (8, -8):
            S.props.append(dict(kind="lib", prop="first_spot", name="fs", pos=(x, 1, .1), yaw=0, size=(1, 1, 1)))
        S.actor("m", avatar="fs_milo", x=11, y=1.5, yaw=0), S.actor("r", avatar="fs_ruby", x=-11, y=1.5, yaw=0)
        g = S.actor("g", avatar="fs_giant", x=3, y=0, yaw=0)
        S.effects.append(dict(t=0, kind="resize", actor="g", floor=0.0, sizes=[2.6] * len(cams)))
    if page == "room":
        S.props.append(dict(kind="lib", prop="couch", name="couch", pos=(6, -5, 0), yaw=0, size=(1, 1, 1)))
        S.props.append(dict(kind="lib", prop="sink", name="sink", pos=(-27, -7.6, 0), yaw=0, size=(1, 1, 1)))
        S.actor("m", avatar="fs_milo", x=2, y=-1.5, yaw=0), S.actor("n", avatar="fs_milo", x=-24, y=-5.5, yaw=-60)
        S.props.append(Puppet(Seg, "boss_controller", 12.5, -4, size=1.1).bake(24, S.duration))
    if page == "field":
        S.props.append(Puppet(Seg, "boss_trophy", 6, 0, size=1.2).bake(24, S.duration))
        S.actor("m", avatar="fs_milo", x=0, y=2, yaw=0)
    for i, c in enumerate(cams):
        S.cut(i / 24, **{k: v for k, v in c.items() if k[0] != "_"})
    return S


if __name__ == "__main__":
    os.makedirs(HERE + "/out/looks", exist_ok=True)
    for page in sys.argv[1:]:
        out = HERE + "/out/looks/" + page
        r = subprocess.run([sys.executable, ENG + "/bounce/run.py", os.path.realpath(__file__), "--sheet-only", "--res", os.environ.get("RES", "960x540"), "--samples", "6", "--out", out],
                           env=dict(os.environ, PAGE=page, TSE_PLUGIN=HERE + "/blender_side.py"), capture_output=True, text=True)
        print(page, "ok" if "done ->" in r.stdout else r.stdout[-2500:] + r.stderr[-1500:])
