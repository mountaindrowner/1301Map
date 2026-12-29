"""The silly ones: Worm, Storm, Fish, Plant, Cow. Each has set(...) with a pose for one moment."""
from kit import *


class Worm:
    """Stands about 2.6 high at size 1. Round, green, yellow hard hat, no arms."""
    def __init__(self, parent=None, hat=True, scale=1.):
        self.root = grp(parent); self.scale = scale; G = mat("#82d446", .42, spec=.45); self.body = Sheet(34, 26, mat("#82d446", .42, spec=.45, vcol=True), True, self.root, col=True)
        s = np.linspace(0, 1, 34); a = np.linspace(0, 2 * np.pi, 26, endpoint=False); g1, g2 = np.array(lin("#7acb40")), np.array(lin("#c9ee7a")); belly = np.clip((np.sin(a) - .25) / .5, 0, 1)[None, :, None] * np.clip((s - .3) / .15, 0, 1)[:, None, None]
        rib = (.86 + .14 * np.cos(s * 2 * np.pi * 9))[:, None, None]; self.col = (g1 * (1 - belly * .85) + g2 * belly * .85) * rib
        self.head = grp(self.root); self.rad = (.74, .68, .70); ball(1, G, self.head, squash=self.rad, seg=40)
        self.face = Face(self.head, self.rad, G, eye=.245, az=21, el=9, mel=-27, brow="#28501a", mw=.27, cheeks="#a8dd4a", brow_len=.98, brow_th=.17, line=.018)
        self.arm = [ball(.30, G, self.root, seg=22) for _ in range(2)]; self.hat = grp(self.head); self.straps = []
        if hat:
            Y, Y2 = mat("#ffc61a", .28, spec=.6), mat("#f0a800", .35, spec=.5)
            lathe([(.80, .0), (.80, .05), (.72, .07), (.71, .12), (.70, .28), (.62, .46), (.44, .60), (.2, .67), (0, .685)], Y, self.hat, 40); lathe([(.72, .02), (.98, -.02), (1.0, .02), (.97, .06), (.72, .09)], Y, self.hat, 40)
            blob([(.55 * math.cos(q), .42 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 24, endpoint=False)], Y, .045, self.hat, loc=(0, .80, .01), rot=(82, 0, 0))
            for x in (-.22, 0, .22): tube([(x, .66 * math.cos(q), .06 + .66 * math.sin(q) * (1.0 - .25 * abs(x))) for q in np.linspace(.12, np.pi - .12, 18)], .055 if x else .075, Y2 if x else Y, self.hat, 8)
            for k in (-1, 1): self.straps.append(tube(bez((k * .66, .1, .02), (k * .80, .16, -.6), (k * .30, .22, -1.12), (0, .24, -1.14)), .028, mat("#6b4a1e", .7), self.hat, 8))

    def set(self, loc=(0, 0, 0), yaw=0., t=0., lean=0., side=0., stretch=1., tall=1., nod=0., turn=0., tilt=0., flex=0., hat=(0, 0), scale=1., alive=1., k=0., tail=1., lie=0., sink=0., **f):
        """lean forward/back, side (toward +x), stretch > 1 = tall and thin; flex 0..1 = the muscles; the rest goes to the face."""
        br = alive * .018 * math.sin(2.3 * t + k); st = max(.35, stretch * (1 + br)); w = st ** -.55; H = 1.55 * tall * st
        tf(self.root, loc, (0, 0, yaw), self.scale * scale)
        s = np.linspace(0, 1, 34); sway = alive * .05 * noise(t, k)
        top = np.array([side + sway, lean + alive * .03 * noise(t, k + 3), H]); base = np.array([0, 0, .34 - .2 * lie])
        P = np.zeros((34, 3)); q = np.clip(s / .42, 0, 1); v = np.clip((s - .30) / .70, 0, 1)
        P[:, 1] = -1.45 * tail * (1 - q) ** 1.3; P[:, 0] = .22 * np.sin((1 - q) * 2.6 + .6 * math.sin(1.1 * t + k)) * (1 - q); P[:, 2] = .20 + .14 * q
        e = v ** 1.25 * (1 + .0 * v); P += np.outer(e, [0, 0, H - .34]); P[:, 0] += top[0] * v ** 1.7; P[:, 1] += top[1] * v ** 1.7
        R = np.interp(s, [0, .05, .2, .42, .62, .85, 1], [.02, .15, .30, .47, .50, .47, .50]) * w * (1 + .035 * np.cos(s * 2 * np.pi * 9)); R *= 1 + .12 * flex * np.exp(-((s - .72) / .12) ** 2)
        P[:, 2] = np.maximum(P[:, 2], R * .92) - sink
        a = np.linspace(0, 2 * np.pi, 26, endpoint=False); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; X = np.tile([1., 0, 0], (34, 1)); X -= d * (X * d).sum(1)[:, None]; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(d, X)
        self.body.set(P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]), self.col)
        h = P[-1] + np.array([0, .05, .42 * (.75 + .25 * st)]); sq = np.array([w ** .6, w ** .6, st ** .45]); tf(self.head, h, Rz(r_(turn + alive * 2 * noise(t, k + 5))) @ Ry(r_(tilt + alive * 1.5 * noise(t, k + 6) + side * 10)) @ Rx(r_(-nod)), sq)
        for i, x in enumerate((-1, 1)): i0 = 22; c = P[i0] + np.array([x * (R[i0] - .10 + .20 * flex), .04, .10 + .16 * flex]); tf(self.arm[i], c, (0, x * 25 * flex, 0), np.array([.9 + .25 * flex, 1, 1.0 + .15 * math.sin(26 * t) * flex]) * max(.02, flex))
        tf(self.hat, (0, -.10, .43 + hat[0]), (12 + hat[1], hat[1] * .6, 0)); f.setdefault("lid", 0.); f["lid"] = max(f["lid"], blink(t, k)); self.face.set(**f); return self


class Storm:
    """A big puffy cloud, about 6 wide at size 1, with eyebrows, stubby arms and a tool belt."""
    def __init__(self, parent=None, scale=1.):
        self.root = grp(parent); self.scale = scale; C, D = mat("#a3b0c2", .95, spec=.05), mat("#8896ab", .95, spec=.05); self.C = C
        self.core = grp(self.root); self.rad = (1.75, 1.25, 1.45); ball(1, C, self.core, squash=self.rad, seg=44)
        self.p = []
        for x, y, z, q, m in ((-1.75, -.1, .15, 1.05, C), (1.75, -.1, .15, 1.05, C), (-2.55, -.25, -.35, .78, D), (2.55, -.25, -.35, .78, D), (-1.0, -.3, 1.05, .98, C), (.95, -.3, 1.15, 1.05, C), (0, -.4, 1.55, .95, C), (-1.35, .15, -.75, .85, D), (1.35, .15, -.75, .85, D), (-.55, -.1, -1.15, .85, D), (.55, -.1, -1.15, .85, D), (0, -1.0, .1, 1.5, D), (-1.9, -.7, .8, .8, D), (1.9, -.7, .8, .8, D)):
            self.p.append((grp(self.root), np.array([x, y, z]))); ball(q, m, self.p[-1][0], seg=30)
        self.face = Face(self.core, self.rad, C, eye=.40, az=17, el=12, mel=-13, brow="#2c3547", mw=.52, cheeks="#c9b3c6", brow_len=1.25, brow_th=.24, line=.03, squash=(1, .7, 1.1), pupil=.46)
        self.arms = []
        for k in (-1, 1): s = Sheet(12, 16, C, True, self.root); h = grp(self.root); ball(.42, C, h, seg=24); ball(.17, C, h, loc=(-k * .30, .12, .22), seg=16); [ball(.19, C, h, loc=(k * (.02 + .18 * i), .05, .34 - .05 * abs(i)), seg=16) for i in (-1, 0, 1)]; self.arms.append((k, s, h))
        b = self.belt = grp(self.root); g = mat("#b9c2cc", .3, spec=.7); B, B2 = mat("#8a5a2c", .7), mat("#5f3b1b", .7); a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        V = np.stack([np.stack([rr * 1.72 * np.cos(a), rr * 1.30 * np.sin(a) - .05, np.full(48, z)], -1) for rr, z in ((.98, -.17), (1.03, -.17), (1.05, 0), (1.03, .17), (.98, .17))]); mesh(V.reshape(-1, 3), gridfaces(5, 48, True), B, True, b); box((.62, .16, .46), mat("#e8b93a", .3, spec=.7), b, (0, 1.33, 0), bev=.06); box((.36, .18, .22), B2, b, (0, 1.36, 0), bev=.03)
        for q in (31, 55, 125, 149): p = (1.80 * math.cos(r_(q)), 1.36 * math.sin(r_(q)) - .05, -.20); gg = grp(b, p, (0, 0, q - 90)); box((.40, .22, .50), B2, gg, bev=.05); (self.wrench if q in (55, 125) else self.hammer)(gg, g)
    def wrench(self, g, m): tube([(0, .03, .1), (0, .03, .62)], .055, m, g, 8); [box((.09, .10, .20), m, g, (x, .03, .74), bev=.03) for x in (-.10, .10)]; box((.28, .10, .10), m, g, (0, .03, .63), bev=.03)
    def hammer(self, g, m): tube([(0, .03, .1), (0, .03, .62)], .055, mat("#c98b4a", .6), g, 8); box((.40, .15, .15), m, g, (0, .03, .68), bev=.04)

    def set(self, loc=(0, 0, 0), yaw=0., t=0., squash=0., hands=(None, None), tilt=0., k=0., scale=1., wind=0., dark=0., pit=0., **f):
        """squash + = flat and wide. hands: places in his own space for the left (-x) and right (+x) hand."""
        s = squash + .025 * math.sin(2.2 * t + k); w, h = 1 + .5 * s, 1 - .6 * s; tf(self.root, np.array(loc) + [0, 0, .10 * math.sin(1.5 * t + k)], Rz(r_(yaw)) @ Ry(r_(tilt + 1.5 * noise(t, k))) @ Rx(r_(-pit)), np.array([w, w, h]) * self.scale * scale)
        for i, (g, p) in enumerate(self.p): tf(g, p * (1 + .035 * math.sin(2.7 * t + i * 1.9)), None, 1 + .045 * math.sin(3.1 * t + 2.3 * i))
        for (k_, sh, hd), q in zip(self.arms, hands):
            a = np.array([k_ * 2.0, .55, -.35]); b = np.array(q if q is not None else (k_ * 2.7, .9, -1.05 + .08 * math.sin(2 * t + k_)), float); m = (a + b) / 2 + np.array([k_ * .35, .15, -.25]); P = bez(a, m, b, n=12); sh.set(tubepts(P, np.linspace(.46, .30, 12), 16)); tf(hd, b, (0, k_ * 12, 0))
        tf(self.belt, (0, .04, -1.10 + .02 * math.sin(3 * t)), (0, 1.5 * math.sin(2.1 * t), 0)); f.setdefault("lid", 0.); f["lid"] = max(f["lid"], blink(t, k)); self.face.set(**f); return self


class Fish:
    """Huge, blue and round, tired eyes, big soft lips. Looks along +y; about 6 wide at size 1. mouth 0..1 opens wide enough for a man."""
    N, R = 48, 40
    def __init__(self, parent=None, scale=1.):
        self.root = grp(parent); self.scale = scale; self.skin = Sheet(self.R, self.N, mat(rough=.38, vcol=True, spec=.45), True, self.root, col=True, flip=True); self.inn = Sheet(12, self.N, mat("#c4587e", .7), True, self.root, flip=False)
        self.lips = Sheet(self.N + 1, 14, mat("#6f8fe0", .35, spec=.5), False, self.root); B, F_ = mat("#3f74d8", .38, spec=.45), mat("#2f5cc0", .45, spec=.4); self.lid = mat("#335fc0", .45)
        self.eyes = []; W, K = mat("#ffffff", .22, spec=.6), mat("#0c0a14", .2, spec=.7)
        for k in (-1, 1):
            g = grp(self.root); ball(1, W, g, seg=36); pu = grp(g); ball(.56, mat("#3a5a30", .4), pu, squash=(1, .26, 1), loc=(0, .87, 0)); ball(.44, K, pu, squash=(1, .32, 1), loc=(0, .885, 0)); ball(.14, mat("#ffffff", .3, emit=1.), pu, loc=(-.16, 1.03, .2), squash=(1, .4, 1), seg=14)
            u, l = dome(1.08, self.lid, g), dome(1.07, B, g); br = tube(bez((-1, 0, -.10), (0, .1, .22), (1, 0, -.10)), [.13 * (1 - .4 * abs(x)) for x in np.linspace(-1, 1, 16)], mat("#1d3a86", .6), self.root, 10); self.eyes.append((k, g, pu, u, l, br))
        fin = [(0, .0), (.35, .32), (.95, .50), (1.45, .36), (1.62, 0), (1.45, -.32), (.95, -.46), (.35, -.28)]; self.fins = [(k, blob(self.round([(k * x, z) for x, z in fin]), F_, .13, self.root)) for k in (-1, 1)]
        tail = [(0, .25), (.5, .7), (1.1, 1.5), (1.5, 1.6), (1.35, .8), (1.15, 0), (1.35, -.8), (1.5, -1.6), (1.1, -1.5), (.5, -.7), (0, -.25)]; self.tail = blob(self.round(tail), F_, .16, self.root); self.dorsal = blob(self.round([(0, 0), (.5, .8), (1.3, 1.1), (2.0, .7), (2.3, 0), (1.2, -.3)]), F_, .14, self.root)
        self.cheek = [ball(.42, mat("#8fa8ee", .7), self.root, squash=(1, .1, .7), seg=18) for _ in range(2)]
    @staticmethod
    def round(p, n=40):
        p = np.array(p, float); q = np.vstack([p, p[:1]]); s = np.linspace(0, len(p), n, endpoint=False); i = s.astype(int); f = s - i; g = lambda k: p[(i + k) % len(p)]; f = f[:, None]
        return .5 * ((2 * g(0)) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (-g(-1) + 3 * g(0) - 3 * g(1) + g(2)) * f ** 3)

    def prof(self, th, w):                                             # th from the mouth (0) to the tail (pi)
        y = 2.9 * np.cos(th); r = 2.65 * np.sin(th) ** .86; back = np.clip((th - 1.75) / 1.39, 0, 1); y = y - 1.7 * back ** 1.5; r = r * (1 - .30 * back) + .32 * back; return y, r

    def set(self, loc=(0, 0, 0), rot=(0, 0, 0), t=0., mouth=0., pucker=0., smile=0., gx=0., gy=0., lid=.34, brow=(0., 0.), squash=0., fins=(0., 0.), wag=1., k=0., scale=1., full=0., low=.15, talk=0.05):
        """fins: how far each side fin is raised, 0 hanging, 1 saluting. full = a lump in the tummy."""
        s = squash + .018 * math.sin(1.7 * t + k); w = 1 + .4 * s; tf(self.root, loc, rot if np.ndim(rot) == 2 else (rot[0], rot[1], rot[2]), np.array([w, 1 - .6 * s, w]) * self.scale * scale)
        o = .13 + .05 * smile + .62 * mouth + .16 * talk; drop = .30 * mouth; th = o + (np.pi - .06 - o) * np.linspace(0, 1, self.R) ** 1.05; y, r = self.prof(th, 0); a = np.linspace(0, 2 * np.pi, self.N, endpoint=False); wig = .22 * wag * np.sin(2.6 * t + k) * np.clip((th - 1.6) / 1.5, 0, 1) ** 2
        ey = 1 + (.10 + .1 * mouth) * np.exp(-th * 1.6); shut = np.exp(-((th - o) / .28) ** 2) * max(0., 1 - (mouth + talk) * 2.5) * (1 - .55 * pucker)      # closed lips are a line, not a hole
        bel = 1 + .16 * full * np.exp(-((th - 1.7) / .5) ** 2)
        X = np.outer(r * bel, np.cos(a)) + wig[:, None]; Z = np.outer(r * ey * bel, np.sin(a)); Z = Z * (1 - .97 * shut[:, None]) + (.26 if smile > 0 else .14) * smile * shut[:, None] * (np.abs(np.cos(a)) ** 2 - .35) - (.34 * np.exp(-th * 1.4))[:, None] * (1 - .3 * mouth); X = X * (1 + .55 * shut[:, None] * (1 - pucker))
        Y = np.repeat(y[:, None], self.N, 1); P = np.stack([X, Y, Z], -1)
        top, bot, sp = np.array(lin("#3b6fd6")), np.array(lin("#cfe3fb")), np.array(lin("#2c58ba")); q = np.clip(.5 - .75 * np.sin(a), 0, 1); q = q[None] ** 1.5 * np.ones((self.R, 1)); c = top * (1 - q[..., None]) + bot * q[..., None]
        A, T = np.meshgrid(a, np.linspace(0, 1, self.R)); d = np.clip(1.4 * np.sin(6 * A + 1) * np.sin(22 * T) - .7, 0, 1) * (np.sin(A) > .1) * (T > .28); c = c * (1 - .7 * d[..., None]) + sp * .7 * d[..., None]; self.skin.set(P, c)
        u = np.linspace(0, 1, 12)[:, None, None]; w_ = u ** .45; rim = P[0]; deep = np.stack([rim[:, 0] * .0, np.full(self.N, -1.2), rim[:, 2] * .0], -1); self.inn.set(np.concatenate([(rim * (1 - w_) + deep * w_)[..., :1], (rim * (1 - u) + deep * u)[..., 1:2], (rim * (1 - w_) + deep * w_)[..., 2:]], -1))
        ring = np.vstack([rim, rim[:1]]); cen = ring[:-1].mean(0); rad = ring - cen; rad /= np.linalg.norm(rad, axis=1)[:, None] + 1e-9; f = np.array([0, 1., 0]); th_ = .15 + .05 * pucker + .05 * mouth; b = np.linspace(0, 2 * np.pi, 14); self.lips.set(ring[:, None] + th_ * (np.cos(b)[None, :, None] * rad[:, None] + np.sin(b)[None, :, None] * f))
        for k_, g, pu, ul, ll, br in self.eyes:
            az, el = 33 + 15 * mouth, 31 + 17 * mouth; q = r_(az); e = r_(el); d = np.array([k_ * math.sin(q) * math.cos(e), math.cos(q) * math.cos(e), math.sin(e)]); th0 = math.acos(d[1]); yy, rr = self.prof(np.array(th0), 0); h = np.hypot(d[0], d[2]); p = np.array([d[0] / h * rr, yy, d[2] / h * rr]); n = np.array([p[0] / 2.65, p[1] / 3.4, p[2] / 2.65]); n /= np.linalg.norm(n); R = Rz(-math.atan2(n[0], n[1]) * .75) @ Rx(math.asin(n[2]) * .55)
            tf(g, p + R @ np.array([0, -.12 + .16 * mouth, 0]), R, (.62, .50, .68)); tf(pu, rot=(gy * 26 - 7, 0, -gx * 28 + k_ * 12)); L = max(lid, blink(t, k)); tf(ul, rot=(-(-62 + 152 * L), k_ * 7, 0)); tf(ll, rot=(180 + (-68 + 60 * low), 0, 0)); tf(br, p + R @ np.array([0, .28, .92 + .35 * brow[0]]), R @ Ry(r_(k_ * (12 - 28 * brow[1]))), .62)
        for (k_, b), v in zip(self.fins, fins): tf(b, (k_ * 2.35, .55, -.45), Rz(r_(-k_ * (22 - 10 * v))) @ Ry(r_(-k_ * (-38 + 7 * math.sin(3.2 * t + k_) + 118 * v))), 1 + .12 * v)
        tf(self.tail, (0, -4.0, .1), Rz(r_(-90 + 26 * wag * math.sin(2.6 * t + k - .9))), 1.05); tf(self.dorsal, (0, .3, 2.35), (8, 0, -90), .95)
        for k_, c in zip((-1, 1), self.cheek): tf(c, (k_ * 1.72, 1.86, -.10 - .1 * mouth), (0, 0, -k_ * 46), max(.01, 1 - 4 * mouth))
        return self


class Plant:
    """A tall leafy plant with a proud smile, about 7 high at size 1; big leaves on top give shade."""
    def __init__(self, parent=None, scale=1.):
        self.root = grp(parent); self.scale = scale; G = mat("#58b63c", .45, spec=.4); self.stem = Sheet(26, 14, mat("#4a9c34", .55), True, self.root); self.head = grp(self.root); self.rad = (1.0, .86, .98); ball(1, G, self.head, squash=self.rad, seg=40)
        self.face = Face(self.head, self.rad, G, eye=.27, az=20, el=13, mel=-17, brow="#23571c", mw=.40, cheeks="#f0a0a0", brow_len=.95, line=.022); self.leaf = []; L, L2 = mat("#4fae38", .5, spec=.35), mat("#3f9430", .5, spec=.35)
        for i in range(9): s = Sheet(12, 9, L if i % 2 else L2, False, self.root); self.leaf.append((s, "top", i))
        for i in range(4): self.leaf.append((Sheet(12, 9, L2 if i % 2 else L, False, self.root), "side", i))
        self.tip = [ball(.16, mat("#ffd24a", .5), self.head, seg=14) for _ in range(3)]; self.hatg = grp(self.head)

    @staticmethod
    def leafpts(a, d, L, W, droop, cup=.25, curl=0.):
        """A leaf from a in direction d (unit), length L, width W, bending down by droop."""
        u = np.linspace(0, 1, 12)[:, None]; v = np.linspace(-1, 1, 9)[None]; d = np.array(d, float); s = np.cross(d, [0, 0, 1.]); s /= np.linalg.norm(s) + 1e-9; up = np.cross(s, d); w = W * np.sin(np.pi * np.clip(u * .97 + .03, 0, 1) ** .75) ** .8 * (1 + .06 * np.cos(u * 26))
        return np.array(a) + (L * u * (1 - .18 * droop * u))[..., None] * d + (w * v)[..., None] * s + ((cup * w * np.abs(v) ** 1.5 - .05 * W * (np.abs(v) < .1)))[..., None] * up - (droop * L * .75 * u ** 2.2)[..., None] * np.array([0, 0, 1.])

    def set(self, loc=(0, 0, 0), yaw=0., t=0., grow=1., bend=(0., 0.), salute=0., k=0., scale=1., tilt=0., nod=0., turn=0., sad=0., tip=0., H=5.0, spread=1., **f):
        """grow 0..1+ (springs up), bend = where the top leans, salute 0..1 = one leaf up to its forehead. tip (degrees) falls over sideways from the root."""
        g = max(.02, grow); tf(self.root, loc, Rz(r_(yaw)) @ Ry(r_(tip)), self.scale * scale); w = .05 * noise(t, k); top = np.array([bend[0] + w, bend[1] + .04 * noise(t, k + 2), H * g]); q = np.linspace(0, 1, 26)[:, None]
        P = np.array([0, 0, 0]) * (1 - q) + np.concatenate([top[0] * q ** 1.8 + .16 * np.sin(q * 5) * min(1, g), top[1] * q ** 1.8, top[2] * q], 1); self.stem.set(tubepts(P, np.interp(q[:, 0], [0, .1, .6, 1], [.34, .24, .19, .22]) * min(1.15, .35 + .65 * g), 14))
        h = P[-1] + np.array([0, .12, .55 * min(1, g)]); sg = min(1.12, .3 + .7 * g) if g > .03 else .02; ro = Rz(r_(turn + 2 * noise(t, k + 4))) @ Ry(r_(tilt + 2.5 * noise(t, k + 1))) @ Rx(r_(-nod)); tf(self.head, h, ro, sg)
        for i, b in enumerate(self.tip): tf(b, (.22 * (i - 1), .1, 1.02 + .14 * (i == 1)))
        n = 0
        for s, kind, i in self.leaf:
            fl = .10 * math.sin(2.1 * t + 1.3 * i + k)
            if kind == "top": a = 2 * np.pi * i / 9 + .2; e = .34 + .22 * (i % 2); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * .9 - .10, math.sin(e)]); d = ro @ (d / np.linalg.norm(d)); base = h + ro @ np.array([0, -.15, .72]) * sg; s.set(self.leafpts(base, d, 2.5 * sg * spread, .62 * sg, .55 + fl + .5 * sad))
            else:
                k_ = (-1, 1, -1, 1)[i]; z = (.62, .56, .34, .28)[i]; j = int(z * 25); base = P[j]; d = np.array([k_ * .85, .30, .42]); d /= np.linalg.norm(d); L = (1.75, 1.75, 1.45, 1.45)[i] * sg
                if i == 1 and salute > 0:
                    v = smooth(salute); tgt = h + np.array([.95, .75, .42]) * sg - base; L = L * (1 - v) + np.linalg.norm(tgt) * 1.0 * v; d = d * (1 - v) + tgt / np.linalg.norm(tgt) * v; d /= np.linalg.norm(d); s.set(self.leafpts(base, d, L, .44 * sg, (.7 + fl) * (1 - v) + .02)); continue
                s.set(self.leafpts(base, d, L, .44 * sg, .7 + fl + .5 * sad))
        f.setdefault("smile", .8); f.setdefault("lid", 0.); f["lid"] = max(f["lid"], blink(t, k)); self.face.set(**f); return self


class Cow:
    """A round brown and white cow, about 4 long and 3.6 high at size 1, facing +y. sack = brown sorry clothes worn like a blanket."""
    def __init__(self, parent=None, sack=True, scale=1., col=("#f3ece0", "#7a4a2c")):
        if sack: col = (col[0], "#a9653a")
        self.root = grp(parent); self.scale = scale; W, B, P, H = mat(col[0], .75), mat(col[1], .75), mat("#eab0a4", .6), mat("#d8c49a", .5); self.body = grp(self.root); ball(1, W, self.body, squash=(1.08, 1.75, 1.0), seg=40)
        for a, e, q in (((175, 5, .5),) if sack else ((62, 28, .55), (-70, 5, .62), (20, 60, .5), (118, 10, .6), (-128, 30, .55), (175, 20, .5))): d = np.array([math.sin(r_(a)) * math.cos(r_(e)), math.cos(r_(a)) * math.cos(r_(e)), math.sin(r_(e))]); n = d / np.array([1.08, 1.75, 1.]); ball(1, B, self.body, loc=d * np.array([1.08, 1.75, 1.0]) * .965, rot=Rz(-math.atan2(n[0], n[1])) @ Rx(math.asin(n[2])), squash=(q, .10, q), seg=22)
        self.legs = []
        for x, y in ((-.62, 1.02), (.62, 1.02), (-.62, -1.05), (.62, -1.05)): g = grp(self.root, (x, y, 1.55)); tube([(0, 0, 0), (0, 0, -1.22)], [.36, .27], W, g, 16); lathe([(.0, -1.56), (.30, -1.56), (.32, -1.45), (.28, -1.22), (0, -1.2)], mat("#4a372a", .5), g, 20); self.legs.append((x, y, g))
        self.head = grp(self.root); self.rad = (.80, .74, .82); ball(1, W, self.head, squash=self.rad, seg=36); ball(1, B, self.head, loc=(.30, .12, .22), squash=(.52, .62, .60), seg=26)
        ball(1, P, self.head, loc=(0, .52, -.40), squash=(.62, .46, .42), seg=30); [ball(.10, mat("#8a4a48", .6), self.head, loc=(k * .24, .94, -.30), squash=(1, .5, 1.2), seg=12) for k in (-1, 1)]
        for k in (-1, 1): tube(bez((k * .42, 0, .62), (k * .78, 0, .80), (k * .74, .05, 1.18)), np.linspace(.15, .05, 16), H, self.head, 12)
        self.ears = [(k, blob(Fish.round([(0, .1), (k * .35, .24), (k * .75, .10), (k * .80, -.08), (k * .4, -.18), (0, -.1)], 26), B if k > 0 else W, .10, self.head)) for k in (-1, 1)]
        self.face = Face(self.head, self.rad, W, eye=.20, az=25, el=20, mel=-32, brow="#4a2c1a", mw=.24, brow_len=.95, teeth=False, line=.02); self.f2 = Face.__new__(Face); f = self.f2; f.rad, f.mel, f.mw, f.line, f.n, f.E, f.te, f.eye, f.sq, f.brow_len = np.array((.62, .46, .42)), -20, .30, .022, 28, [], None, .1, (1, 1, 1), 1
        g = grp(self.head, (0, .52, -.40)); f.mo, f.to = Sheet(5, 28, mat("#4a1020", .6), True, g), Sheet(4, 28, mat("#e8697a", .5), True, g); hide(self.face.mo.ob), hide(self.face.to.ob); self.tail = Sheet(14, 8, W, True, self.root); self.tuft = ball(.17, B, self.root, squash=(1, 1, 1.5), seg=14); sack or ball(.30, B, self.head, loc=(0, .28, .72), squash=(1.2, .8, .6), seg=18)
        if sack: self.sack = Sheet(16, 25, sackcloth(), False, self.root, uv=(2, 1.4)); self.cap = Sheet(6, 24, sackcloth(), True, self.head); rp = mat("#cda56a", .85); self.ropes = [Sheet(25, 8, rp, True, self.root) for _ in range(2)]
        else: self.sack = None

    def set(self, loc=(0, 0, 0), yaw=0., t=0., walk=None, nod=0., turn=0., tilt=0., k=0., scale=1., squash=0., open_=0., smile=-.5, **f):
        """walk = how far through its steps (in steps); nod + = head down."""
        s = squash + .014 * math.sin(1.6 * t + k); tf(self.root, loc, (0, 0, yaw), self.scale * scale); bob = 0.
        for i, (x, y, g) in enumerate(self.legs):
            p = 0. if walk is None else (walk + (.0, .5, .5, .0)[i]) % 1
            if walk is None: a, up = 0., 0.
            else: a = (22 * (1 - 2 * p / .62)) if p < .62 else (-22 + 44 * smooth((p - .62) / .38)); up = .16 * math.sin(np.pi * max(0, (p - .62) / .38)); bob += .02 * math.cos(4 * np.pi * p)
            tf(g, (x, y, 1.55 + up - (1 - math.cos(r_(a))) * 1.5), (a, 0, 0))
        b = np.array([0, 0, 2.15 + bob - .3 * s]); sq = np.array([1 + .4 * s, 1 + .3 * s, 1 - .5 * s]); tf(self.body, b, (1.2 * math.sin(1.6 * t + k), 0, 0), sq)
        h = np.array([0, 2.02, 3.05 + bob - .42 * nod - .25 * s]); R = Rz(r_(turn + 2 * noise(t, k))) @ Ry(r_(tilt + 2 * noise(t, k + 2))) @ Rx(r_(-22 * nod - 1.5 * math.sin(1.6 * t + k))); tf(self.head, h + np.array([0, -.18 * nod, 0]), R)
        for k_, e in self.ears: tf(e, (k_ * .68, -.05, .42), Rz(r_(k_ * -12)) @ Ry(r_(k_ * (24 + 6 * math.sin(2.3 * t + k_) + 26 * nod))))
        P = bez((0, -1.65, 2.5), (.1 * math.sin(2 * t + k), -2.35, 2.6), (.35 * math.sin(2 * t + k - .6), -2.15, 1.2), n=14); self.tail.set(tubepts(P, .07, 8)); tf(self.tuft, P[-1])
        if self.sack:
            u = np.linspace(-1, 1, 25)[None]; v = np.linspace(-1, 1, 16)[:, None]; a = u * 1.95; ry = np.sqrt(np.maximum(.0, 1 - (v * .80) ** 2)); rad = 1.10 * sq[0] * ry + .11; an = np.clip(np.abs(a), 0, np.pi / 2); dr = np.maximum(0, np.abs(a) - np.pi / 2); fold = .05 * np.sin(9 * v + 2 * np.sign(u)) * np.abs(u) ** 3
            X = np.sign(a) * (rad * np.sin(an) + .10 * dr + fold + .06 * np.abs(u)); Z = b[2] + (1.02 * sq[2] * ry + .12) * np.cos(an) - dr * 1.05 * ry - .03 * np.sin(1.8 * t + k + v) * np.abs(u) ** 3; Y = np.broadcast_to(v * 1.42, X.shape) * (1 + .04 * np.abs(u)); G = np.stack([X, Y, Z], -1); self.sack.set(G); [o.set(tubepts(G[r_i] * np.array([1.02, 1, 1]) + np.array([0, 0, .02]), .055, 8)) for o, r_i in zip(self.ropes, (1, 14))]
            q = np.linspace(0, 2 * np.pi, 24, endpoint=False); e = np.array([.60, .52, .40, .25, .12, .01]); z = np.array([.40, .56, .68, .77, .81, .825]) + .07; self.cap.set(np.stack([e[:, None] * 1.12 * np.cos(q), e[:, None] * np.sin(q) - .02, np.repeat(z[:, None], 24, 1) + .03 * np.sin(6 * q) * e[:, None]], -1))
        f.setdefault("lid", .3); f["lid"] = max(f["lid"], blink(t, k)); f.setdefault("brow", (.1, -.9, 0)); self.face.set(**f); self.f2.set(open_=open_, wide=.35, smile=smile); return self


# ------------------------------------------------------------------ painted cloth
def paint(name, fn, w=512, h=512):
    """Makes a picture once: fn(u, v) -> colours 0..255. v = 0 at the top of the cloth."""
    p = os.path.join(TEX, name + ".png")
    if not os.path.exists(p):
        u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); im = np.clip(fn(u, v), 0, 255).astype(np.uint8)[::-1, :, ::-1]; q = f"{p}.{os.getpid()}.png"; cv2.imwrite(q, im); os.replace(q, p)
    return p


def rgbf(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def sackcloth():
    def f(u, v):
        rg = np.random.default_rng(3); n = cv2.GaussianBlur(rg.normal(0, 1, u.shape), (0, 0), 1.2); n2 = cv2.GaussianBlur(rg.normal(0, 1, u.shape), (0, 0), 22) * 22; wv = .5 * np.sin(u * 2 * np.pi * 90) + .5 * np.sin(v * 2 * np.pi * 90)
        return rgbf("#6b4a2d")[None, None] * (1 + .10 * wv + .16 * n + .07 * n2)[..., None]
    return mat("#ffffff", .95, tex=paint("sack", f), spec=.05)
