"""ei_plain: the whole outdoor world of Even If in one place. Screen left is +x; the usual camera is on the +y side.
Statue (0,-76) on a brick base 6 high, stairs y -48.5..-60.5 (x +-7). King's platform (-30,-52): floor 4 high, x -42..-18, y -60..-44, stairs in front
y -36..-44 (x -34..-26), throne step 5 high at y -50.5 and back, throne at (-30,-56). Furnace (40,-46): its door is at y -34, x 35..45.
The Kid's stone (13,-40) is .8 high. Crowd stands at y > -28, looking toward -y. The city is at y +150."""
import math
import random

import bpy
import numpy as np

import sets as S
from sets import Batch, mat

BRICK = ("#c98f5c", "#bf8350", "#d49c68", "#c4895a")
DARK = ("#a9643c", "#9c5a35", "#b57044")
BLUE, BLUE2, GOLD, CREAM = "#1f57a6", "#2c6cc0", "#e9b23c", "#f1dfb4"


def smooth_mesh(name, V, F, m, sub=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    ob = S._link(bpy.data.objects.new(name, me))
    if sub:
        md = ob.modifiers.new("s", "SUBSURF")
        md.levels = md.render_levels = sub
    return ob


def loft(name, rings, m, n=64, sq=3.2, at=(0, 0, 0), pleat=None):
    """rings: (z, rx, ry[, dy]); squarish ovals stacked up and joined, closed at both ends."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    r = (np.abs(c) ** sq + np.abs(s) ** sq) ** (-1 / sq)
    V, F = [], []
    for q in rings:
        k = 1 + (pleat(q[0]) * np.cos(18 * a) if pleat else 0)
        dy = q[3] if len(q) > 3 else 0
        V += [(at[0] + q[1] * r[i] * c[i] * (k[i] if pleat else 1), at[1] + dy + q[2] * r[i] * s[i] * (k[i] if pleat else 1), at[2] + q[0]) for i in range(n)]
    for j in range(len(rings) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n - 1, -1, -1)), tuple((len(rings) - 1) * n + i for i in range(n))]
    return smooth_mesh(name, V, F, m)


def tube(name, P, R, m, n=20):
    P = [np.array(p, float) for p in P]
    V, F = [], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        r = R[i] if isinstance(R, (list, tuple)) else R
        V += [p + r * (math.cos(a) * u + math.sin(a) * w) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for j in range(len(P) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n - 1, -1, -1)), tuple((len(P) - 1) * n + i for i in range(n))]
    return smooth_mesh(name, V, F, m)


def ball(name, c, r, m, sc=(1, 1, 1)):
    n, k = 20, 12
    V = [(c[0] + r * sc[0] * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), c[1] + r * sc[1] * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n), c[2] - r * sc[2] * math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
    return smooth_mesh(name, V, F, m)


def bricks(B, x0, x1, y, z0, z1, ms, rng, bw=2.3, bh=.75, depth=.5, hole=None, axis="x", out=1):
    """A wall face of single bricks. axis x: runs along x at y, facing out (+-1) in y; axis y: runs along y (x0..x1 are y values) at x = y."""
    rows = max(1, int(round((z1 - z0) / bh)))
    bh = (z1 - z0) / rows
    for k in range(rows):
        z, u = z0 + bh * (k + .5), x0 - (bw / 2 if k % 2 else 0)
        while u < x1 - .05:
            a, b = max(u, x0), min(u + bw, x1)
            u += bw
            for a, b in ([(a, b)] if not hole else hole(a, b, z)):
                if b - a < .12:
                    continue
                w, c = b - a - .07, (a + b) / 2
                d = depth + rng.uniform(-.03, .05)
                B.box((c, y + out * (d / 2 - .25), z) if axis == "x" else (y + out * (d / 2 - .25), c, z), (w, d, bh - .07) if axis == "x" else (d, w, bh - .07), ms[rng.randrange(len(ms))])


def rosette(B, x, y, z, r, mg, mc, axis="y", out=1):
    """A plain eight-petal flower tile, the most common pattern on Babylonian glazed brick."""
    for i in range(8):
        a = math.pi * i / 4
        u, w = r * .62 * math.cos(a), r * .62 * math.sin(a)
        p, sz = ((x + u, y + out * .05, z + w), (r * .42, .12, r * .42)) if axis == "y" else ((x + out * .05, y + u, z + w), (.12, r * .42, r * .42))
        B.box(p, sz, mc)
    B.box((x, y + out * .06, z) if axis == "y" else (x + out * .06, y, z), (r * .6, .16, r * .6) if axis == "y" else (.16, r * .6, r * .6), mg)


def trim(B, x0, x1, y, z, h, M, axis="x", out=1, step=None):
    """Blue tile band with gold edges and flower tiles."""
    L, c = x1 - x0, (x0 + x1) / 2
    bx = (lambda u, w, zz, hh, d, m: B.box((u, y + out * d / 2, zz), (w, abs(d) + .3, hh), m)) if axis == "x" else (lambda u, w, zz, hh, d, m: B.box((y + out * d / 2, u, zz), (abs(d) + .3, w, hh), m))
    bx(c, L, z, h, .28, M["blue"])
    for s in (-1, 1):
        bx(c, L + .06, z + s * (h / 2 - .06), .14, .36, M["gold"])
    step = step or h * 1.25
    n = max(1, int(L / step))
    for i in range(n):
        u = x0 + L * (i + .5) / n
        rosette(B, *((u, y + out * .42, z) if axis == "x" else (y + out * .42, u, z)), h * .34, M["gold"], M["cream"], "y" if axis == "x" else "x", out)


def palm(rng, h, lean, M):
    """One date palm as a single mesh with three materials, so it can be used many times."""
    vs, fs, mi = [], [], []

    def box8(P, k):
        o = len(vs)
        vs.extend(P)
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(o + i for i in f)), mi.append(k)
    n = int(h / .9)
    cx = lambda z: lean * (z / h) ** 2 * h * .12
    for i in range(n):                                             # trunk: short rings, a little wider at the top of each
        z, r0, r1 = i * h / n, .62 - .22 * i / n, .74 - .24 * i / n
        o, k = len(vs), 9
        for zz, r in ((z, r0), (z + h / n, r1)):
            vs.extend((cx(zz) + r * math.cos(2 * math.pi * j / k), r * math.sin(2 * math.pi * j / k), zz) for j in range(k))
        for j in range(k):
            fs.append((o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + k + j)), mi.append(0)
        fs.append(tuple(o + k + j for j in range(k))), mi.append(0)
    top = np.array((cx(h), 0, h))
    for i in range(22):                                            # leaves: arching ribs with leaflets on both sides
        a, up, L = 2 * math.pi * i / 22 * 2.38, (1.15, .75, .3, -.1)[i % 4] + rng.uniform(-.1, .1), rng.uniform(6.2, 7.6)
        d, sd = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        P = [top + d * L * u * (1 - .12 * u) + np.array((0, 0, L * (up * u - (.62 + .35 * up) * u * u))) for u in np.linspace(0, 1, 11)]
        for j in range(1, 11):
            p, q = P[j - 1], P[j]
            for s in (-1, 1):
                w = 1.75 * math.sin(math.pi * min(1, .16 + .84 * (j / 11))) ** .7
                t = (q - p) * .52 + (sd * s * w + np.array((0, 0, -.32 * w)))
                o = len(vs)
                vs.extend([p, p + (q - p) * .8, p + (q - p) * .8 + t, p + t * .98]), fs.append((o, o + 1, o + 2, o + 3)), mi.append(1 + (i % 2))
    for i in range(5):                                             # bunches of dates
        a = 2 * math.pi * i / 5 + .3
        for k in range(9):
            c = top + np.array((math.cos(a) * (.95 + .1 * (k % 3)), math.sin(a) * (.95 + .1 * (k % 3)), -.5 - .2 * k)) + np.array([rng.uniform(-.16, .16) for _ in range(3)])
            r = .17
            box8([tuple(c + r * np.array(q)) for q in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))], 3)
    me = bpy.data.meshes.new("palm")
    me.from_pydata([tuple(map(float, v)) for v in vs], [], fs)
    for k in ("trunk", "leaf", "leaf2", "date"):
        me.materials.append(M[k])
    me.polygons.foreach_set("material_index", mi)
    return me


def stairs(B, x0, x1, y0, y1, h, n, M, rng, tr=True):
    """n steps from y0 (front, floor) back to y1 (top, h)."""
    d = (y1 - y0) / n
    for i in range(n):
        z, y = h * (i + 1) / n, y0 + d * i
        w = 0
        while w < x1 - x0 - .1:
            q = min(2.6 if w or i % 2 else 1.5, x1 - x0 - w)      # joints staggered like real steps
            B.box((x0 + w + q / 2, (y + y1) / 2, z - h / n / 2), (q - .014, abs(y1 - y), h / n - .012), M["step"][rng.randrange(3)])
            w += q
    if tr:
        for x in (x0 - .7, x1 + .7):                               # low side walls going up in blocks
            for i in range(0, n, 2):
                z, y = h * (i + 2) / n + .55, y0 + d * i
                B.box((x, y + d, z / 2), (1.3, abs(2 * d) + .02, z), M["brick"][i // 2 % 3])
                B.box((x, y + d, z + .1), (1.5, abs(2 * d) + .02, .22), M["blue"])


def platform(B, x0, x1, y0, y1, z0, z1, M, rng, band=1.0):
    """A brick block with a tile band around the top; y1 is the front (+y)."""
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - .02), (x1 - x0, y1 - y0, z1 - z0), M["mortar"])
    t = z1 - band - .1
    bricks(B, x0, x1, y1, z0, t, M["brick"], rng), bricks(B, x0, x1, y0, z0, t, M["brick"], rng, out=-1)
    bricks(B, y0, y1, x0, z0, t, M["brick"], rng, axis="y", out=-1), bricks(B, y0, y1, x1, z0, t, M["brick"], rng, axis="y")
    trim(B, x0 - .05, x1 + .05, y1, z1 - band / 2 - .1, band, M), trim(B, x0 - .05, x1 + .05, y0, z1 - band / 2 - .1, band, M, out=-1)
    trim(B, y0, y1, x0, z1 - band / 2 - .1, band, M, axis="y", out=-1), trim(B, y0, y1, x1, z1 - band / 2 - .1, band, M, axis="y")
    tx, ty = max(1, round((x1 - x0) / 3)), max(1, round((y1 - y0) / 3))
    for i in range(tx):                                            # floor slabs on top
        for j in range(ty):
            w, d = (x1 - x0 + .7) / tx, (y1 - y0 + .7) / ty
            B.box((x0 - .35 + w * (i + .5), y0 - .35 + d * (j + .5), z1 - .06), (w - .05, d - .05, .14), M["slab"][rng.randrange(3)])


def statue(M):
    g, g2 = M["statue"], M["statue2"]
    at = (0, -76, 6)
    pl = lambda z: .028 * max(0, min(1, (34 - z) / 6))
    loft("robe", [(0, 7.4, 5.8), (.5, 7.7, 6.0), (1.2, 7.6, 5.9), (6, 7.1, 5.5), (16, 6.4, 4.9), (28, 5.7, 4.3), (35, 5.3, 3.9), (37, 5.3, 3.9), (42, 5.9, 4.1), (49, 6.7, 4.3), (53.5, 7.0, 4.2), (55.6, 6.4, 3.8), (57, 4.6, 3.2), (57.8, 2.7, 2.6), (60, 2.5, 2.5)], g, n=108, at=at, pleat=pl)
    for z, h, k in ((2.4, 1.0, 1.035), (4.2, .5, 1.03)):           # two plain bands near the hem, a belt, a collar
        loft("band", [(z, 7.5 * k, 5.85 * k), (z + .1, 7.62 * k, 5.95 * k), (z + h, 7.5 * k, 5.85 * k), (z + h + .1, 7.3 * k, 5.7 * k)], g2, at=at)
    loft("belt", [(34.6, 5.3, 3.9), (34.8, 5.75, 4.3), (37.2, 5.75, 4.3), (37.4, 5.3, 3.9)], g2, at=at)
    loft("collar", [(55.1, 6.6, 3.9), (55.4, 6.9, 4.2), (56.6, 5.6, 3.9), (57.6, 3.0, 2.9)], g2, at=at)
    X = lambda x, y, z: (x, at[1] + y, at[2] + z)
    for s in (-1, 1):
        tube("arm", [X(s * 6.3, 0, 54.2), X(s * 7.5, .1, 51.5), X(s * 8.1, .5, 46), X(s * 8.2, 1.4, 41), X(s * 7.4, 3.0, 38.9), X(s * 5.2, 4.9, 39.6), X(s * 2.8, 5.7, 41.0)], [1.5, 2.2, 2.3, 2.2, 2.2, 1.9, 1.7], g)
        tube("cuff", [X(s * 3.5, 5.45, 40.5), X(s * 2.5, 5.8, 41.2)], [1.95, 1.9], g2)
        ball("hand", X(s * 1.25, 6.0, 41.7), 1.5, g, (1.15, .8, .95))
        loft("foot", [(0, 2.9, 4.6), (.4, 3.1, 4.8), (1.7, 3.0, 4.6), (2.8, 2.4, 3.9), (3.4, 1.6, 3.0)], g, at=(s * 3.9, at[1] + 4.2, at[2]))
        for i in range(5):                                         # toes: big, round and very polished
            r = (1.35, .86, .78, .70, .62)[i]
            ball("toe", (s * (1.95 + (0, 1.62, 2.78, 3.80, 4.62)[i]), at[1] + 9.0 - .24 * i * i ** .3, at[2] + r * .92), r, g, (1, 1.35, 1))
            ball("nail", (s * (1.95 + (0, 1.62, 2.78, 3.80, 4.62)[i]), at[1] + 9.0 - .24 * i * i ** .3 + r * .88, at[2] + r * 1.3), r * .5, g2, (1, .75, .75))
    hz = 59.0
    loft("head", [(hz, 2.9, 2.9), (hz + .5, 3.7, 3.7), (hz + 1.6, 4.1, 4.1), (hz + 8, 4.1, 4.1), (hz + 9.4, 3.7, 3.7), (hz + 9.9, 2.6, 2.6)], g, at=at, sq=4.4)
    loft("cap", [(hz + 7.6, 4.2, 4.2), (hz + 7.8, 4.55, 4.55), (hz + 9.2, 4.55, 4.55), (hz + 9.3, 4.2, 4.2), (hz + 12.4, 4.0, 4.0), (hz + 13.6, 3.3, 3.3), (hz + 14, 1.8, 1.8)], g2, at=at, sq=4.0)
    for s in (-1, 1):                                              # a plain, sleepy carved face
        tube("eye", [X(s * (1.75 + .85 * math.cos(a)), 4.12, hz + 5.0 - .42 * math.sin(a)) for a in np.linspace(.15, math.pi - .15, 9)], .17, g2, 8)
        ball("ear", X(s * 4.2, 0, hz + 4.6), .95, g, (.5, .8, 1.25))
    loft("nose", [(hz + 3.3, .55, .5), (hz + 3.6, .62, .75), (hz + 5.6, .30, .25)], g, at=(0, at[1] + 4.1, at[2]))
    tube("mouth", [X(-1.0, 4.16, hz + 2.2), X(0, 4.2, hz + 2.25), X(1.0, 4.16, hz + 2.2)], .15, g2, 8)


def throne(B, M, x, y, z):
    B.box((x, y, z + .3), (4.6, 3.6, .6), M["blue"])
    B.box((x, y + 1.82, z + .3), (4.7, .1, .16), M["gold"])
    B.box((x, y + .1, z + .62), (3.7, 3.3, .14), M["purple"])
    B.box((x, y - 1.7, z + 4.2), (4.6, .7, 8.4), M["blue"])
    B.box((x, y - 1.3, z + 3.6), (3.5, .2, 5.6), M["purple"])
    B.box((x, y - 1.7, z + 8.55), (5.2, .95, .5), M["gold"])
    for i in (-1, 0, 1):
        B.box((x + i * 1.6, y - 1.7, z + 9.1), (.8, .7, .8), M["gold"])
    for s in (-1, 1):
        B.box((x + s * 2.25, y - 1.32, z + 4.2), (.35, .3, 8.4), M["gold"])
        B.box((x + s * 2.35, y + .1, z + 1.45), (.75, 3.4, 1.7), M["blue"])
        B.box((x + s * 2.35, y + .15, z + 2.38), (.95, 3.7, .24), M["gold"])
        rosette(B, x + s * 2.35, y + 1.82, z + 1.4, .55, M["gold"], M["cream"])
    rosette(B, x, y - 1.28, z + 7.4, .8, M["gold"], M["cream"])


def glow_wall():
    """The back of the furnace: golden near the floor, deep orange-red higher up, with soft brick lines."""
    m = S.emit_mat("ep_back", "#ff9a3a", 1.0)
    N, L = m.node_tree.nodes, m.node_tree.links
    em = next(n for n in N if n.type == "EMISSION")
    g, sep, mp, rp = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeValToRGB")
    mp.inputs[1].default_value, mp.inputs[2].default_value = 0, 12
    e = rp.color_ramp.elements
    e[0].color, e[1].color = S.hexcol("#ffb23e"), S.hexcol("#9c3a14")
    k = e.new(.42)
    k.color = S.hexcol("#e4701f")
    L.new(g.outputs["Position"], sep.inputs[0]), L.new(sep.outputs[2], mp.inputs[0]), L.new(mp.outputs[0], rp.inputs[0])
    br, cb = N.new("ShaderNodeTexBrick"), N.new("ShaderNodeCombineXYZ")
    L.new(sep.outputs[0], cb.inputs[0]), L.new(sep.outputs[2], cb.inputs[1]), L.new(cb.outputs[0], br.inputs[0])
    br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Mortar Smooth"].default_value = .45, .025, .6
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (1, 1, 1, 1), (.88, .86, .84, 1), (.66, .6, .56, 1)
    mx = N.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1
    L.new(rp.outputs[0], mx.inputs[6]), L.new(br.outputs[0], mx.inputs[7]), L.new(mx.outputs[2], em.inputs[0])
    return m


def furnace(B, M, rng, x, y):
    """Front face at y; a big stepped brick oven with an arched door 10 wide and 11.5 high, and a glowing chimney."""
    HW, SP = 5.0, 6.5                                              # half width of the door, height where the arch starts
    top = lambda u: SP + math.sqrt(max(0, HW * HW - u * u))

    def hole(a, b, z):
        if z > SP + HW + .3:
            return [(a, b)]
        w = HW + .9 if z < SP else math.sqrt(max(0, (HW + .9) ** 2 - (z - SP) ** 2))
        l, r = x - w, x + w
        return [(a, min(b, l)), (max(a, r), b)]
    tiers = [(17.0, 0, 6.5), (15.8, 6.5, 13), (14.2, 13, 18), (11.5, 18, 22), (8.5, 22, 25.5)]
    for i, (hw, z0, z1) in enumerate(tiers):
        yf = y - .8 * i * (i > 1) * .9
        bricks(B, x - hw, x + hw, yf, z0, z1, M["dbrick"], rng, 2.5, .93, .9, hole)
        for s in (-1, 1):
            bricks(B, y - 24, yf, x + s * hw, z0, z1, M["dbrick"], rng, 2.5, .93, .9, axis="y", out=s)
            B.box((x + s * (hw - .8), (yf + y - 24) / 2 - .4, (z0 + z1) / 2), (1.4, 23 - (y - yf), z1 - z0), M["dmortar"])
        if z0 >= SP + HW:
            B.box((x, yf - 1.0, (z0 + z1) / 2), (2 * hw - .4, 1.3, z1 - z0), M["dmortar"])
        else:                                                      # behind the bricks, around the door
            for s in (-1, 1):
                B.box((x + s * (hw + HW + .8) / 2, yf - .9, (z0 + z1) / 2), (hw - HW - .8, 1.3, z1 - z0), M["dmortar"])
        if z1 > 13:
            B.box((x, y - 12.6, z1 - .1), (2 * hw + .5, 23.6, .3), M["dmortar"])
    for i in range(24):                                            # fill above the arch
        u = -HW - .9 + (i + .5) * (2 * HW + 1.8) / 24
        w = (2 * HW + 1.8) / 24
        z = top(max(-HW, min(HW, u)))
        B.box((x + u, y - .9, (z + 13) / 2), (w + .01, 1.3, 13 - z), M["dmortar"])
    N = 17                                                         # the arch: blue and gold tiles
    for i in range(N):
        a = math.pi * (i + .5) / N
        c = (x + (HW + .75) * math.cos(a), y + .35, SP + (HW + .75) * math.sin(a))
        ob = S.box("arch", c, (1.5, 1.0, 1.08), M["blue"] if i % 2 else M["gold"], bevel=.06)
        ob.rotation_euler = (0, -a, 0)
    for s in (-1, 1):
        for k in range(6):
            B.box((x + s * (HW + .75), y + .35, .55 + k * 1.08), (1.5, 1.0, 1.02), M["gold"] if k % 2 else M["blue"])
        for zz, hw in ((0, 17.0), (0, 11.0)):                       # buttresses
            B.box((x + s * (hw - .9), y + .7, 6.2), (2.2, 2.2, 12.4), M["dbrick"][0]), B.box((x + s * (hw - .9), y + .7, 12.7), (2.7, 2.7, .7), M["blue"]), B.box((x + s * (hw - .9), y + .7, 13.15), (2.3, 2.3, .3), M["gold"])
    trim(B, x - 15.9, x + 15.9, y - .5, 14.2, 1.7, M)
    trim(B, x - 11.6, x + 11.6, y - 2.2, 21.0, 1.3, M)
    # inside: a deep warm room that can be seen through the door
    for s in (-1, 1):
        B.box((x + s * 7.2, y - 12, 7), (.6, 21, 14), M["inside"])
    B.box((x, y - 12, 13.8), (15, 21, .5), M["inside"]), B.box((x, y - 12, .04), (15, 23, .12), M["infloor"])
    B.box((x, y - 21.8, 7), (15, .5, 14), M["back"])
    B.cone((x, y - 12, 25.5), 5.5, 4.2, 5.5, M["dbrick"][1], 20), B.cone((x, y - 12, 30.6), 4.9, 4.9, .8, M["blue"], 20), B.cone((x, y - 12, 31.35), 3.7, 3.7, .1, M["glow"], 20)
    for i in range(3):                                             # a broad low ramp to the door
        B.box((x, y + 1.6 + i * .9, .12 - .035 * i), (13 + i * 1.6, 1.0 + 3.0 - i, .06), M["slab"][i])


def crenels(B, x0, x1, y, z, w, d, h, m):
    n = int((x1 - x0) / (2 * w))
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        B.box((x, y, z + h * .35), (w, d, h * .7), m), B.box((x, y, z + h * .85), (w * .5, d, h * .3), m)


def city(B, M, rng):
    y = 150
    B.box((0, y + 6, 11), (520, 10, 22), M["far"][0]), B.box((0, y + .8, 17.8), (520, .8, 2.2), M["blue"])
    crenels(B, -260, 260, y + 2, 22, 3.6, 3, 4, M["far"][1])
    for x in range(-240, 241, 40):
        if abs(x) < 30:
            continue
        B.box((x, y, 14), (13, 14, 28), M["far"][1]), B.box((x, y - 7.2, 22.6), (13.2, .6, 2.4), M["blue"])
        crenels(B, x - 6.5, x + 6.5, y - 5, 28, 2.6, 3, 4, M["far"][2])
    # the blue gate
    for s in (-1, 1):
        B.box((s * 15, y - 5, 19), (15, 18, 38), M["blue"]), crenels(B, s * 15 - 7.5, s * 15 + 7.5, y - 12, 38, 3, 3, 4.5, M["blue2"])
        for k in range(4):
            for i in range(3):
                rosette(B, s * 15 + (i - 1) * 4.4, y - 14.3, 7 + k * 8, 1.7, M["gold"], M["cream"], out=-1)
        for zz in (3.2, 34.8):
            B.box((s * 15, y - 14.2, zz), (15.2, .5, 1.1), M["gold"])
    B.box((0, y, 24), (16, 12, 20), M["blue"]), B.box((0, y - 6.3, 15), (15.4, .5, .9), M["gold"]), B.box((0, y - 6.1, 7), (12, .4, 14), M["shade"])
    crenels(B, -8, 8, y - 5, 34, 2.6, 3, 4, M["blue2"])
    for x, h, s in ((95, 6, 1.0), (-120, 5, .8)):                  # stepped towers inside the city
        for k in range(h):
            w = (62 - k * 9.5) * s
            B.box((x, y + 70, (k + .5) * 12 * s), (w, w, 12 * s), M["far"][k % 3])
            B.box((x, y + 70 - w / 2, (k + 1) * 12 * s - 1), (w + .4, .8, 1.8 * s), M["blue"] if k % 2 else M["far"][2])
    for i in range(46):                                            # houses
        x = rng.uniform(-230, 230)
        w, h = rng.uniform(12, 24), rng.uniform(24, 36)
        B.box((x, y + rng.uniform(20, 55), h / 2), (w, w, h), M["far"][rng.randrange(3)])


def build(rng, lk):
    rng = random.Random(4)
    M = dict(brick=[mat("ep_b%d" % i, c, .95) for i, c in enumerate(BRICK)], dbrick=[mat("ep_d%d" % i, c, .95) for i, c in enumerate(DARK)], mortar=mat("ep_mortar", "#94643f", 1.0), dmortar=mat("ep_dmortar", "#74421f", 1.0),
             blue=mat("ep_blue", BLUE, .35), blue2=mat("ep_blue2", BLUE2, .4), gold=mat("ep_gold", GOLD, .4), cream=mat("ep_cream", CREAM, .5), purple=mat("ep_purple", "#6a2f9c", .85),
             step=[mat("ep_s%d" % i, c, .9) for i, c in enumerate(("#e7cd9d", "#ddc08c", "#edd6aa"))], slab=[mat("ep_f%d" % i, c, .9) for i, c in enumerate(("#e2c896", "#dbbf8b", "#e8d1a2"))],
             far=[mat("ep_far%d" % i, c, .95) for i, c in enumerate(("#d2a06c", "#dcae7c", "#c8955f"))], shade=mat("ep_shade", "#4a3120", 1.0),
             inside=mat("ep_in", "#a34d24", .95, .16), infloor=mat("ep_inf", "#a85a2c", .9, .12), glow=S.emit_mat("ep_glow", "#ffb347", 1.5), back=glow_wall(),
             trunk=mat("ep_trunk", "#8a6238", .95), leaf=mat("ep_leaf", "#5f8f34", .8), leaf2=mat("ep_leaf2", "#4a7a2c", .8), date=mat("ep_date", "#b5601f", .6))
    for n, c, me, ro in (("statue", "#ffc23a", .75, .22), ("statue2", "#ffb01f", .75, .28)):
        m = mat("ep_" + n, c, ro, spec=.6)
        m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = me
        M[n] = m
    w = bpy.context.scene.world.node_tree                          # shiny things mirror a warm bright sky, not the violet fill light
    lp = next(n for n in w.nodes if n.type == "LIGHT_PATH")
    mix = next(n for n in w.nodes if n.type == "MIX_SHADER")
    N, L = w.nodes.new, w.links.new
    tc, sp, rp, bg, m2 = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeMixShader")
    L(tc.outputs["Generated"], sp.inputs[0]), L(sp.outputs["Z"], rp.inputs[0]), L(rp.outputs[0], bg.inputs[0])
    rp.color_ramp.elements.new(.12), rp.color_ramp.elements.new(.4)
    for e, (p, c) in zip(rp.color_ramp.elements, ((0, "#e8c48e"), (.12, "#fff3dc"), (.4, "#ffe6bf"), (1, "#d9c6b4"))):
        e.position, e.color = p, S.hexcol(c)
    old = mix.inputs[1].links[0].from_socket
    L(lp.outputs["Is Glossy Ray"], m2.inputs[0]), L(old, m2.inputs[1]), L(bg.outputs[0], m2.inputs[2]), L(m2.outputs[0], mix.inputs[1])

    S.plane("ep_sand", -900, -900, 900, 900, -.05, S._noise_mat("ep_sandm", "#dcb886", "#e6c698", scale=6, rough=.95))
    S.plane("ep_joint", -62, -82, 62, 84, -.012, mat("ep_joint", "#bd9c6a", .95))
    B = Batch("ep_ground")
    for i in range(-20, 21):
        for j in range(-27, 28):
            x, y = i * 3.0 + (1.5 if j % 2 else 0), j * 3.0
            if abs(x) < 60.5:
                B.box((x, y, -.03), (2.93, 2.93, .06), M["slab"][rng.randrange(3)])
    B.build()
    B = Batch("ep_statue")
    platform(B, -17, 17, -91, -57, 0, 3, M, rng), platform(B, -13, 13, -88, -60.5, 3, 6, M, rng)
    stairs(B, -7, 7, -48.5, -60.5, 6, 12, M, rng)
    B.build()
    statue(M)
    B = Batch("ep_king")
    platform(B, -42, -18, -60, -44, 0, 4, M, rng, 1.2)
    stairs(B, -34, -26, -36, -44, 4, 8, M, rng)
    platform(B, -36, -24, -59.5, -50.5, 4, 5, M, rng, .5)
    throne(B, M, -30, -56, 5)
    B.box((-30, -60.6, 10.5), (24, 1.2, 13), M["blue"])            # blue tile wall behind the throne
    for k in range(5):
        for i in range(9):
            if abs(i - 4) > 0 or k > 3:
                rosette(B, -30 + (i - 4) * 2.55, -59.95, 6.4 + k * 2.4, .82, M["gold"], M["cream"])
    for zz in (4.6, 16.6):
        B.box((-30, -59.95, zz), (24.2, .3, .4), M["gold"])
    crenels(B, -42, -18, -60.6, 17, 1.6, 1.4, 1.9, M["blue2"])
    for x in (-41, -19):                                           # posts with a striped sun roof
        B.cone((x, -46, 4), .75, .6, 13, M["cream"], 14), B.box((x, -46, 4.4), (2, 2, .8), M["blue"]), B.box((x, -46, 16.6), (1.9, 1.9, .9), M["gold"])
    R = Batch("ep_roof")                                           # casts no shadow, so faces on the throne stay bright
    for i in range(12):
        R.box((-41 + i * 2, -53, 17.5), (2.0, 16.5, .25), M["purple"] if i % 2 else M["cream"])
        R.box((-41 + i * 2, -44.8, 17.0), (2.0, .2, 1.2), M["purple"] if i % 2 else M["cream"])
        R.box((-41 + i * 2, -44.72, 16.32), (2.0, .22, .2), M["gold"])
    R.build(shadows=False)
    platform(B, 10.6, 15.4, -42.4, -37.6, 0, .8, M, rng, .4)       # the Kid's stone
    B.build()
    B = Batch("ep_furnace")
    furnace(B, M, rng, 40, -34)
    B.build()
    B = Batch("ep_city")
    city(B, M, rng)
    for s in (-1, 1):                                              # low hills far behind the statue
        for i in range(9):
            B.cone((s * (30 + i * 46) + rng.uniform(-14, 14), -330 - rng.uniform(0, 80), -1), rng.uniform(50, 90), rng.uniform(16, 30), rng.uniform(14, 34), M["far"][i % 3], 9, rng.random())
    B.build()
    kinds = [palm(rng, h, l, M) for h, l in ((17, .5), (21, -.4), (14, .9), (24, .3))]
    spots = [(-52, -40), (-58, -22), (-50, -64), (60, -58), (66, -30), (58, -12), (24, -78), (-24, -80), (30, -92), (-34, -92), (-60, 6), (62, 12), (-64, 34), (66, 40), (-58, 62), (60, 66), (14, -98), (-15, -100), (72, -76), (-68, -78), (48, -96), (-50, -104)]
    spots += [(rng.choice((-1, 1)) * rng.uniform(26, 180), rng.uniform(92, 136)) for _ in range(30)] + [(rng.choice((-1, 1)) * rng.uniform(16, 170), rng.uniform(-210, -115)) for _ in range(26)]
    for i, (x, y) in enumerate(spots):
        ob = S._link(bpy.data.objects.new("palm", kinds[i % 4]))
        ob.location, ob.rotation_euler, k = (x, y, -.05), (0, 0, rng.uniform(0, 6.28)), rng.uniform(.88, 1.15)
        ob.scale = (k, k, k)
