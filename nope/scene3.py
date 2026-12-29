from play import *
S, E, Q = S_, E_, CUE
STORM = dict(fill=1.1, fillc="#e8f0ff")


@cut("19", S[19] - .16)
def _(s):                                                              # God talked to the wind: the Storm cracks his knuckles
    s.light("day", sky=("#cfe0ec", "#8fb2cc", "#5d86ac")); sea = Sea(.2, 60, 90, y0=-140, y1=24); st = Storm(scale=1.0); c = s.cue("crack"); [cloud((x, -110, z), q, "#dfe8f0", i) for i, (x, z, q) in enumerate(((-24, 26, 6), (22, 34, 6)))]; bt = Boat(True, .5)
    w = Worm(None, scale=.34); b = barrel(None, s=.9)
    def up(t, i):
        sea.show(t); g = smooth((t - .5) / .35); k = boing(t, c, 1, 4, 5); x = .62 - .24 * g - .12 * smooth((t - c + .05) / .08); z = -.55 + .10 * math.sin(3 * t); ro = 30 * math.sin(14 * (t - c)) * math.exp(-4 * max(0, t - c)) if t > c else 0
        st.set((0, 0, 7.4), 0, t, hands=((-2.7 * (1 - g) - x * g, .9 + 1.6 * g, -1.05 * (1 - g) + z * g), (2.7 * (1 - g) + x * g, .9 + 1.6 * g, -1.05 * (1 - g) + (z + .12 * k) * g)), squash=.06 * k, smile=.55, brow=(.1 + .3 * boing(t, c, 1, 2, 4), .35, .2), lid=.12, tilt=3 * math.sin(2 * t) + 3 * k, gy=0, open_=.0); bt.show(ride(sea, 1.4, -22, t, 0, 2, .8, .8, .3), t, .4)
        q = float(sea.h(np.array(-2.4), np.array(4.), t)); wz_ = bar(b, -2.4, 4., q, t); w.set((-2.4, 4., wz_), 0, t, gx=.4, gy=.8, turn=14, brow=(.4, 0, 0)); s.frame((0, 0, 7.3), 7.0 - .7 * smooth(t / s.d), 0, -2, fy=.33, fx=.5)
    s.up(up)


@cut("20a", S[20] - .14)
def _(s):                                                              # "On it!"
    s.light("storm", **STORM); st = Storm(scale=1.0); stormsky(s); a = s.S(20); R = Rain(); sea = Sea(.5, 60, 90, y0=-140, y1=24, c=("#1b5f8f", "#3f93b8", "#eaf6fb"))
    s.worm((-2.3, 3.0, 4.0), -10, .3, 1) if False else None
    s.up(lambda t, i: (sea.show(t), R.show(t), st.set((0, 0, 7.4 + boing(t, a - .1, .6, 2.6, 5)), 0, t, hands=(None, (2.6 - 1.15 * pop(t, a - .1, .3), .9 + .9 * pop(t, a - .1, .3), -1.05 + 2.25 * pop(t, a - .1, .3))), squash=-.14 * boing(t, a - .1, 1, 3, 5), smile=.9, brow=(.5, 0, 0), pit=4, **s.talk(20, t)), s.frame((0, 0, 7.3), 6.4 - .5 * pop(t, a - .1, .4), 0, -2, fy=.34, fx=.5)))


def giant(t0, v=9., A=11., w=6.5): return lambda x, y, t: A * np.exp(-((x - (t0 - t) * -v) / w) ** 2)


def coaster(s, tw):
    """Up a giant wave and down the other side. tw = when the boat is on top."""
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .45, y1=8., big=lambda x, y, t: 13.5 * np.exp(-((x + 10.5 * (tw - t)) / 7.5) ** 2) * (1 - .25 * np.clip((y + 6) / 60, -1, 1) ** 2), scale=1.5, up=1.0, k=1.0, L=4.5, xr=(-40, 40)); return V


def cling(s, V, tw, names=("sail1", "captain", "sail3"), xs=(-4.6, .3, 4.6)):
    for j, (n, x) in enumerate(zip(names, xs)):
        def m(t, j=j): h = smooth((t - tw + .1) / .25) * (1 - smooth((t - tw - .75) / .3)); return dict(mood="worried" if t < tw - .1 else "awe", mouth="a" if h > .4 or math.sin(5 * t + j) > .4 else "o", las=100 + 62 * h + 6 * math.sin(11 * t + j), ras=100 + 62 * h + 6 * math.sin(12 * t + 2 * j), lar=18, rar=18, le=30 - 20 * h, re=30 - 20 * h, hip=1.86 - .16 * h + .14 * math.sin(math.pi * np.clip((t - tw - .2) / .4, 0, 1)), turn=(12, 0, -12)[j] + 5 * math.sin(4 * t + j), nod=-10 * h)
        V.crew(n, m, x, .5, 0, k=j * 1.3, cloak=False)


@cut("20b", Q["boom"] - .02)
def _(s):                                                              # BOOM. The boat goes up a wave like a roller coaster
    tw = 1.05; V = coaster(s, tw); st = Storm(scale=1.25); cling(s, V, tw); w = Worm(None, scale=.42)
    def up(t, i):
        p = V.at((0, 0, 3), t); st.set((.8, -7, 22.5 + .3 * math.sin(7 * t)), 0, t, hands=((-2.6, 1.2, .3 + .9 * math.sin(9 * t)), (2.6, 1.2, .3 - .9 * math.sin(9 * t))), smile=.9, brow=(.3, .4, 0), open_=.5, squash=.08 * math.sin(9 * t), pit=14); setm(w.root, np.eye(4)); w.set((0, 0, 0), 0, t, side=-.1, gy=.4, brow=(.8, -.3, 0), open_=.4, wide=.1, tail=.3); bpy.context.view_layer.update(); setm(w.root, V.M(t) @ M4((-10.05, 0, 4.95)) @ np.array(w.root.matrix_basis))
        zc = 5.5 + .62 * (p[2] - 3); s.frame((0, 0, zc + 2.2), 21, 0, 4, fy=.44, fx=.5, roll=2 * math.sin(6 * t) + 3 * boing(t, 0, 1, 7, 4))
    s.up(up)


THROW = lambda t, a, p, v, g=16.: np.array(p, float) + np.array(v, float) * max(0, t - a) - np.array([0, 0, .5 * g * max(0, t - a) ** 2])


def splash(s, at, a, n=34, size=1., seed=2):
    """Drops flying up at time a around a place."""
    rg = random.Random(seed); W_ = mat("#eef9ff", .3, spec=.5); D = [(ball(rg.uniform(.10, .30) * size, W_, seg=10), rg.uniform(0, 6.28), rg.uniform(.6, 3.2) * size, rg.uniform(4, 10) * size ** .5) for _ in range(n)]
    def up(t, i):
        d = t - a
        for b, q, v, w in D: z = .1 + w * d - 9 * d * d; tf(b, (at[0] + v * math.cos(q) * d, at[1] + v * math.sin(q) * d, at[2] + z), None, 1 if 0 < d and z > -.3 else .001)
    s.up(up)


@cut("21", S[21] - .14)
def _(s):                                                              # everything goes off the boat
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .42, yaw=0, L=6.5); ts = s.cue("toss"); hs = [ts[0] - .62, ts[1] - .60, ts[2] - .58]
    B1, T1, L1 = barrel(None, s=1.25), table_like(), lunch()
    def heave(a, k=1): return lambda t: (lambda u, v: dict(mood="worried", mouth="o" if v > .2 and t < a + .5 else "", las=62 * u + 95 * v, ras=62 * u + 95 * v, lar=2, rar=2, le=44 * u * (1 - v), re=44 * u * (1 - v), pitch=-9 * u * (1 - v) + 12 * v * math.exp(-2.5 * max(0, t - a)), hip=1.94 - .16 * u * (1 - v), turn=k * 8 * math.sin(2 * t)))(smooth((t - a + .75) / .35), smooth((t - a + .07) / .14) * (1 - smooth((t - a - .8) / .4)))
    f = [V.crew("sail1", heave(hs[0]), 2.6, .7, 0, k=1.), V.crew("captain", heave(hs[1]), -1.9, .4, 0, k=2.)]; [splash(s, (p[0], p[1], 0), a, seed=j) for j, (p, a) in enumerate((((3.4, 8.2), ts[0]), ((-2.0, 8.4), ts[1])))]
    w = s.worm((0, 0, 0), 0, .30, 1, brow=(.6, -.2, 0), lid=0)
    s.ups.pop()
    def up(t, i):
        for o, g, a, pos, vel, sp_, off in ((B1, f[0], hs[0], (2.6, 2.2, 5.6), (.9, 9., 4.2), 300, (0, 1.2, -.5)), (T1, f[1], hs[1], (-1.9, 2.4, 5.9), (-.2, 9., 4.2), -260, (0, 1.2, -.3))):
            q = g.spot(i); h = (q["l"][0] + q["r"][0]) / 2; h = V.at(h + np.array(off), t); p = h if t < a else THROW(t, a, V.at((q["l"][0] + q["r"][0]) / 2 + np.array(off), t) * 0 + np.array(pos) + [0, 0, 1.2], vel, 17); tf(o, p, (-sp_ * max(0, t - a), 0, 0 if o is B1 else 8), 1.)
        tf(L1, (0, 0, -20)); p = V.at((.3, -2.2, 0), t); w.set(V.at((5.4, 3.6, 2.35), t), 6, t, gx=-.6, gy=.2, turn=-14, brow=(.6, -.2, 0), lid=0); s.frame((.3, 0, 6.0), 9.6 - .3 * t, 0, 7, fy=.36, fx=.5, roll=2.2 * math.sin(2.3 * t))
    s.up(up)


def table_like(): g = grp(); box((2.6, 1.5, .2), WD("#a06c40", 3), g, (0, 0, .5), bev=.05); [box((.2, .2, 1.3), mat("#7a4c2a", .85), g, (x, y, -.2), bev=.04) for x in (-1.1, 1.1) for y in (-.5, .5)]; return g
def lunch(s=1.):
    g = grp(None, scale=s); ball(.52, mat("#d9543f", .85), g, (0, 0, 0), squash=(1, .85, .8)); [blob([(0, 0), (k * .5, .42), (k * .62, .16)], mat("#d9543f", .85), .07, g, loc=(0, .05, .36)) for k in (-1, 1)]; ball(.13, mat("#c94632", .85), g, (0, .05, .42)); [ball(.075, mat("#fff1dc", .8), g, (.34 * math.cos(q) * .9, .40, .26 * math.sin(q)), squash=(1, .5, 1), seg=8) for q in np.linspace(0, 6.28, 6)[:-1]]; tube(bez((.2, .1, .35), (.55, .15, .7), (.75, .1, 1.1)), [.13] * 14 + [.10, .05], mat("#e8b56a", .8), g, 10); return g


@cut("22", S[22] - .30)
def _(s):                                                              # "Not my lunch!" in slow motion
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .30, L=6.5); L1 = lunch(1.05); sl = lambda t: t * .5; W_ = WHO["sail3"]["size"]; a = .15; sp0 = s.cue("lunch")
    def pos(t): u = np.clip(t / (sp0 + .1), 0, 1); return np.array([-1.5 - .9 * u, 2.6 + 1.0 * u, 7.1 + 1.6 * u - 5.2 * u ** 2.4])
    f = V.crew("sail3", lambda t: dict(mood="awe", mouth=s.says(22, t) or "o", x=.8 - 1.0 * smooth(t / 1.6), lato=(-2.2 - .5 * smooth(t / 1.8), 2.0 + .5 * smooth(t / 1.8), 6.0 - .8 * smooth(t / 1.9), smooth((t + .1) / .5)), ras=-20 - 20 * smooth(t), rar=50, re=30, turn=10, nod=4 + 8 * smooth(t / 1.8), pitch=18 * smooth(t / 1.6), roll=8 * smooth(t / 1.6), gx=-.5, gy=.2), .8, .6, 12, k=1.); splash(s, (-2.7, 4.2, 2.2), sp0 + .1, 22, .8); w = Worm(None, scale=.30)
    s.up(lambda t, i: (tf(L1, pos(t), (40 * t, 60 * t, 30 * t), 1), w.set(V.at((4.2, 3.7, 2.35), t), 0, t * .5, gx=-.7, gy=.6, turn=-16, brow=(.9, -.4, 0), lid=0, open_=.3, wide=0), s.frame((-.7, .6, 5.9), 6.6 - .3 * t, -4, 4, fy=.37, fx=.5, roll=-3 + 2 * t)))


def below(s, roll=lambda t: 9 * math.sin(1.7 * t), props=True):
    """In the dark room under the deck; the whole room tips and the camera goes with it."""
    L = s.light("below", amb=.95, fill=.85, fillc="#ffe2bd", sky=("#6a5444", "#4e3e34", "#3a2e28")); g, l = hold(); lamp((3.0, 5.5, 7.8), "#ffd090", 620, .6); lamp((1.6, 1.8, 7.6), "#ffc060", 90, .4, False); lamp((-4, 3, 6), "#7fa4d8", 160, 1., False); s.up(lambda t, i: tf(l, (1.6, -1.6, 8.2), (0, -1.7 * roll(t - .15), 0))); return roll


@cut("23", S[23] - .14)
def _(s):                                                              # asleep, sliding from wall to wall
    X = lambda t: 1.35 * math.sin(2 * math.pi * (t + .2) / 2.0); R = below(s, lambda t: -11 * math.sin(2 * math.pi * (t + .38) / 2.0)); W_ = WHO["jonah"]["size"]; hit = s.cue("slide"); bub = ball(.34, mat("#d9f0ff", .1, spec=.9), None, seg=20)
    f = s.folk("jonah", lambda t: dict(mood="happy", lid=1., hip=1.99, fk=(4, 8, 2, 6), las=14, ras=6 + 6 * math.sin(3 * t), rat=10, lat=30, lar=6, le=70, re=20, nod=-6 + 5 * math.sin(3.1 * t), tilt=10 * math.cos(2 * math.pi * (t + .2) / 2.0), mouth="o" if math.sin(3.1 * t) > 0 else ""), 0, 0, 0, feet=still(0, 0, 0, W_), k=.4, plat=lambda t: M4((X(t) - 2.9, .6, .62)) @ M4(rot=(0, 0, -90)) @ M4(rot=(0, 34, 0)) @ M4(rot=(90, 0, 0)) @ M4(rot=(0, 0, 180)) if False else M4((X(t) - 3.0, .4, 1.25)) @ M4(rot=(0, 90, 0)) @ M4(rot=(0, 0, 30)), blinks=[])
    crate_ = crate(None, (0, 0, 0), None, .9)
    def up(t, i):
        x = X(t); tf(crate_, (np.clip(x * 1.25, -2, 1.9) + (3.0 if False else 0), -2.4, 0), (0, 0, 8)); H = f.spot(i)["head"]; M = f.plat(t); p = (M @ np.array([*(H[0] + H[1] @ np.array([.12, .78, -.18])), 1.]))[:3]; tf(bub, p, None, (.4 + .75 * (.5 + .5 * math.sin(3.1 * t)),) * 3); s.frame((0, 0, 1.9), 9.2, 0, 16, fy=.42, fx=.5, roll=R(t))
    s.up(up); s.worm((-3.6, 0.6, 0), -10, .30, 1, lid=.4, gx=.5, turn=10, fn=lambda t: dict(loc=None) if False else {})


def wetcap(s, fn, x, y, yaw, **k):
    f = s.folk("captain", fn, x, y, yaw, wet=1., k=2., **k); tfh = tinyfish(None, .85, "#ff9a3a"); W_ = mat("#cfeaff", .1, spec=.8); dr = [(ball(.07, W_, squash=(1, 1, 1.5), seg=8), random.Random(j).uniform(-1.3, 1.3), random.Random(j + 40).uniform(0, 1)) for j in range(5)]
    def up(t, i):
        H = f.spot(i)["head"]; p = H[0] + H[1] @ np.array([0, .10, 1.62]); flp = 16 * math.sin(16 * t) * max(0, math.sin(2.1 * t)) ; tf(tfh, p + [0, 0, .10 * abs(math.sin(8 * t)) * max(0, math.sin(2.1 * t))], (0, flp, yaw + 8))
        for b, dx, ph in dr: u = (1.3 * t + ph) % 1; tf(b, H[0] + [dx, .75, -1.0 - 4.6 * u * u], None, 1)
    s.up(up); return f


@cut("24", S[24] - .16)
def _(s):                                                              # "How are you SLEEPING?"
    R = below(s); W3 = s.W(24, 3)[1]
    wetcap(s, lambda t: add(dict(sp(s, 24, t, 3), mood="angry" if t > W3 - .15 else "worried"), las=24 + 40 * smooth((t - W3 + .15) / .15), ras=24 + 40 * smooth((t - W3 + .15) / .15), lar=34, rar=34, le=60, re=60, lat=-30, rat=-30, pitch=5 * smooth((t - W3 + .1) / .15), roll=-.4 * R(t)), 0, 0, 0, blinks=[.5]); s.worm((-2.4, 1.2, 0), -14, .28, 2, gx=.5, gy=.7, turn=16); s.up(lambda t, i: s.frame((0, .4, 5.4), 4.8 - .5 * smooth((t - W3 + .15) / .2), 0, 2, fy=.38, fx=.5, roll=.45 * R(t)))


def jsit(s, fn, x=0., y=.6, yaw=0., **k): cr = crate(None, (x, y - .35, 0), (0, 0, 4)); cr.scale = (1.7, 1.3, .50); return s.folk("jonah", lambda t: dict(SITG, **fn(t)), x, y, yaw, k=.4, **k)


@cut("25a", S[25] - .16)
def _(s):                                                              # he sits up: "This one's my fault."
    R = below(s)
    jsit(s, lambda t: add(dict(sp(s, 25, t), mood="neutral", lid=.75 - .4 * smooth((t - .15) / .3), pitch=-62 * (1 - smooth((t + .05) / .35)) - 3, las=-16, ras=-16 + 90 * bump(t, .5, .75, 1.3, 1.6), re=20 + 30 * bump(t, .5, .75, 1.3, 1.6), le=8, lar=12, rar=12, tilt=6, roll=-.3 * R(t)), turn=5 * math.sin(2 * t)), 0, 0, 0, blinks=[1.2]); s.worm((2.5, .8, 0), 18, .28, 2, gx=-.5, gy=.4, turn=-16); s.up(lambda t, i: s.frame((0, .4, 3.75), 5.2 - .2 * t, 5, 6, fy=.40, fx=.5, roll=.45 * R(t)))


@cut("25b", WD_[25][5][1] - .10)
def _(s):                                                              # "I'm running from God."
    R = below(s); jsit(s, lambda t: add(dict(sp(s, 25, t), mood="worried", las=-16, ras=-16, le=8, re=8, lar=12, rar=12, gx=.8 * smooth((t - .9) / .15), turn=-14 * smooth((t - .9) / .2), tilt=-5, roll=-.3 * R(t)), pitch=-3), 0, 0, 0, blinks=[1.5]); s.worm((-2.1, .8, 0), -18, .26, 2, gx=.5, gy=.4, turn=16); s.up(lambda t, i: s.frame((0, .4, 3.72), 3.9 - .15 * t, -5, 3, fy=.38, fx=.5, roll=.45 * R(t)))


@cut("26", S[26] - .14)
def _(s):                                                              # "The God who made the ocean?"
    R = below(s); wetcap(s, lambda t: add(dict(sp(s, 26, t, 3), mood="worried"), tilt=8 * smooth(t / .4), las=10, ras=10 + 60 * bump(t, .7, .95, 1.6, 1.9), rar=10 + 26 * bump(t, .7, .95, 1.6, 1.9), rat=-30, re=30, le=20, pitch=4, roll=-.4 * R(t)), 0, 0, 0, blinks=[1.1]); s.worm((2.2, 1.2, 0), 14, .28, 2, gx=-.5, gy=.7, turn=-16); s.up(lambda t, i: s.frame((0, .4, 5.4), 4.2 - .15 * t, 4, 1, fy=.38, fx=.5, roll=.45 * R(t)))


@cut("27", S[27] - .14)
def _(s):                                                              # "Yes."
    R = below(s); a = s.S(27); jsit(s, lambda t: dict(mouth=s.says(27, t), mood="neutral", lid=.25, nod=12 * bump(t, a - .05, a + .12, a + .2, a + .45), las=-16, ras=-16, le=8, re=8, lar=12, rar=12, roll=-.3 * R(t), pitch=-3), 0, 0, 0, blinks=[a + .55]); s.worm((2.1, .8, 0), 18, .26, 2, gx=-.5, gy=.4, turn=-16); s.up(lambda t, i: s.frame((0, .4, 3.72), 3.7, 0, 3, fy=.38, fx=.5, roll=.45 * R(t)))


@cut("28a", S[28] - .14)
def _(s):                                                              # "You ran away from him..."
    R = below(s); wetcap(s, lambda t: add(dict(sp(s, 28, t, 3), mood="worried"), tilt=-6, las=10, ras=52, rat=30, rar=6, re=92, le=16, pitch=2, gy=.5 * bump(t, .3, .5, 1.1, 1.3), roll=-.4 * R(t)), 0, 0, 0, blinks=[1.6]); s.worm((-2.2, 1.2, 0), -14, .28, 2, gx=.5, gy=.7, turn=16); s.up(lambda t, i: s.frame((0, .4, 5.4), 4.0 - .1 * t, -4, 1, fy=.38, fx=.5, roll=.45 * R(t)))


@cut("28b", WD_[28][5][1] - .10)
def _(s):                                                              # "...on the OCEAN?" everyone stops and looks
    R = below(s, lambda t: 6 * math.sin(1.7 * t) * math.exp(-.8 * t)); lk = s.cue("look"); lf = lambda t: smooth((t - lk + .1) / .18)
    wetcap(s, lambda t: add(dict(sp(s, 28, t, 3), mood="worried"), las=20, ras=20, lar=22, rar=16, lat=-30, rat=-30, le=50, re=50, turn=36, pitch=4), 2.0, -1.0, -28, blinks=[.6]); jsit(s, lambda t: dict(mood="worried", las=-16, ras=-16, le=8, re=8, lar=12, rar=12, gx=.6 * math.sin(3 * t) * (1 - lf(t)), nod=-2, pitch=-3), .15, 1.6, 0, blinks=[1.0])
    s.folk("sail1", lambda t: dict(mood="neutral", turn=50 - 90 * lf(t), nod=8, las=30, ras=30, le=60, re=60, gx=-.5 * lf(t)), -1.0, -2.0, 6, k=1.); s.folk("sail3", lambda t: dict(mood="neutral", turn=-40 + 88 * smooth((t - lk) / .2), nod=12, las=30, ras=30, le=60, re=60, gx=.5), -2.75, -.6, 14, k=3.); s.worm((-1.9, 2.5, 0), -20, .30, 2, fn=lambda t: dict(turn=60 * lf(t) - 20, gx=.6), gy=.5, lid=0); s.up(lambda t, i: s.frame((-.2, 0, 4.7), 7.6 - .5 * smooth(t / s.d), 0, 5, fy=.35, fx=.5, roll=.45 * R(t)))


@cut("29", S[29] - .16)
def _(s):                                                              # "I didn't think it through." Long pause. Thunder.
    R = below(s, lambda t: 5 * math.sin(1.7 * t)); th = s.cue("thunder"); fl = lamp((-3, 8, 6), "#dfeaff", 0, 1., False)
    jsit(s, lambda t: add(dict(sp(s, 29, t), mood="neutral" if t < th - .02 else "worried", lid=.12), las=-16, ras=-16, le=8, re=8, lar=12, rar=12, pitch=-3, roll=-.3 * R(t), turn=3 * math.sin(1.4 * t), gy=.9 * smooth((t - th - .1) / .1), tilt=4), 0, 0, 0, blinks=[1.15, 1.55]); s.worm((2.0, .8, 0), 14, .26, 2, gx=0, gy=0, turn=-10, lid=.4, fn=lambda t: {}); s.up(lambda t, i: (setattr(fl.data, "energy", 2600 * max(0, math.exp(-9 * max(0, t - th)) * (1 if t > th else 0) + .6 * (1 if th + .16 < t < th + .24 else 0))), s.frame((0, .4, 3.72), 3.9 - .35 * smooth(t / s.d), 0, 3, fy=.38, fx=.5, roll=.45 * R(t))))


@cut("30", S[30] - .16)
def _(s):                                                              # "Just throw me in." He sighs.
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .34, L=6.5); w = Worm(None, scale=.30); f = V.crew("jonah", lambda t: add(dict(sp(s, 30, t), mood="sad" if t < 1.6 else "neutral", lid=.35), las=4 + 14 * bump(t, .3, .6, 1.1, 1.4), ras=4 + 14 * bump(t, .3, .6, 1.1, 1.4), lar=6 + 34 * bump(t, .3, .6, 1.1, 1.4), rar=6 + 34 * bump(t, .3, .6, 1.1, 1.4), lat=-40 * bump(t, .3, .6, 1.1, 1.4), rat=-40 * bump(t, .3, .6, 1.1, 1.4), le=20, re=20, pitch=-4 * bump(t, 0, .2, .3, .6) + 5 * smooth((t - 1.4) / .5), nod=6 * smooth((t - 1.5) / .5), tilt=5), 0, .4, 0, k=.4, wet=.6, blinks=[.2, 1.8]); s.up(lambda t, i: (w.set(V.at((2.7, 3.7, 2.2), t), 0, t, gx=-.5, gy=.7, turn=-14), s.frame((0, .4, 6.0), 4.8 - .15 * t, 3, 3, fy=.37, fx=.5, roll=1.6 * math.sin(1.9 * t))))


@cut("31a", S[31] - .14)
def _(s):                                                              # "That seems rude."
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .34, L=6.5); V.crew("captain", lambda t: add(dict(sp(s, 31, t, 2), mood="worried", lid=.15), las=8, ras=8 + 40 * bump(t, .1, .35, .9, 1.2), rar=8 + 20 * bump(t, .1, .35, .9, 1.2), re=60, le=24, tilt=7, pitch=-2), 0, .4, 0, k=2., wet=.8, blinks=[.75]); w = Worm(None, scale=.30); s.up(lambda t, i: (w.set(V.at((-2.6, 3.7, 2.2), t), 0, t, gx=.5, gy=.7, turn=14), s.frame((0, .4, 6.5), 4.7 - .15 * t, -3, 3, fy=.37, fx=.5, roll=1.6 * math.sin(1.9 * t + 1))))


@cut("31b", Q["row"] - .18)
def _(s):                                                              # they row; the boat goes backwards
    s.light("storm", **STORM); stormsky(s); st = Storm(scale=.95); r0 = s.cue("row"); V = Voyage(s, .30, x=lambda t: 1.2 - 2.3 * t - .25 * math.sin(2 * math.pi * t / .5), L=6., scale=1.55, up=1.1, xr=(-34, 34)); ph = lambda t: 2 * math.pi * (t - r0) / .55; g0 = s.d - .75
    ow = mat("#a8713f", .7); oars = [(tube([(0, 0, 1.6), (0, 0, -3.6)], .10, ow, None, 10), box((.5, .10, 1.2), ow, None, bev=.04), x) for x in (4.9, -4.5)]
    def m(j):
        def f(t): k = 1 - smooth((t - g0) / .25); c = math.cos(ph(t)) * k; return dict(mood="worried" if t < g0 else "neutral", pitch=10 + 13 * c, las=58 - 16 * c, ras=58 - 16 * c, le=34 + 26 * c, re=34 + 26 * c, lar=2, rar=2, lat=10, rat=10, turn=(1 - k) * (-72 if j else 72), nod=2, gx=(1 - k) * (-.5 if j else .5) * -1)
        return f
    f = [V.crew("sail2", m(0), 2.7, .3, 0, k=1.), V.crew("captain", m(1), -2.5, .3, 0, k=2.)]
    def up(t, i):
        k = 1 - smooth((t - g0) / .25)
        for o, b, x in oars: a = ph(t); M = V.M(t) @ M4((x, 3.4, 2.9)) @ M4(rot=(34 + 13 * math.sin(a) * k, 30 * math.cos(a) * k, 0)); setm(o, M), setm(b, M @ M4((0, 0, -3.9)))
        p = V.at((0, 0, 0), t); st.set((p[0] + .6, -5, 15.4), 0, t, hands=((-1.0, 2.2, .55), (1.0, 2.2, .55)), smile=.2, brow=(.4, 0, .5), lid=.2, gy=-.7, gx=0, pit=12); s.frame((p[0] * .93, 0, 7.0), 11.4, 0, 3, fy=.40, fx=.5, roll=1.2 * math.sin(2 * t))
    s.up(up); w = Worm(None, scale=.36); s.up(lambda t, i: w.set(V.at((.35, 4.42, 1.80), t), 0, t, gx=-.5, turn=-14, tail=.3))


@cut("32a", S[32] - .16)
def _(s):                                                              # they felt really bad about it
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .26, L=6.5); a = s.cue("overboard") if False else s.d + .2
    for n, x, y, yw, kk in (("captain", 1.85, -.2, -20, 2.), ("sail1", -1.95, -.2, 20, 1.)): V.crew(n, lambda t, kk=kk: dict(mood="sad", tilt=6 * math.sin(1.6 * t + kk), las=52, ras=52, lat=14, rat=14, le=40, re=40, nod=6, turn=8 * math.sin(1.3 * t + kk), gy=-.2), x, y, yw, k=kk, wet=.5)
    V.crew("jonah", lambda t: dict(mood="neutral", lid=.4, las=2, ras=2, lar=6, rar=6, le=12, re=12, nod=3 + 5 * bump(t, .7, .85, .9, 1.1), hip=2.0), 0, 1.6, 0, k=.4, wet=.5, blinks=[.6]); w = Worm(None, scale=.30); s.up(lambda t, i: (w.set(V.at((-3.4, 3.4, 2.2), t), 0, t, gx=.5, gy=.6, turn=14, brow=(.6, -.6, 0), smile=-.4), s.frame((0, .4, 6.2), 7.2 - .3 * t, 0, 4, fy=.36, fx=.5, roll=1.5 * math.sin(1.9 * t))))


def after(s, calm=True):
    s.light("day", sun=("#fff0c8", 4.0, 44, 34)); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-26, 40, 5), (22, 50, 6)))]


@cut("32b", Q["overboard"] - .22)
def _(s):                                                              # up and over, splash
    s.light("storm", **STORM); stormsky(s); V = Voyage(s, .26, L=6., scale=1.55, up=1.1); a = s.cue("overboard"); sp_ = s.cue("splash"); W_ = WHO["jonah"]["size"]; P0 = np.array([0, 2.0, 6.2]); T = sp_ - a
    def pl(t): u = np.clip((t - a) / T, 0, 1.4); p = P0 + np.array([.4 * u, 7.2 * u, 3.4 * 4 * u * (1 - u) * .7 - 6.5 * u ** 2 - 0]); return M4(p) @ M4(rot=(-60 * u - 6, 88 + 14 * u, 0)) @ M4((0, 0, -3.2))
    for n, x, k in (("captain", 2.9, 2.), ("sail1", -2.9, 1.)): V.crew(n, lambda t, k=k: (lambda v: dict(mood="sad", mouth="o" if v > .3 else "", las=66 + 70 * v, ras=66 + 70 * v, le=30 - 20 * v, re=30 - 20 * v, pitch=-6 + 14 * v, hip=1.9 + .08 * v))(smooth((t - a + .10) / .16)), x, .0, 0, k=k, wet=.5)
    s.folk("jonah", lambda t: dict(mood="neutral", lid=.3, hip=1.99, fk=(6, 4, 2, 10), las=6, ras=6, lar=8 + 20 * smooth((t - a) / .3), rar=8 + 20 * smooth((t - a) / .3), le=14, re=14, turn=30), 0, 0, 0, feet=still(0, 0, 0, W_), k=.4, plat=pl, wet=.5); splash(s, (.4, 9.2, .3), sp_ - .02, 60, 1.5)
    w = Worm(None, scale=.40); s.up(lambda t, i: (w.set(V.at((-8.6, 1.5, 2.9), t), 0, t, gx=.6, turn=20, gy=.4, brow=(.8, -.3, 0), lid=0), s.frame((0, 0, 7.0), 11.6, 0, 6, fy=.40, fx=.5, roll=1.5 * math.sin(1.9 * t))))


@cut("32c", Q["sun"] - .04)
def _(s):                                                              # instant sunshine
    after(s); V = Voyage(s, .07, L=6., scale=1.55, up=1.1, rain=False, calm=True, wind=.15); bs = [bird(None, 1.5) for _ in range(3)]
    for n, x, k in (("captain", 2.9, 2.), ("sail1", -2.9, 1.)): V.crew(n, lambda t, k=k: dict(mood="neutral" if t > .1 else "awe", las=136 * math.exp(-5 * t) + 4, ras=136 * math.exp(-5 * t) + 4, le=14, re=14, turn=(-46 if k > 1.5 else 46) * bump(t, .28 + .1 * k * .3, .5, 9, 10), gx=0), x, .0, 0, k=k, wet=.5, blinks=[.22, .5])
    w = Worm(None, scale=.40)
    def up(t, i):
        w.set(V.at((.35, 4.42, 1.80), t), 0, t, gx=.2, turn=10, gy=.7, brow=(.4, 0, .4))
        for j, (g, fl) in enumerate(bs): fl(t + j * .3); tf(g, (7 - 7 * t - 3.5 * j, -4 - j, 14.5 + .9 * (j % 2) + .3 * math.sin(4 * t + j)), (0, 0, 80))
        s.frame((0, 0, 7.0), 11.6, 0, 6, fy=.40, fx=.5)
    s.up(up)


@cut("33", S[33] - .16)
def _(s):                                                              # "All done!"
    after(s); sea = Sea(.10, 60, 90, y0=-140, y1=24, c=("#1a86cf", "#4fc0ec", "#ffffff")); st = Storm(scale=1.0); a = s.S(33); g0 = s.E(33) - .1; w = Worm(None, scale=.34); b = barrel(None, s=.9)
    def up(t, i):
        sea.show(t); k = pop(t, a - .05, .28); f = max(0, t - g0); u = bump(t, 0, .12, .3, .5); go = 1.1 * f * f + 1.2 * f; st.set((go * 1.6, -3 * f, 7.4 + go * .9 + boing(t, a, .3, 2.6, 5)), 0, t, hands=((-1.0 * k - 2.7 * (1 - k), 2.0, -.95), (1.0 * k + 2.7 * (1 - k) if f <= 0 else 2.2, 2.0 - .8 * min(1, 4 * f), -.95 + min(1, 4 * f) * (2.3 + .5 * math.sin(16 * t)))), smile=1., brow=(.6, 0, 0), squash=-.12 * boing(t, a, 1, 3, 5), tilt=-6 * min(1, 3 * f), **s.talk(33, t))
        q = float(sea.h(np.array(-2.3), np.array(4.), t)); wz_ = bar(b, -2.3, 4., q, t); w.set((-2.3, 4., wz_), 0, t, gx=.4, gy=.8, turn=14); s.frame((0, 0, 7.3), 7.0, 0, -2, fy=.34, fx=.5)
    s.up(up)


@cut("34", S[34] - .16)
def _(s):                                                              # the Worm checks his tiny scroll
    after(s); V = Voyage(s, .08, L=6.5, rain=False, calm=True, wind=.2); w = Worm(None, scale=1.0); sc = scroll(None, .55); r = s.cue("scroll") if False else .3; oh = s.W(34, 5)[1]; no = s.W(34, 6)[1]
    def up(t, i):
        d = smooth((t - oh + .1) / .25); p = V.at((0, 3.95, 2.0), t); q = s.talk(34, t); hi = s.beat(34, t); w.set(p, 0, t, gx=-.45 * smooth((t - .75) / .2) * (1 - smooth((t - no) / .25)), gy=.25 * (1 - d) - .1, nod=-4 * hi + 7 * smooth((t - .75) / .2) * (1 - smooth((t - no) / .25)), stretch=1.06 - .16 * d + .05 * hi + .05 * boing(t, .1, 1, 2.5, 4), smile=.5 - 1.1 * d, brow=(.55 * (1 - d) + .15, -.75 * d, 0), lid=.05 + .32 * d, turn=-14 * smooth((t - .75) / .2) * (1 - smooth((t - no) / .25)) + 5 * math.sin(1.5 * t), hat=(0, -8 * d), **q)
        h = pop(t, .35, .4); tf(sc, p + np.array([-1.05, .75, 1.35 * h - .4 + .04 * math.sin(3 * t)]) - [0, 0, .5 * d], (4, 8 + 10 * d, 24), .55 * max(.01, h)); s.frame((-.2, 4, p[2] + 1.75), 3.5 - .25 * smooth(t / s.d), 0, 3, fy=.36, fx=.5)
    s.up(up)
