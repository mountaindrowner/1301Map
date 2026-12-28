"""EVEN IF: every shot, timed to audio/timings.json.  SHOTS[id]() -> stage.Shot.  Screen left is +x. Places: see sets/ei_plain.py."""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
from stage import *  # noqa: E402,F401,F403
import cast, clips, rig  # noqa: E402,E401

SH, ME, AB, KID, KING, HER, OFF = "ei_shadrach", "ei_meshach", "ei_abednego", "ei_kid", "ei_king", "ei_herald", "ei_official"
SHOTS = {}


def shot(fn):
    SHOTS[fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- the trumpet and the Kid
TL = 4.9


def trumpet(S, who, geo, reach=(.55, 1.55), vis=None):
    """geo(t) -> mouthpiece place, direction. The hands hold it there (use grips() in the pose)."""
    S.hold("trumpet", lambda t, B: None if vis and not vis(t) else (geo(t)[0], along(geo(t)[1]), 1.0))


def grips(geo, t, a=.6, b=1.6, w=1.0, lw=None, under=.17):
    """Hand places on the trumpet: left hand near the mouth, right hand further out."""
    p, d = np.array(geo(t)[0], float), np.array(geo(t)[1], float)
    d = d / np.linalg.norm(d)
    dn = np.array([0, 0, -under])
    return dict(lato=(*(p + d * a + dn), w if lw is None else lw), rato=(*(p + d * b + dn), w))


def g_low(x, y, yaw, floor):
    """Carried across the body, bell low on the right."""
    p = at(x, y, yaw, -.75, .95, 3.05, floor)
    q = at(x, y, yaw, 1.9, 2.0, .75, floor)
    return p, tuple(b - a for a, b in zip(p, q))


def g_play(x, y, yaw, floor, up=.10, side=0.0):
    p = at(x, y, yaw, 0, .66, 3.33, floor)
    f = at(0, 0, yaw, side, 1, up)
    return p, f


def g_tall(x, y, yaw, floor, side=1.05, ahead=.75):
    """Standing on its bell next to him: taller than he is."""
    return at(x, y, yaw, side, ahead, TL + .02, floor), (0, 0, -1)


def mix(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a[0], b[0])), tuple(p / np.linalg.norm(a[1]) * (1 - u) + q / np.linalg.norm(b[1]) * u for p, q in zip(a[1], b[1]))


def three(x0, y, gap=5.0, yaw=180.):
    """Meshach, Shadrach, Abednego in a row; seen from in front: the same order in every scene."""
    k = 1 if abs(yaw) > 90 else -1
    return dict(me=(ME, x0 - k * gap, y), sh=(SH, x0, y + .3 * k), ab=(AB, x0 + k * gap, y))


def talking(n, t, hand=1.0, side="r", words=None):
    """Head and one hand move on the words."""
    q, k = say(n, t)
    s = side + "a"
    e = bump(t, T[n] - .15, T[n] + .25, E[n] - .1, E[n] + .45) * hand
    add(q, **{s + "s": 26 * e + 12 * k * hand, s + "r": 6 * e, side + "e": 48 * e + 16 * k * hand})
    return q


def knock(t, amount=1.0):
    """Abednego's shaking knees, exactly as in the approved test."""
    w = 2 * math.pi
    q = amount * (.75 + .25 * math.sin(2.1 * t))
    return dict(knock=-11 * q * (1 + math.sin(w * 4.7 * t)), hip=1.90 + .012 * q * math.sin(w * 7.9 * t + 1), roll=.8 * q * math.sin(w * 5.3 * t + .7), tilt=1.2 * q * math.sin(w * 5.3 * t),
                las=2.5 * q * math.sin(w * 6.1 * t), ras=2.5 * q * math.sin(w * 6.7 * t + 2))


# ================================================================ Scene 1: the rule
def statue_shot(id, t0, t1, u=None, picks=None):
    c = lambda t, S: (np.array((7., 34., 5.5)), (lambda k: np.array((-.6 * k, -74., 7 + 43 * k)))(smooth((t - t0 - .9) / 4.3)), 46.)
    S = Shot(id, t0, t1, c, picks=picks)
    S.crowd(u or (lambda t, g: -9.), near=34, most=16)
    return S


@shot
def s01():
    return statue_shot("s01", 0, 6.75, picks=[.7, 6.3])


KX, KY, KF = 13., -39.8, .8                                        # the Kid's place on his stone


@shot
def s02():
    S = Shot("s02", 6.75, 8.5, cam((13.9, -27.2, 4.0), (12.7, -39.8, 3.55), 33), picks=[7.75])
    geo = lambda t: g_tall(KX, KY, -4, KF)

    def fn(t):
        q, k = say(2, t)
        add(q, gy=keys(t, (6.9, .8), (7.0, 0)), gx=keys(t, (6.85, -.7), (7.0, 0)), turn=keys(t, (6.9, -14), (7.15, 0)), nod=-3, mood="neutral")
        q.update(rato=(*at(KX, KY, -4, 1.02, .72, 2.55, KF), 1), las=-6, lar=22, le=62, lat=30)
        return q
    S.person("kid", KID, KX, KY, -4, fn, KF)
    trumpet(S, "kid", geo)
    return S


@shot
def s03():
    """The king polishes the statue's big toe with his sleeve and looks at himself in it."""
    kx, ky, ya = 5.35, -65.6, 74.
    S = Shot("s03", 8.5, 14.2, cam((6.2, -52.6, 10.0), (3.3, -66.3, 9.1), 34, (5.4, -54.4, 9.6), (3.2, -66.4, 8.9), 32), picks=[11.2])
    toe = (2.15, -66.55, 6 + 2.62)

    def fn(t):
        rub = bump(t, 8.6, 8.9, 11.9, 12.3)
        a = 2 * math.pi * 1.7 * t
        adm = bump(t, 12.0, 12.5, 14.1, 14.9)
        return dict(pitch=40 - 8 * adm + 1.5 * math.sin(a) * rub, nod=4 + 8 * adm, turn=-26 + 10 * adm, mood="smug", tilt=8 * adm, hip=1.72, gx=-.3, gy=-.6, mouth="",
                    lato=(toe[0] + .3 * math.cos(a) * rub + .25, toe[1] + .25 * math.sin(a) * rub, toe[2] + .05, 1), ras=-4 - 30 * adm, rar=14, re=34 + 40 * adm)
    S.person("king", KING, kx, ky, ya, fn, 6)
    S.crowd(near=1)
    return S


SCROLL = [(-59.9, 9.25), (-59.5, 6.5), (-58.9, 6.1)] + [(-59.0 + i * 1.0 + .5 * j, 6.02 - .5 * (i + j) + .06) for i in range(1, 11) for j in (0, 1)] + [(-47.4, .2), (-46.4, .07), (-22, .06)]


@shot
def s04():
    S = Shot("s04", 14.2, 20.7, cam((2.4, -46.5, 11.6), (0, -61, 10.2), 32, (3.4, -25.5, 6.4), (.1, -51, 7.8), 46, t0=16.2, t1=18.8), picks=[15.6, 19.6])
    hx, hy = 0., -61.2

    def fn(t):
        q, k = say(4, t)
        r = 1.0 + .2 * math.sin(3.4 * t)
        add(q, nod=11, gy=-.7, pitch=2, mood="neutral")
        q.update(lato=(*at(hx, hy, 0, -1.15, 1.25, 3.15 + .1 * k, 6), 1), rato=(*at(hx, hy, 0, 1.15, 1.25, 3.15 + .1 * k, 6), 1))
        return q
    S.person("herald", HER, hx, hy, 0, fn, 6)
    for i, x in enumerate((-9.6, 9.6)):                            # two guards who watch the scroll go by
        S.person("g%d" % i, "ei_guard", x, -60.2 + 1.2, 0, lambda t, i=i: dict(turn=(-1 if i else 1) * -keys(t, (15, 0), (16, 26)) * (-1), nod=8 * bump(t, 16, 17, 22, 23), gy=-.4), 3)
    n = lambda t: keys(t, (14.2, 2.2), (15.0, 4.0), (19.9, 36.), ease=lambda u: u ** 1.15)
    S.fx.append(dict(t=0, kind="scroll", path=SCROLL, x=0., w=2.3, r=.85, len=[round(n(S.t0 + i / 24), 3) for i in range(S.N)]))
    S.crowd(near=20, clear=((0, -26, 5),), lane=3.5, rows=(-29, -20), look=lambda t, g: dict(nod=6 * bump(t, 16, 18, 22, 23)))
    return S


@shot
def s05a():
    S = Shot("s05a", 20.7, 22.3, cam((-3.5, -43.5, 7.6), (-1.0, -22, 3.2), 42), picks=[21.95])

    def look(t, g):
        a = 21.05 + .35 * g[4]
        return dict(turn=keys(t, (a, 0), (a + .32, 62)), gx=keys(t, (a - .12, 0), (a, 1), (a + .5, 1), (a + .7, .3)), twist=keys(t, (a + .1, 0), (a + .45, 12)))
    S.crowd(near=46, most=22, look=look, mood="worried")
    return S


def furnace_flames(S, x=40., y=-46., n=11, tall=1.0, seed=3, wide=4.6):
    rg, L = random.Random(seed), []
    for i in range(n):
        L.append((x - wide + 2 * wide * i / (n - 1) + rg.uniform(-.3, .3), y + rg.uniform(-3, 3), rg.uniform(3.2, 6.2) * tall, rg.uniform(.9, 1.35), rg.uniform(0, 6)))
    S.flames(L, (26, x - 4.5, x + 4.5, y - 6, y + 11, 11))


def furnace_light(S, k=1.0, out=2600.):
    S.lamp((40, -40, 6), lambda t: (k(t) if callable(k) else k) * 1500, "#ffa24a", 2, .16)
    S.lamp((40, -29, 5.5), lambda t: (k(t) if callable(k) else k) * out, "#ff9a45", 3, .14, 2)


@shot
def s05b():
    S = Shot("s05b", 22.3, 24.4, cam((33.0, 4.0, 6.8), (39.6, -36, 10.6), 44), picks=[23.3])
    furnace_flames(S), furnace_light(S)
    S.crowd(near=32, most=12, lane=4.0, look=lambda t, g: dict(turn=max(-55, min(55, -toward(g[0], g[1], 40, -34) * 0 + ((toward(g[0], g[1], 40, -34) - 180 - g[3] + 180) % 360 - 180)))))
    return S


@shot
def s06():
    S = Shot("s06", 24.4, 27.15, cam((13.5, -29.6, 5.2), (12.9, -39.8, 4.15), 25), picks=[25.6])
    geo = lambda t: g_low(KX, KY, 0, KF)

    def fn(t):
        q, k = say(6, t)
        add(q, turn=keys(t, (24.4, 34), (24.75, 34), (25.05, 0)), gx=keys(t, (24.55, .8), (24.65, 0)), nod=-1, lid=.12, tilt=3 * k, mood="neutral")
        q.update(grips(geo, t, .5, 1.7))
        return q
    S.person("kid", KID, KX, KY, 0, fn, KF)
    trumpet(S, "kid", geo)
    return S


NOTE, BOW1, HONK, BOW2, SOUP = (TM[k] for k in ("note", "bow1", "honk", "bow2", "soup"))


def play(t, geo, on, off):
    """Breath in, cheeks puff, lean into the note."""
    br, no = bump(t, on - .75, on - .15, on - .1, on + .15), bump(t, on - .05, on + .15, off, off + .3)
    q = dict(pitch=-7 * br + 6 * no, nod=-4 * br - 3 * no, mouth="puff" if on - .03 < t < off else ("o" if on - .6 < t < on - .03 else ""), gy=.4 * no, mood="neutral", lid=.0)
    q.update(grips(geo, t))
    return q


@shot
def s07a():
    S = Shot("s07a", 27.15, 29.85, cam((20.8, -25.6, 4.4), (12.5, -37.4, 3.9), 39), picks=[29.2])
    ya = -14
    lo, hi = g_low(KX, KY, ya, KF), g_play(KX, KY, ya, KF, .16)
    geo = lambda t: mix(lo, hi, smooth((t - 27.3) / .8))

    def fn(t):
        q = play(t, geo, NOTE, 29.7)
        if t < E[7] + .1:
            q["mouth"] = say(7, t)[0]["mouth"]
        return q
    S.person("kid", KID, KX, KY, ya, fn, KF)
    trumpet(S, "kid", geo)
    return S


@shot
def s07b():
    S = Shot("s07b", 29.85, 32.4, cam((5, -50, 15.5), (3, -6, 1.5), 42), picks=[30.75, 32.0])
    S.crowd(wave(BOW1 - .05, 36.), near=52, most=22)
    return S


@shot
def s08a():
    S = Shot("s08a", 32.4, 34.3, cam((18.2, -27.6, 4.6), (12.75, -38.6, 3.9), 36), picks=[33.4, 34.12])
    ya = -8
    lo, hi = g_low(KX, KY, ya, KF), g_play(KX, KY, ya, KF, .12)
    geo = lambda t: mix(lo, hi, smooth((t - 33.55) / .32))

    def fn(t):
        a = bump(t, 32.5, 33.5, 33.75, 33.98)                      # ah... AH...
        z = smooth((t - 33.95) / .08)
        q = dict(mood="worried", pitch=-13 * a + 9 * z, nod=-17 * a - 1 * z, mouth=say(8, t)[0]["mouth"] if t < 33.62 else ("a" if t < 33.95 else "puff"), lid=1. if t > 33.8 else .3 * a, gy=.6 * a, roll=2 * a)
        q.update(grips(geo, t))
        return q
    S.person("kid", KID, KX, KY, ya, fn, KF)
    trumpet(S, "kid", geo)
    return S


SOX, SOY = 3.2, -27.0                                              # the Soup Guy


def soup_guy(S, u, t0):
    """He goes down with everybody; the soup leaves the bowl a moment later."""
    s, ya = cast.SIZE["ei_soup"], 180.

    def fn(t):
        v = max(-1., u(t))
        q = clips.bow(v, 0., 1., ya, SOX, SOY, s, (2, 1, 0, "worried"))
        w = 1 - smooth((v - .45) / .3)
        q.update(lato=(*at(SOX, SOY, ya, -.85, 1.25, 2.9 - 1.5 * smooth(v / .6)), w), rato=(*at(SOX, SOY, ya, .85, 1.25, 2.9 - 1.5 * smooth(v / .6)), w), lid=0., mouth="o" if v > .15 else "")
        return q
    S.person("soup", "ei_soup", SOX, SOY, ya, fn)


@shot
def s08b():
    """Everybody was just standing back up: down they all go again, fast and clumsy, and the soup flies."""
    S = Shot("s08b", 34.3, 36.5, cam((1.2, -43.5, 6.8), (2.8, -24.5, 2.7), 37), picks=[34.75, 35.65])
    u = lambda t, g: .42 + .1 * g[4] + (.95 - .1 * g[4]) * smooth((t - BOW2 + .1 - .22 * g[5]) / .55)
    soup_guy(S, lambda t: -.2 + 1.45 * smooth((t - 34.9) / .75), 34.3)

    def bowl(t, B):
        l, r = B["soup"]["l"][0], B["soup"]["r"][0]
        v = smooth((t - 35.0) / .5)
        c = (l + r) / 2
        z = max(.02, c[2] - .15)
        f = smooth((t - 35.25) / .35)
        return (c[0], c[1] - .1 - .6 * f, z * (1 - f) + (.4 + 1.7 * math.sin(math.pi * f)) * f if f else z), (48 * v + 130 * f, 0, 0), 1.0
    S.hold("bowl", lambda t, B: bowl(t, B) if t < 35.3 else None), S.hold("bowl_empty", lambda t, B: bowl(t, B) if t >= 35.3 else None)
    S.hold("soup_wave", lambda t, B: None if not 35.3 <= t < 35.95 else ((SOX, SOY - 1.6 - 2.2 * (t - 35.3), 1.5 + 4.6 * (t - 35.3) - 8.5 * (t - 35.3) ** 2), (-20 + 60 * (t - 35.3), 0, 180), 1 + .6 * (t - 35.3)))
    S.hold("soup_splat", lambda t, B: None if t < 35.9 else ((SOX, SOY - 3.6, .03), (0, 0, 0), min(1, .5 + 3 * (t - 35.9))))
    S.crowd(u, near=36, most=17, clear=((SOX, SOY, 4.2),), mood="worried")
    return S


@shot
def s09():
    S = Shot("s09", 36.5, 39.0, cam((1.4, -40.2, 4.0), (3.1, -28.6, 2.35), 35), picks=[38.0])
    s, ya = cast.SIZE["ei_soup"], 176.

    def fn(t):
        q = clips.bow(1.3, 0., 1., ya, SOX, SOY, s, (0, 0, 0, "neutral"))
        h = keys(t, (36.75, 0), (37.35, 1))
        q.update(pitch=102 - 44 * h, nod=-5 - 44 * h, lid=max(0., 1 - 1.5 * h), gy=.2 * h, gx=keys(t, (37.7, 0), (37.8, .8), (38.3, .8), (38.4, 0)), mood="sad", tilt=5 * h, le=60 - 30 * h, re=60 - 30 * h, las=45 + 14 * h, ras=45 + 14 * h)
        return q
    S.person("soup", "ei_soup", SOX, SOY, ya, fn)

    def hat(t, B):
        c, R = B["soup"]["head"]
        up = R @ np.array([0, 0, 1.])
        return c + up * 1.98, R @ rig.Rx(math.pi) @ rig.Ry(.05), .98
    S.hold("bowl_empty", hat), S.hold("drip", lambda t, B: (B["soup"]["head"][0] + B["soup"]["head"][1] @ np.array([0, .12, 1.0]), B["soup"]["head"][1], .8))
    S.hold("soup_splat", lambda t, B: ((SOX, SOY - 3.9, .03), (0, 0, 0), 1))
    S.crowd(down, near=34, most=13, clear=((SOX, SOY, 4.2),), mood="worried")
    return S


# ================================================================ Scene 2: still standing
FX, FY = 6., -9.


def friends(S, fns=None, x0=FX, y=FY, yaw=180., gap=5.2, extra=None):
    for k, (av, x, yy) in three(x0, y, gap, yaw).items():
        S.person(k, av, x, yy, yaw, (fns or {}).get(k))


def scared(t, a=1.0):
    return add(knock(t, a), mood="worried", pitch=3, las=8, ras=8, le=30, re=30, lar=4, rar=4)


@shot
def s10():
    S = Shot("s10", 39.0, 44.1, cam((5.2, -55, 21), (5.6, 3, 1.0), 40, (5.4, -50, 18), (5.8, 0, 1.4), 38), picks=[41.8])
    friends(S, dict(ab=lambda t: scared(t)))
    S.crowd(down, near=60, most=20, clear=((FX - 5.2, FY, 4.3), (FX, FY, 4.3), (FX + 5.2, FY, 4.3)))
    return S


def close(id, who, t0, t1, fn=None, pick=None, fov=23, dy=-10.5, z=4.9, dx=.9):
    av, x, y = three(FX, FY, 5.2)[who]
    h = 4.45 * cast.SIZE[av]
    S = Shot(id, t0, t1, cam((x + dx, y + dy, z), (x, y, h - .45), fov), picks=[pick or (t0 + t1) / 2])
    friends(S, {**dict(ab=lambda t: scared(t)), **({who: fn} if fn else {})})
    S.crowd(down, near=30, most=14, clear=((FX - 5.2, FY, 4.3), (FX, FY, 4.3), (FX + 5.2, FY, 4.3)), lane=2.5)
    return S


NAMES = [w for w in W[11]]


@shot
def s11a():
    return close("s11a", "sh", 44.1, W[11][1][1] - .12, lambda t: dict(mood="neutral", nod=-3), 44.9)


@shot
def s11b():
    return close("s11b", "me", W[11][1][1] - .12, W[11][2][1] - .12, lambda t: dict(mood="happy", tilt=5, nod=-2))


@shot
def s11c():
    return close("s11c", "ab", W[11][2][1] - .12, 49.05, lambda t: add(scared(t), gx=keys(t, (46.9, -.8), (47.0, 0), (47.7, 0), (47.8, .7), (48.3, .7), (48.4, 0)), gy=0.), 47.4)


KSX, KSY = 11., -23.5                                              # the Kid has come down to the three friends


@shot
def s12():
    S = Shot("s12", 49.05, 51.4, cam((12.2, -13.4, 4.2), (10.8, -23.5, 3.0), 27), picks=[50.75])
    ya = 8
    geo = lambda t: (at(KSX, KSY, ya, .62, 1.0, .15), (0, .02, 1))

    def fn(t):
        q, k = say(12, t)
        add(q, tilt=-11, roll=-3, turn=keys(t, (49.1, -30), (49.25, -30), (49.5, 4)), gx=keys(t, (49.1, -.8), (49.2, 0)), mood="worried", pitch=5, hip=1.86)
        q.update(lato=(*at(KSX, KSY, ya, .42, .95, 1.75), 1), rato=(*at(KSX, KSY, ya, .82, .95, 2.35), 1))
        return q
    S.person("kid", KID, KSX, KSY, ya, fn)
    S.hold("trumpet", lambda t, B: (geo(t)[0], along(geo(t)[1]), 1.0))
    S.crowd(down, near=26, most=12, clear=((KSX, KSY, 4),), lane=3)
    return S


@shot
def s13():
    return close("s13", "me", 51.4, 54.9, lambda t: add(talking(13, t), mood="happy", nod=9 * bump(t, 53.5, 53.7, 53.75, 54.0) + 7 * bump(t, 54.05, 54.25, 54.3, 54.6) - 3, turn=6, tilt=3), 53.3, 27, z=5.2)


@shot
def s14():
    S = Shot("s14", 54.9, 56.9, cam((11.8, -12.8, 4.0), (10.9, -23.5, 2.75), 29), picks=[55.75])
    ya = 0
    geo = lambda t: g_low(KSX, KSY, ya, 0)

    def fn(t):
        q, k = say(14, t)
        add(q, turn=keys(t, (54.95, 0), (55.15, 38), (55.35, 38), (55.55, 0), (56.2, 0), (56.4, -40), (56.65, -40), (56.85, 20)), gx=keys(t, (54.9, 1), (55.3, 1), (55.4, 0), (56.1, 0), (56.2, -1)), mood="worried", pitch=4, hip=1.9 + .03 * math.sin(20 * t))
        q.update(grips(geo, t, .5, 1.7))
        return q
    S.person("kid", KID, KSX, KSY, ya, fn)
    trumpet(S, "kid", geo)
    S.crowd(down, near=26, most=12, clear=((KSX, KSY, 4),), lane=3)
    return S


@shot
def s15():
    return close("s15", "sh", 56.9, 60.05, lambda t: add(talking(15, t, .9), mood="happy" if t > 58.8 else "neutral", gy=keys(t, (58.3, 0), (58.4, .8), (58.8, .8), (58.9, 0)), nod=-6 * bump(t, 58.2, 58.5, 58.9, 59.3)), 58.55, 25, z=5.0)


@shot
def s16():
    av, x, y = three(FX, FY, 5.2)["ab"]
    S = Shot("s16", 60.05, 65.3, cam((x + 1.2, y - 15.5, 3.9), (x, y, 2.55), 27, (x + .8, y - 12.5, 4.2), (x, y, 3.1), 25), picks=[61.2, 63.2])

    def fn(t):
        q, k = say(16, t)
        dn, firm = bump(t, 60.2, 60.55, 61.7, 62.1), keys(t, (62.2, 0), (62.9, 1))
        add(q, **knock(t, 1 - .25 * firm))
        add(q, pitch=4.5 * (1 - firm) + 7 * dn - 2.5 * firm, nod=26 * dn - 5 * firm, las=8 + 10 * dn, ras=8 + 10 * dn, le=36 - 26 * firm + 14 * dn, re=36 - 26 * firm + 14 * dn, lat=20 * (1 - firm), rat=20 * (1 - firm),
            gy=keys(t, (60.15, 0), (60.25, -1), (61.75, -1), (61.87, 0)), mood="worried")
        return q
    friends(S, dict(ab=fn, sh=lambda t: dict(turn=16 * bump(t, 60.6, 61.1, 64.5, 65.2), gx=.5 * bump(t, 60.4, 60.6, 64.5, 65), mood="happy")))
    S.crowd(down, near=32, most=14, clear=((FX - 5.2, FY, 4.3), (FX, FY, 4.3), (FX + 5.2, FY, 4.3)), lane=2.6)
    return S


# ================================================================ Scene 3: the king
TX, TF = -30., 5.                                                  # throne: seat edge at y -54.2


def seated(t, **kw):
    """On the throne, hands on the arm rests."""
    q = dict(x=TX, y=-55.35, yaw=0, hip=1.10, pitch=-2, lato=(TX - 2.35, -54.4, TF + 2.62, 1), rato=(TX + 2.35, -54.4, TF + 2.62, 1), mood="smug", lar=10, rar=10)
    return add(q, **kw)


def king(S, fn, sit=True):
    f = Feet(TX, -53.95 if sit else -52.6, 0, cast.SIZE[KING], .55)
    return S.person("king", KING, TX, -55.35 if sit else -52.6, 0, fn, TF, feet=f)


def court(S, off=True):
    """The guards beside the throne and the little table with the king's grapes."""
    for i, x in enumerate((-39.2, -20.8)):
        S.person("g%d" % i, "ei_guard", x, -55.5, (-1 if i == 0 else 1) * 8, lambda t, i=i: dict(gx=0, nod=2), 4)
    S.hold("stand_table", lambda t, B: ((TX - 4.4, -54.6, TF - .98), (0, 0, 0), 1))


@shot
def s17():
    """He runs up the steps, holding his cap on."""
    S = Shot("s17", 65.3, 70.2, cam((-26.6, -54.0, 10.8), (-30.2, -40.6, 5.8), 44, (-27.0, -55.0, 10.6), (-30.4, -43.6, 6.8), 40), LATE, picks=[67.6])
    y0, y1, t0, t1 = -29.5, -45.4, 64.3, 69.0
    zf = lambda y: 0. if y > -36.2 else 4. if y < -43.6 else 4 * (-36.2 - y) / 7.4
    pa = lambda t: y0 + (y1 - y0) * smooth((t - t0) / (t1 - t0)) ** .92
    s, dt = cast.SIZE[OFF], .18
    f = _StairFeet(TX, pa, t0, t1, dt, s, zf)

    def fn(t):
        q, k = say(17, t)
        e = 1 - smooth((t - 68.5) / .5)
        sw = math.sin(math.pi * (t - t0) / dt)
        y = pa(t)
        pant = math.sin(9 * t) * (1 - e)
        add(q, y=y, pitch=8 * e + 3 * pant * .6, roll=2.5 * e * sw, las=-34 * sw * e + 40 * (1 - e), le=70 * e + 50 * (1 - e), mood="worried", nod=-10, hip=f.hip(t), twist=5 * sw * e)
        q["rato"] = (*at(TX, y, 180, .95, .2, 4.95, f.body(t)), 1)    # one hand on his cap
        q["x"] = TX
        return q
    S.person("off", OFF, TX, y0, 180, fn, feet=f)
    S.hold("tablet", lambda t, B: (B["off"]["l"][0] + B["off"]["l"][1] @ np.array([.45, .1, -.1]), B["off"]["chest"][1] @ rig.Rz(math.pi / 2) @ rig.Rx(.2), .9))
    S.crowd(down, near=24, most=12, clear=((TX, -30, 7), (FX, FY, 9)), rows=(-99, 99))
    friends(S)
    return S


class _StairFeet(Feet):
    """Short fast steps; every foot lands on top of a step."""
    def __init__(self, x, pa, t0, t1, dt, s, zf):
        super().__init__(x, pa(t0), 180, s, .42)
        self.pa, self.zf, self.t0, self.t1, self.dt = pa, zf, t0, t1, dt

    def top(self, y):
        return 0. if y > -35.9 else 4. if y <= -43 else .5 * math.ceil((-36 - y) / 1.0 + .001) if y < -36 else 0.

    def place(self, k, i):
        t = self.t0 + self.dt * i
        y = self.pa(min(t + .55 * self.dt, self.t1 + 9))
        if -44.2 < y < -35.6:                                      # the middle of a step
            y = -36.5 - round(-36.5 - y)
        return self.x(k), y

    def x(self, k):
        return TX - k * self.w * self.s

    def get(self, k, t):
        i = (t - self.t0) / self.dt
        n0 = int(math.floor(i))
        odd = (n0 % 2 == 0) == (k == 1)                            # this foot is in the air now
        a = self.place(k, n0 - 1 if odd else n0)
        b = self.place(k, n0 + 1)
        if t >= self.t1:
            a = b = self.place(k, int((self.t1 - self.t0) / self.dt) + 2)
        u = (i - n0) if odd and t < self.t1 else 0.
        e = smooth(u)
        za, zb = self.top(a[1]), self.top(b[1])
        z = za + (zb - za) * smooth(min(1, u * 1.6)) + .5 * math.sin(math.pi * u)
        return (a[0], a[1] + (b[1] - a[1]) * e, 180.), z / self.s, u == 0

    def body(self, t):
        return sum(self.top(self.place(1, int((q - self.t0) / self.dt))[1]) for q in np.linspace(t - .12, t + .30, 9)) / 9

    def hip(self, t):
        return (self.body(t) + 1.62 * self.s) / self.s


def tablet(S, who="off", side="l"):
    S.hold("tablet", lambda t, B: (B[who][side][0] + B[who][side][1] @ np.array([.55 if side == "l" else -.55, .12, -.05]), B[who]["chest"][1] @ rig.Rx(-.5), .95))


@shot
def s18():
    S = Shot("s18", 70.2, 72.5, cam((-27.6, -42.4, 8.2), (-29.9, -54.6, 9.4), 33), LATE, picks=[71.3])

    def fn(t):
        q, k = say(18, t)
        l = keys(t, (70.2, 0), (70.45, -4), (71.0, 26))
        return add(seated(t, pitch=l + q["pitch"], nod=q["nod"] - .55 * l, mood="smug"), mouth=q["mouth"], gy=-.4)
    king(S, fn), court(S)
    S.hold("grapes", lambda t, B: ((TX - 4.4, -54.6, TF + 1.84), (0, 0, 0), 1))
    return S


@shot
def s19():
    S = Shot("s19", 72.5, 79.25, cam((-31.7, -41.6, 10.2), (-29.9, -54.8, 9.6), 34, (-31.4, -42.6, 10.2), (-29.9, -54.8, 9.7), 32), LATE, picks=[77.6])
    ws = [w for w in W[19] if w[0].lower().strip(".,") in ("trumpets", "oboes", "lyres", "zithers")]

    def fn(t):
        q, k = say(19, t)
        c = bump(t, 74.6, 75.1, 79.1, 79.6)                        # one hand taps the other: one, two, three, four
        tap = max([math.exp(-((t - w[1] - .06) / .10) ** 2) for w in ws] or [0])
        n = sum(t > w[1] for w in ws)
        L, R = at(TX, -55.35, 0, -.75, 1.75, 2.45, TF), at(TX, -55.35, 0, .35 - .14 * n, 1.95, 3.35 - .5 * tap, TF)
        a, b = (TX - 2.35, -54.4, TF + 2.62), (TX + 2.35, -54.4, TF + 2.62)
        p = seated(t, pitch=q["pitch"] + 3 * c, nod=q["nod"] + 5 * c, mood="smug", tilt=4 * math.sin(1.7 * n) * c)
        p.update(mouth=q["mouth"], lato=(*(u + (v - u) * c for u, v in zip(a, L)), 1), rato=(*(u + (v - u) * c for u, v in zip(b, R)), 1), gy=-.5 * c)
        return p
    king(S, fn), court(S)
    S.hold("grapes", lambda t, B: ((TX - 4.4, -54.6, TF + 1.84), (0, 0, 0), 1))
    return S


OX, OY = -24.2, -47.2


@shot
def s20():
    """The whole list again: the shadows slide over the ground and the Official falls asleep standing up."""
    S = Shot("s20", 79.25, 82.6, cam((-24.5, -27.0, 12.4), (-27.2, -51.5, 7.7), 36), LATE, picks=[79.6, 82.0])
    n = S.N
    S.fx.append(dict(t=0, kind="sunmove", az=[-30 - 75 * smooth(i / n) for i in range(n)], elev=[50 - 34 * smooth(i / n) for i in range(n)]))

    def fk(t):
        w = math.sin(2 * math.pi * 2.2 * t)
        return add(seated(t, pitch=2 * w, nod=4 * w, turn=10 * math.sin(3 * t)), mouth=("a", "e", "o", "")[int(t * 7) % 4], ras=0, rato=(*at(TX, -55.35, 0, 1.5, 1.6, 3.5 + .5 * w, TF), 1))

    def fo(t):
        s = keys(t, (80.2, 0), (81.0, 1))
        jerk = bump(t, 81.3, 81.4, 81.45, 81.7)
        return dict(nod=4 + 27 * s - 12 * jerk + 2.5 * math.sin(2.2 * t) * s, pitch=5 * s, roll=4 * s * math.sin(1.4 * t), lid=min(1., 1.2 * s), mouth="o" if s > .9 and math.sin(2.2 * t) > .2 else "", mood="neutral", las=26 * (1 - s) + 4, le=60 - 44 * s, tilt=9 * s)
    king(S, fk), court(S)
    S.person("off", OFF, OX, OY, -14, fo, 4), tablet(S)
    S.hold("grapes", lambda t, B: ((TX - 4.4, -54.6, TF + 1.84), (0, 0, 0), 1))
    return S


@shot
def s21():
    S = Shot("s21", 82.6, 87.75, cam((-26.6, -40.6, 6.4), (-29.6, -53.4, 9.8), 38, (-27.0, -41.6, 6.6), (-29.8, -53.2, 10.2), 35), LATE, picks=[84.2, 86.4])

    def fn(t):
        q, k = say(21, t)
        up = keys(t, (82.75, 0), (82.95, -.10), (83.55, 1))
        u = max(0, up)
        pt = bump(t, 83.3, 83.7, 84.7, 85.2)                       # points at the furnace, then opens both arms
        op = bump(t, 85.2, 85.7, 87.3, 88.0)
        y = -55.35 + 2.0 * u
        a, b = (TX - 2.35, -54.4, TF + 2.62), (TX + 2.35, -54.4, TF + 2.62)
        p = dict(x=TX, y=y, yaw=0, hip=1.10 + .84 * u, pitch=22 * math.sin(math.pi * u) - 4 * u + q["pitch"], nod=q["nod"] - 4 * op, turn=34 * pt * -1, gx=-.8 * pt, mood="angry" if t < 85.2 else "smug", mouth=q["mouth"], twist=-8 * pt)
        w = 1 - smooth(u * 2.2)
        add(p, ras=88 * pt * .2 + 24 * op + 10 * k * op, rar=88 * pt + 34 * op, re=8 * pt + 36 * op, las=24 * op + 10 * k * op, lar=34 * op + 6, le=30 * op + 20)
        p.update(lato=(*a, w), rato=(*b, w))
        return p
    f = Feet(TX, -53.6, 0, cast.SIZE[KING], .55)
    S.person("king", KING, TX, -55.35, 0, fn, TF, feet=f), court(S)
    S.hold("grapes", lambda t, B: ((TX - 4.4, -54.6, TF + 1.84), (0, 0, 0), 1))
    return S


CX, CY = -30., -28.5                                               # the friends in front of the king's steps


def before_king(id, t0, t1, camera, fns, picks, crowd=STAY):
    S = Shot(id, t0, t1, camera, LATE, picks=picks)
    friends(S, fns, CX, CY)
    S.crowd(crowd, near=34, most=13, clear=((CX, CY, 8.5), (CX - 6, CY, 5), (CX + 6, CY, 5)), lane=3.0, mood="worried")
    return S


@shot
def s22():
    """No fear in his face."""
    return before_king("s22", 87.75, 90.6, cam((CX + .8, CY - 10.4, 5.3), (CX, CY + .3, 4.65), 24), dict(sh=lambda t: add(say(22, t)[0], nod=-5, pitch=-2, mood="neutral", mouth=(say(22, t)[0]["mouth"] or ("smile" if t > 89.5 else "")), gy=.25), ab=lambda t: scared(t)), [88.95, 90.2])


@shot
def s23():
    x = CX + 5.2
    c = cam((x + 1.6, CY - 15.5, 4.2), (x - .4, CY - 1.5, 2.9), 29, (x + .7, CY - 12.2, 4.5), (x, CY - 2.0, 3.75), 24, t0=90.7, t1=93.2)
    st = Feet(x, CY, 180, 1.0)
    st.step(1, 90.75, 91.1, x, CY - 2.0, 180, .2), st.step(-1, 91.05, 91.4, x, CY - 2.0, 180, .2)

    def fn(t):
        q, k = say(23, t)
        u = keys(t, (90.65, 0), (91.35, 1))
        firm = keys(t, (91.6, 0), (92.6, 1))
        add(q, **knock(t, (1 - .3 * firm) * (1 - .8 * bump(t, 90.7, 90.85, 91.25, 91.45))))
        add(q, y=CY - 2.0 * u, pitch=5 * bump(t, 90.6, 90.8, 91.1, 91.5) - 2 * firm, nod=4 * (1 - firm) - 5 * firm, las=6, ras=6, le=26 - 14 * firm, re=26 - 14 * firm, mood="worried" if t < 92.6 else "neutral")
        q["y"] = CY - 2.0 * u
        if not (t < 90.7 or t > 91.45):
            q["hip"] = None
        return q
    S = Shot("s23", 90.6, 95.45, c, LATE, picks=[91.7, 94.2])
    gz = lambda t: dict(turn=-14 * bump(t, 91.2, 91.7, 97, 98) , gx=-.6 * bump(t, 91.1, 91.3, 97, 98), mood="neutral")
    for k, (av, xx, yy) in three(CX, CY, 5.2).items():
        if k == "ab":
            S.person(k, av, xx, yy, 180, lambda t: dict(fn(t), x=x), feet=st)
        else:
            S.person(k, av, xx, yy, 180, lambda t: dict(turn=16 * bump(t, 91.2, 91.7, 97, 98), gx=.6 * bump(t, 91.1, 91.3, 97, 98)))
    S.crowd(STAY, near=34, most=13, clear=((CX, CY, 8.5), (CX - 6, CY, 5), (CX + 6, CY, 5)), lane=3.0, mood="worried")
    return S


@shot
def s24():
    x, y, ya = -14.5, -29.5, 66.                                   # the Kid stands at the side and has heard it all
    c = at(x, y, 40, .4, 11.2, 4.3)
    S = Shot("s24", 95.45, 100.45, cam(c, (x, y, 2.85), 28, at(x, y, 40, .3, 9.4, 4.1), (x, y, 2.95), 26), LATE, picks=[98.9])
    hi, lo = g_play(x, y, ya, 0, -.02), g_low(x, y, ya, 0)
    geo = lambda t: mix(hi, lo, smooth((t - 95.7) / 2.3))

    def fn(t):
        q, k = say(24, t, .7)
        add(q, mood="awe" if t < 98.2 else "neutral", turn=8 - 30 * smooth((t - 98.0) / .8) * 0, nod=-4 + 6 * smooth((t - 98.2) / .8), gy=.2, gx=.2)
        q.update(grips(geo, t))
        return q
    S.person("kid", KID, x, y, ya, fn)
    trumpet(S, "kid", geo)
    S.crowd(STAY, near=30, most=12, clear=((x, y, 4.2), (CX, CY, 9)), lane=3.0, mood="worried")
    return S


# ================================================================ Scene 4: the furnace
def glow_on_king(S, k=1.0):
    S.lamp((-19, -40, 9), lambda t: 1500 * (k(t) if callable(k) else k), "#ff9a45", 3, .14)
    S.lamp((-26, -33, 12), 2300, "#ffd0a4", 4, .03)                # soft light on his face: it must read on a projector


@shot
def s25():
    S = Shot("s25", 100.45, 104.45, cam((-29.0, -41.8, 9.6), (-29.9, -52.9, 10.3), 29, (-29.2, -43.6, 9.9), (-29.9, -52.9, 10.5), 26), DUSK, picks=[102.6])

    def fn(t):
        q, k = say(25, t)
        sh = smooth((t - 101.0) / 1.2)
        tr = 1.2 * math.sin(2 * math.pi * 8 * t) * sh
        add(q, mood="angry", pitch=6 + 3 * k, las=34 + 20 * k, ras=34 + 20 * k, lar=20, rar=20, le=88 + 10 * k, re=88 + 10 * k, roll=tr * .5, tilt=tr, nod=2, hip=1.9)
        return q
    king(S, fn, False), court(S), glow_on_king(S)
    S.lamp((-29, -46, 11), lambda t: 260 * smooth((t - 101.0) / 1.4), "#ff3a22", 1.2, .1)
    S.hold("grapes", lambda t, B: ((TX - 4.4, -54.6, TF + 1.84), (0, 0, 0), 1))
    return S


@shot
def s26():
    S = Shot("s26", 104.45, 107.05, cam((38.6, 5.0, 5.6), (39.9, -34, 8.6), 50, (38.8, 2.0, 5.6), (39.9, -34, 8.4), 48), DUSK, picks=[106.2])
    furnace_flames(S, n=13, tall=1.35)
    furnace_light(S, lambda t: 1.0 + .8 * smooth((t - 104.6) / 1.6), 2300)
    for i, (x, y) in enumerate(((35.0, -21.5), (45.0, -21.5))):    # two guards lean away and shade their eyes
        ya = toward(x, y, 40, -8)

        def fn(t, x=x, y=y, i=i, ya=ya):
            u = smooth((t - 105.0) / .7)
            sd = "l" if i else "r"
            return {"pitch": -7 * u, "nod": 3 * u, "turn": (1 if i else -1) * -34 * u, sd + "ato": (*at(x, y, ya, .55 if sd == "r" else -.55, 1.15, 4.75 * 1.12), u), "lid": .5 * u, "mood": "worried", "mouth": "o" if u > .5 else ""}
        S.person("g%d" % i, "ei_guard", x, y, ya, fn)
    S.crowd(near=26, most=8, lane=8, rows=(-12, 60), look=lambda t, g: dict(pitch=-6 * smooth((t - 105) / .8)))
    return S


@shot
def s27():
    """His grapes turned into raisins. He picks one up and stares at it."""
    S = Shot("s27", 107.05, 111.6, cam((-31.2, -43.6, 9.3), (-30.4, -54.6, 9.2), 31, (-31.0, -44.6, 9.2), (-30.3, -54.6, 9.5), 28), DUSK, picks=[107.5, 110.6])
    bx = lambda t: at(TX, -55.35, 0, -1.0, 1.65, 2.2, TF)

    def fn(t):
        u = keys(t, (108.6, 0), (109.0, .0), (109.7, 1))
        dip = bump(t, 108.5, 108.9, 109.0, 109.3)
        p = seated(t, pitch=4, mood="neutral", nod=17 - 13 * u + 6 * bump(t, 110.9, 111.1, 111.2, 111.6), turn=-14 + 12 * u)
        b, h = bx(t), at(TX, -55.35, 0, .75, 1.85, 3.45, TF)
        top = (b[0] + .5, b[1] + .2, b[2] + 1.0)
        rest = at(TX, -55.35, 0, 1.0, 1.5, 3.5, TF)
        r = keys(t, (107.1, rest), (108.5, rest), (108.9, top), (109.05, top), (109.7, h))
        p.update(lato=(b[0], b[1] + .05, b[2] - .02, 1), rato=(*r, 1), gx=keys(t, (107.2, .5), (109.1, .5), (109.25, 0)), gy=keys(t, (107.2, -1), (109.1, -1), (109.3, -.25)), mouth="o" if 107.9 < t < 108.4 else "", mood="awe" if 107.8 < t < 109 else "neutral", lid=0.)
        return p
    king(S, fn), glow_on_king(S, 1.8)
    for i, x in enumerate((-39.2, -20.8)):
        S.person("g%d" % i, "ei_guard", x, -55.5, 0, None, 4)
    S.hold("grapes", lambda t, B: (np.array(bx(t)) + (0, 0, .02), (0, 0, 0), .92) if t < 107.85 else None)
    S.hold("raisins", lambda t, B: (np.array(bx(t)) + (0, 0, .02), (0, 0, 0), .92) if t >= 107.85 else None)
    S.hold("raisin", lambda t, B: None if t < 109.02 else (B["king"]["r"][0] + B["king"]["r"][1] @ np.array([0, .30, -.22]), (0, 20 * t, 40), 1.15))
    return S


RX, RY = 40., -21.5                                                # the friends, tied up, in front of the furnace door


def roped(S, who):
    for k in who:
        av = dict(me=ME, sh=SH, ab=AB)[k]
        S.hold("ropes", lambda t, B, k=k, s=cast.SIZE[av]: (B[k]["chest"][0], B[k]["chest"][1], s), "ropes_" + k)


@shot
def s28():
    S = Shot("s28", 111.6, 116.55, cam((41.2, 5.6, 5.6), (40, -21.5, 5.6), 44, (41.0, 4.2, 5.4), (40, -21.5, 5.5), 43), DUSK, picks=[114.6])
    furnace_flames(S, n=11, tall=1.1), furnace_light(S, 1.0, 2400)
    S.lamp((44, -8, 9), 1500, "#ffb574", 3, .05)

    def fn(k):
        def f(t):
            q = dict(las=2, ras=2, lar=-1, rar=-1, le=14, re=14, lat=0, rat=0, mood="worried" if k == "ab" and t < 114.9 else "neutral")
            d = dict(me=-1, ab=1, sh=0)[k]                         # the outer two look at Shadrach; he looks at each of them; then they nod
            if k == "sh":
                add(q, turn=keys(t, (112.4, 0), (112.8, 30), (113.6, 30), (114.1, -30), (115.4, -30), (115.9, 0)), gx=keys(t, (112.3, 0), (112.4, .8), (113.5, .8), (113.6, -.8), (115.3, -.8), (115.4, 0)))
            else:
                a = 112.9 if k == "ab" else 112.3
                add(q, turn=-d * keys(t, (a, 0), (a + .4, 34), (115.6, 34), (116.0, 0)) * -1 * (-1), gx=-d * bump(t, a - .1, a, 115.5, 115.6) * .8)
            n0 = dict(sh=113.0, me=113.35, ab=114.7)[k]
            add(q, nod=11 * bump(t, n0, n0 + .2, n0 + .25, n0 + .5) + (11 * bump(t, 114.4, 114.6, 114.65, 114.9) if k == "sh" else 0))
            if k == "ab":
                add(q, **{a: v for a, v in knock(t, .8).items() if a not in ("las", "ras")})
            return q
        return f
    friends(S, {k: fn(k) for k in ("sh", "me", "ab")}, RX, RY, 0., 4.0), roped(S, ("sh", "me", "ab"))
    for i, x in enumerate((29.6, 50.4)):
        S.person("g%d" % i, "ei_guard", x, -24.5, toward(x, -24.5, 40, -14), lambda t: dict(mood="neutral"))
    S.crowd(near=20, most=6, lane=8, rows=(-20, 10))
    return S


BX, BY, BYAW = 25., -17.5, -128.                                   # the Kid watches the furnace from here


@shot
def s29():
    """And in they went. Only the Kid's face, lit orange."""
    p = at(BX, BY, BYAW, .3, 8.4, 4.0)
    S = Shot("s29", 116.55, 119.85, cam(p, (BX, BY, 3.1), 25, at(BX, BY, BYAW, .2, 7.4, 3.8), (BX, BY, 3.2), 24), DUSK, picks=[118.6])
    geo = lambda t: g_low(BX, BY, BYAW, 0)
    lit = lambda t: 1.0 + 1.1 * bump(t, 117.6, 118.0, 118.3, 119.4)
    S.lamp(at(BX, BY, BYAW, 2.2, 6.0, 4.4), lambda t: 620 * lit(t), "#ff9436", 1.4, .20)
    S.lamp(at(BX, BY, BYAW, -3.0, 5.0, 2.2), lambda t: 240 * lit(t), "#ffb45e", 1.4, .24, 3)

    def fn(t):
        q, k = say(29, t, .6)
        add(q, mood="sad", nod=-2 + 5 * smooth((t - 118.6) / .9), gy=keys(t, (118.7, 0), (118.9, -.4)), pitch=-3 * bump(t, 117.6, 117.9, 118.2, 119))
        q.update(grips(geo, t, .5, 1.7))
        return q
    S.person("kid", KID, BX, BY, BYAW, fn)
    trumpet(S, "kid", geo)
    S.crowd(near=26, most=10, clear=((BX, BY, 4),), lane=3, mood="worried")
    return S


@shot
def s30():
    """The trumpet touches the ground."""
    a = at(BX, BY, BYAW, 3.6, 9.6, 2.5)
    S = Shot("s30", 119.85, 124.45, cam(a, at(BX, BY, BYAW, .3, 1.0, 1.75), 37, at(BX, BY, BYAW, 3.2, 8.9, 2.3), at(BX, BY, BYAW, .3, 1.0, 1.75), 36), DUSK, picks=[121.0, 123.2])
    lo = g_low(BX, BY, BYAW, 0)
    fl = (at(BX, BY, BYAW, -1.5, 1.75, .17), at(0, 0, BYAW, 1, .16, .05))
    geo = lambda t: mix(lo, fl, smooth((t - 119.9) / 2.0))
    S.lamp(at(BX, BY, BYAW, 3, 7.0, 4.2), 620, "#ff9436", 1.6, .16), S.lamp(at(BX, BY, BYAW, -4, 5.0, 3), 240, "#ffb45e", 1.4, .2, 3)

    def fn(t):
        q, k = say(30, t, .5)
        u = smooth((t - 119.9) / 1.7)                              # kneels on both knees, puts it down, keeps looking at the fire
        lt = smooth((t - 122.0) / .9)
        x, y, _ = at(BX, BY, BYAW, 0, .635 * .8 * u, 0)
        q.update(x=x, y=y, hip=2.0 - .86 * u, pitch=24 * u * (1 - .72 * lt), nod=18 * u * (1 - lt) - 2 * lt, mood="sad", gy=-.8 * u * (1 - lt), yaw=BYAW)
        q.update(grips(geo, t, .7, 2.3, 1 - lt))
        q["las"] = q["ras"] = 16.
        q["le"] = q["re"] = 26.
        return q
    S.person("kid", KID, BX, BY, BYAW, fn)
    trumpet(S, "kid", geo)
    S.crowd(near=26, most=10, clear=((BX, BY, 4.4),), lane=3, mood="worried")
    return S


# ================================================================ Scene 5: four
@shot
def s31():
    S = Shot("s31", 124.45, 127.4, cam((-27.6, -41.0, 7.6), (-29.8, -53.6, 9.7), 36), DUSK, picks=[126.0])

    def fn(t):
        q, k = say(31, t)
        up = keys(t, (124.55, 0), (124.75, -.08), (125.1, 1))
        u = max(0, up)
        a, b = (TX - 2.35, -54.4, TF + 2.62), (TX + 2.35, -54.4, TF + 2.62)
        w = 1 - smooth(u * 2)
        return dict(x=TX, y=-55.35 + 1.9 * u, yaw=0, hip=1.10 + .86 * u, pitch=24 * math.sin(math.pi * u) + 5 * u + q["pitch"], nod=q["nod"] - 3, turn=-16 * u, gx=-.5 * u, mood="awe", mouth=q["mouth"] or ("o" if t < 125.4 else ""),
                    ras=(30 + 10 * k) * u, rar=26 * u, re=50 * u, las=14 * u, lar=18 * u, le=40 * u, lato=(*a, w), rato=(*b, w))
    S.person("king", KING, TX, -55.35, 0, fn, TF, feet=Feet(TX, -53.6, 0, cast.SIZE[KING], .55)), court(S), glow_on_king(S, 1.8)
    S.hold("raisins", lambda t, B: ((TX - 4.4, -54.6, TF + 1.84), (0, 0, 0), .92))
    return S


@shot
def s32():
    S = Shot("s32", 127.4, 130.75, cam((-25.6, -28.0, 11.0), (-26.2, -50.6, 7.9), 36), DUSK, picks=[129.4])

    def fo(t):
        q, k = say(32, t)
        n = [bump(t, a, a + .1, a + .12, a + .3) for a in (127.6, 128.0, 129.35)]   # one, two, three: taps each on the tablet
        add(q, nod=15 - 11 * bump(t, 128.3, 128.5, 128.9, 129.2) - 13 * bump(t, 129.4, 129.7, 131, 132), gy=keys(t, (127.4, -1), (128.3, -1), (128.4, .3), (129.0, .3), (129.1, -1), (129.5, -1), (129.6, .2)), mood="neutral", turn=26 * bump(t, 128.2, 128.5, 129, 129.3))
        q.update(lato=(*at(OX, OY, -6, -.35, 1.35, 2.75, 4), 1), rato=(*at(OX, OY, -6, .30 + .1 * n[1] + .2 * n[2], 1.62 + .1 * sum(n), 3.35 - .2 * sum(n), 4), 1))
        return q
    S.person("off", OFF, OX, OY, -6, fo, 4)
    S.hold("tablet", lambda t, B: (at(OX, OY, -6, .15, 1.62, 3.15, 4), rig.Rz(math.radians(174)) @ rig.Rx(.85), .95))
    S.hold("stylus", lambda t, B: (B["off"]["r"][0] + (0, .1, .1), (-40, 0, 200), .8))
    S.person("king", KING, TX, -52.9, 0, lambda t: dict(turn=-30 + 14 * bump(t, 128, 128.4, 130, 130.6), gx=-.7, mood="awe", mouth="o", pitch=5, ras=24, re=60, las=14, le=30), TF, feet=Feet(TX, -52.9, 0, 1.22, .55))
    court(S), glow_on_king(S, 1.8)
    return S


def four(S, x, y, scale=1.0, light=True):
    """The three friends and the Fourth Man strolling inside the furnace, seen through the door."""
    for i, (k, av, dx, dy) in enumerate((("me", ME, 3.7, .5), ("sh", SH, 1.35, -1.1), ("ab", AB, -.75, 1.3))):
        ya = 24 - 20 * i
        S.person(k, av, x + dx, y + dy, ya, lambda t, i=i: dict(las=9 * math.sin(3.3 * t + i), ras=-9 * math.sin(3.3 * t + i), mood="happy", turn=14 * math.sin(.9 * t + 2 * i), le=15, re=15))
    man(S, lambda t: (x - 3.45, y - .9, -8.), side=1)


def man(S, path, side=1, touch=None, size=1.16, light=900.):
    """The Fourth Man: only warm light. path(t) -> x, y, yaw. No face, no voice, no details."""
    def fn(t, B):
        x, y, ya = path(t)
        sw = 7 * math.sin(2 * math.pi * .82 * t)
        j = dict(larm=[sw, 3, 0, 0, 0, 0, 1], rarm=[-sw, -3, 0, 0, 0, 0, 1], head=[1.5 * math.sin(1.1 * t), 1.5 * math.sin(.8 * t), 0, 0, 0, 0, 1])
        if touch:
            j.update(touch(t))
        return (x, y, .02), (1.0 * math.sin(1.64 * math.pi * t), 1.0 * math.sin(.82 * 2 * math.pi * t), ya), size, j
    S.hold("light_man", fn)
    S.lamp(lambda t: (path(t)[0], path(t)[1] + 1.3, 4.2), light, "#ffe3a6", 1.6, .03, shadow=False)


@shot
def s33():
    S = Shot("s33", 130.75, 134.95, cam((40.6, -3.0, 6.0), (40, -34, 7.6), 36, (40.1, -19.5, 5.4), (40, -40, 5.0), 43, t0=130.9, t1=134.9, push=0), DUSK, picks=[131.4, 134.5])
    rg, L = random.Random(8), []
    for i in range(10):
        L.append((33.8 + i * 1.38, -52.5 + rg.uniform(-.8, .8), rg.uniform(5, 8), rg.uniform(1.1, 1.5), rg.uniform(0, 6)))
    for s in (-1, 1):
        for i in range(4):
            L.append((40 + s * 6.0, -37.5 - i * 3.4, rg.uniform(3, 4.5), .95, rg.uniform(0, 6)))
    S.flames(L, (30, 35.5, 44.5, -52, -36, 11))
    four(S, 40.0, -44.0), furnace_light(S, 1.2, 1500)
    S.lamp((40, -37.5, 7), 700, "#ffcf8a", 2, .06)
    return S


MANX = -5.95
V = 1.42                                                           # walking speed inside, as in the approved test


def inside(id, t0, t1, camera, picks, extra=None, fourth=True, first=134.95):
    S = Shot(id, t0, t1, camera, INSIDE, "ei_fire", picks)
    rg, L = random.Random(3), []
    for s in (-1, 1):
        for i in range(17):
            L.append((s * (rg.uniform(7.4, 8.4) + (2.6 if fourth and s < 0 else 0)), -20 + i * 2.5, rg.uniform(3.2, 5.2), rg.uniform(1.0, 1.4), rg.uniform(0, 6)))
        for i in range(10):
            L.append((s * (rg.uniform(9.4, 10.6) + (1.2 if fourth and s < 0 else 0)), -20 + i * 3.4, rg.uniform(6, 9.5), rg.uniform(1.5, 2.0), rg.uniform(0, 6)))
    for i in range(9):
        L.append((-9 + i * 2.25 + rg.uniform(-.4, .4), rg.uniform(-22.5, -21), rg.uniform(6.5, 10.5), rg.uniform(1.5, 2.1), rg.uniform(0, 6)))
    S.flames(L, (56, -8, 8, -19, 6, 16))
    P0 = lambda t: -13.0 + V * (t - first)                         # how far the group has come
    who = dict(me=(ME, 4.4, -.8, .58, 0., -1), sh=(SH, 1.15, -2.0, .60, .36, 1), ab=(AB, -1.9, .1, .56, .21, 1))
    for k, (av, x, dy, dt, off, fi) in who.items():
        s = cast.SIZE[av]
        a0 = t0 - 3 * dt - off
        path = lambda t, x=x, dy=dy: (x + .12 * math.sin(.8 * t + x), P0(min(t, t1 + 2)) + dy, 0)
        f = Feet(*path(a0), s)
        f.walk(path, a0, a0 + dt * (int((t1 - t0) / dt) + 7), dt, first=fi, lift=.15)

        def fn(t, k=k, path=path, a0=a0, dt=dt, fi=fi):
            x, y, _ = path(t)
            sw = fi * math.sin(math.pi * (t - a0) / dt)
            q = dict(x=x, y=y, pitch=.8, roll=1.5 * math.cos(math.pi * (t - a0) / dt), twist=1.5 * sw, las=13 * sw, ras=-13 * sw, le=15, re=15, mood="happy")
            return add(q, **extra[k](t)) if extra and k in extra else q
        S.person(k, av, *path(t0), fn, feet=f, alive=.8)
    if fourth:
        man(S, lambda t: (MANX - .8 * (id == "s37"), P0(t) + (.22 if id == "s37" else -.1), 0), touch=(extra or {}).get("man"))
    for pos, e, k in (((9, 0, 5), 900, 0), ((-9, 0, 5), 900, 2), ((0, -17, 9), 1500, 4)):
        S.lamp(pos, e, "#ffb060", 2.2, .16, k)
    S.lamp(lambda t: (2, P0(t) + 17, 8), 3000, "#ffe9cf", 2.2, .05, 5)
    return S, P0


def follow(p, q, fov, p2=None, q2=None, fov2=None, t0=0, t1=1, first=134.95):
    """A camera that walks backwards in front of the group."""
    c = cam(p, q, fov, p2, q2, fov2, t0, t1, push=0)

    def fn(t, S):
        a, b, f = c(t, S)
        y = -13.0 + V * (t - first)
        return a + (0, y, 0), b + (0, y, 0), f
    return fn


@shot
def s34():
    """The ropes were gone. They were walking around in there. (We don't see the Fourth Man yet: only his light, from the side.)"""
    look = dict(me=lambda t: (lambda h: dict(las=50 * h, le=62 * h, lat=-22 * h, nod=14 * h, turn=17 * h, gx=.6 * h, gy=-.8 * h))(bump(t, 135.6, 136.4, 138.2, 138.9)),
                ab=lambda t: dict(turn=keys(t, (135.2, 0), (136.0, 26), (137.2, 26), (138.2, 0)), nod=-7 * bump(t, 135.2, 136, 138, 139), mood="awe" if t < 139 else "happy", mouth="o" if 135.8 < t < 137.2 else "", gx=.8 * bump(t, 135.1, 135.3, 137.2, 137.4), gy=.6 * bump(t, 135.1, 135.3, 137.6, 137.9)),
                sh=lambda t: dict(turn=-22 * bump(t, 138, 138.6, 140, 140.7), gx=-.7 * bump(t, 137.9, 138, 140, 140.2)))
    c = follow((2.8, 27.5, 6.6), (1.5, -1, 4.9), 42, (2.3, 25.5, 6.0), (1.5, -1, 4.8), 41, 134.95, 141)
    S, P0 = inside("s34", 134.95, 141.05, c, [136.3, 139.6], look, fourth=False)
    S.lamp(lambda t: (-7.5, P0(t) + 2.5, 5), lambda t: 900 * smooth((t - 138.5) / 2), "#ffe3a6", 1.6, .03)
    return S


@shot
def s35():
    c = follow((-1.4, 23.5, 5.6), (-3.6, -.8, 4.7), 40, (-2.4, 21.5, 5.2), (-3.9, -.6, 4.7), 39, 141.05, 143.6)
    ab = lambda t: dict(turn=34 * smooth((t - 142.2) / .7) * 1, gx=.9 * bump(t, 142.0, 142.15, 143.4, 143.7), mood="awe", mouth="o" if t > 142.7 else "", nod=-4 * smooth((t - 142.2) / .7))
    return inside("s35", 141.05, 143.65, c, [142.9], dict(ab=ab, sh=lambda t: dict(turn=24 * smooth((t - 142.5) / .7), gx=.6)))[0]


@shot
def s36():
    """No voice: four full seconds of the four of them, walking in the light."""
    c = follow((.2, 34.0, 6.6), (-.85, -.5, 6.4), 45, (-.7, 32.5, 6.2), (-.85, -.5, 6.2), 44, 143.65, 147.75, 139.4)
    return inside("s36", 143.65, 147.75, c, [145.8], dict(ab=lambda t: dict(turn=16 * bump(t, 144.5, 145.2, 146.4, 147.2), gx=.4)), first=139.4)[0]


@shot
def s37():
    c = follow((-2.6, 18.0, 5.0), (-4.0, -.2, 4.7), 47, (-3.4, 16.6, 4.9), (-4.05, -.2, 4.7), 46, 147.75, 152.3)
    ab = lambda t: dict(turn=40 * bump(t, 148.1, 148.8, 153, 154), nod=-12 * bump(t, 148.2, 148.9, 153, 154), gx=.9 * bump(t, 147.9, 148.05, 153, 154), gy=.6 * bump(t, 147.9, 148.05, 153, 154), mood="happy", tilt=-4 * bump(t, 149, 149.6, 153, 154))
    tm = lambda t: (lambda h: dict(rarm=[2 * h, -90 * h, 0, 0, 0, 0, 1], head=[4 * h, 6 * h, 0, 0, 0, 0, 1]))(smooth((t - 148.6) / 1.1))
    return inside("s37", 147.75, 152.3, c, [150.2, 151.6], dict(ab=ab, man=tm))[0]


# ================================================================ Scene 6: out
@shot
def s38():
    x, y = 40., -20.
    S = Shot("s38", 152.3, 158.4, cam((41.4, -32.4, 5.6), (39.9, -20, 5.3), 33, (41.0, -30.8, 5.5), (39.9, -20, 5.4), 31), GOLD, picks=[154.6])
    S.lamp((40, -31, 6), 1300, "#ff9f48", 2.5, .14)

    def fn(t):
        q, k = say(38, t)
        sh = bump(t, 152.3, 152.9, 156.6, 157.1)
        call = bump(t, 156.6, 157.1, 158.2, 159)
        add(q, pitch=7 * sh, nod=-2, mood="awe", mouth=q["mouth"] or ("o" if t > 156.4 or t < 154.6 else "a"), lid=0., las=20 + 14 * k * call, le=40, lar=10 + 20 * call)
        q.update(rato=(*at(x, y, 180, 1.0, 1.0, 5.75), sh))
        add(q, ras=52 * call + 14 * k * call, re=26 * call, rar=10 * call)
        return q
    S.person("king", KING, x, y, 180, fn)
    S.person("off", OFF, x - 6.2, y + 3.0, 172, lambda t: dict(pitch=9, mood="awe", mouth="o" if t > 155 else "", gx=0)), S.person("g1", "ei_guard", x + 6.4, y + 3.4, 186, lambda t: dict(pitch=6, mood="awe"))
    S.crowd(near=34, most=13, clear=((x, y, 6), (x - 6, y + 3, 4.5), (x + 6, y + 3, 4.5)), lane=3.5, mood="awe", lean=lambda t, g: 9 * smooth((t - 153 - g[4]) / 1.0))
    return S


@shot
def s39():
    """Three friends step out. The crowd gasps and leans in all at once."""
    S = Shot("s39", 158.4, 163.1, cam((41.0, 2.0, 6.6), (40, -30, 6.4), 42, (40.6, 1.0, 6.2), (40, -27, 5.8), 42), GOLD, picks=[159.3, 162.0])
    furnace_flames(S, n=11, y=-48), furnace_light(S, .9, 1500)
    for k, av, x0, x1, dy, dt, off, fi in (("me", ME, 43.0, 44.0, -1.5, .50, .1, -1), ("sh", SH, 40, 40, 0., .52, 0, 1), ("ab", AB, 37.0, 36.0, -1.2, .48, .2, 1)):
        a0, a1 = 157.6 - off, 161.8
        pa = lambda t, x0=x0, x1=x1, dy=dy, a0=a0, a1=a1: (lambda u: (x0 + (x1 - x0) * smooth(u), -38.5 + 14.5 * u * (1.3 - .3 * u) + dy, 0))(max(0., min(1., (t - a0) / (a1 - a0))))
        f = Feet(*pa(a0), cast.SIZE[av])
        f.walk(pa, a0, a1, dt, first=fi, lift=.17)

        def fn(t, pa=pa, a0=a0, a1=a1, dt=dt, fi=fi, k=k):
            x, y, _ = pa(t)
            sw, e = clips.swing(t, a0, a1, dt, fi, 17)
            q = dict(x=x, y=y, pitch=2 * e, las=sw, ras=-sw, le=14, re=14, mood="happy")
            return add(q, turn=dict(me=-20, sh=0, ab=20)[k] * bump(t, 161.6, 162.0, 163, 164))
        S.person(k, av, *pa(a0), fn, feet=f)
    g0 = lambda t: smooth((t - 159.35) / .3)

    def look(t, g):
        return dict(turn=max(-60, min(60, (toward(g[0], g[1], 40, -26) - 180 - g[3] + 180) % 360 - 180)), pitch=14 * g0(t - .15 * g[4]) - 4 * bump(t, 159.0, 159.25, 159.3, 159.5))
    S.crowd(near=32, most=14, lane=5.5, look=look, mood="awe", rows=(-30, 60))
    return S


MX, MY = 40., -21.


def out_front(id, t0, t1, camera, fns, picks, others=()):
    S = Shot(id, t0, t1, camera, GOLD, picks=picks)
    furnace_flames(S, n=9, y=-48), furnace_light(S, .8, 900)
    friends(S, fns, MX, MY, 0., 4.9)
    S.lamp((MX + 6, MY + 15, 9), 1300, "#ffe2bd", 3, 0.)
    return S


@shot
def s40():
    mx = MX + 4.9                                                  # Meshach
    ox, oy = mx - 3.9 + .4, MY + 2.6
    ya = toward(ox, oy, mx, MY)
    S = out_front("s40", 163.1, 165.75, cam((mx - 3.0, MY + 19.0, 5.4), (mx - 2.3, MY, 4.3), 37), dict(me=lambda t: dict(turn=-26, gx=-.6, nod=10, mood="happy", lar=26, las=26, le=30), sh=lambda t: dict(turn=20, mood="happy")), [164.4])
    ox, oy, ya = mx - 4.0, MY + 2.4, -62.

    def fn(t):
        q, k = say(40, t)
        sn = bump(t, 163.1, 163.25, 163.35, 163.5) + bump(t, 164.75, 164.95, 165.1, 165.3)
        add(q, pitch=17 + 7 * sn, nod=8 + 6 * sn, mood="awe", ras=6, re=20)
        q["lato"] = (mx - 2.55, MY + .95, 2.75, 1)
        return q
    S.person("off", OFF, ox, oy, ya, fn)
    return S


@shot
def s41():
    mx = MX + 4.9

    def fn(t):
        q = talking(41, t, .5, "l")
        c = bump(t, 166.2, 166.7, 168.0, 168.5)
        add(q, mood="happy", tilt=5 * c, nod=-2)
        q["rato"] = (*at(mx, MY, 0, 1.0, .3, 5.0), c)            # straightens his cap
        return q
    return out_front("s41", 165.75, 170.45, cam((mx + .9, MY + 11.8, 5.2), (mx, MY, 4.35), 27), dict(me=fn, sh=lambda t: dict(turn=22 * bump(t, 166.5, 167, 170, 171), mood="happy")), [167.4, 169.6])


@shot
def s42():
    ax = MX - 4.9

    def fn(t):
        q, k = say(42, t)
        dn = bump(t, 170.5, 170.9, 172.6, 173.1)
        return add(q, nod=30 * dn - 2, pitch=8 * dn, gy=keys(t, (170.5, 0), (170.6, -1), (172.6, -1), (172.75, 0)), mood="awe" if t < 172.8 else "happy", las=10 * dn + 24 * bump(t, 173, 173.4, 174.6, 175.2), ras=10 * dn + 24 * bump(t, 173, 173.4, 174.6, 175.2), lar=4 + 14 * bump(t, 173, 173.4, 174.6, 175.2), rar=4 + 14 * bump(t, 173, 173.4, 174.6, 175.2), le=20, re=20)
    return out_front("s42", 170.45, 175.15, cam((ax - 1.0, MY + 15.8, 4.2), (ax, MY, 2.75), 27, (ax - .7, MY + 13.8, 4.4), (ax, MY, 3.1), 26), dict(ab=fn, sh=lambda t: dict(turn=-22, gx=-.5, mood="happy")), [171.9, 174.2])


@shot
def s43():
    """He takes off his crown and holds it to his chest."""
    kx, ky, ya = 31.5, -14.0, -8.
    S = Shot("s43", 175.15, 180.55, cam((30.2, -1.8, 6.2), (32.0, -14.2, 5.0), 35, (30.4, -2.8, 6.0), (32.0, -14.2, 5.2), 33), GOLD, picks=[175.5, 178.6])
    off = 176.15
    head = lambda B: (B["king"]["head"][0] + B["king"]["head"][1] @ np.array([0, 0, .38 + .5]) * 1.22, B["king"]["head"][1])

    def fn(t):
        q, k = say(43, t)
        ch, rs = at(kx, ky, ya, .1, 1.05, 3.55), at(kx, ky, ya, 1.0, .5, 7.1)
        top, topl = at(kx, ky, ya, 1.1, .25, 5.95), at(kx, ky, ya, -1.1, .25, 5.95)
        r = keys(t, (175.2, top), (off, top), (off + .35, at(kx, ky, ya, .9, .7, 7.0)), (off + 1.0, at(kx, ky, ya, .95, 1.25, 3.0)))
        l = keys(t, (175.2, topl), (off, topl), (off + .35, at(kx, ky, ya, -.9, .7, 7.0)), (off + 1.0, at(kx, ky, ya, -.95, 1.25, 3.0)))
        add(q, mood="awe" if t < 177.2 else "happy", nod=-3 - 6 * bump(t, 177.4, 177.9, 179.4, 180.2), gy=.7 * bump(t, 177.3, 177.5, 179, 179.5), pitch=-2)
        q.update(rato=(*r, smooth((t - 175.2) / .3)), lato=(*l, smooth((t - 175.2) / .3)))
        return q
    S.person("king", "ei_king2", kx, ky, ya, fn)

    def crown(t, B):
        c, R = head(B)
        if t < off:
            return c, R, 1.22
        l, r = B["king"]["l"][0], B["king"]["r"][0]
        m = (l + r) / 2
        u = smooth((t - off) / .35)
        v = smooth((t - off - .2) / .7)
        return c * (1 - u) + m * u, B["king"]["chest"][1] @ rig.Rx(-1.05 * v), 1.22
    S.hold("crown", crown)
    furnace_flames(S, n=9, y=-48), furnace_light(S, .8, 900)
    friends(S, dict(sh=lambda t: dict(turn=20, mood="happy"), me=lambda t: dict(turn=24, mood="happy"), ab=lambda t: dict(turn=26, mood="happy")), 42.5, -25., 10., 4.7)
    S.crowd(near=20, most=6, lane=5, rows=(-14, 30), clear=((kx, ky, 5),), mood="happy")
    return S


# ================================================================ Scene 7: the handoff
G7 = 4.3                                                           # the friends stand a little closer together now
LX = FX + G7 + 4.1
PX, PY = 14., -34.                                                 # the Kid, back in front of everybody
HALF = lambda t, g: -.3 + .92 * smooth((t - 181.45 - .35 * g[4]) / .6)


def kid_front(id, t0, t1, camera, geo, fn, picks, u, look=GOLD, mood=None, pose=None, most=17):
    S = Shot(id, t0, t1, camera, look, picks=picks)
    S.person("kid", KID, PX, PY, 180, fn)
    trumpet(S, "kid", geo)
    S.crowd(u, near=40, most=most, clear=((PX, PY, 5),), lane=2.6, mood=mood, pose=pose)
    return S


@shot
def s44():
    lo, hi = g_low(PX, PY, 180, 0), g_play(PX, PY, 180, 0, .12, .0)
    geo = lambda t: mix(lo, hi, smooth((t - 181.5) / .7))

    def fn(t):
        q = dict(turn=keys(t, (180.9, -26), (181.5, 0)), gx=keys(t, (181.4, -.8), (181.5, 0)), mood="neutral", pitch=-4 * bump(t, 181.7, 182.2, 182.5, 183))
        q.update(grips(geo, t))
        return q
    return kid_front("s44", 180.55, 182.8, cam((9.6, -51.5, 6.4), (15.0, -30.5, 3.3), 39), geo, fn, [182.6], HALF)


@shot
def s45():
    """Everybody stops halfway down, confused."""
    lo, hi = g_low(PX, PY, 180, 0), g_play(PX, PY, 180, 0, .12, .0)
    geo = lambda t: mix(hi, lo, smooth((t - 182.95) / .4))

    def fn(t):
        q, k = say(45, t)
        up = bump(t, 184.2, 184.6, 185.2, 185.7)
        add(q, turn=keys(t, (183.0, 0), (183.3, 40), (183.9, 40), (184.3, -40), (185.2, -40), (185.8, 0)), mood="worried" if t < 184.4 else "happy", nod=2)
        q.update(grips(geo, t, .5, 1.7, lw=1 - bump(t, 183.0, 183.3, 186.6, 187.2)))
        wv = math.sin(2 * math.pi * 2.3 * t)
        add(q, las=70 * bump(t, 183.0, 183.3, 186.6, 187.2) + 34 * up, lar=34 * bump(t, 183.0, 183.3, 186.6, 187.2) + 14 * wv * bump(t, 183.0, 183.3, 184.2, 184.5), le=20)
        return q
    conf = lambda t, g: dict(turn=(24 if g[4] > .5 else -24) * bump(t, 183.6 + g[5], 184 + g[5], 185.4 + g[5], 185.9 + g[5]), nod=-16, lid=0., gy=.4, gx=(.7 if g[4] > .5 else -.7) * bump(t, 183.5 + g[5], 183.6 + g[5], 185.4 + g[5], 185.5 + g[5]), pitch=1.2 * math.sin(5 * t + 9 * g[4]))
    return kid_front("s45", 182.8, 187.45, cam((14.8, -50.5, 7.8), (13.8, -27.5, 2.9), 36), geo, fn, [183.5, 186.2], lambda t, g: .60 + .02 * math.sin(3 * t + 7 * g[4]), mood="worried", pose=conf, most=18)


QX, QY = -12., 46.                                                 # out on the plain, turned away from the statue: only hills and sky behind them
SONG = TM["trumpet"]
LINE = dict(me=(ME, 5.7, -.3), sh=(SH, 1.75, -.8), ab=(AB, -2.2, -.3))   # how far to the right hand side, how far ahead


def sky_shot(id, t0, t1, camera, kid, geo, fr, picks):
    S = Shot(id, t0, t1, camera, GOLD, picks=picks)
    S.person("kid", KID, *at(QX, QY, -90, -5.9, 1.2, 0)[:2], -90, kid)
    trumpet(S, "kid", geo)
    for k, (av, sd, ah) in LINE.items():
        S.person(k, av, *at(QX, QY, -90, sd, ah, 0)[:2], -90, fr[k])
    S.fx.append(dict(t=0, kind="noshadow", names=["ep_furnace", "statue"]))
    return S


K46 = (*at(QX, QY, -90, -5.9, 1.2, 0)[:2], -90)
sky = lambda side, ahead, up: at(QX, QY, -90, side, ahead, up)


@shot
def s46a():
    lo, hi = g_low(*K46, 0), g_play(*K46, 0, .55, .35)
    geo = lambda t: mix(lo, hi, smooth((t - 188.7) / .7))

    def fn(t):
        q, k = say(46, t)
        up = bump(t, 188.2, 188.55, 189, 189.6)
        add(q, mood="happy", nod=-12 * up, gy=.9 * bump(t, 188.15, 188.25, 189, 189.3), pitch=-3 * bump(t, 188.8, 189.3, 189.5, 190))
        q.update(grips(geo, t))
        return q
    return sky_shot("s46a", 187.45, 189.35, cam(sky(-5.6, 15.5, 2.5), sky(-5.3, 0, 3.6), 34), fn, geo, {k: (lambda t: dict(mood="happy", turn=-24, gx=-.4)) for k in ("sh", "me", "ab")}, [188.7])


@shot
def s46b():
    """He plays, and it's beautiful. The three friends lift their hands."""
    hi = g_play(*K46, 0, .55, .35)
    geo = lambda t: (hi[0], (hi[1][0], hi[1][1] + .05 * math.sin(1.6 * t), hi[1][2] + .05 * math.sin(1.1 * t)))

    def fn(t):
        q = play(t, geo, SONG, 195.6)
        return add(q, roll=3 * math.sin(1.6 * t), pitch=-5 + 2 * math.sin(1.1 * t), nod=-7, lid=.8 if (t % 3.2) > .5 else 0.)

    def up(a, k):
        def f(t):
            u = smooth((t - a) / 1.5)
            sw = 3 * math.sin(1.4 * t + k)
            return dict(las=(158 + sw) * u, ras=(158 - sw) * u, lar=4 - 30 * u, rar=4 - 30 * u, le=10 * (1 - u) + 4, re=10 * (1 - u) + 4, nod=-13 * u, gy=.9 * u, mood="happy", pitch=-3 * u, roll=1.6 * math.sin(1.4 * t + k))
        return f
    return sky_shot("s46b", 189.35, 195.85, cam(sky(-1.2, 34, 2.2), sky(-.1, 0, 7.0), 47, sky(1.4, 35.5, 2.2), sky(0, 0, 8.0), 48), fn, geo, dict(sh=up(190.6, 0), me=up(191.3, 2), ab=up(191.9, 4)), [190.3, 193.8])


@shot
def s47():
    S = statue_shot("s47", 195.85, 201.75, u=wave(198.6, 46.), picks=[196.6, 201.3])
    return S


@shot
def s48():
    """The Kid walks over and stands next to the three friends."""
    S = Shot("s48", 201.75, 205.55, cam((9.4, -43, 11.5), (9.3, -6, 5.0), 43, (9.4, -40, 10.5), (9.1, -6, 4.8), 43), GOLD, picks=[202.6, 204.9])
    x0, x1, a0, a1, dt = 20.5, LX, 201.2, 203.9, .30
    s = cast.SIZE[KID]
    pa = lambda t: (x0 + (x1 - x0) * (lambda u: u * (2 - u))(max(0., min(1., (t - a0) / (a1 - a0)))), FY - .6, 90.)
    f = Feet(*pa(a0), s)
    f.walk(pa, a0, a1, dt, first=1, lift=.18)
    f.step(1, 203.95, 204.2, x1, FY - .6, 135, .15), f.step(-1, 204.15, 204.4, x1, FY - .6, 180, .15), f.step(1, 204.35, 204.55, x1, FY - .6, 180, .12)
    yaw = lambda t: keys(t, (203.85, 90), (204.5, 180))
    geo = lambda t: g_low(pa(t)[0], FY - .6, yaw(t), 0)

    def fn(t):
        x, y, _ = pa(t)
        q, k = say(48, t)
        sw, e = clips.swing(t, a0, a1, dt, 1, 6)
        add(q, x=0, pitch=3 * e, roll=2.5 * e * math.cos(math.pi * (t - a0) / dt), twist=.6 * sw, mood="happy", turn=keys(t, (203.6, 0), (203.9, 24), (204.5, 0)))
        q.update(x=x, y=y, yaw=yaw(t)), q.update(grips(geo, t, .5, 1.7))
        return q
    S.person("kid", KID, *pa(a0), fn, feet=f)
    trumpet(S, "kid", geo)
    friends(S, dict(ab=lambda t: dict(turn=26 * bump(t, 202.8, 203.3, 204.8, 205.5), mood="happy", gx=.6 * bump(t, 202.7, 202.8, 204.8, 205)), sh=lambda t: dict(turn=16 * bump(t, 203, 203.5, 205, 206), mood="happy"), me=lambda t: dict(turn=14 * bump(t, 203.2, 203.7, 205, 206), mood="happy")), gap=G7)
    S.crowd(down, near=44, most=18, clear=((FX - G7, FY, 4.3), (FX, FY, 4.3), (FX + G7, FY, 4.3), (15, FY - .6, 4.2), (20, FY - .6, 4.2)), lane=2.6)
    return S




def last(id, t0, t1, fn, picks, camera, u=down, geo=None, crowd_mood=None):
    S = Shot(id, t0, t1, camera, GOLD, picks=picks)
    geo = geo or (lambda t: g_low(LX, FY - .6, 180, 0))
    S.person("kid", KID, LX, FY - .6, 180, lambda t: (lambda q: dict(grips(geo, t, .5, 1.7), **q))(fn(t)))
    trumpet(S, "kid", geo)
    friends(S, {k: (lambda t: dict(mood="happy")) for k in ("sh", "me", "ab")}, gap=G7)
    S.crowd(u, near=36, most=14, clear=((FX - G7, FY, 4.3), (FX, FY, 4.3), (FX + G7, FY, 4.3), (LX, FY - .6, 5.2)), lane=4.6, mood=crowd_mood)
    return S


FACE = lambda: cam((LX - 1.2, FY - 14.6, 4.2), (LX - .3, FY, 3.15), 29, (LX - 1.0, FY - 13.2, 4.1), (LX - .3, FY, 3.1), 28)


@shot
def s49():
    return last("s49", 205.55, 209.75, lambda t: add(say(49, t)[0], turn=keys(t, (205.6, -34), (205.8, -34), (206.1, 0)), gx=keys(t, (205.65, -.8), (205.75, 0)), tilt=5 * bump(t, 207.8, 208.2, 209.6, 210), mood="happy" if t < 205.9 else "neutral", nod=-2), [207.0, 209.0], FACE())


@shot
def s50():
    def fn(t):
        q, k = say(50, t)
        pt = bump(t, 210.9, 211.25, 212.9, 213.4)                  # points out of the screen, toward the stage
        add(q, mood="happy", nod=-2, turn=9 * pt, pitch=2 * pt)
        q["lato"] = (*at(LX, FY - .6, 180, -.95, 2.1, 2.95 + .08 * k), 1) if pt > .02 else None
        if q["lato"]:
            g = grips(lambda t: g_low(LX, FY - .6, 180, 0), t, .5, 1.7)["lato"]
            q["lato"] = tuple(a + (b - a) * pt for a, b in zip(g, q["lato"]))
        else:
            q.pop("lato")
        return q
    return last("s50", 209.75, 213.55, fn, [212.1], cam((LX + .9, FY - 14.0, 3.7), (LX + .15, FY, 3.1), 29))


HONK2, BOW3, SOUP2 = TM["honk2"], TM["bow3"], TM["soup2"]


@shot
def s51():
    lo, hi = g_low(LX, FY - .6, 180, 0), g_play(LX, FY - .6, 180, 0, .14, .75)
    geo = lambda t: mix(mix(lo, hi, smooth((t - HONK2 + .35) / .3)), lo, smooth((t - HONK2 - .55) / .5))

    def fn(t):
        q, k = say(51, t)
        a = bump(t, 213.7, 214.7, HONK2 - .2, HONK2 + .02)
        z = bump(t, HONK2 - .05, HONK2 + .05, HONK2 + .3, HONK2 + .7)
        after = smooth((t - HONK2 - .7) / .3)
        add(q, mood="worried", pitch=-13 * a + 9 * z, nod=-17 * a - 1 * z, lid=1. if HONK2 - .2 < t < HONK2 + .45 else .35 * a, gy=.6 * a, turn=keys(t, (HONK2 + .9, 0), (HONK2 + 1.2, 34), (HONK2 + 1.9, 34), (HONK2 + 2.2, 0)), gx=keys(t, (HONK2 + .8, 0), (HONK2 + .9, .9), (HONK2 + 1.8, .9), (HONK2 + 1.9, 0)))
        if HONK2 - .03 < t < HONK2 + .35:
            q["mouth"] = "puff"
        q.update(grips(geo, t))
        return q
    st = lambda t, g: -.4 + 1.75 * smooth((t - BOW3 + .05 - .2 * g[5]) / .6)
    return last("s51", 213.55, TM["card"], fn, [214.8, 215.65, 217.4], cam((LX - 2.0, FY - 19.5, 5.4), (LX - 1.7, FY, 3.3), 34), u=st, geo=geo, crowd_mood="worried")
