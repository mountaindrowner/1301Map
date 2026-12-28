"""The people of Even If, dressed from museum carvings:  python cast.py [names]
Carvings used: Nabonidus stela (British Museum); Met 322611, 322613 (king, courtiers: shawls, fringe, armbands, sandals),
322620 (crown prince: curled hair, square beard), 322623/322625 (soldiers: pointed helmets), 322612 (woman and boy: long dress, belted tunic),
324596 (tribute bearers: soft caps), 322586 (Babylon's blue and gold tile)."""
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import bodies as B
from bodies import rgb, step


def outfit(base, trim, skin, shawl=None, shawl_trim=None, belt="#7a4a26", belt2=None, hem=.30, sleeve=3.05, style="shawl", motif="rosette",
           strap="#6b4022", bracelet=None, neck=.36, tiers=0, under=None, rope=False, both=False, straps=False):
    base, trim, skin, belt, strap = map(rgb, (base, trim, skin, belt, strap))
    shawl = rgb(shawl) if shawl else None
    strim = rgb(shawl_trim) if shawl_trim else trim
    belt2 = rgb(belt2) if belt2 else trim

    def fn(part, X, H, D, N):
        arm, leg = "Arm" in part, "Leg" in part
        cx, hw = {"Left Arm": (-1.5, .5), "Right Arm": (1.5, .5)}.get(part, (0, 1.0))
        x = X - cx
        side = np.abs(N[..., 0]) > .72
        if leg:                                                    # the inside of a leg is not an outside side
            side &= np.abs(X) > .5
        u = np.where(side, np.sign(N[..., 0]) * (hw + .5 - D), np.where(D >= 0, x, np.sign(x + 1e-6) * (2 * hw + 1) - x))
        top = N[..., 1] > .8
        c = np.empty(X.shape + (3,))

        def cloth(col, amt=1.0, f=8.5):
            q = np.sin(f * u + 1.3 * np.sin(1.7 * H + .6)) * .055 + np.sin(2.3 * f * u + 2.1 * np.cos(1.3 * H)) * .03
            crease = -.13 * np.exp(-((np.abs(((u * 1.9 + .12 * np.sin(2.2 * H)) % 1) - .5)) / .055) ** 2) * step(-H, -2.05, -.9)
            k = 1 + amt * (q + crease)
            return col * k[..., None]

        def put(mask, col):
            c[mask] = (col if col.ndim > 1 else np.broadcast_to(col, c.shape))[mask]

        def tassels(edge, length, col, per=.085, along=None):
            """A fringe hanging below edge(H): stripes with gaps, two tones."""
            a = u if along is None else along
            i = np.floor(a / per)
            inside = (np.abs(a / per - i - .5) < .40)
            z = edge - H
            put((z > 0) & (z < length) & inside, (col * np.where(i % 2 == 0, 1.0, .82)[..., None]) * (1 - .25 * (z / length))[..., None])
            put((z > 0) & (z < length * .22), col * .72)

        def band(lo, hi, b, m, kind=motif):
            k = (H > lo) & (H < hi)
            put(k, b)
            mid, r = (lo + hi) / 2, (hi - lo) / 2
            if kind == "rosette":
                p = r * 2.3
                q = ((u / p) % 1 - .5) * p
                d = np.hypot(q, H - mid)
                put(k & (d < r * .72), m), put(k & (d < r * .26), b)
            elif kind == "zigzag":
                p = r * 2.2
                q = np.abs((u / p) % 1 - .5) * 2
                put(k & (np.abs((H - mid) / r - (q * 1.5 - .75)) < .34), m)
            elif kind == "blocks":
                put(k & (((u / (r * 1.5)) % 1) < .5) & (np.abs(H - mid) < r * .55), m)
            put(k & (np.minimum(H - lo, hi - H) < r * .16), m)

        # skin and sandals
        c[...] = skin
        if leg:
            f = X - np.sign(X) * .5
            put(H < .07, strap * .7)
            put((H < .22) & (D < -.10), strap)                      # heel cup, as on the carvings
            put((H > .19) & (H < .26), strap)                       # strap around the ankle and one down between the toes
            put((H < .22) & (D > .2) & (np.abs(f + .12) < .045), strap)
            for k in (-1, 0, 1):                                    # toes
                put((H > .07) & (H < .17) & (D > .44) & (np.abs(f - .20 * k - .16) < .012), skin * .62)
        if arm:
            put((H < 2.12) & (D > .3) & (np.abs(((x + .5) * 4) % 1 - .5) > .46) & (np.abs(x) < .45), skin * .80)     # fingers
        # tunic
        cover = H > hem
        if arm:
            cover = H > sleeve
        put(cover, cloth(base))
        if leg and not arm:
            tassels(hem + .10 + 0 * H, .13, trim)
            band(hem + .10, hem + .30, base * .62, trim)
        if arm:
            band(sleeve, sleeve + .13, base * .62, trim, "blocks")
        if tiers and (leg or part == "Torso"):
            for k in range(tiers):
                e = 1.92 - k * (1.92 - hem - .42) / max(tiers - 1, 1)
                tassels(e + 0 * H, .22, trim)
        # shawl: over their left shoulder, across to the right hip, then down to a curved fringed edge
        if shawl is not None and not both:
            if part == "Torso":
                lo, hi = 2.44 + .40 * (1 - X), 3.12 + 1.12 * (1 - X)
                put((H > lo) & (H < hi), cloth(shawl, 1.0, 7)), put((H > lo) & (H < lo + .10), strim), put((H < hi) & (H > hi - .10), strim)
                tassels(lo, .17, strim)
            if part == "Left Arm":
                put(H > sleeve - .10, cloth(shawl)), put((H > sleeve - .10) & (H < sleeve + .02), strim), tassels(sleeve - .10 + 0 * H, .13, strim)
            if leg:
                e = .74 + 1.24 * np.clip((X + .75) / 1.6, 0, 1) ** 1.5
                put(H > e, cloth(shawl, 1.0, 7)), put((H > e) & (H < e + .09), strim), tassels(e, .15, strim)
        if both:                                                   # a shawl around both shoulders (women, elders)
            if part == "Torso":
                e = np.where(D > 0, 2.75 + 1.05 * np.abs(X) ** .8 * 0 + 1.15 * (1 - np.abs(X)) ** 1.4, 2.62)
                put(H > e, cloth(shawl, 1.0, 7)), put((H > e) & (H < e + .09), strim), tassels(e + 0 * H, .14, strim)
            if arm:
                put(H > 2.86, cloth(shawl)), put((H > 2.86) & (H < 2.96), strim), tassels(2.86 + 0 * H, .13, strim)
        # neck, belt
        if part == "Torso":
            d = np.hypot(X, (4.0 - H) * 1.05 + np.where(D > 0, .0, .22))
            front = (D > .2) | top
            if not both:
                put(front & (d < neck + .09) & (D > 0), trim), put(front & (d < neck) & (D > 0), skin)
            if straps:
                put(np.abs(np.abs(X) - .55 * (H - 2.3) / 1.7 - .05) < .085, belt)
            if rope:
                w = np.sin(2 * math.pi * (u * 5.5 + H * 9))
                put((H > 2.16) & (H < 2.36), belt * (1 + .22 * w)[..., None])
                for q, l in ((-.10, 2.0), (.10, 2.0)):
                    put((D > .4) & (np.abs(X - .32 - q * (2.4 - H) * 2) < .055) & (H < 2.2) & (H > l), belt * .9)
                put((D > .4) & (np.hypot(X - .32, H - 2.26) < .15), belt * 1.1), put((D > .4) & (np.abs(np.hypot(X - .32, H - 2.26) - .15) < .018), belt * .6)
            else:
                put((H > 2.0) & (H < 2.34), belt * (1 + .06 * np.sin(40 * H))[..., None])
                put((np.abs(H - 2.31) < .035) | ((np.abs(H - 2.04) < .035)), belt2)
                put((H > 2.10) & (H < 2.25) & ((u / .22) % 1 < .5), belt2 * .9)
        if leg and rope:
            for q in (-.10, .10):
                put((D > .4) & (np.abs(X - .32 - q * (2.4 - H) * 2) < .055) & (H > 1.55), belt * .9)
                put((D > .4) & (np.abs(X - .32 - q * 1.75) < .085) & (H > 1.48) & (H < 1.62), belt * .75)
        if bracelet is not None and arm:
            b = rgb(bracelet)
            put((H > 2.24) & (H < 2.40), b), put(np.abs(np.abs(H - 2.32) - .07) < .014, b * .6)
            put((D > .4) & (np.hypot(x, H - 2.32) < .13), b * 1.12), put((D > .4) & (np.abs(np.hypot(x, H - 2.32) - .085) < .016), b * .6)
        # soft shading where things meet
        if part == "Torso":
            c[...] *= (1 - .10 * step(H, 2.6, 2.0))[..., None]
        if leg:
            c[...] *= (1 - .14 * np.exp(-(2.0 - H) / .12))[..., None]
        return c
    return fn


HAIR = dict(hair="#1d1512", hair2="#2b201a")
DARK = dict(hair="#120e0d", hair2="#201917")
BROWN = dict(hair="#2e1f17", hair2="#3d2a1f")
GREY = dict(hair="#5b524c", hair2="#6f6560")
S = ["#d2a175", "#bf8b61", "#dcae86", "#ab7853", "#c9976b", "#b7845c"]


def cap_round(m, c, band, h=.62, r=.70, lean=(0, 0), sq=4.2, flop=0.0):
    m.lathe([(r - .06, .38), (r, .40), (r + .01, .46), (r + flop, .46 + h * .35), (r + flop - .03, .46 + h * .62), (r * .66, .46 + h * .92), (r * .3, .46 + h), (0, .46 + h * 1.01)], c, sq, lean=lean)
    m.lathe([(r + .01, .37), (r + .045, .39), (r + .045, .53), (r + .01, .55)], band, sq)


def shadrach(m):
    B.hair_back(m), B.beard(m, .20)
    cap_round(m, "cap", "trim", .92, .69)
    m.lathe([(.60, .98), (.63, 1.0), (.58, 1.10), (.55, 1.12)], "trim", 4.2)


def meshach(m):
    B.hair_back(m), B.beard(m, .10, thick=.10)
    cap_round(m, "cap", "trim", .60, .70, sq=3.0, flop=.10)
    m.lathe([(.36, 1.02), (.38, 1.05), (.30, 1.10), (0, 1.12)], "trim", 3.0)


def abednego(m):
    B.hair_back(m, low=-.36), B.beard(m, .05, thick=.05)
    cap_round(m, "cap", "trim", .36, .68, sq=4.6)
    m.ball((0, .86, 0), .10, "trim")
    for i in range(5):
        m.ball((.05 + .09 * i, .90 - .012 * i * i, .03 * i), .045, "trim", 8, 5)
    m.ball((.46, .66, .13), .085, "trim")


def king(m):
    B.hair_back(m, low=-.52), B.beard(m, .62, rows=5, thick=.12, wide=.42)
    m.lathe([(.65, .36), (.72, .38), (.72, .60), (.70, .62)], "gold", 4.4)
    m.lathe([(.70, .58), (.67, .75), (.58, 1.10), (.44, 1.45), (.27, 1.75), (.16, 1.90), (.13, 1.98), (.17, 2.05), (.12, 2.15), (0, 2.18)], lambda i, j: "gold" if i >= 6 else "cap", 3.4)
    m.lathe([(.60, 1.02), (.625, 1.03), (.58, 1.16), (.555, 1.17)], "gold", 3.4)
    for i in range(12):
        x, z = B.on_head(2 * math.pi * i / 12, .735, 4.4)
        m.ball((x, .49, z), .065, "cap" if i % 2 else "white", 10, 6)
    for s in (-1, 1):                                              # ribbons down the back of the cap
        for z, f in ((.755, 1), (.735, -1)):                       # an outside and an inside, with a little thickness
            P = np.array([[[s * .16 - .09, .5 - .16 * i, z], [s * .16 + .09, .5 - .16 * i, z]] for i in range(7)])
            m.grid(P, lambda i, j: "gold" if i > 4 else "ribbon", N=np.broadcast_to(np.array([0., 0., f]), P.shape))


def king_bare(m):
    """The king without his cap (he holds it at the end)."""
    B.curly(m, 12, .12, n=300), B.hair_back(m, low=-.52), B.beard(m, .62, rows=5, thick=.12, wide=.42)


def herald(m):
    B.hair_back(m), B.beard(m, .30, thick=.06, wide=.30)
    m.lathe([(.65, .37), (.71, .39), (.70, .60), (.76, 1.02), (.74, 1.06), (0, 1.02)], "cap", 4.4)
    m.lathe([(.72, .38), (.75, .39), (.74, .55), (.71, .56)], "trim", 4.4)


def official(m):
    B.hair_back(m)
    m.lathe([(.65, .37), (.69, .39), (.695, .80), (.66, .98), (.52, 1.10), (.28, 1.16), (0, 1.17)], "cap", 4.0)
    m.lathe([(.69, .56), (.712, .57), (.712, .66), (.69, .67)], "trim", 4.0), m.lathe([(.69, .37), (.71, .38), (.71, .43), (.69, .44)], "trim", 4.0)


def guard(m):
    B.hair_back(m, low=-.38, curls=False), B.beard(m, .16)
    m.lathe([(.66, .34), (.735, .36), (.735, .46), (.71, .48), (.68, .70), (.55, 1.02), (.34, 1.30), (.14, 1.52), (.05, 1.68), (0, 1.72)], lambda i, j: "bronze2" if i < 3 else "bronze", 3.6)


def kid(m):
    B.curly(m, 4, .135)


def soup(m):
    B.curly(m, 9, .10, n=300), B.beard(m, .08, thick=.12)


P = lambda hair=HAIR, **k: dict(hair, **k)
CAST = {
    "ei_shadrach": (lambda: outfit("#2a62c4", "#f0d48a", S[0], shawl="#102a5e", belt="#e7dcc0", belt2="#b8892f"), S[0], P(cap="#2458b4", trim="#f0d48a"), shadrach, "neutral", 1.12),
    "ei_meshach": (lambda: outfit("#84923f", "#f3e3b0", S[1], shawl="#434d1c", belt="#c98b3a", belt2="#5b3a1a", motif="zigzag"), S[1], P(BROWN, cap="#7c8a3b", trim="#f3e3b0"), meshach, "happy", 1.06),
    "ei_abednego": (lambda: outfit("#c74a35", "#f7d9a0", S[2], shawl="#74201a", belt="#f0dfc0", belt2="#a5642a", motif="blocks"), S[2], P(DARK, cap="#bf4531", trim="#f7d9a0"), abednego, "worriedsoft", 1.0),
    "ei_kid": (lambda: outfit("#efe3c6", "#5fb0de", S[4], belt="#b98a4e", hem=.86, sleeve=2.78, rope=True, neck=.44, motif="none"), S[4], P(DARK), kid, "neutral", .80),
    "ei_king": (lambda: outfit("#4a1f72", "#f2b92e", S[5], shawl="#8648bf", belt="#f2b92e", belt2="#7d4d10", tiers=4, bracelet="#f7c640"), S[5], P(DARK, cap="#5b2a86", ribbon="#8648bf", gold="#f2b92e", white="#fff3d6"), king, "smug", 1.22),
    "ei_king2": (lambda: outfit("#4a1f72", "#f2b92e", S[5], shawl="#8648bf", belt="#f2b92e", belt2="#7d4d10", tiers=4, bracelet="#f7c640"), S[5], P(DARK), king_bare, "neutral", 1.22),
    "ei_herald": (lambda: outfit("#a4522a", "#ecd2a0", S[3], shawl="#7a3a1d", belt="#ddc79a", belt2="#6b3a1c", bracelet="#c98f3a", motif="zigzag"), S[3], P(HAIR, cap="#a4522a", trim="#ecd2a0"), herald, "neutral", 1.10),
    "ei_official": (lambda: outfit("#cdb083", "#8a5a30", S[2], shawl="#a98a5c", belt="#8a5a30", belt2="#ecd9ae", motif="blocks"), S[2], P(BROWN, cap="#cdb083", trim="#8a5a30"), official, "neutral", 1.0),
    "ei_guard": (lambda: outfit("#7b5534", "#c98f3a", S[1], belt="#4d3018", belt2="#c98f3a", hem=.86, straps=True, bracelet="#b9822f", motif="blocks"), S[1], P(HAIR, bronze="#c08a3c", bronze2="#8f6226"), guard, "neutral", 1.12),
    "ei_soup": (lambda: outfit("#c9932f", "#6b3d1c", S[4], belt="#6b3d1c", belt2="#efd79a", motif="zigzag"), S[4], P(BROWN), soup, "happy", 1.04),
}

# the crowd: the same few robe shapes in many colours, with different hair, caps and shawls
C1 = [("#8c6239", "#e8cfa0"), ("#5f7a6b", "#e9dcb4"), ("#b07a4a", "#5a3720"), ("#7d4a3c", "#e7c48f"), ("#c7ad7c", "#7b4f2a"), ("#6d6a8a", "#e6d5a8"), ("#94793a", "#f0e0b0"), ("#4f6b7d", "#e4cf9c"),
      ("#a65f45", "#f0d9ad"), ("#7f8a5c", "#efe2b8"), ("#b89567", "#6d3f26"), ("#875a6b", "#ecd3a8")]


def man(hat, blen):
    def f(m):
        if hat == "cap":
            B.hair_back(m), cap_round(m, "cap", "trim", .42, .69)
        elif hat == "tall":
            B.hair_back(m), cap_round(m, "cap", "trim", .74, .68)
        elif hat == "wrap":                                        # a cloth band around the hair
            B.curly(m, 3, .11, n=260), m.lathe([(.70, .33), (.735, .35), (.735, .46), (.70, .48)], "trim", 4.4)
        else:
            B.curly(m, 6, .12)
        if blen:
            B.beard(m, blen, thick=.07)
    return f


def woman(shawl):
    def f(m):
        B.long_hair(m)
        if shawl:
            B.head_shawl(m, "cap", "trim")
        else:
            m.lathe([(.675, .30), (.705, .32), (.705, .40), (.675, .42)], "trim", 4.6)
    return f


def crowd():
    rows = [("m", "cap", .12, 1.1), ("w", True, 0, 1.0), ("m", "curly", .2, 1.05), ("c", "curly", 0, .74), ("w", False, 0, 1.02), ("m", "wrap", .08, 1.12), ("w", True, 0, .98), ("m", "tall", .26, 1.08),
            ("g", False, 0, .72), ("m", "curly", 0, 1.0), ("w", True, 0, 1.03), ("m", "cap", .34, 1.0)]
    hairs = [HAIR, DARK, BROWN, HAIR, DARK, BROWN, GREY, HAIR, BROWN, DARK, HAIR, GREY]
    for i, (k, a, b, size) in enumerate(rows):
        (c, t), (c2, t2) = C1[i], C1[(i * 5 + 3) % 12]
        sk, mo = S[(i * 5 + 1) % 6], ("zigzag", "blocks", "rosette", "none")[i % 4]
        belt, belt2 = ("#7a4a26", "#e6cf98") if i % 2 else ("#e0cda0", "#7a4a26")
        kw = dict(belt=belt, belt2=belt2, motif=mo)
        if k == "m" and i % 3 != 2:
            kw.update(shawl=c2, shawl_trim=t2)
        if k in "wg":
            kw.update(shawl=c2, shawl_trim=t2, both=(k == "w"), sleeve=2.6)
            if k == "g":
                kw.pop("shawl"), kw.pop("shawl_trim")
        if k == "c":
            kw.update(hem=.8, rope=True, belt="#a37a45")
        head = man(a, b) if k in "mc" else woman(a)
        CAST["ei_c%02d" % (i + 1)] = ((lambda c=c, t=t, sk=sk, kw=kw: outfit(c, t, sk, **kw)), sk, P(hairs[i], cap=c2 if k == "w" else c, trim=t2 if k == "w" else t), head, "neutral" if i % 2 else "happy", size)


crowd()
SIZE = {k: v[5] for k, v in CAST.items()}


def make(n):
    fn, skin, pal, head, face, _ = CAST[n]
    return B.person(n, fn(), skin, pal, head, face)


if __name__ == "__main__":
    want = sys.argv[1:] or list(CAST)
    want = [w if w.startswith("ei_") else "ei_" + w for w in want]
    with ProcessPoolExecutor(4) as ex:
        print("made", *ex.map(make, want))
