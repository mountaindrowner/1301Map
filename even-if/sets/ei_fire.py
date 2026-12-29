"""ei_fire: the inside of the furnace. Warm brick room with a clear path down the middle; the flames are the "flames" effect (blender_side.py).  The side walls stand back so no flame pokes into the bricks."""
import sets as S


def build(rng, lk):
    S.plane("fi_floor", -60, -60, 60, 60, 0, S.mat("fi_joint", "#6b3318", .95))
    fl = [S.mat("fi_f%d" % i, c, .85) for i, c in enumerate(("#a8734f", "#9c6a48", "#b37d58"))]
    for i in range(-6, 7):
        for j in range(-13, 9):
            S.box("fi_t", (i * 2.4 + (1.2 if j % 2 else 0), j * 2.0, .0), (2.32, 1.92, .014), fl[rng.randrange(3)], bevel=0)
    dark = S.mat("fi_mortar", "#4a2413", 1.0)
    S.box("fi_m", (0, -26.2, 14), (64, 1.4, 40), dark, bevel=0)
    for s in (-1, 1):
        S.box("fi_m", (s * 17.4, 0, 14), (1.4, 90, 40), dark, bevel=0)
    br = [S.mat("fi_b%d" % i, c, .95) for i, c in enumerate(("#8d5638", "#804c30", "#9a6242"))]
    for row in range(22):
        z = .55 + row * 1.1
        for i in range(-6, 7):
            S.box("fi_k", (i * 2.7 + (1.35 if row % 2 else 0), -25, z), (2.6, 1.6, 1.02), br[rng.randrange(3)], bevel=.07)
        for s in (-1, 1):
            for j in range(-10, 7):
                S.box("fi_k", (s * 16.2, j * 2.7 + (1.35 if row % 2 else 0), z), (1.6, 2.6, 1.02), br[rng.randrange(3)], bevel=.07)
