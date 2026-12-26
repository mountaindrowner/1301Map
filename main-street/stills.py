"""Test pictures of the set: LOOK=dusk SHOTS=0,2 python <engine>/bounce/run.py main-street/stills.py --sheet-only --out X"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.realpath(__file__))]
import anim
import street_props

street_props.register_sizes()
CAMS = [dict(tx=0, ty=0, tz=6.5, dist=17, az=0, el=5, fov=62),            # chair, church behind
        dict(tx=0, ty=-60, tz=17, dist=50, az=0, el=-9, fov=60),          # the church
        dict(tx=0, ty=30, tz=3, dist=52, az=0, el=20, fov=55),            # down the whole table
        dict(tx=0, ty=-1, tz=4.6, dist=12, az=22, el=9, fov=58),          # beside the chair
        dict(tx=0, ty=30, tz=4, dist=34, az=180, el=10, fov=60),          # looking back down the street
        dict(tx=-14, ty=-2, tz=3, dist=16, az=-90, el=10, fov=55),        # curb on the right, table behind
        dict(tx=8, ty=-34, tz=9, dist=34, az=0, el=-3, fov=62),           # church sign and entry
        dict(tx=-1.6, ty=-1.2, tz=5.6, dist=12.5, az=-6, el=1, fov=62),   # the pastor on guard
        dict(tx=0, ty=0, tz=3.6, dist=9, az=0, el=12, fov=50)]           # the name card


def build():
    pick = [int(x) for x in os.environ.get("SHOTS", "0,1,2,3,4,5").split(",")]
    S = anim.Scene("street_stills", duration=len(pick) / 24, set_name="main_street")
    lk = os.environ.get("LOOK", "dusk")
    S.look = street_props.LATE if lk == "late" else lk
    S.actor("max", avatar="ben", x=-14.0 if pick == [5] else -6.5, y=-1.0, yaw=0)
    if os.environ.get("DINERS"):
        street_props.diners(S, int(os.environ["DINERS"]))
    S.props.append(dict(kind="lib", prop="chair_max", pos=[0, 0, 0], yaw=0))
    import act
    p = S.actor("pastor", avatar="pastor", x=-3.1, y=-1.2, yaw=-4)
    act.pose(p, -2.0, {"rarm.swing": 96, "rarm.raise": 6})
    p.held = [("ladle", 0.0, 9.0)]
    for i, k in enumerate(pick):
        S.cut(i / 24, **CAMS[k])
    return S
