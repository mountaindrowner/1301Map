"""Sets for Nope: sea, boat, dock, below deck, fish belly, beach, Nineveh, the hill, and small props."""
from actors import *
import random


def ground(c="#9ccf6a", size=400, z=0., c2=None, parent=None): return mesh([(-size, -size, z), (size, -size, z), (size, size, z), (-size, size, z)], [(0, 1, 2, 3)], mat(c, .95, spec=.05), True, parent)
def cloud(loc, s=1., c="#ffffff", seed=0, parent=None):
    rg = random.Random(seed); g = grp(parent, loc, None, s); m = mat(c, 1., emit=.0, spec=0.); [ball(rg.uniform(.8, 1.35) * (1.3 if i == 2 else 1), m, g, ((i - 2.5) * 1.25, rg.uniform(-.3, .3), rg.uniform(-.1, .5)), seg=20, squash=(1, .8, .72)).__setattr__("visible_shadow", abs(loc[1]) < 60) for i in range(6)]; return g


class Sea:
    """Blocky, faceted water. h(x, y, t) is its height; amp 0 = flat calm, 1 = storm."""
    def __init__(self, amp=.1, size=60, n=84, c=("#1f7fc4", "#46b3e6", "#eafaff"), y0=-60, y1=14, foam=.8, x0=None, x1=None, big=None):
        self.amp, self.big, self.foam = amp, big, foam; x = np.linspace(x0 if x0 is not None else -size, x1 if x1 is not None else size, n); y = y1 + (y0 - y1) * np.linspace(0, 1, n) ** 1.7; self.X, self.Y = np.meshgrid(x, y); self.c = [np.array(lin(q)) for q in c]
        rg = np.random.default_rng(4); self.jx, self.jy, self.jz = rg.uniform(-.35, .35, self.X.shape), rg.uniform(-.3, .3, self.X.shape), rg.uniform(-1, 1, self.X.shape); dx = abs(x[1] - x[0]); self.X = self.X + self.jx * dx; self.sh = Sheet(n + 9, n, mat(rough=.28, vcol=True, spec=.5), False, None, smooth_=False, flip=True, col=True); self.fr = rg.uniform(-1, 1, (3, 9, n))
    def h(self, x, y, t):
        a = self.amp; z = a * (1.15 * np.sin(.33 * x + 1.25 * t) + .8 * np.sin(.42 * y - 1.0 * t + .28 * x + 1) + .42 * np.sin(.85 * x + .5 * y + 2.0 * t)) + .05 * np.sin(1.1 * x + 1.6 * t) * np.cos(.9 * y + 1.1 * t)
        if self.big: z = z + self.big(x, y, t)
        return z
    def show(self, t):
        z = self.h(self.X, self.Y, t); e = z + .10 * (.6 + self.amp) * self.jz; top = self.amp * 1.45 + .10; k = np.clip((e / max(top, .16) + 1) / 2, 0, 1)[..., None]; c = self.c[0] * (1 - k) + self.c[1] * k; f = np.clip((e - top * .80) / (.22 * top + .05), 0, 1)[..., None] * self.foam; c = c * (1 - f) + self.c[2] * f; P = np.stack([self.X, self.Y, e], -1); k = np.arange(1, 10)[:, None]; dz = k * 1.5 + .06 * k ** 3        # the front of the water, going down
        F = np.stack([self.X[0] + self.fr[0] * .35, self.Y[0] + self.fr[1] * .5 + .25 * k, e[0] - dz + self.fr[2] * .5], -1); q = np.clip(1.05 - .085 * k + .22 * self.fr[0], .15, 1.3)[..., None]; self.sh.set(np.concatenate([F[::-1], P]), np.concatenate([(self.c[0] * (.45 + .5 * q) + self.c[1] * .40 * q)[::-1], c]))


def wood(n="wood", c="#a8713f", k=5):
    def f(u, v):
        rg = np.random.default_rng(6); i = np.floor(v * k).astype(int) % k; ton = rg.uniform(.82, 1.1, k)[i]; g = np.sin(u * 40 + 5 * np.sin(v * 60 + i * 3) + i * 9) * .05 + np.sin(v * 420 + 3 * np.sin(u * 12 + i)) * .05; e = np.abs((v * k) % 1 - .5) > .47; b = np.abs((u * 3 + i * .37) % 1 - .5) > .494
        return rgbf(c) * ((ton * (1 + g)) * np.where(e | b, .55, 1))[..., None]
    return paint(n, f, 512, 512)
WD = lambda c="#a8713f", k=5: mat("#ffffff", .75, tex=wood("wood_%s_%d" % (c[1:], k), c, k), spec=.15)


def planks(x0, x1, y0, y1, z, m, parent=None, rep=(2, 2)):
    V = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; return mesh(V, [(0, 1, 2, 3)], m, True, parent, uv=[(0, 0), (rep[0], 0), (rep[0], rep[1]), (0, rep[1])])


class Boat:
    """Wooden sailing boat about 12 long, 5 wide. Its own space: deck at z = 0, bow toward -x (right of the picture)."""
    def __init__(self, sail=True, scale=1.):
        self.root = grp(); self.scale = scale; X = np.linspace(-6.4, 6.4, 29); u = np.abs(X / 6.4); self.b = 2.55 * (1 - u ** 3.2) ** .62 + .06; self.rl = .95 + 1.35 * u ** 2.6; keel = -2.1 + 2.3 * u ** 3.5; a = np.linspace(-1, 1, 17)
        P = lambda k: np.stack([np.repeat(X[:, None], 17, 1), self.b[:, None] * k * np.sign(a) * np.abs(np.sin(a * np.pi / 2)) ** .7, self.rl[:, None] - (self.rl - keel)[:, None] * k * np.cos(a * np.pi / 2) ** .8], -1)
        s = Sheet(29, 17, WD("#9a5f33", 9), False, self.root, uv=(1, 2)); s.set(P(1.)); s = Sheet(29, 17, WD("#b67c49", 9), False, self.root, uv=(1, 2), flip=True); s.set(P(.94))
        for k in (0, -1): tube(P(1.0)[:, k] + [0, 0, .02], .13, mat("#6f4322", .7), self.root, 10)
        q = P(1.02); [tube(q[:, k], .07, mat("#c94f36" if k in (2, 14) else "#7d4c27", .7), self.root, 8) for k in (2, 14)]
        m = 25; xd = np.linspace(-5.6, 5.6, m); bd = np.interp(xd, X, self.b) * .955; s = Sheet(m, 2, WD("#c08a55", 8), False, self.root, uv=(2, 3)); s.set(np.stack([np.stack([xd, -bd, 0 * xd], 1), np.stack([xd, bd, 0 * xd], 1)], 1))
        for e in (-1, 1): tube(bez((e * 6.2, 0, .4), (e * 7.0, 0, 1.6), (e * 6.7, 0, 3.0)), np.linspace(.24, .13, 16), mat("#6f4322", .7), self.root, 12); ball(.24, mat("#e0b050", .4), self.root, (e * 6.7, 0, 3.1), seg=16)
        self.mast = grp(self.root, (-.9, -.9, 0)); self.sail = None
        if sail:
            lathe([(.22, 0), (.20, 4), (.14, 9.2), (.0, 9.3)], mat("#8a5a30", .7), self.mast, 16); tube([(-3.1, .2, 8.2), (3.1, .2, 8.2)], .12, mat("#8a5a30", .7), self.mast, 10)
            def f(u, v): c = rgbf("#efe3c6") * np.ones(u.shape + (1,)); m_ = np.abs((u * 5) % 1 - .5) < .16; c[m_] = rgbf("#c9583f"); return c * (1 + .03 * np.sin(v * 300) + .03 * np.sin(u * 300))[..., None]
            self.sail = Sheet(14, 14, mat("#ffffff", .9, tex=paint("sail", f), spec=.05), False, self.mast); [tube([(k * 3.0, .2, 8.2), (k * 4.2, .8, 1.1)], .035, mat("#d8c49a", .9), self.mast, 6) for k in (-1, 1)]
    def show(self, M, t, wind=.6):
        setm(self.root, np.asarray(M) @ M4(scale=self.scale)); u, v = np.meshgrid(np.linspace(-1, 1, 14), np.linspace(0, 1, 14))
        if self.sail: b = wind * (1.1 + .12 * math.sin(5 * t)) * np.cos(u * np.pi / 2) ** .7 * np.sin(np.pi * np.clip(v * .9 + .05, 0, 1)); self.sail.set(np.stack([u * 2.9 * (1 - .04 * v), .3 + b + .05 * np.sin(8 * v + 9 * t) * wind, 8.1 - 5.0 * v + .35 * v * np.abs(u) ** 2], -1))


def ride(sea, x, y, t, yaw=0., L=4., B_=2., k=.85, up=.55):
    """How a boat sits on the water at (x, y): 4x4."""
    c, s = math.cos(r_(yaw)), math.sin(r_(yaw)); H = lambda a, b: float(sea.h(np.array(x + a * c - b * s), np.array(y + a * s + b * c), t)); f, a, l, r = H(L, 0), H(-L, 0), H(0, B_), H(0, -B_)
    return M4((x, y, (f + a + l + r) / 4 + up)) @ M4(rot=(0, 0, yaw)) @ M4(rot=(math.degrees(math.atan2(l - r, 2 * B_)) * k, -math.degrees(math.atan2(f - a, 2 * L)) * k, 0))


# ------------------------------------------------------------------ props
def barrel(parent=None, loc=(0, 0, 0), rot=None, s=1.):
    g = grp(parent, loc, rot, s); lathe([(.0, 0), (.42, 0), (.52, .3), (.56, .6), (.52, .9), (.42, 1.2), (.36, 1.2), (.35, 1.12), (0, 1.12)], WD("#a8713f", 5), g, 24, uv=(1, 1)); [lathe([(r - .01, z), (r + .03, z + .01), (r + .03, z + .09), (r - .01, z + .10)], mat("#5b5f66", .4), g, 24) for r, z in ((.485, .16), (.485, .94))]; return g
def crate(parent=None, loc=(0, 0, 0), rot=None, s=1.):
    g = grp(parent, loc, rot, s); box((1, 1, 1), mat("#b98550", .8), g, (0, 0, .5), bev=.03); [box((1.06, 1.06, .13), mat("#8a5a30", .8), g, (0, 0, z), bev=.03) for z in (.07, .93)]; [box((.13, 1.06, 1.0), mat("#8a5a30", .8), g, (x, 0, .5), bev=.03) for x in (-.47, .47)]; return g
def jar(parent=None, loc=(0, 0, 0), s=1., c="#b8633c"):
    g = grp(parent, loc, None, s); lathe([(0, 0), (.22, 0), (.42, .35), (.45, .65), (.30, .95), (.17, 1.08), (.17, 1.25), (.24, 1.30), (.19, 1.32), (.12, 1.2), (0, 1.0)], mat(c, .6), g, 26); lathe([(.452, .56), (.462, .58), (.462, .66), (.452, .68)], mat("#f0dcb0", .7), g, 26); [tube(bez((k * .17, 0, 1.18), (k * .52, 0, 1.2), (k * .40, 0, .82)), .045, mat(c, .6), g, 8) for k in (-1, 1)]; return g
def coinbag(parent=None, loc=(0, 0, 0), s=1.):
    g = grp(parent, loc, None, s); ball(.42, mat("#9a6a38", .85), g, (0, 0, .34), squash=(1, .9, .82)); lathe([(.12, .60), (.13, .66), (.26, .84), (.20, .84), (.08, .66)], mat("#9a6a38", .85), g, 18); lathe([(.13, .60), (.17, .62), (.17, .67), (.13, .69)], mat("#e8c46a", .6), g, 18); return g
def coin(parent=None, s=1.): return lathe([(0, 0), (.13, 0), (.14, .02), (.13, .04), (0, .04)], mat("#ffd24a", .25, spec=.8), parent, 18, scale=s)
def sandal(parent=None, loc=(0, 0, 0), rot=None, s=1.):
    g = grp(parent, loc, rot, s); o = [(.24 * math.cos(q) * (1.0 if math.sin(q) > 0 else .85), .50 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 28, endpoint=False)]; blob(o, mat("#7a4a26", .8), .07, g, loc=(0, 0, .07), rot=(-90, 0, 0)); tube(bez((-.23, .05, .08), (0, .12, .42), (.23, .05, .08)), .05, mat("#5a341a", .7), g, 8); tube(bez((0, .32, .08), (0, .22, .22), (0, .08, .26)), .035, mat("#5a341a", .7), g, 8); tube(bez((-.20, -.30, .08), (0, -.62, .38), (.20, -.30, .08)), .04, mat("#5a341a", .7), g, 8); return g
def scroll(parent=None, s=1.):
    g = grp(parent, scale=s); sh = Sheet(12, 6, mat("#f3e6c4", .85), False, g); sh.set([[(x, .10 * math.sin(v * 3.1), .5 - v) for x in np.linspace(-.34, .34, 6)] for v in np.linspace(0, 1, 12)]); [tube([(-.44, 0, z), (.44, 0, z)], .07, mat("#c98b4a", .6), g, 12) for z in (.52, -.52)]; [box((.46 - .1 * (i % 3), .01, .03), mat("#6b4a2d", .9), g, (.0, .10 * math.sin((.5 - z) * 3.1) + .02, z), bev=0) for i, z in enumerate((.34, .22, .10, -.02, -.14, -.26))]; return g
def seaweed(pts, r=.10, parent=None): return tube(pts, np.linspace(r, r * .3, len(pts)), mat("#3f8f4a", .4, spec=.5), parent, 8, flat=.35)
def tinyfish(parent=None, s=1., c="#ff9a3a"):
    g = grp(parent, scale=s); ball(1, mat(c, .4, spec=.5), g, squash=(.52, .20, .34)); blob([(.4, 0), (.85, .32), (.76, 0), (.85, -.32)], mat(c, .5), .05, g); blob([(-.15, .3), (.1, .52), (.28, .28)], mat(c, .5), .04, g)
    for k in (-1, 1): ball(.12, mat("#ffffff", .3), g, (-.28, k * .15, .08), seg=14); ball(.065, mat("#0c0a0c", .3), g, (-.30, k * .25, .08), seg=10)
    return g
def starfish(parent=None, s=1.): return blob([((.5 if i % 2 == 0 else .21) * math.sin(i * np.pi / 5), (.5 if i % 2 == 0 else .21) * math.cos(i * np.pi / 5)) for i in np.arange(0, 10, .25) if True] if False else Fish.round([((.52 if i % 2 == 0 else .22) * math.sin(i * np.pi / 5), (.52 if i % 2 == 0 else .22) * math.cos(i * np.pi / 5)) for i in range(10)], 50), mat("#ff7d4f", .7), .12, parent, scale=s)
def shell(parent=None, loc=(0, 0, 0), s=.3, c="#ffd9cf"): return blob([(.5 * math.sin(a) * (1 + .06 * math.cos(9 * a)), .45 * math.cos(a) * (1 + .06 * math.cos(9 * a))) for a in np.linspace(0, 2 * np.pi, 40, endpoint=False)], mat(c, .5), .18, parent, loc=loc, rot=(-80, 0, 20), scale=s)
def bird(parent=None, s=1., c="#ffffff"):
    g = grp(parent, scale=s); ball(1, mat(c, .7), g, squash=(.18, .42, .17)); w = [Sheet(2, 5, mat(c, .7), False, g) for _ in (0, 1)]; tube([(0, .4, .02), (0, .56, 0)], [.05, .015], mat("#ffb03a", .5), g, 8)
    def flap(t):
        for k, sh in zip((-1, 1), w): a = .5 * math.sin(9 * t); x = np.linspace(0, 1.1, 5); z = x * a + .22 * np.sin(x * 2.4); sh.set(np.stack([np.stack([k * x, .16 - .12 * x, z], 1), np.stack([k * x, -.16 - .20 * x, z], 1)]))
    return g, flap
def palm(loc, h=7., seed=0, s=1., parent=None):
    g = grp(parent, loc, None, s); rg = random.Random(seed); b = rg.uniform(-1.2, 1.2); P = bez((0, 0, 0), (b * .2, 0, h * .5), (b, 0, h)); tube(P, np.linspace(.34, .20, 16) * (1 + .10 * np.cos(np.arange(16) * np.pi)), mat("#a07a4c", .9), g, 12)
    for i in range(9): a = 2 * np.pi * i / 9 + rg.random() * .3; s_ = Sheet(12, 9, mat("#4f9e3a" if i % 2 else "#3f8a30", .6), False, g); s_.set(Plant.leafpts(P[-1], np.array([math.cos(a), math.sin(a), .45]) / 1.1, 3.0, .42, .75))
    [ball(.20, mat("#7a4a26", .7), g, P[-1] + [.25 * math.cos(q), .25 * math.sin(q), -.2], seg=12) for q in (0, 2, 4)]; return g
def rock(loc, s=1., seed=0, c="#9a9184", parent=None):
    rg = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.)
    for v in bm.verts: v.co = Vector(np.array(v.co) * (1 + rg.uniform(-.14, .14)) * [1.15, .9, .72])
    me = bpy.data.meshes.new("r"); bm.to_mesh(me); bm.free(); me.materials.append(mat(c, .95)); me.update(); return tf(_link_(me, parent), loc, (0, 0, rg.uniform(0, 360)), s)
def _link_(me, parent): from kit import _link; return _link(bpy.data.objects.new("r", me), parent)
def tufts(n, area, seed=0, c=("#7fbf4e", "#5fa53a"), s=1., hf=None, flowers=True, parent=None):
    """Little clumps of grass and flowers on a rectangle (x0, x1, y0, y1); hf(x, y) = ground height."""
    rg = random.Random(seed); V, F, C_ = [], [], []; fl = []
    for i in range(n):
        x, y = rg.uniform(*area[:2]), rg.uniform(*area[2:]); z = hf(x, y) if hf else 0; q = np.array(lin(rg.choice(c)))
        for j in range(5): a = rg.uniform(0, 6.28); w, h = .05 * s, rg.uniform(.25, .5) * s; o = len(V); d = np.array([math.cos(a), math.sin(a)]); b = np.array([x, y]) + d * .06 * s; V += [(b[0] - d[1] * w, b[1] + d[0] * w, z - .03), (b[0] + d[1] * w, b[1] - d[0] * w, z - .03), (b[0] + d[0] * .16 * s, b[1] + d[1] * .16 * s, z + h)]; F.append((o, o + 1, o + 2)); C_ += [q * .8, q * .8, q * 1.15]
        if flowers and i % 4 == 0: fl.append((x + .1, y, z + .34 * s, rg.choice(["#ffffff", "#ffd24a", "#ff9ab0", "#c9a0ff"])))
    mesh(V, F, mat(rough=.9, vcol=True, spec=.05), False, parent, col=C_); [ball(.075 * s, mat(c_, .8), parent, (x, y, z), seg=8) for x, y, z, c_ in fl]


# ------------------------------------------------------------------ places
def hillh(hills): return lambda x, y: max([0.] + [H * math.sqrt(max(0, 1 - ((x - a) / R) ** 2 - ((y - b) / R) ** 2)) - s for a, b, R, H, s in hills])
def hills_(hs, cols=("#8fc95e", "#7fbd52", "#a3d56e")):
    for i, (a, b, R, H, s) in enumerate(hs): ball(1, mat(cols[i % len(cols)], .95, spec=.05), None, (a, b, -s), squash=(R, R, H), seg=160).visible_shadow = R < 60


def bricks(n, c="#c9a06a", rows=16, cols=10):
    def f(u, v):
        r = np.floor(v * rows).astype(int); x = u * cols + .5 * (r % 2); i = np.floor(x).astype(int); rg = np.random.default_rng(5); t = rg.uniform(.88, 1.08, (rows + 1, cols + 2))[r % (rows + 1), i % (cols + 2)]; e = (np.abs((v * rows) % 1 - .5) > .455) | (np.abs(x % 1 - .5) > .475); return rgbf(c) * (t * np.where(e, .80, 1.))[..., None]
    return paint("brick_" + n, f, 512, 512)
BR = lambda n="a", c="#d8b27c": mat("#ffffff", .92, tex=bricks(n, c), spec=.05)
def wallbox(size, m, parent=None, loc=(0, 0, 0), rot=None, rep=.25):
    """A box with the brick picture laid on every side at the same scale; loc = middle of the bottom."""
    x, y, z = np.array(size, float) / 2; V, F, U = [], [], []
    for n, a, b in (((0, 1, 0), (-1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0))):
        n, a, b = map(np.array, (n, a, b)); h = np.array([x, y, z]); o = len(V)
        for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((n + s * a + t * b) * h + [0, 0, z]); U.append(((s + 1) * (np.abs(a) @ h) * rep, (t + 1) * (np.abs(b) @ h) * rep))
        F.append((o, o + 1, o + 2, o + 3))
    return mesh(V, F, m, False, parent, uv=U, loc=loc, rot=rot)
def battlements(x0, x1, y, z, m, parent=None, w=1.1, d=.8):
    n = max(1, int(abs(x1 - x0) / (w * 1.7))); [(box((w, d, .55), m, parent, (x, y, z + .27), bev=.04), box((w * .6, d, .5), m, parent, (x, y, z + .75), bev=.04)) for x in np.linspace(x0 + w / 2, x1 - w / 2, n)]
def house(loc, size, c="#dcb988", parent=None, seed=0, yaw=0.):
    rg = random.Random(seed); g = grp(parent, loc, (0, 0, yaw)); w, d, h = size; wallbox((w, d, h), BR(c[1:], c), g); box((w + .3, d + .3, .3), mat(c, .9), g, (0, 0, h), bev=.06); D = mat("#5a3a22", .8); box((1.3, .12, 2.6), D, g, (rg.uniform(-.2, .2) * w, d / 2 + .03, 1.3), bev=.05)
    for x in (-.32, .32): box((.75, .12, .85), mat("#3a2a20", .9), g, (x * w, d / 2 + .03, h * .68), bev=.05); box((1.0, .5, .12), mat(rg.choice(["#b5452f", "#2f6a9a", "#d9a24a"]), .85), g, (x * w, d / 2 + .25, h * .68 + .58), rot=(-22, 0, 0), bev=.03)
    [box((.16, .5, .16), mat("#8a5a30", .8), g, (x, d / 2 + .15, h - .45), bev=.02) for x in np.linspace(-w / 2 + .5, w / 2 - .5, 4)]; return g


def tilebase(n="glaze", a="#2f6fae", b="#f0dcb0"):
    def f(u, v): q = u * 6 % 1 - .5; z = v * 2 % 1 - .5; d = np.hypot(q, z); c = np.where((d < .30)[..., None], rgbf(b), rgbf(a)); c = np.where((d < .15)[..., None], rgbf("#e0a03a"), c); return np.where(((np.abs(v - .5) > .44))[..., None], rgbf("#e0a03a"), c)
    return mat("#ffffff", .35, tex=paint(n, f, 512, 170), spec=.5)


def gate(loc=(0, 0, 0), parent=None, w=5., open_=True):
    """The great gate of Nineveh: two towers, a deep arch, blue glazed bands."""
    g = grp(parent, loc); W = BR("gate", "#d9b47e"); C = mat("#d9b47e", .92); G = tilebase()
    for k in (-1, 1):
        wallbox((4.2, 4, 13), W, g, (k * (w / 2 + 2.1), 0, 0)); battlements(k * (w / 2 + 2.1) - 2.1, k * (w / 2 + 2.1) + 2.1, 1.7, 13, C, g, .8); wallbox((30, 2.6, 8.6), W, g, (k * (w / 2 + 19.2), -.6, 0)); battlements(k * (w / 2 + 19.2) - 15, k * (w / 2 + 19.2) + 15, .4, 8.6, C, g)
        for z in (2.3, 9.8): mesh([(-2.12, 2.03, z), (2.12, 2.03, z), (2.12, 2.03, z + 1.0), (-2.12, 2.03, z + 1.0)], [(3, 2, 1, 0)], G, True, g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], loc=(k * (w / 2 + 2.1), 0, 0))
    a = np.linspace(0, np.pi, 25); r = w / 2; V = [(-r, 1.3, 11.4), (r, 1.3, 11.4)]; top = [(r * math.cos(q), 1.3, 5.2 + r * math.sin(q)) for q in a]; F = []; V = []
    for i in range(24): o = len(V); (x0, _, z0), (x1, _, z1) = top[i], top[i + 1]; V += [(x0, 1.3, z0), (x1, 1.3, z1), (x1, 1.3, 11.4), (x0, 1.3, 11.4), (x0, -2, z0), (x1, -2, z1)]; F += [(o, o + 1, o + 2, o + 3), (o + 1, o, o + 4, o + 5)]
    mesh(V, F, W, True, g, uv=[(v[0] * .25, v[2] * .25) for v in V]); battlements(-r, r, 1.0, 11.4, C, g, .8)
    for i, q in enumerate(np.linspace(0, np.pi, 13)): box((.5, .3, .62), mat("#2f6fae" if i % 2 else "#e0a03a", .4), g, ((r + .30) * math.cos(q), 1.4, 5.2 + (r + .30) * math.sin(q)), rot=(0, 90 - math.degrees(q), 0), bev=.04)
    return g


def city_square(seed=0):
    """Inside Nineveh: paving, houses, gate at the back, a well. People stand around the origin."""
    def f(u, v): k = 7; r = np.floor(v * k).astype(int); x = u * k + .37 * r; i = np.floor(x).astype(int); rg = np.random.default_rng(8); t = rg.uniform(.9, 1.06, (k + 2, k * 3))[r % (k + 2), i % (k * 3)]; e = (np.abs((v * k) % 1 - .5) > .475) | (np.abs(x % 1 - .5) > .475); return rgbf("#d9c096") * (t * np.where(e, .84, 1))[..., None]
    planks(-40, 40, -40, 40, 0, mat("#ffffff", .95, tex=paint("paving", f), spec=.05), None, (9, 9)); gate((0, -20, 0)); rg = random.Random(seed); cs = ["#dcb988", "#cfa877", "#e6caa0", "#c99b6b"]
    for x, y, w, h, yaw in ((9.5, -10, 6, 6.5, -28), (-9.5, -10, 6, 7.5, 28), (13, -2, 6, 5.5, -62), (-13, -2, 6, 6, 62), (15, -15, 7, 9, -20), (-15, -15, 7, 8.4, 20)): house((x, y, 0), (w, 5, h), rg.choice(cs), None, int(x * 7 + y), yaw)
    [palm((x, -14, 0), 8, i, .9) for i, x in enumerate((6.4, -6.2))]; [jar(None, (x, y, 0), s) for x, y, s in ((6.9, -6.6, 1.), (7.6, -6.2, .8), (-6.8, -6.8, 1.1))]


def well(loc=(0, 0, 0), s=1.):
    g = grp(None, loc, None, s); S_ = mat("#b7a78c", .95); S2 = mat("#a39378", .95)
    for z in range(3): [box((.62, .42, .36), S_ if (i + z) % 2 else S2, g, (1.05 * math.cos(2 * np.pi * (i + .5 * z) / 11), 1.05 * math.sin(2 * np.pi * (i + .5 * z) / 11), .19 + .37 * z), rot=(0, 0, 360 * (i + .5 * z) / 11 + 90), bev=.07) for i in range(11)]
    lathe([(.86, 1.1), (.84, .3), (0, .3)], mat("#2a2420", .9), g, 24); lathe([(.0, .32), (.84, .32)], mat("#2f6f96", .15, spec=.8), g, 24); return g


def minicity(loc, s=1., seed=1, warm=1.):
    """Nineveh seen from the hill."""
    g = grp(None, loc, None, s); rg = random.Random(seed); C = ["#e2c08e", "#d3aa76", "#ecd2a6", "#c99b6b"]; ground_ = lathe([(0, .02), (34, .02), (36, -.3)], mat("#d9c096", .95), g, 48)
    a = np.linspace(0, 2 * np.pi, 27, endpoint=False)
    for i, q in enumerate(a):
        x, y = 30 * math.cos(q), 30 * math.sin(q); wallbox((7.2, 1.6, 6), BR("mini", "#d9b47e"), g, (x, y, 0), (0, 0, math.degrees(q) + 90), .12)
        if i % 3 == 0: wallbox((3.4, 3.4, 9), BR("mini", "#d9b47e"), g, (x, y, 0), (0, 0, math.degrees(q) + 90), .12); box((3.9, 3.9, .7), mat("#c99b6b", .9), g, (x, y, 9.2), rot=(0, 0, math.degrees(q) + 90))
    pts = []
    for _ in range(900):
        r, q = 26 * math.sqrt(rg.random()), rg.uniform(0, 6.28); x, y = r * math.cos(q), r * math.sin(q)
        if math.hypot(x, y - 4) < 7.5 or any(math.hypot(x - a, y - b) < 4.6 for a, b in pts): continue
        pts.append((x, y))
    for i, (x, y) in enumerate(pts): w, d, h = rg.uniform(2.6, 4), rg.uniform(2.6, 4), rg.uniform(2.4, 5.5); c = C[i % 4]; yw = rg.choice((0, 8, -10)); wallbox((w, d, h), mat(c, .92), g, (x, y, 0), (0, 0, yw)); box((w + .3, d + .3, .3), mat("#c99b6b", .9), g, (x, y, h), rot=(0, 0, yw), bev=.05); box((.7, .1, 1.3), mat("#5a3a22", .8), g, (x, y + d / 2 + .02, .65), bev=.02); [box((.45, .1, .5), mat("#4a3020", .9), g, (x + q, y + d / 2 + .02, h * .72), bev=.02) for q in (-.8, .8)]
    for i in range(4): k = 9 - 2 * i; wallbox((k, k, 2.6), BR("zig", "#e0b87c" if i % 2 else "#d3a468"), g, (0, -13, 2.6 * i), None, .12)
    box((2.2, 2.2, 1.8), mat("#2f6fae", .4), g, (0, -13, 11.3)); [palm((x, y, 0), 5, i, .7, g) for i, (x, y) in enumerate(((5, 9), (-6, 8), (8, 2), (-8, 1)))]; return g


class Belly:
    """Inside the fish: a round soft room, blue at the top and pink below, breathing slowly."""
    def __init__(self):
        self.R, self.N = 30, 60; self.sh = Sheet(self.R, self.N, mat(rough=.38, vcol=True, spec=.4), True, None, flip=False, col=True); th = np.linspace(.04, np.pi - .04, self.R); a = np.linspace(0, 2 * np.pi, self.N, endpoint=False); self.T, self.A = np.meshgrid(th, a, indexing="ij"); z = np.cos(self.T); k = np.clip(z * .55 + .5, 0, 1)[..., None]; rib = np.cos(self.A * 9) ** 8 * np.sin(self.T) ** .5; self.rib = rib; q = np.array(lin("#d9799c")) * (1 - k) + np.array(lin("#5b6fd0")) * k; self.col = q * (1 + .28 * rib[..., None])
        lathe([(0, 0), (3.6, 0), (3.9, .02), (4.05, -.05)], mat("#5fb7cf", .08, spec=.8), None, 48, loc=(0, 0, .02))
    def show(self, t):
        b = 1 + .022 * math.sin(1.5 * t); r = (7.2 - .42 * self.rib + .10 * np.sin(3 * self.A + 5 * self.T + .8 * t)) * b; P = np.stack([r * np.sin(self.T) * np.cos(self.A), r * np.sin(self.T) * np.sin(self.A) * np.where(np.sin(self.A) > 0, 1 + 3.4 * np.sin(self.A), 1), 5.6 + .92 * r * np.cos(self.T)], -1); P[..., 2] = np.where(P[..., 2] < .35, .35 - .35 * np.exp((P[..., 2] - .35) * .8) + -.02, P[..., 2]); self.sh.set(P, self.col)


def hold(parent=None, H=8.6, Y=21.):
    """The room below deck. Camera looks in from +y."""
    g = grp(parent); W = WD("#8a5a34", 6); planks(-6.5, 6.5, -3.6, Y, 0, WD("#a06c40", 8), g, (2, 2))
    mesh([(-6.5, -3.6, 0), (6.5, -3.6, 0), (6.5, -3.6, H), (-6.5, -3.6, H)], [(3, 2, 1, 0)], W, True, g, uv=[(0, 0), (2, 0), (2, 1.6), (0, 1.6)])
    for k in (-1, 1): mesh([(k * 5, -3.6, 0), (k * 5, Y, 0), (k * 5, Y, H), (k * 5, -3.6, H)], [(0, 1, 2, 3)], W, True, g, uv=[(0, 0), (1.4, 0), (1.4, 1.6), (0, 1.6)])
    mesh([(-5, -3.6, H), (5, -3.6, H), (5, Y, H), (-5, Y, H)], [(0, 1, 2, 3)], WD("#7a4c2a", 8), True, g, uv=[(0, 0), (2, 0), (2, 1.4), (0, 1.4)])
    for x in (-3.4, 0, 3.4): tube(bez((x, -3.4, 0), (x, -3.75, 4), (x, -3.3, H)), .2, mat("#5f3b1f", .8), g, 10); box((.4, Y + 3, .4), mat("#5f3b1f", .8), g, (x, Y / 2 - 2, H - .22), bev=.06)
    lamp_ = grp(g, (1.6, -1.6, H - .4)); tube([(0, 0, 0), (0, 0, -.8)], .03, mat("#3a2a20"), lamp_, 6); lathe([(0, -1.35), (.26, -1.3), (.32, -1.1), (.26, -.86), (.08, -.78)], mat("#ffb24a", .3, emit=1.15), lamp_, 32); [lathe([(q_, z_ - .035), (q_ + .03, z_), (q_, z_ + .035)], mat("#4a3322", .6), lamp_, 32) for q_, z_ in ((.265, -1.31), (.325, -1.09), (.265, -.86))]; ball(.10, mat("#fff0c0", .3, emit=1.7), lamp_, (0, .28, -1.1), seg=16); [barrel(g, p, s=1.15) for p in ((3.9, -2.8, 0), (2.7, -3.0, 0))]; crate(g, (-4.1, -2.8, 0), None, 1.4); return g, lamp_
