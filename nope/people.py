"""The people of Nope: who wears what, and real 3D robes, cloaks and sleeves that hang from the body.
Costume notes: long fringed Assyrian tunics, belts, shawls, tall cap and square curled beard for the king; plain belted tunics, a striped cloak and sandals for Jonah."""
from kit import *
import cast, bodies as B, rig, faces
from actors import paint, rgbf
from cast import S, HAIR, DARK, BROWN, GREY, P as PAL, man, woman, cap_round
AV = B.A
import rbx_import


# ------------------------------------------------------------------ who they are
def jonah(m): B.curly(m, 8, .125, n=300), B.beard(m, .10, thick=.09)
def captain(m): B.curly(m, 3, .10, n=230), B.beard(m, .52, thick=.17, wide=.46), m.lathe([(.70, .30), (.745, .32), (.745, .50), (.70, .52)], "trim", 4.4), [m.ball((-.70 + .035 * math.cos(q), -.30 + .10 * math.sin(q), -.05 + .02 * math.cos(q)), .035, "gold", 8, 5) for q in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
def sailor(band, blen, seed): return lambda m: (B.curly(m, seed, .11, n=240), B.beard(m, blen, thick=.08) if blen else None, m.lathe([(.70, .30), (.74, .32), (.74, .46), (.70, .48)], "trim", 4.4), [m.ball((.50 + .05 * i, .36 - .10 * i, .66), .07, "trim", 8, 5) for i in range(3)])
def king(m):
    B.hair_back(m, low=-.52), B.beard(m, .60, rows=5, thick=.12, wide=.42)
    m.lathe([(.69, .36), (.70, .60), (.66, 1.0), (.58, 1.35), (.50, 1.58), (.40, 1.68), (0, 1.72)], "cap", 3.6), m.lathe([(.70, .34), (.745, .36), (.745, .62), (.70, .64)], "gold", 4.0), m.lathe([(.60, 1.20), (.635, 1.21), (.60, 1.36), (.57, 1.37)], "gold", 3.6)
    for i in range(12): x, z = B.on_head(2 * math.pi * i / 12, .755, 4.0); m.ball((x, .49, z), .055, "red" if i % 2 else "white", 10, 6)
def kingbare(m): B.curly(m, 12, .12, n=300), B.hair_back(m, low=-.52), B.beard(m, .60, rows=5, thick=.12, wide=.42)
def squarebeard(hat, n=.34, rows=3):
    def f(m): B.hair_back(m), B.beard(m, n, rows=rows, thick=.10, wide=.40), (cap_round(m, "cap", "trim", .42, .69) if hat == "cap" else cap_round(m, "cap", "trim", .74, .68) if hat == "tall" else B.curly(m, 6, .12))
    return f
def baby(m): B.curly(m, 5, .09, n=150), [m.ball((.05 * math.sin(i * 1.4), .74 + .07 * i, -.05 * i), .085 - .012 * i, "hair", 9, 6) for i in range(4)]


# name: skin, hair colours, head, face, size, tunic, trim, belt, and the clothes that are built in 3D
def P_(skin, pal, head, size, base, trim, belt, belt2="#d9c08a", length=1.90, sleeve="mid", fringe=False, cloak=None, shawl=None, motif="none", rope=False, stripes=None, mood="neutral"):
    return dict(skin=skin, pal=pal, head=head, size=size, base=base, trim=trim, belt=belt, belt2=belt2, length=length, sleeve=sleeve, fringe=fringe, cloak=cloak, shawl=shawl, motif=motif, rope=rope, stripes=stripes, mood=mood)
WHO = dict(
    jonah=P_(S[1], PAL(BROWN), jonah, 1.06, "#cdb07c", "#8a6a3c", "#7a4a26", cloak=("#2f5fae", "#e9dcc0", "#1d3b78")),
    captain=P_(S[3], PAL(DARK, trim="#b5452f", gold="#ffc93c"), captain, 1.16, "#5d7a86", "#e4d3a4", "#c2a46a", length=1.52, sleeve="short", rope=True),
    sail1=P_(S[0], PAL(HAIR, trim="#d9b24a"), sailor("", .06, 4), 1.05, "#a8603a", "#ecd2a0", "#5b3a1e", length=1.28, sleeve="short"),
    sail2=P_(S[5], PAL(DARK, trim="#3f7a6a"), sailor("", .14, 9), 1.10, "#c9b07e", "#6d4a2a", "#6b3a1e", length=1.42, sleeve="short"),
    sail3=P_(S[4], PAL(BROWN, trim="#8c3f52"), sailor("", 0, 2), .98, "#6f8250", "#efe2b8", "#7a4a26", length=1.28, sleeve="short"),
    man1=P_(S[2], PAL(HAIR, cap="#8c3b2f", trim="#ecc873"), squarebeard("cap"), 1.08, "#9c4a34", "#efcf8a", "#5a2f1c", fringe=True, shawl=("#d9a24a", "#7a3a1d"), motif="zigzag"),
    man2=P_(S[3], PAL(DARK, cap="#3f5f86", trim="#e8d29a"), squarebeard("tall", .30, 3), 1.12, "#46678e", "#eed9a2", "#d9c08a", "#6b3a1e", fringe=True, shawl=("#27405f", "#e8d29a"), motif="blocks"),
    man3=P_(S[1], PAL(GREY), squarebeard("", .40, 4), 1.05, "#7d7a45", "#f0e0b0", "#6b4022", fringe=True, motif="blocks"),
    man4=P_(S[4], PAL(BROWN, trim="#d9b24a"), man("wrap", .10), 1.02, "#b88548", "#6b3d1c", "#6b3d1c", fringe=True, motif="zigzag", ),
    wom1=P_(S[0], PAL(DARK, cap="#a63f5a", trim="#f0cf8f"), woman(True), 1.0, "#c9764e", "#f2d9a0", "#8a4a26", fringe=True, sleeve="long", length=1.94),
    wom2=P_(S[2], PAL(HAIR, cap="#3f7f7a", trim="#efe0b0"), woman(True), 1.02, "#5a9a90", "#f2e2b4", "#e4cf98", "#7a4a26", fringe=True, sleeve="long", length=1.94),
    wom3=P_(S[5], PAL(BROWN, cap="#6b4a8a", trim="#ecd3a8"), woman(True), .98, "#8a6aa6", "#f0dcb0", "#e0cda0", "#7a4a26", fringe=True, sleeve="long", length=1.94),
    kid1=P_(S[1], PAL(DARK), man("curly", 0), .72, "#d9954a", "#7a3a1d", "#7a4a26", length=1.40, sleeve="short", rope=True), kid2=P_(S[4], PAL(BROWN, trim="#d9b24a"), woman(False), .70, "#7fa65a", "#f0e2b4", "#a37a45", length=1.75),
    baby=P_(S[2], PAL(DARK), baby, .42, "#e8dcc0", "#c25b3a", "#c25b3a", length=1.45, sleeve="short"),
    king=P_(S[5], PAL(DARK, cap="#7a2436", gold="#f7c640", white="#fff3d6", red="#c23b3b"), king, 1.20, "#6a2148", "#f2b93a", "#f2b93a", "#7d4d10", fringe=True, sleeve="long", length=1.94, shawl=("#8f2f5c", "#f2b93a"), motif="rosette"),
    kingbare=P_(S[5], PAL(DARK), kingbare, 1.20, "#d8c49a", "#a37a45", "#7a4a26", length=1.90, sleeve="mid"),
)
for n, w in WHO.items():
    cast.CAST["np_" + n] = ((lambda w=w: cast.outfit(w["base"], w["trim"], w["skin"], belt=w["belt"], belt2=w["belt2"], hem=2.10 - w["length"] + .06, sleeve=dict(short=3.0, mid=2.80, long=2.45)[w["sleeve"]], motif=w["motif"], rope=w["rope"], neck=.34, shawl=(w["shawl"] or [None])[0], shawl_trim=(w["shawl"] or [None, None])[1])), w["skin"], w["pal"], w["head"], w["mood"], w["size"])
    cast.SIZE["np_" + n] = w["size"]
def make(n): B.person("np_" + n, cast.CAST["np_" + n][0](), WHO[n]["skin"], cast.CAST["np_" + n][2], WHO[n]["head"]); return n


# ------------------------------------------------------------------ cloth pictures
def robetex(n):
    w = WHO[n]; b, tr = rgbf(w["base"]), rgbf(w["trim"])
    def f(u, v):
        rg = np.random.default_rng(1); c = b * (1 + .035 * np.sin(u * 2 * np.pi * 130) + .035 * np.sin(v * 2 * np.pi * 110) + .05 * cv2.GaussianBlur(rg.normal(0, 1, u.shape), (0, 0), 9) * 9)[..., None]
        put = lambda m, q: c.__setitem__(m, (q if np.ndim(q) == 3 else np.broadcast_to(q, c.shape))[m]); H = .93 if w["fringe"] else 1.0
        put((v > H - .085) & (v < H - .01), b * .58); put((np.abs(v - H + .080) < .006) | (np.abs(v - H + .014) < .006), tr); k = (v > H - .07) & (v < H - .022); q = u * 28 % 1 - .5; z = (v - H + .046) / .024
        put(k & ((np.hypot(q * 1.4, z * .55) < .42) if w["motif"] == "rosette" else (np.abs(z - (np.abs(q) * 4 - 1)) < .45) if w["motif"] == "zigzag" else (np.abs(q) < .27) & (np.abs(z) < .6)), tr)
        if w["fringe"]: i = np.floor(u * 120); g = u * 120 % 1; put(v > H, tr * np.where(i % 2 == 0, 1., .84)[..., None] * (1 - .5 * (np.abs(g - .5) > .34))[..., None]); put((v > H) & (v < H + .012), tr * .7)
        return c
    return paint("robe_" + n, f, 1024, 512)
def stripetex(n, cols, k=9):
    a, b, d = map(rgbf, cols)
    def f(u, v):
        q = u * k % 1; c = np.where((q < .58)[..., None], a, np.where((q < .68)[..., None], d, np.where((q < .90)[..., None], b, d))); rg = np.random.default_rng(2)
        c = c * (1 + .05 * np.sin(v * 2 * np.pi * 120) + .05 * cv2.GaussianBlur(rg.normal(0, 1, u.shape), (0, 0), 8) * 8)[..., None]; e = v > .955; c[e] = np.broadcast_to(d, c.shape)[e]; return c
    return paint("cloak_" + n, f, 1024, 512)


# ------------------------------------------------------------------ the shape of a hanging robe
NTH = 60; TH = np.linspace(0, 2 * np.pi, NTH, endpoint=False); DIR = np.stack([np.cos(TH), np.sin(TH)], 1)
def _boxpts(hx, hy, z0, z1, n=10):
    a = np.array([(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)], float) * [hx, hy]; z = np.linspace(z0, z1, n); return np.concatenate([np.c_[a, np.full(8, q)] for q in z])
THIGH, SHIN = _boxpts(.49, .495, -.30, 1.0), _boxpts(.485, .49, -.98, .30)
def rrect(hx, hy, p=4.): return (np.abs(np.cos(TH) / hx) ** p + np.abs(np.sin(TH) / hy) ** p) ** (-1 / p)
def bones(fr, bend, s):
    """Where the body blocks are: middle of the chest, chest turn, and points on the legs."""
    L = np.array([fr["loc"][0], fr["loc"][1], (fr["loc"][2] + 3) * s]); T = Rz(fr["yaw"]) @ rig._xyz(fr["joints"]["Torso"]); pts = []
    for k, n in ((-1, "Left"), (1, "Right")):
        a, b, c = fr["joints"][n + " Leg"]; M = T @ Ry(b) @ Rz(c) @ Rx(a); o = np.array([k * .5, 0, -1.]) @ T.T + np.array([0, 0, -1.]) @ M.T
        pts += [L + s * (o + THIGH @ M.T), L + s * (o + SHIN @ (M @ Rx(-r_(bend[n + " Shin"]))).T)]
    return L, T, np.concatenate(pts)


class Skirt:
    """Everything below the belt. Worked out for all pictures in one go, so it can swing after the body moves."""
    def __init__(self, tex, length, rows=15, margin=.075, flare=.16, top=.10, parent=None, fold=1., uv=(1, 1), chest=False):
        self.len, self.R, self.m, self.fl, self.top, self.fold, self.chest = length, rows, margin, flare, top, fold, chest; self.sh = Sheet(rows + (5 if chest else 0), NTH, tex, True, parent, uv=uv, flip=True)

    def bake(self, frames_, s, fps, floor=True):
        out, lagp, lagv, rd, rv = [], None, np.zeros(3), None, None; dt = 1 / fps; u = np.linspace(0, 1, self.R)
        fold = 1 + self.fold * .045 * (u ** .8)[:, None] * (np.sin(9 * TH + .7) + .55 * np.sin(17 * TH + 2.))[None]; self.rings = []
        for i, (fr, bend, info) in enumerate(frames_):
            L, T, pts = bones(fr, bend, s); up = T[:, 2]; hip = L - up * s; tilt = math.degrees(math.acos(max(-1, min(1, up[2])))); k = smooth((tilt - 38) / 34); air = bool(info.get("air")); k = 1. if air else k
            a = up * k + np.array([0, 0, 1.]) * (1 - k); a /= np.linalg.norm(a); y = T[:, 1] - a * (T[:, 1] @ a); y /= np.linalg.norm(y); F = np.stack([np.cross(y, a), y, a], 1)
            q = (pts - hip) @ F / s; h = self.top - self.len * (1 - info.get("hem", 0.)) * u; exc = np.zeros(self.R)
            if floor and not air and k < .6: lo = (.03 - hip[2] / s) / max(.4, a[2]); exc = np.maximum(0, lo + .02 * (1 - u) - h); h = np.maximum(h, lo + .02 * (1 - u) * (exc > 0))
            dots = q[:, :2] @ DIR.T; env = np.zeros((self.R, NTH)); dz = self.len / self.R * .5 + .09
            for j in range(self.R):
                w = np.abs(q[:, 2] - h[j]) < dz
                if w.any(): env[j] = dots[w].max(0) + self.m
            r0 = rrect(1.0, .5) + self.m * .8; env[0] = r0; env[1] = np.maximum(env[1], r0)
            # a lap: when a thigh comes up (sitting, kneeling) the cloth goes over the top of it instead of letting it through
            rad = np.hypot(q[:, 0], q[:, 1]); hi = (q[:, 2] > self.top + .02) & (rad > .66) & (not air) & (k < .6); lift = np.zeros(NTH)
            if hi.any():
                g_ = np.clip(((q[hi, :2] / rad[hi, None]) @ DIR.T - .80) / .12, 0, 1); lift = (np.clip(q[hi, 2] - self.top + self.m * .9, 0, .75)[:, None] * g_).max(0)
                for _ in range(3): lift = .5 * lift + .25 * (np.roll(lift, 1) + np.roll(lift, -1))
                g_ = np.clip(lift / .12, 0, 1); env[1] = np.maximum(env[1], g_ * (dots[hi].max(0) + self.m) + (1 - g_) * env[1])
            hz = h[:, None] + lift[None] * (1 - np.clip((u - u[1]) / (1 - u[1]), 0, 1)[:, None]) ** 1.2
            rest = env.copy()
            for j in range(1, self.R): rest[j] = np.maximum(rest[j], rest[j - 1] - .015)
            rest = rest + self.fl * u[:, None] ** 1.3 + .42 * exc[:, None]; rest = .5 * rest + .25 * (np.roll(rest, 1, 1) + np.roll(rest, -1, 1)); env += .42 * exc[:, None] * .6
            c = hip - .2 * a * s
            if lagp is None: lagp, rd, rv = c.copy(), rest.copy(), np.zeros_like(rest)
            for _ in range(6):                                         # the cloth is pulled along by the body, a moment late, and swings past
                d_ = dt / 6; w = 2 * np.pi * 1.9; lagv += (w * w * (c - lagp) - 2 * .42 * w * lagv) * d_; lagp += lagv * d_; w = 2 * np.pi * 3.4; rv += (w * w * (rest - rd) - 2 * .5 * w * rv) * d_; rd += rv * d_
            d = np.clip((F.T @ (lagp - c))[:2] / s, -.9, .9); sw = (d @ DIR.T)[None] * (u ** 1.4)[:, None]; r = np.maximum(rd + sw, env) * fold; r = np.maximum(r, env - .02)
            P = np.stack([r * DIR[:, 0], r * DIR[:, 1], hz + .012 * (u ** 2)[:, None] * np.sin(9 * TH)], -1)
            bt = np.array([T.T @ (F @ p) for p in ()]) if False else None; top = np.stack([r0 * DIR[:, 0], r0 * DIR[:, 1], self.top + lift], -1) @ T.T
            W = hip + s * (P @ F.T); W[0] = hip + s * top; W[1] = .5 * W[1] + .5 * (hip + s * (np.stack([r[1] * DIR[:, 0], r[1] * DIR[:, 1], hz[1]], -1) @ T.T)) if k < .99 else W[1]
            if self.chest:                                             # a rough outer robe also covers the chest and shoulders
                g = []
                for z, m in ((2.07, -.30), (2.075, .03), (1.96, .10), (1.2, .11), (.55, .10)): q_ = (rrect(1.0, .5, 5.) + m); g.append(hip + s * (np.stack([q_ * DIR[:, 0], q_ * DIR[:, 1], np.full(NTH, z)], -1) @ T.T))
                W = np.concatenate([np.array(g), W])
            out.append(W); self.rings.append((hip, F, h, r, u, T, L))
        self.P = out

    def show(self, i): self.sh.set(self.P[i])


class Cloak:
    """Hangs from both shoulders down the back, outside the skirt, and swings behind."""
    A = np.radians(np.linspace(207, 333, 23))
    def __init__(self, tex, length=2.0, parent=None, gap=.09): self.len, self.gap = length, gap; self.sh = Sheet(18, len(self.A), tex, False, parent, uv=(1, 1), flip=False)
    def bake(self, sk, s, fps):
        self.P = []; dt = 1 / fps; lp, lv = None, np.zeros(3); ca, sa = np.cos(self.A), np.sin(self.A); zt = np.array([1.05, .98, .75, .45, .1, -.3, -.7]); nl = 18 - len(zt); ul = np.linspace(.10, 1, nl) * self.len / sk.len
        for hip, F, h, r, u, T, L in sk.rings:
            c = L + 0
            if lp is None: lp = c.copy()
            for _ in range(6): d_ = dt / 6; w = 2 * np.pi * 1.35; lv += (w * w * (c - lp) - 2 * .38 * w * lv) * d_; lp += lv * d_
            d = np.clip((F.T @ (lp - c))[:2] / s, -1.3, 1.3); rr = (np.abs(ca / 1.02) ** 5 + np.abs(sa / .5) ** 5) ** (-1 / 5); W = []
            for z in zt: q = rr + (.03 if z > 1 else self.gap) + .05 * (1 - z) * .5; W.append(L + s * (np.stack([q * ca, q * sa, np.full(len(ca), z)], -1) @ T.T))
            for v in ul:
                hh = np.interp(v, u, h); rj = np.array([np.interp(v, u, r[:, int(round(a / (2 * np.pi) * NTH)) % NTH]) for a in self.A]); sw = d[0] * ca + d[1] * sa; q = np.maximum(rj + self.gap + .05, rj + self.gap + .16 * v + sw * (.35 + .65 * v)) + .03 * np.sin(11 * self.A) * v
                W.append(hip + s * (np.stack([q * ca, q * sa, np.full(len(ca), hh)], -1) @ F.T))
            self.P.append(np.array(W))
    def show(self, i): self.sh.set(self.P[i])


# ------------------------------------------------------------------ one person
class Folk:
    """name from WHO; fn(t) -> pose (see even-if/rig.py BASE), feet = rig.Feet. plat(t) -> 4x4 for whatever they stand on (a boat deck, or a throw through the air)."""
    def __init__(self, n, fn, feet, parent=None, k=0., blinks=(), alive=1., snap=(), head=1., sack=False, robe=True, cloak=True, wet=0., tag="", plat=None, spring=True):
        self.n, self.w, self.plat, self.head = n, WHO[n], plat, head; self.base = grp(parent); self.a = rbx_import.import_avatar(os.path.join(AV, "np_" + n), n + tag); self.a["root"].parent = self.base; self.s = self.w["size"]
        self.p = rig.Person(n, "np_" + n, fn, feet, k, blinks, alive, spring); self.fn = fn; w = self.w; self.cl = []
        img = next(x for x in self.a["parts"]["Head"].data.materials[0].node_tree.nodes if x.type == "TEX_IMAGE"); self.img = img; self.low = {o.name[len(n + tag) + 1:].split(".")[0]: o for o in self.a["collection"].objects if o.name[len(n + tag) + 1:].split(".")[0] in ("Left Forearm", "Right Forearm", "Left Shin", "Right Shin")}
        dk = 1 - .32 * wet
        if wet:
            for o in self.a["collection"].objects:
                if o.type == "MESH":
                    for m in o.data.materials: b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .55 if "Head" in o.name else .3; b.inputs["Specular IOR Level"].default_value = .25 if "Head" in o.name else .5
        if robe:
            self.skirt = Skirt(mat("#ffffff", .85 - .42 * wet, tex=robetex(n), spec=.1 + .3 * wet), w["length"], parent=self.base); self.cl.append(self.skirt)
            z = dict(short=(.55, .60), mid=(.95, .66), long=(1.0, .68))[w["sleeve"]]; tx = mat(w["base"], .85 - .42 * wet, spec=.1 + .3 * wet); tr = mat(w["trim"], .8)
            for kk, side in ((-1, "Left"), (1, "Right")):              # sleeves: open tubes around the upper arm, wider at the end
                o = self.a["parts"][side + " Arm"]; lathe([(0, 1.065), (.40, 1.06), (.53, 1.045), (.565, .95), (.58, .6), (z[1], 1.0 - z[0]), (z[1] - .045, 1.0 - z[0])], tx, o, 32, 6.); lathe([(z[1] - .01, 1.0 - z[0] + .10), (z[1] + .012, 1.0 - z[0] + .09), (z[1] + .014, 1.0 - z[0] + .015), (z[1] - .03, 1.0 - z[0] - .004)], tr, o, 32, 6.)
                if w["sleeve"] == "long": f = self.low[side + " Forearm"]; lathe([(.55, -.02), (.60, -.25), (.70, -.55), (.66, -.56)], tx, f, 32, 6.); lathe([(.665, -.44), (.695, -.45), (.715, -.55), (.68, -.57)], tr, f, 32, 6.)
            bm, b2 = mat(w["belt"], .7), mat(w["belt2"], .5); T_ = self.a["parts"]["Torso"]
            if w["rope"]:
                th = np.linspace(0, 2 * np.pi, 160); q_ = (np.abs(np.cos(th) / 1.07) ** 5 + np.abs(np.sin(th) / .57) ** 5) ** (-1 / 5)
                for ph in (0, np.pi): tube(np.stack([(q_ + .035 * np.cos(38 * th / 2 + ph)) * np.cos(th), (q_ + .035 * np.cos(38 * th / 2 + ph)) * np.sin(th), -.86 + .05 * np.sin(38 * th / 2 + ph)], 1), .05, bm, T_, 8, caps=False)
                for x in (.24, .40): tube(bez((.32, .62, -.86), (x, .70, -1.05), (x + .03 * (x - .3) * 10, .72, -1.50)), .05, bm, T_, 8)
                ball(.11, bm, T_, loc=(.32, .64, -.86), seg=14)
            else:
                V = [np.stack([rrect(1.0 + d, .5 + d, 5.) * DIR[:, 0], rrect(1.0 + d, .5 + d, 5.) * DIR[:, 1], np.full(NTH, z)], -1) for d, z in ((.0, -1.0), (.085, -.99), (.095, -.84), (.085, -.69), (.0, -.68))]; mesh(np.concatenate(V), gridfaces(5, NTH, True), bm, True, T_)
                for z in (-.95, -.73): V = [np.stack([rrect(1.0 + d, .5 + d, 5.) * DIR[:, 0], rrect(1.0 + d, .5 + d, 5.) * DIR[:, 1], np.full(NTH, z + e)], -1) for d, e in ((.08, -.025), (.112, -.02), (.112, .02), (.08, .025))]; mesh(np.concatenate(V), gridfaces(4, NTH, True), b2, True, T_)
            if w["cloak"] and cloak:
                m = mat("#ffffff", .85 - .5 * wet, tex=stripetex(n, w["cloak"]), spec=.1 + .4 * wet); self.cloak = Cloak(m, 2.05, self.base)
                for kk in (-1, 1):                                     # over each shoulder and down the front
                    x0, x1 = (.40, 1.07) if kk > 0 else (-1.07, -.40); path = [(-.58, .7), (-.60, 1.0), (-.45, 1.09), (0, 1.10), (.45, 1.09), (.63, 1.0), (.64, .6), (.65, .1), (.66, -.5), (.66, -.98)]; sh = Sheet(10, 6, m, False, self.a["parts"]["Torso"], uv=(.3, 1)); sh.set([[(x + (.10 * kk * max(0, .2 - z_) * (abs(x) < .8)), y, z_) for x in np.linspace(x0, x1, 6)] for y, z_ in path])
            else: self.cloak = None
        else: self.skirt = self.cloak = None
        self.sack = None
        if sack: from actors import sackcloth; self.sack = Skirt(sackcloth(), min(w["length"], 1.90) - .13, margin=.15, flare=.10, parent=self.base, chest=True, uv=(2.5, 1.6), fold=1.2); self.cl.append(self.sack); lathe([(1.13, -.93), (1.16, -.90), (1.16, -.80), (1.13, -.77)], mat("#4a3018", .9), self.a["parts"]["Torso"], 48, 6., squash=(1, .56))

    def bake(self, fps, n):
        self.fr = self.p.bake(fps, n)
        for i, (fr, bend, info) in enumerate(self.fr):
            info["hem"] = self.fn(i / fps).get("hem", 0.)
            q = self.p.raw(i / fps) if "fk" in self.fn(i / fps) else None
            if q:                                                      # legs posed directly: flying through the air, sitting in a hammock
                w = q["fk"][4] if len(q["fk"]) > 4 else 1.; info["air"] = q.get("air", True)
                for (nm, th, kn) in (("Left", q["fk"][0], q["fk"][1]), ("Right", q["fk"][2], q["fk"][3])): a, b, c = fr["joints"][nm + " Leg"]; fr["joints"][nm + " Leg"] = [a * (1 - w) + r_(th) * w, b * (1 - w), c * (1 - w)]; bend[nm + " Shin"] = bend[nm + " Shin"] * (1 - w) + kn * w
        for c in self.cl: c.bake(self.fr, self.s, fps)
        if self.cloak: self.cloak.bake(self.skirt, self.s, fps)
        return self

    def show(self, i, t):
        fr, bend, _ = self.fr[i]; s = self.s
        if self.plat: setm(self.base, self.plat(t))
        tf(self.a["root"], (fr["loc"][0], fr["loc"][1], fr["loc"][2] * s), Rz(fr["yaw"]), s)
        for n, j in self.a["joints"].items():
            if n in fr["joints"]:
                a, b, c = fr["joints"][n]; R = rig._xyz((a, b, c)) if n in ("Torso", "Head") else Ry(b) @ Rz(c) @ Rx(a); o = np.array(j.get("o") or tuple(j.location)); j["o"] = tuple(o); tf(j, o, R, self.head if n == "Head" else 1.)
        for n, o in self.low.items(): tf(o, rot=Rx(r_(bend[n]) * (1 if "Forearm" in n else -1)))
        f = os.path.join(faces.DIR, fr["face"] + ".png"); self.img.image = bpy.data.images.load(f, check_existing=True)
        for c in self.cl: c.show(i)
        if self.cloak: self.cloak.show(i)

    def spot(self, i):
        """Places in the space they stand in: head, chest, l, r (hands)."""
        fr, bend, _ = self.fr[i]; return rig.spots(fr, bend, self.s)


def still(x, y, yaw, s, w=.5): return rig.Feet(x, y, yaw, s, w)
