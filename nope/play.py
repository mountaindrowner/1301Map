"""The stage manager: which shot runs when, where the camera is, and everyday poses. Times inside a shot start at 0."""
import json
from people import *
from places import *
import talk
J = json.load(open(os.path.join(HERE, "audio", "timings.json"))); ENV = json.load(open(os.path.join(HERE, "audio", "env.json"))); FPS = 24; TOTAL = J["total"]; NF = int(round(TOTAL * FPS))
S_, E_ = {l["n"]: l["start"] for l in J["lines"]}, {l["n"]: l["end"] for l in J["lines"]}; WD_ = {l["n"]: l["words"] for l in J["lines"]}; CUE = J["cues"]; CUTS = []


def cut(name, start):
    """A new picture begins at `start` (seconds of the whole video)."""
    def d(fn): CUTS.append([name, round(max(0, start) * FPS), fn]); return fn
    return d


def table():
    c = sorted(CUTS, key=lambda q: q[1]); return [(n, f, (c[i + 1][1] if i + 1 < len(c) else NF), fn) for i, (n, f, fn) in enumerate(c)]


class Shot:
    def __init__(self, name, f0, f1, look="day", fov=30, **lk):
        self.name, self.f0, self.f1, self.n, self.T = name, f0, f1, f1 - f0, f0 / FPS; self.d = self.n / FPS; self.ups = []; self.cam = Cam(fov); self.folks = []; self.near = 0
    def light(self, name="day", **kw): self.L = light(name, **kw); return self.L
    def S(self, n): return S_[n] - self.T
    def E(self, n): return E_[n] - self.T
    def W(self, n, i=None): w = [(a, b - self.T, c - self.T) for a, b, c in WD_[n]]; return w if i is None else w[i]
    def cue(self, k, i=None): v = CUE[k]; return (v[i] if i is not None else v) - self.T if not isinstance(v, list) or i is not None else [q - self.T for q in v]
    def up(self, f): self.ups.append(f); return f
    def talk(self, n, t, gain=1.):
        """Mouth of a 3D face while line n is spoken."""
        u = (t - self.S(n)) * 48; e = ENV[str(n)]
        if not 0 <= u < len(e): return dict(open_=0., wide=.5)
        o = float(np.interp(u, np.arange(len(e)), e)); m = talk.mouth(self.W(n), t); return dict(open_=min(1, gain * o * (.95 if m == "a" else .75 if m == "o" else .5 if m == "e" else .12)), wide=dict(a=.55, o=.05, e=.95).get(m, .5))
    def beat(self, n, t): return talk.beat(self.W(n), t)
    def says(self, n, t): return talk.mouth(self.W(n), t)
    def folk(self, n, fn, x=0., y=0., yaw=0., feet=None, w=.5, **kw):
        g = lambda t: dict(dict(x=x, y=y, yaw=yaw), **fn(t)); f = Folk(n, g, feet or still(x, y, yaw, WHO[n]["size"], w), tag="_%d" % len(self.folks), **kw).bake(FPS, max(2, self.n)); f.p.spring; self.folks.append(f); self.ups.append(lambda t, i, f=f: f.show(i, t)); return f
    def worm(self, loc, yaw=0., scale=.22, k=1., fn=None, parent=None, **kw):
        """The Worm waiting in the background, a little bored."""
        w = Worm(parent, scale=scale); self.ups.append(lambda t, i: w.set(loc, yaw, t, k=k, **{**dict(gx=.5 * math.sin(.9 * t + k), lid=.25, brow=(.1, 0, .15 * math.sin(.8 * t + k)), smile=.15, side=.12 * math.sin(1.1 * t + k)), **kw, **(fn(t) if fn else {})})); return w
    def frame(self, p, w, yaw=0., el=4., fy=.36, fx=.47, roll=0., fov=None):
        """Camera so that place p sits fx from the left and fy from the top, with w units of world across the picture at that distance."""
        v = fov or self.cam.v; h = w * 16 / 9; d = h / 2 / math.tan(r_(v) / 2); a, e = r_(yaw), r_(el); q = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); right = np.array([-math.cos(a), math.sin(a), 0]); up = np.cross(right, -q)
        at = np.array(p, float) - up * (.5 - fy) * h - right * (fx - .5) * w; self.cam.look(at + q * d, at, roll, v); self.cam.c.clip_start = max(.1, d - self.near) if self.near else .1
    def run(self, i): t = i / FPS; [u(t, i) if u.__code__.co_argcount - len(u.__defaults__ or ()) >= 2 else u(t) for u in self.ups]


# ------------------------------------------------------------------ poses
CROSS = dict(las=16, ras=30, lat=80, rat=80, lar=5, rar=5, le=80, re=84)
HIPS = dict(las=-18, ras=-18, lar=42, rar=42, lat=-10, rat=-10, le=82, re=82)
PRAY = dict(las=48, ras=48, lat=38, rat=38, lar=2, rar=2, le=72, re=72)
def mix(a, b, u):
    k = set(a) | set(b); return {q: (a.get(q, rig.BASE.get(q, 0)) * (1 - u) + b.get(q, rig.BASE.get(q, 0)) * u) if not isinstance(a.get(q, b.get(q)), str) else (a if u < .5 else b).get(q, rig.BASE.get(q)) for q in k}
def headspot(x, y, yaw, s, dx=0., dy=0., dz=0.):
    """A place near the head of someone standing at (x, y): dx to their right (+x when they face us), dy in front, dz up, in body units from the middle of the head."""
    a = r_(yaw); return (x + s * (dx * math.cos(a) - dy * math.sin(a)), y + s * (dx * math.sin(a) + dy * math.cos(a)), s * (4.55 + dz))
def ears(x, y, yaw, s, u=1.): return dict(lato=(*headspot(x, y, yaw, s, -1.02, .12, -.02), u), rato=(*headspot(x, y, yaw, s, 1.02, .12, -.02), u))
def salute(x, y, yaw, s, u=1.): return dict(rato=(*headspot(x, y, yaw, s, .78, .70, .42), u))
def blinks(seed, dur): rg = random.Random(seed); t, o = rg.uniform(.3, 2.2), []; exec("while t < dur:\n o.append(t); t += rg.uniform(1.8, 3.8)", {"rg": rg, "dur": dur, "o": o, "t": t}); return o
def onoff(t, a, b, d=.18): return smooth((t - a) / d) * (1 - smooth((t - b) / d))


# ------------------------------------------------------------------ more shared pieces
def sp(s, n, t, g=4.): return dict(mouth=s.says(n, t), nod=-g * s.beat(n, t))
def add(a, **b): q = dict(a); [q.__setitem__(k, (q.get(k, 0) + v) if isinstance(v, (int, float)) and k not in ("lid",) else v) for k, v in b.items()]; return q
def ft(s, n, t, g=1.1): m = s.talk(n, t); return dict(talk=m["open_"] * g, pucker=(1 - m["wide"]) * .6)
KNEEL = dict(hip=1.49, fk=(0, 90, 0, 90), air=False)
SITG = dict(hip=1.0, fk=(88, 86, 88, 90), air=False)
def bar(b, x, y, z, t, sc=.9, k=0.): tf(b, (x - .58 * sc, y - .14 * sc, z - .10 * sc), (6 * math.sin(2 * t + k), 90, 14), sc); return z + .40 * sc
def lying(x, y, z, yaw, roll, s): return M4((x, y, z)) @ M4(rot=(0, 0, yaw)) @ M4(rot=(0, roll, 0)) @ M4(rot=(90, 0, 0))


class Rain:
    def __init__(self, area=(-14, 14, -14, 9), H=16., n=420, seed=1, slant=.18):
        rg = np.random.default_rng(seed); x, y, z = rg.uniform(area[0], area[1], n), rg.uniform(area[2], area[3], n), rg.uniform(0, H, n); L = rg.uniform(.5, 1.0, n); V, F = [], []
        for k in (0, 1):
            for a, b, c, l in zip(x, y, z + k * H, L): o = len(V); V += [(a - .018, b, c), (a + .018, b, c), (a + .018 + slant * l, b, c + l), (a - .018 + slant * l, b, c + l)]; F.append((o, o + 1, o + 2, o + 3))
        self.H, self.sl = H, slant; self.ob = noshadow(mesh(V, F, mat("#d8e8f8", .5, emit=.35), False)); self.ob.visible_diffuse = self.ob.visible_glossy = False
    def show(self, t, v=26.): d = (v * t) % self.H; self.ob.location = (-self.sl * d, 0, -d)


def stormsky(s, n=7):
    [cloud((x, -70 - 6 * (i % 2), 26 + 5 * (i % 3)), 5.5, "#5c6b7e", i) for i, x in enumerate(np.linspace(-38, 38, n))]


class Voyage:
    """Sea, boat and everybody on it. M(t) is the deck, in the world."""
    def __init__(self, s, amp=.55, big=None, x=lambda t: 0., y=0., yaw=0., scale=1.75, up=1.25, k=.85, rain=True, sail=True, calm=False, foam=.9, wind=.7, L=6.5, xr=None, y1=24):
        self.s = s; c = ("#1b5f8f", "#3f93b8", "#eaf6fb") if not calm else ("#1a86cf", "#4fc0ec", "#ffffff"); a = xr or (-46, 46); self.sea = Sea(amp, 46, 104, c=c, y0=-90, y1=y1, foam=foam, big=big, x0=a[0], x1=a[1]); self.boat = Boat(sail, scale); self.t0 = 5.
        yw = yaw if callable(yaw) else (lambda t: yaw); self.M = lambda t: ride(self.sea, x(t), y, t, yw(t), L, 2.6, k, up); self.rain = Rain() if rain else None
        def go(t, i): self.sea.show(t); self.boat.show(self.M(t), t, wind); self.rain and self.rain.show(t)
        s.up(go)
    def lean(self, t): R = self.M(t)[:3, :3]; return math.degrees(math.asin(np.clip(R[2, 0], -1, 1))), math.degrees(math.asin(np.clip(R[2, 1], -1, 1)))
    def at(self, p, t): return (self.M(t) @ np.array([*p, 1.]))[:3]
    def crew(self, n, fn, x, y, yaw=0., **kw):
        """Somebody on deck: he leans against the tilt of the boat."""
        def g(t): a, b = self.lean(t); c, d = math.cos(r_(yaw)), math.sin(r_(yaw)); q = fn(t); q["roll"] = q.get("roll", 0) + .55 * (a * c + b * d); q["pitch"] = q.get("pitch", 0) + .45 * (b * c - a * d); return q
        return self.s.folk(n, g, x, y, yaw, plat=self.M, **kw)
