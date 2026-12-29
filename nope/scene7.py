from scene6 import *
import scene1, scene2


@cut("67a", S[67] - .20)
def _(s):                                                              # so what did Jonah say? He looks at the city...
    hill(s, "gold", sun=("#ffd49a", 4.3, 30, 38)); s.folk("jonah", lambda t: dict(mood="neutral", las=6, ras=6, lar=6, rar=6, le=16, re=16, turn=-34 + 5 * math.sin(1.4 * t), gx=-.5, lid=.12, nod=2, tilt=4), 0, 0, 92, k=.4, blinks=[.8]); s.worm((1.7, 1.5, 0), 14, .26, 2, gx=-.6, gy=.7, turn=-16); s.up(lambda t, i: s.frame((0, .3, 4.75), 5.2 - .2 * t, 0, 5, fy=.37, fx=.5))


@cut("67b", WD_[67][5][1] - .14)
def _(s):                                                              # ... then at us
    hill(s, "gold", sun=("#ffd49a", 4.3, 30, 38)); a = s.W(67, 9)[1] - .5; s.folk("jonah", lambda t: (lambda v: dict(mood="neutral", las=6, ras=6, lar=6, rar=6, le=16, re=16, twist=0, turn=-14 - 46 * v, gx=-.3 * (1 - v), lid=.12, nod=2 - 3 * v, tilt=4))(smooth((t - a) / .35)), 0, 0, 70, k=.4, blinks=[a + .1, a + 1.0]); s.worm((1.6, 1.5, 0), 14, .26, 2, gx=-.6, gy=.7, turn=-16); s.up(lambda t, i: s.frame((0, .3, 4.75), 4.4 - .4 * smooth(t / s.d), 0, 4, fy=.37, fx=.5))


def finale(s): hill(s, "gold", sun=("#ffd49a", 4.3, 30, 38)); tufts(24, (-2.6, 2.6, 4.6, 6.4), 3, hf=lambda x, y: -9 + 9 * math.sqrt(1 - (x / 24) ** 2 - (y / 17) ** 2), c=("#8db653", "#b7bf5c"), s=.7, flowers=False)


@cut("68", S[68] - .20)
def _(s):                                                              # "So I guess it's your turn."
    finale(s); w = Worm(None, scale=1.0); y = s.W(68, 4)[1]
    s.up(lambda t, i: (w.set((0, 5.4, -.46), 26 * (1 - smooth((t - .1) / .4)), t, gx=0, gy=0, nod=-4 * s.beat(68, t) + 4 * smooth((t - y) / .3), stretch=1.03 + .04 * s.beat(68, t), brow=(.25 + .35 * smooth((t - y) / .2), 0, 0), lid=.08, smile=.35, tilt=6 * smooth((t - y) / .4), **s.talk(68, t)), s.frame((0, 5.4, 1.38), 3.9 - .5 * smooth(t / s.d), 0, 4, fy=.37, fx=.5)))


@cut("69", S[69] - .42)
def _(s):                                                              # "Moo." she walks by, still in her sorry clothes
    finale(s); w = Worm(None, scale=1.0); c = Cow(scale=1.0); a = s.S(69); X = lambda t: -4.3 + 2.35 * t
    s.up(lambda t, i: (c.set((X(t), 1.4, .05), -80, t, walk=X(t) / 1.87, turn=34 * smooth((t - a + .4) / .3) * (1 - smooth((t - a - .8) / .4)), nod=.25 - .3 * bump(t, a - .1, a + .1, a + .5, a + .8), open_=max(s.talk(69, t)["open_"], .5 * bump(t, a, a + .08, a + .5, a + .7)), lid=.36, brow=(.25, -1., 0), k=1.), w.set((-.15, 5.4, -.46), 0, t, gx=np.clip(X(t) * .35, -.9, .9), gy=.55, turn=-12 * np.clip(X(t) * .5, -1, 1), brow=(.4, 0, .3), lid=.15, smile=.05), s.frame((0, 4.0, 2.35), 5.6, 0, 6, fy=.38, fx=.5)))


@cut("70", S[70] - .20)
def _(s):                                                              # "When God says go..." one eyebrow. Cut.
    finale(s); w = Worm(None, scale=1.0); e = s.cue("eyebrow")
    s.up(lambda t, i: (w.set((0, 5.4, -.46), 0, t, gx=0, gy=0, nod=-4 * s.beat(70, t), stretch=1.03 + .05 * s.beat(70, t), brow=(.05, .15 * (1 - smooth((t - e) / .12)), 1.15 * smooth((t - e) / .12)), lid=.16, smile=.4, skew=.15 * smooth((t - e) / .15), **s.talk(70, t)), s.frame((0, 5.4, 1.38), 3.1 - .35 * smooth(t / s.d), 0, 3, fy=.37, fx=.5)))
