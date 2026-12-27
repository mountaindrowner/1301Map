"""fs_room: inside Milo's house, one long bright room seen from +y. Living area x -3..17 (couch is a prop), dining table at
x -11, bathroom corner x -34..-20. Back wall y -9. Shelf on the wall at (13.2, -8.3, 4.3)."""
import math

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

BACK = -9.0


def build(rng, lk):
    night = bool(lk.get("night"))
    glass = emit_mat("fr_glass", "#22336e" if night else "#bfe6ff", 1.0 if night else 1.15)
    trim, wall = mat("fr_trim", "#fffaf0", .6), mat("fr_wall", "#ffe9c6", .85)
    wall2, low = mat("fr_wall2", "#a7dccb", .85), mat("fr_low", "#e9b978", .8)
    plane("fr_floor", -19, BACK - 1, 40, 60, 0.0, S._noise_mat("fr_planks", "#c9a27c", "#b98f69", scale=3.0, rough=.55, bump=.05, detail=2))
    plane("fr_tiles", -60, BACK - 1, -19, 60, 0.0, K.checker_mat("fr_tiles", "#ffffff", "#bfe3ee", 2.0, rough=.3))
    B = Batch("fr_shell")
    B.box((-1, BACK - .25, 7), (36, .5, 14), wall)
    B.box((-1, BACK + .05, 1.6), (36, .12, 3.2), low)
    B.box((-1, BACK + .1, 3.3), (36, .2, .25), trim)
    B.box((-1, BACK + .1, .25), (36, .2, .5), trim)
    B.box((-40, BACK - .25, 7), (42, .5, 14), wall2)
    B.box((-40, BACK + .02, 2.6), (42, .1, 5.2), mat("fr_bathtile", "#ffffff", .3))
    for k in range(28):
        B.box((-60.5 + k * 1.5, BACK + .08, 2.6), (.07, .03, 5.2), mat("fr_grout", "#c9dde4", .8))
    for z in (1.3, 2.6, 3.9, 5.2):
        B.box((-40, BACK + .08, z), (42, .03, .07), mat("fr_grout", "#c9dde4", .8))
    B.box((-19, BACK + 3.2, 7), (.6, 7, 14), wall)                # wall between dining and bathroom
    B.box((17.2, 6, 7), (.5, 30, 14), wall)
    for x, w in ((6.5, 6.0), (-11, 5.0)):                          # windows with curtains
        B.box((x, BACK + .12, 7.6), (w + .8, .3, 5.0), trim)
        B.box((x, BACK + .28, 7.6), (w, .1, 4.3), glass)
        B.box((x, BACK + .34, 7.6), (.2, .1, 4.3), trim)
        B.box((x, BACK + .34, 7.6), (w, .1, .2), trim)
        for s in (-1, 1):
            for q in range(3):
                B.box((x + s * (w / 2 + .75 - q * .45), BACK + .55 + .12 * (q % 2), 7.2), (.5, .3, 6.2), mat("fr_curtain", "#ff8f70", .9))
        B.box((x, BACK + .6, 10.5), (w + 3, .2, .2), mat("fr_rod", "#8a5a33", .5))
    # shelf, pictures, lamp, rug, plant, mirror
    B.box((13.2, BACK + .75, 4.3), (4.6, 1.5, .25), mat("fr_wood", "#8a5a33", .6))
    for s in (-1, 1):
        B.box((13.2 + s * 1.7, BACK + .5, 3.9), (.2, 1.0, .7), mat("fr_wood", "#8a5a33", .6))
    for x, z, w, h, c in ((-3.6, 7.6, 2.2, 2.8, "#4fc3ff"), (-.9, 7.2, 1.7, 2.0, "#ffd23c"), (-16.4, 7.4, 2.0, 2.4, "#ff8fc0"), (13.2, 8.6, 3.0, 2.2, "#7ee081")):
        B.box((x, BACK + .1, z), (w + .4, .2, h + .4), trim)
        B.box((x, BACK + .22, z), (w, .06, h), mat("fr_pic" + c, c, .7))
        B.cone((x, BACK + .27, z - h * .3), .01, .01, .01, trim, 3)
    B.cone((6, -2, .02), 6.5, 6.5, .06, mat("fr_rug", "#5aa9d6", .95), 40)
    B.cone((6, -2, .05), 5.6, 5.6, .06, mat("fr_rug2", "#8fd0ee", .95), 40)
    B.cone((-1.6, -7.2, 0), .8, .3, .3, mat("fr_wood", "#8a5a33", .6), 16)
    B.box((-1.6, -7.2, 3), (.2, .2, 6), mat("fr_wood", "#8a5a33", .6))
    B.cone((-1.6, -7.2, 5.8), 1.3, .8, 1.6, emit_mat("fr_shade", "#ffdf9c", 2.2 if night else 1.1), 20)
    B.box((-27, BACK + .12, 7.3), (4.6, .25, 4.6), trim)
    B.box((-27, BACK + .28, 7.3), (4.0, .08, 4.0), emit_mat("fr_mirror", "#dff4fb", .8))
    # dining table
    B.box((-11, -3.6, 2.75), (9.0, 3.6, .3), mat("fr_table", "#d9955a", .5))
    for x in (-15, -7):
        for y in (-5, -2.2):
            B.box((x, y, 1.3), (.4, .4, 2.6), mat("fr_table", "#d9955a", .5))
    B.build()
    P = Batch("fr_plant")
    P.cone((15.2, -7.4, 0), .7, .95, 1.5, mat("fr_pot", "#e8705a", .7), 18)
    for k in range(14):
        a = k * 2.4
        P.cone((15.2 + .5 * math.cos(a) * (k % 3), -7.4 + .4 * math.sin(a) * (k % 3), 1.4), .28, 0, 2.2 + .5 * (k % 3), mat("fr_leaf%d" % (k % 2), ("#5fae45", "#7cc653")[k % 2], .8), 5)
    P.build()
    k = .30 if night else 1.0
    for x in (-30, -11, 6):
        K.area_light((x, 3, 13), (12, 10), 950 * k, "#8fa4ff" if night else "#fff2dd", shadow=True, square=True)
    if night:
        S.point((-1.6, -6.6, 7.2), "#ffc27a", 260, 1.0)
        S.point((-11, -1, 8.5), "#ffc27a", 420, 1.5)
