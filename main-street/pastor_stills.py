"""Look at the pastor close up:  python <engine>/bounce/run.py main-street/pastor_stills.py --sheet-only --out X"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.realpath(__file__))]
import anim
import street_props

street_props.register_sizes()


def build():
    S = anim.Scene("pastor_stills", duration=6 / 24, set_name="main_street")
    S.look = street_props.LATE if os.environ.get("LOOK") == "late" else "dusk"
    p = S.actor("pastor", avatar="pastor_bare", x=-3.1, y=-1.2, yaw=0)
    p.face(0, "pastor_happy")
    q = S.actor("guard", avatar="pastor", x=-9.1, y=-1.2, yaw=0)
    q.face(0, "pastor_neutral")
    for i, c in enumerate((dict(tx=-3.1, ty=-1.2, tz=5.6, dist=5.0, az=0, el=2), dict(tx=-3.1, ty=-1.2, tz=5.6, dist=5.0, az=40, el=10),
                           dict(tx=-3.1, ty=-1.2, tz=5.6, dist=5.0, az=-40, el=10), dict(tx=-3.1, ty=-1.2, tz=5.8, dist=5.0, az=150, el=20),
                           dict(tx=-9.1, ty=-1.2, tz=5.6, dist=5.0, az=6, el=2), dict(tx=-9.1, ty=-1.2, tz=3.5, dist=10.5, az=-14, el=3))):
        S.cut(i / 24, fov=44, **c)
    return S
