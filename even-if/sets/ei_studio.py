"""ei_studio: a plain warm backdrop for looking at costumes."""
import sets as S


def build(rng, lk):
    m = S.mat("st_floor", "#e6cfa6", .95)
    S.plane("st_floor", -400, -400, 400, 400, 0, m)
    S.box("st_back", (0, -60, 60), (900, 2, 140), S.mat("st_back", "#dfeaf0", 1.0))
