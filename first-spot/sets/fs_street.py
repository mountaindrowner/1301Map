"""fs_street: Milo's and Ruby's porches side by side on a bright neighbourhood street. Studs.
Camera side is +y. Screen left is +x. Milo's house x 12, Ruby's x -12, neighbours at +-38 and +-63. Porch floors: y -10..-4,
1.0 high, with one step (0.5) in front. Lawn to y 7, sidewalk y 7..12, road y 13..27, houses across the road at y 46.
Fence between the two houses at y -7 (the Trophy hides behind it). First Spots stand on the lawn at (x-4 / x+4, 1)."""
import math
import random

import bmesh
import bpy

import sets as S
from sets import Batch, mat, plane

HOUSES = [(12, "#7fb8e6", "#e2574c", "#5b6f92"), (-12, "#a8d9a4", "#f2b134", "#7a5a78"), (38, "#f4c987", "#3f8f86", "#a2543f"),
          (-38, "#e9a3a0", "#3f6fb8", "#6a5b7e"), (64, "#c7b4e3", "#e2574c", "#4f6f8f"), (-64, "#f3e2a0", "#4d9a57", "#8f5a46")]


def gable(name, x, y0, y1, w, z, h, m, over=1.0):
    """Roof with the ridge along y (gable end facing the street)."""
    a, t = w / 2 + over, .45
    v, f = [], []
    for y in (y0 - over, y1 + over):
        v += [(x - a, y, z - over * h / (w / 2)), (x, y, z + h), (x + a, y, z - over * h / (w / 2)),
              (x - a, y, z - over * h / (w / 2) + t), (x, y, z + h + t * 1.2), (x + a, y, z - over * h / (w / 2) + t)]
    for i, j in ((0, 1), (1, 2), (2, 5), (5, 4), (4, 3), (3, 0)):
        f.append((i, j, j + 6, i + 6))
    f += [(0, 3, 4, 1), (1, 4, 5, 2), (6, 7, 10, 9), (7, 8, 11, 10)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(m)
    me.update()
    return S._link(bpy.data.objects.new(name, me))


def tri(name, x, y, w, z, h, m):
    me = bpy.data.meshes.new(name)
    v = [(x - w / 2, y, z), (x + w / 2, y, z), (x, y, z + h), (x - w / 2, y - .4, z), (x + w / 2, y - .4, z), (x, y - .4, z + h)]
    me.from_pydata(v, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    me.materials.append(m)
    me.update()
    return S._link(bpy.data.objects.new(name, me))


def house(x, wall, door, roof, i, face=1, y=0.0, detail=True):
    """Front wall at y - 10 facing +y (face=1), or mirrored for the other side of the road."""
    Y = lambda v: y + face * v
    B = Batch("house%d" % i)
    wm, tr, dm = mat("hw" + wall, wall, .85), mat("hs_trim", "#fffaf0", .6), mat("hd" + door, door, .5)
    rm, glass, wood = mat("hr" + roof, roof, .85), S.emit_mat("hs_glass", "#cdeaff", .55), mat("hs_deck", "#c99b6d", .7)
    W, H = 19.0, 11.0
    B.box((x, Y(-18), H / 2), (W, 16, H), wm)
    if detail:                                                   # siding lines
        for k in range(1, 11):
            B.box((x, Y(-9.98), k * 1.0), (W, .06, .07), mat("hl" + wall, S_dark(wall), .85))
    B.box((x, Y(-9.9), .5), (W + .2, .3, 1.0), mat("hs_base", "#b9b2a8", .9))
    for s in (-1, 1):
        B.box((x + s * W / 2, Y(-10), H / 2), (.6, .6, H), tr)
    # door on the outer side of the middle, windows
    B.box((x, Y(-9.85), 4.2), (3.7, .3, 6.6), tr)
    B.box((x, Y(-9.75), 4.1), (3.0, .3, 6.2), dm)
    B.box((x, Y(-9.62), 5.9), (1.7, .2, 1.5), glass)
    B.box((x - 1.05, Y(-9.55), 3.8), (.3, .3, .3), mat("hs_knob", "#ffc62e", .25))
    for s in (-1, 1):
        B.box((x + s * 5.9, Y(-9.85), 5.3), (4.6, .3, 4.5), tr)
        B.box((x + s * 5.9, Y(-9.72), 5.3), (3.9, .2, 3.8), glass)
        B.box((x + s * 5.9, Y(-9.62), 5.3), (.2, .2, 3.8), tr)
        B.box((x + s * 5.9, Y(-9.62), 5.3), (3.9, .2, .2), tr)
        B.box((x + s * 5.9, Y(-9.4), 2.7), (4.6, .9, .7), dm)
    # porch: deck, step, posts, rail, roof
    B.box((x, Y(-7), .5), (W - 1, 6.2, 1.0), wood)
    B.box((x, Y(-3.86), .52), (W - 1, .12, .9), tr)
    B.box((x, Y(-3.2), .25), (6.4, 1.3, .5), wood)
    for s in (-1, 1):
        for px in (3.6, 8.7):
            B.box((x + s * px, Y(-4.35), 4.6), (.55, .55, 7.4), tr)
        for z in (1.7, 2.9):
            B.box((x + s * 6.15, Y(-4.35), z), (5.0, .22, .22), tr)
        for q in range(7):
            B.box((x + s * (4.1 + q * .68), Y(-4.35), 2.2), (.2, .2, 1.3), tr)
    B.box((x, Y(-7), 8.35), (W + .4, 6.8, .5), tr)
    B.box((x, Y(-7), 8.75), (W + 1.2, 7.4, .4), rm)
    B.build()
    y0, y1 = sorted((Y(-26), Y(-10)))
    gable("roof%d" % i, x, y0, y1, W, H, 6.6, rm)
    tri("gable%d" % i, x, Y(-10) + (.2 if face > 0 else .2), W, H, 6.6, wm)
    B = Batch("attic")
    B.box((x, Y(-9.8), H + 2.2), (2.6, .3, 2.6), tr)
    B.box((x, Y(-9.65), H + 2.2), (2.0, .2, 2.0), glass)
    B.build()


def S_dark(h, k=.86):
    h = h.lstrip("#")
    return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


def blob(name, r, m, rng, squash=.85, rough=.1, sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co *= 1 + rng.uniform(-rough, rough)
        v.co.z *= squash
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return S._link(bpy.data.objects.new(name, me))


def inst(ob, loc, yaw=0.0, scale=1.0):
    o = S._link(bpy.data.objects.new(ob.name, ob.data))
    o.location, o.rotation_euler, o.scale = loc, (0, 0, math.radians(yaw)), (scale,) * 3
    return o


def trees(rng, spots):
    greens = [S._noise_mat("fs_leaf%d" % i, c, d, scale=1.6, rough=.95, bump=.3, detail=3) for i, (c, d) in enumerate((("#6fc04a", "#4c9a36"), ("#8bcf55", "#5fab3d")))]
    bark = mat("fs_bark", "#8f6b4a", .95)
    protos = [blob("crown%d" % i, 3.4, greens[i % 2], rng, .92, .06) for i in range(2)]
    for p in protos:
        p.location = (0, 0, -50)
    B = Batch("trunks")
    for x, y, s in spots:
        B.cone((x, y, 0), .75 * s, .5 * s, 6 * s, bark, 9)
        for k, (dx, dy, dz, r) in enumerate(((0, 0, 9.2, 1.15), (2.1, .6, 7.6, .8), (-2.0, .8, 7.9, .85), (.3, -1.9, 7.8, .8), (.2, 1.6, 8.1, .75))):
            inst(protos[k % 2], (x + dx * s, y + dy * s, dz * s), rng.uniform(0, 360), r * s)
    B.build()


def street(rng):
    conc = S.concrete_mat("fs_walk", "#dcd5ca")
    G = Batch("fs_ground")
    G.box((0, 9.5, .03), (240, 5.0, .1), conc)
    for k in range(-24, 25):
        G.box((k * 5.0, 9.5, .085), (.10, 5.0, .012), mat("fs_joint", "#a9a297", .9))
    G.box((0, 12.3, .08), (240, .6, .2), mat("fs_curb", "#ece6db", .9))
    G.box((0, 27.7, .08), (240, .6, .2), mat("fs_curb", "#ece6db", .9))
    G.box((0, 30.5, .03), (240, 5.0, .1), conc)
    G.box((0, 20, -.03), (240, 14.9, .1), S.asphalt_mat("fs_road"))
    for k in range(-20, 21):
        G.box((k * 6.0, 20, .025), (3.0, .35, .02), mat("fs_line", "#ffe9a8", .8))
    for x, *_ in HOUSES:                                          # front paths
        G.box((x, 2.2, .04), (4.2, 9.6, .1), conc)
    G.build(shadows=False)
    F = Batch("fs_fence")
    fw = mat("fs_fence", "#fffaf0", .6)
    for x0, x1, y in ((-2.35, 2.35, -7.0), (22.0, 28.4, -7.0), (-28.4, -22.0, -7.0)):
        n = int((x1 - x0) / .72)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            F.box((x, y, 2.35), (.58, .2, 4.7), fw)
            F.cone((x, y, 4.7), .38, 0, .5, fw, 4, math.pi / 4)
        for z in (1.2, 3.7):
            F.box(((x0 + x1) / 2, y - .16, z), (x1 - x0 + .5, .16, .36), fw)
    F.build()
    hedge = S._noise_mat("fs_hedge", "#5fae45", "#3f8a34", scale=2.2, rough=.95, bump=.35, detail=3)
    h = blob("bush", 1.15, hedge, rng, .85, .06)
    h.location = (0, 0, -50)
    fl = [blob("fl%d" % i, .28, mat("fsfl%d" % i, c, .7), rng, .8, .1, 1) for i, c in enumerate(("#ff6f91", "#ffd23c", "#b48cff", "#ffffff"))]
    for f in fl:
        f.location = (0, 0, -50)
    for x, *_ in HOUSES:
        for s in (-1, 1):
            for q in range(4):
                inst(h, (x + s * (4.3 + q * 1.45), -3.0, .75), rng.uniform(0, 360), rng.uniform(.8, .95))
                for _ in range(2):
                    inst(fl[rng.randrange(4)], (x + s * (4.3 + q * 1.45) + rng.uniform(-.6, .6), -2.2, rng.uniform(.8, 1.35)), 0, rng.uniform(.8, 1.2))


def build(rng, lk):
    rng = random.Random(1301)
    plane("fs_grass", -500, -500, 500, 500, 0.0, S._noise_mat("fs_lawn", "#7cc653", "#69b545", scale=.8, rough=.95, bump=.05, detail=4))
    street(rng)
    for i, q in enumerate(HOUSES):
        house(*q, i)
    for i, (x, w, d, r) in enumerate(((0, "#f4c987", "#3f6fb8", "#6a5b7e"), (25, "#c7b4e3", "#4d9a57", "#5b6f92"), (-25, "#7fb8e6", "#f2b134", "#a2543f"), (50, "#a8d9a4", "#e2574c", "#7a5a78"), (-50, "#f3e2a0", "#e2574c", "#4f6f8f"))):
        house(x, w, d, r, 20 + i, face=-1, y=42.0, detail=False)
    trees(rng, [(25, -1.5, .85), (-25, -10, 1.0), (51, -2, 1.0), (-51, -2, .95), (0, -22, 1.35), (26, -26, 1.5), (-27, -28, 1.5), (52, -30, 1.4), (-52, -30, 1.5),
                (12, 33.5, .8), (-13, 34, .9), (38, 34, .9), (-38, 34, .8), (78, 4, 1.2), (-78, 4, 1.2), (78, 38, 1.2), (-78, 38, 1.2), (12, -34, 1.5), (-12, -36, 1.5)])
    hill = S._noise_mat("fs_hill", "#8fcf78", "#7abf68", scale=.05, rough=1, bump=0, detail=2)
    for x, y, r in ((-90, -170, 70), (20, -200, 85), (130, -170, 75), (190, -40, 60), (-190, -40, 60), (-100, 190, 70), (60, 200, 80)):
        b = blob("hill", r, hill, rng, .34, .01)
        b.location = (x, y, -4)
