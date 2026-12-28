"""ei_test: sunny stone pavement and a low mud-brick wall. Only for the animation test (the lines in the floor show if a foot slides)."""
import sets as S


def build(rng, lk):
    base = S.mat("te_joint", "#b99a6b", .95)
    S.plane("te_base", -400, -400, 400, 400, 0, base)
    B = [S.Batch("te_%d" % i) for i in range(1)][0]
    tones = [S.mat("te_s%d" % i, c, .9) for i, c in enumerate(("#e2c896", "#dbbf8b", "#e8d1a2"))]
    for i in range(-14, 15):
        for j in range(-16, 9):
            S.box("te_t", (i * 3.0 + (1.5 if j % 2 else 0), j * 3.0, .0), (2.9, 2.9, .012), tones[rng.randrange(3)], bevel=0)
    br = [S.mat("te_b%d" % i, c, .95) for i, c in enumerate(("#c98f5c", "#bf8350", "#d49c68"))]
    S.box("te_m", (0, -34.6, 3), (110, 1.6, 6.4), S.mat("te_mort", "#8a5f3c", 1.0), bevel=0)
    for row in range(5):
        for i in range(-13, 14):
            S.box("te_w", (i * 3.4 + (1.7 if row % 2 else 0), -34, .6 + row * 1.2), (3.3, 2, 1.12), br[rng.randrange(3)], bevel=.08)
    S.box("te_trim", (0, -34, 6.5), (100, 2.3, .8), S.mat("te_blue", "#2f62a8", .5), bevel=.08)
