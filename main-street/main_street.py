"""main_street: one long dinner table down the middle of Main Street, with Church of the Crossroads at the end.

Studs. The empty chair is a prop at (0, 0) facing +y; the table runs from y 2.4 toward +y, the church stands behind the
chair at y -72, modeled from photos of the real building: cream stucco gable, open arch with the cross on the peak,
curved bell-wall entry with a big arched window, red tile roofs, arched porch gate, low wing with three arched niches,
raised-letter sign, fan palms, round hedges. "u" below is left-to-right as you face the church (world x = -u).
Curbs at x +-14 (0.5 high), shop fronts at x +-21, alleys at y 4..10 (x < 0) and y 20..26 (x > 0).
"""
import math
import random

import bmesh
import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

CY = -72.0                       # church front wall
TY0, MOD, NMOD = 2.4, 8.0, 9     # table start, module length, modules
FACE, CURB = 21.0, 14.0
R180 = (math.radians(90), 0, math.radians(180))


# ------------------------------------------------------------------ shapes
def _mesh(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.update()
    return S._link(bpy.data.objects.new(name, me))


def inst(ob, loc, yaw=0.0, scale=1.0):
    o = S._link(bpy.data.objects.new(ob.name, ob.data))
    o.location, o.rotation_euler, o.scale = loc, (0, 0, math.radians(yaw)), (scale,) * 3
    return o


def arch(u, w, z0, top, n=14):
    """Round-topped opening: centre u, width w, sill z0, crown at top."""
    r, zc = w / 2, top - w / 2
    return [(u - r, z0), (u + r, z0)] + [(u + r * math.cos(math.pi * k / n), zc + r * math.sin(math.pi * k / n))
                                        for k in range(n + 1)]


def slab(name, outline, holes, y, thick, m, cx=0.0, rot=R180):
    """Flat wall in the (u, z) plane with holes; its front face is at y, facing +y."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", thick / 2
    for pts in [outline] + list(holes):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for q, (u, z) in zip(sp.points, pts):
            q.co = (u, z, 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name, cu)
    me = bpy.data.meshes.new_from_object(tmp)
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.materials.append(m)
    ob = S._link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = (cx, y - thick / 2, 0), rot
    return ob


def hump(w, shoulder, neck, r, top, n=12):
    """Mission bell-wall outline: straight sides, sloped shoulders, a round hump in the middle."""
    a = [(-w / 2, 0), (w / 2, 0), (w / 2, shoulder), (r + 0.5, neck), (r, neck + 0.5)]
    zc = top - r
    a += [(r * math.cos(math.pi * k / n), zc + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return a + [(-r, neck + 0.5), (-r - 0.5, neck), (-w / 2, shoulder)]


def tiles(name, p0, p1, q0, q1, m, pitch=1.0, amp=0.17):
    """Barrel-tile roof between the eave p0-p1 and the ridge q0-q1."""
    d = math.dist(p0, p1)
    nu, nv = max(4, int(d / pitch) * 6), max(3, int(math.dist(p0, q0) / 1.5) * 2)
    v = []
    for j in range(nv + 1):
        course = j // 2 / (nv / 2)
        for i in range(nu + 1):
            s, t = i / nu, min(1.0, course + (1.0 / (nv / 2) if j % 2 else 0.0))
            a = [p0[k] + (p1[k] - p0[k]) * s for k in range(3)]
            b = [q0[k] + (q1[k] - q0[k]) * s for k in range(3)]
            c = [a[k] + (b[k] - a[k]) * t for k in range(3)]
            c[2] += amp * (1 + math.sin(2 * math.pi * s * d / pitch)) + (0.0 if j % 2 else 0.16)
            v.append(c)
    f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
         for j in range(nv) for i in range(nu)]
    ob = _mesh(name, v, f, m)
    md = ob.modifiers.new("thick", "SOLIDIFY")
    md.thickness, md.offset = 0.35, -1
    return ob


def blob(name, r, m, rng, squash=0.85, rough=0.1, sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co *= 1 + rng.uniform(-rough, rough)
        v.co.z *= squash
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return S._link(bpy.data.objects.new(name, me))


def palm(rng, trunk, green, h=11.0):
    """Texas fan palm: shaggy trunk, round head of fan leaves. Returns [trunk, leaves] at the origin."""
    B = Batch("palm_trunk")
    for k in range(int(h)):
        B.cone((0, 0, k), 0.95 - 0.02 * k, 1.2 - 0.02 * k, 1.05, trunk, 9, k * 0.4)
    tr = B.build()[0]
    v, f = [], []
    for i in range(44):
        az, el = i * 2.39996, math.radians(-50 + 125 * ((i * 0.618) % 1.0))
        L = rng.uniform(3.0, 3.8)
        d = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
        side = (-math.sin(az), math.cos(az), 0)
        up = (-math.cos(az) * math.sin(el), -math.sin(az) * math.sin(el), math.cos(el))
        hub = [d[k] * L * 0.55 + (h + 0.6 if k == 2 else 0) for k in range(3)]
        o = len(v)
        v += [[(h if k == 2 else 0) + side[k] * s for k in range(3)] for s in (-0.09, 0.09)] + [hub]
        f.append((o, o + 1, o + 2))
        for b in range(9):
            a = math.radians(-76 + 19 * b)
            ln = L * 0.95 * (0.72 + 0.28 * math.cos(a))
            dr = [d[k] * math.cos(a) + side[k] * math.sin(a) for k in range(3)]
            wd = [-d[k] * math.sin(a) + side[k] * math.cos(a) for k in range(3)]
            o = len(v)
            mid = [hub[k] + dr[k] * ln * 0.5 for k in range(3)]
            tip = [hub[k] + dr[k] * ln - up[k] * 0.3 - (0.75 if k == 2 else 0) for k in range(3)]
            v += [hub, [mid[k] + wd[k] * 0.3 for k in range(3)], tip, [mid[k] - wd[k] * 0.3 for k in range(3)]]
            f.append((o, o + 1, o + 2, o + 3))
    return [tr, _mesh("palm_leaves", v, f, green)]


def oak(rng, trunk, greens, s=1.0):
    B = Batch("oak_trunk")
    B.cone((0, 0, 0), 1.5 * s, 1.0 * s, 8 * s, trunk, 9)
    obs = B.build()
    for i in range(11):
        a, r = i * 2.4, (2.0 + 5.2 * (i / 10)) * s
        b = blob("oak", rng.uniform(3.2, 4.6) * s, greens[i % 2], rng, 0.75, 0.13)
        b.location = (r * math.cos(a), r * math.sin(a), (9.5 + rng.uniform(-1, 3.2) + (2.0 if i < 4 else 0)) * s)
        obs.append(b)
    return obs


def spot(loc, aim, color, energy, angle):
    from mathutils import Vector
    L = bpy.data.lights.new("spot", "SPOT")
    L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = energy, S.hexcol(color)[:3], math.radians(angle), 0.8, 1.0
    ob = S._link(bpy.data.objects.new("spot", L))
    ob.location = loc
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ the church
def church(rng, lk, night, dusk):
    stucco = S._noise_mat("ch_stucco", "#f7eee0", "#ebdfca", scale=9.0, rough=0.92, bump=0.22, detail=6)
    trim = mat("ch_trim", "#f6ecd9", 0.85)
    tile = S._noise_mat("ch_tile", "#c2593a", "#9c4029", scale=1.6, rough=0.75, bump=0.1)
    dark = mat("ch_frame", "#3a2c24", 0.5)
    lit = emit_mat("ch_glow", "#ffb45e", 1.25 if night else (1.05 if dusk else 0.35))
    W2, EAVE, PEAK = 27.0, 18.0, 29.0
    peak = -0.0

    def glow(u, w, z0, top, y, bars=1):
        """Lit window behind an opening: warm pane + dark bars."""
        slab("ch_pane", arch(u, w + 0.3, z0, top + 0.15), [], y, 0.1, lit)
        B = Batch("ch_bars")
        for k in range(1, bars + 1):
            B.box((-(u - w / 2 + w * k / (bars + 1)), y + 0.12, (z0 + top) / 2), (0.18, 0.18, top - z0), dark)
        B.box((-u, y + 0.12, top - w / 2), (w, 0.18, 0.18), dark)
        B.build()

    # sanctuary: the big gable, windows along the base, body behind
    small = [(u, 2.6, 2.2, 6.2) for u in (15.4, 19.2, 23.0, -16.0)]
    gable = [(-W2, 0), (W2, 0), (W2, EAVE), (peak + 3.4, PEAK), (peak - 3.4, PEAK), (-W2, EAVE)]
    slab("ch_gable", gable, [arch(*s) for s in small], CY, 1.4, stucco)
    slab("ch_body", [(-W2 + .3, 0), (W2 - .3, 0), (W2 - .3, EAVE - .8), (0, PEAK - 1.2), (-W2 + .3, EAVE - .8)], [],
         CY - 1.5, 58.0, stucco)
    for u, w, z0, top in small:
        glow(u, w, z0, top, CY - 0.9)
    # the open arch with the cross, on the peak
    TW, TH = 6.8, 13.0
    slab("ch_tower", [(-TW / 2, PEAK - .5), (TW / 2, PEAK - .5)] + arch(0, TW, PEAK, PEAK + TH)[2:],
         [arch(0, TW - 2.3, PEAK + 0.5, PEAK + TH - 1.15)], CY, 1.5, trim)
    B = Batch("ch_cross")
    B.box((0, CY - 0.75, PEAK + 5.2), (1.05, 1.25, 10.4), trim)
    B.box((0, CY - 0.75, PEAK + 7.7), (TW - 2.0, 1.1, 1.05), trim)
    # entry: curved bell wall standing out from the gable, big arched window, two slots
    EY, EW = CY + 8.0, 21.0
    big, slots = (0, 5.8, 12.6, 20.2), [(-4.9, 1.5, 13.4, 18.0), (4.9, 1.5, 13.4, 18.0)]
    door = (0, 7.0, 0.0, 8.6)
    slab("ch_entry", hump(EW, 16.0, 21.4, 3.9, 25.6), [arch(*q) for q in [big] + slots + [door]], EY, 1.2, stucco)
    glow(*big, EY - 1.0, bars=3)
    for q in slots:
        glow(*q, EY - 0.9, bars=0)
    glow(*door, EY - 1.0, bars=3)
    for s in (-1, 1):                                           # sides of the entry + tile caps
        B.box((s * (EW / 2 - 0.5), EY - 4.6, 8.0), (1.0, 7.0, 16.0), stucco)
        x0, x1 = s * (EW / 2 + 0.7), s * 4.0
        tiles("ch_cap", (x0, EY - 1.2, 15.6), (x0, CY, 15.6), (x1, EY - 1.2, 20.4), (x1, CY, 20.4), tile)
    # porch: tile roof out to the little arched gate
    GY, GW = EY + 13.0, 14.0
    slab("ch_gate", hump(GW, 7.8, 11.4, 2.3, 14.6),
         [arch(0, 5.0, 0, 8.4), arch(-4.7, 1.2, 2.6, 6.4), arch(4.7, 1.2, 2.6, 6.4)], GY, 1.2, stucco)
    for s in (-1, 1):
        x0 = s * 7.3
        tiles("ch_porch", (x0, GY - 1.2, 7.7), (x0, EY, 7.7), (0, GY - 1.2, 11.2), (0, EY, 11.2), tile)
        B.box((s * 6.2, (GY + EY) / 2, 7.4), (0.9, GY - EY - 1, 0.9), trim)
        for y in (EY + 4.0, EY + 8.6):
            B.box((s * 6.2, y, 3.6), (1.2, 1.2, 7.2), stucco)
    B.box((0, (GY + EY) / 2, 0.16), (15, GY - EY + 2, 0.32), S.concrete_mat("ch_walk", "#d9cbb2"))
    # left wing: flat roof, cornice, three arched niches with windows
    wx, wy = W2 + 14.0, CY - 5.0
    niches = [(-8.4, 5.4, 0.8, 7.6), (0, 5.4, 0.8, 7.6), (8.4, 5.4, 0.8, 7.6)]
    slab("ch_wing", [(-14, 0), (14, 0), (14, 13.5), (-14, 13.5)], [arch(*q) for q in niches], wy, 1.4, stucco, cx=wx)
    B.box((wx, wy - 15.4, 6.6), (28, 28, 13.2), stucco)
    B.box((wx, wy - 14.4, 13.7), (29.6, 31, 0.9), trim)
    B.box((wx, wy + 0.25, 8.9), (26.4, 0.9, 0.7), trim)
    for q in niches:
        B.box((wx - q[0], wy - 0.95, 3.0), (2.6, 0.12, 3.2), lit)
        B.box((wx - q[0], wy - 0.85, 3.0), (0.15, 0.15, 3.2), dark)
        B.box((wx - q[0], wy - 0.85, 3.0), (2.6, 0.15, 0.15), dark)
    # tile lean-tos on both sides of the gable, low block on the right
    for x0, x1 in ((W2 - 6.0, W2 + 1.5), (-W2 - 11.0, -W2 + 0.5)):
        B.box(((x0 + x1) / 2, CY + 2.0, 3.8), (abs(x1 - x0), 5.4, 7.6), stucco)
        tiles("ch_lean", (x0 - .4, CY + 5.6, 7.5), (x1 + .4, CY + 5.6, 7.5), (x0 - .4, CY - .4, 11.2), (x1 + .4, CY - .4, 11.2), tile)
    B.box((-W2 - 12, CY - 14, 7.5), (24, 26, 15.0), stucco)
    B.box((-W2 - 12, CY - 14, 15.2), (25, 27, 0.8), trim)
    # the sign: raised letters on a stucco wall with end posts (a little closer to the street than the real one)
    sx, sy, sw = 14.6, -29.0, 17.6
    B.box((sx, sy, 2.3), (sw, 1.0, 4.0), stucco)
    B.box((sx, sy + 0.42, 2.4), (sw - 2.4, 0.4, 2.7), trim)
    for s in (-1, 1):
        B.box((sx + s * sw / 2, sy, 2.6), (1.5, 1.7, 5.2), stucco)
        B.box((sx + s * sw / 2, sy, 5.3), (1.8, 2.0, 0.35), trim)
    B.box((sx, sy, 4.4), (sw, 1.3, 0.3), trim)
    B.build()
    letters = "#7d5b3c"
    ob = K.text("CHURCH", (sx + 4.75, sy + 0.66, 2.42), 1.36, letters, extrude=0.09)
    K.text("OF THE", (sx + 1.05, sy + 0.66, 2.42), 0.62, letters, extrude=0.09)
    K.text("CROSSROADS", (sx - 3.75, sy + 0.66, 2.42), 1.36, letters, extrude=0.09)

    # grounds: path, lawn edge, hedges, palms, oak, agaves
    G = Batch("ch_ground")
    G.box((0, (GY - 20.0) / 2, 0.05), (9.0, -20.0 - GY, 0.1), S.concrete_mat("ch_path", "#dccdb4"))
    G.box((0, -20.4, 0.25), (28.0, 0.7, 0.5), S.concrete_mat("ch_curb", "#c8c2ba"))
    G.build(shadows=False)
    hedge = S._noise_mat("ch_hedge", "#4f8a3a", "#2f6427", scale=3.0, rough=0.95, bump=0.5, detail=5)
    leafs = [S._noise_mat("oak%d" % i, c, d, scale=2.0, rough=0.95, bump=0.5, detail=5)
             for i, (c, d) in enumerate((("#4b7d35", "#2c5524"), ("#5d9140", "#38682b")))]
    bark = S._noise_mat("ch_bark", "#8a6f55", "#5f4a38", scale=3.0, rough=0.95, bump=0.4)
    h0 = blob("hedge", 1.75, hedge, rng, 0.92, 0.05)
    h0.location = (6.8, -39.6, 1.4)
    for s in (-1, 1):
        for k in range(7):
            if s > 0 and -37 < -24.0 - 4.0 * k < -23:
                continue                                         # the sign stands here
            inst(h0, (s * 6.8, -24.0 - 4.0 * k, 1.4), rng.uniform(0, 360), rng.uniform(0.94, 1.05))
    for u in (12.5, 16.4, 20.3, 24.2, -12.8, -16.6):
        inst(h0, (-u, CY + 3.4 + (4.5 if u > 20 else 0), 1.5), rng.uniform(0, 360), 1.1)
    low = blob("lowhedge", 1.2, leafs[1], rng, 0.7, 0.08, 2)
    low.location = (sx + 8.5, sy + 2.0, 0.6)
    for x in (6.6, 4.8, -7.0, -8.8):
        inst(low, (sx + x, sy + 2.0, 0.6), rng.uniform(0, 360))
    fan = S._noise_mat("palm_green", "#6f9a4a", "#47752f", scale=2.0, rough=0.7)
    p = palm(rng, bark, fan)
    spots = [(12.6, -56.0, 1.0), (-13.4, -54.0, 1.12), (19.5, -60.0, 0.9)]
    for i, (x, y, sc) in enumerate(spots):
        for o in p:
            if i == 0:
                o.location = (x, y, 0)
            else:
                inst(o, (x, y, 0), 70 * i, sc)
    v, f = [], []                                               # agaves under the sign
    for cx in (12.6, 15.4, 18.0):
        for k in range(12):
            a, o = k * 2.4, len(v)
            l, z = 1.0, 0.5 + 0.5 * (k / 12)
            c, s_ = math.cos(a), math.sin(a)
            v += [(cx - s_ * .12, sy + 2 + c * .12, 0), (cx + s_ * .12, sy + 2 - c * .12, 0), (cx + c * l, sy + 2 + s_ * l, z * 1.6)]
            f.append((o, o + 1, o + 2))
    _mesh("agave", v, f, mat("agave", "#7fa08a", 0.7))
    tree = oak(rng, bark, leafs)
    for o in tree:
        o["at"] = tuple(o.location)
    TREES = [(-25, -40, 1.15), (40, -44, 1.0), (-52, -60, 1.2), (58, -30, 1.1), (74, -52, 1.3), (-48, -26, 1.0), (-74, -44, 1.3),
             (66, -84, 1.4), (-70, -96, 1.4), (90, -20, 1.3), (-90, -14, 1.3), (47, -8, 1.1), (-47, -6, 1.1), (-44, 48, 1.0),
             (45, 50, 1.0), (-58, 100, 1.2), (60, 100, 1.2), (100, -75, 1.5), (-104, -70, 1.5), (30, -108, 1.4), (-34, -112, 1.4)]
    for i, (x, y, sc) in enumerate(TREES):
        a = math.radians(70 * i)
        for o in tree:
            px, py, pz = o["at"]
            q = o if i == 0 else inst(o, (0, 0, 0))
            q.location = (x + sc * (px * math.cos(a) - py * math.sin(a)), y + sc * (px * math.sin(a) + py * math.cos(a)), pz * sc)
            q.rotation_euler, q.scale = (0, 0, a), (sc,) * 3
    if night or dusk:                                            # floodlights so the church glows at the end of the street
        e = 1.0 if night else 0.8
        for (x, y, z), aim, w, ang in (((-19, -34, 1.2), (-15, CY, 13), 30000, 85), ((19, -36, 1.2), (15, CY, 13), 30000, 85),
                                       ((0, GY + 9, 1.0), (0, GY, 8), 1300, 110), ((-7, CY + 14, 18), (0, CY, PEAK + 8), 6500, 50),
                                       ((7, CY + 14, 18), (0, CY, PEAK + 8), 6500, 50), ((sx, sy + 9, .8), (sx, sy, 2.4), 2600, 95)):
            spot((x, y, z), aim, "#fff0da", w * e, ang)
    return leafs, bark


# ------------------------------------------------------------------ the street
def shop(side, y0, y1, h, wall, name, a1, a2, glass, trim, dark, sign="#fff4dc"):
    """One shop front facing the street on x = side*FACE."""
    B, yc, w = Batch("shop"), (y0 + y1) / 2, y1 - y0

    def bx(out, y, z, d, wy, hz, m):                             # out: studs in front of the wall
        B.box((side * (FACE - out), y, z), (d, wy, hz), m)
    B.box((side * (FACE + 9), yc, h / 2), (18, w - 0.2, h), wall)
    bx(0.3, yc, h - 0.5, 1.2, w - 0.1, 1.0, trim)
    bx(0.2, yc, h + 0.35, 1.8, w + 0.3, 0.7, trim)
    bx(0.15, yc, 0.9, 0.5, w - 0.4, 1.4, trim)
    bx(0.15, yc - w * .16, 4.4, 0.4, w * .56, 5.2, dark)         # big window
    bx(0.25, yc - w * .16, 4.4, 0.4, w * .56 - .6, 4.6, glass)
    for k in (-1, 0, 1):
        bx(0.35, yc - w * .16 + k * w * .14, 4.4, 0.4, 0.2, 4.8, dark)
    bx(0.15, yc + w * .3, 3.7, 0.4, 3.6, 7.0, dark)              # door
    bx(0.25, yc + w * .3, 4.2, 0.4, 2.6, 5.2, glass)
    n = int((w - 1.6) / 1.4)
    for k in range(n):                                          # striped awning
        y = yc + (k - (n - 1) / 2) * 1.4
        for j in range(5):
            bx(0.5 + j * 0.7, y, 9.4 - j * 0.42, 0.75, 1.4, 0.3, a1 if k % 2 else a2)
        bx(3.6, y, 7.25, 0.15, 1.4, 0.8, a1 if k % 2 else a2)
    bx(0.4, yc, 11.0, 0.5, w * .74, 2.3, dark)
    if h > 17:
        for k in (-1, 0, 1):                                    # upstairs windows
            bx(0.2, yc + k * w * .29, h - 4.2, 0.4, 3.0, 3.8, trim)
            bx(0.3, yc + k * w * .29, h - 4.2, 0.4, 2.3, 3.1, glass if k else dark)
    B.build()
    size = min(1.75, w * .70 / (0.80 * len(name)))
    K.text(name, (side * (FACE - 0.72), yc, 10.95), size, sign, rot=(math.radians(90), 0, math.radians(-90 * side)),
           extrude=0.08, emit=0.9)


def street(rng, lk, night, dusk, leafs, bark):
    side_m = S.concrete_mat("ms_walk", "#cfc8c0")
    curb = S.concrete_mat("ms_curb", "#dcd6cc")
    G = Batch("ms_ground")
    G.box((0, 36.0, -0.2), (28.0, 112.0, 0.44), S.asphalt_mat("ms_road"))
    for s in (-1, 1):
        G.box((s * 19.0, 36.0, 0.22), (9.0, 112.0, 0.5), side_m)
        G.box((s * 14.3, 36.0, 0.25), (0.7, 112.0, 0.5), curb)
        for k in range(28):
            G.box((s * 19.0, -18 + k * 4.0, 0.475), (9.0, 0.08, 0.02), mat("ms_joint", "#9a948c", 0.9))
    G.box((0, -22, 0.03), (60, 5, 0.06), side_m)
    G.build(shadows=False)

    trim, dark = mat("ms_trim", "#fbf1df", 0.7), mat("ms_dark", "#3b2b2b", 0.6)
    glass = emit_mat("ms_glass", "#ffb968", 1.0 if night else (0.9 if dusk else 0.45))
    c = lambda n, h: mat("ms_" + n, h, 0.75)
    red, white, teal, gold = c("red", "#d9483b"), c("white", "#fff7ea"), c("teal", "#2f9c95"), c("gold", "#f2b134")
    navy, pink, green = c("navy", "#2f4b7c"), c("pink", "#ef8fa3"), c("green", "#4f9d58")
    brick = S._brick_mat("ms_brick")
    P = [(-1, -14, 4, 15, c("cream", "#f3d8a7"), "BAKERY", red, white), (-1, 10, 26, 20, brick, "TAQUERIA", green, white),
         (-1, 26, 43, 16, c("blue", "#8fc1d8"), "BARBER", navy, white), (-1, 43, 61, 19, c("coral", "#eb9a7c"), "BOOKS", teal, white),
         (-1, 61, 80, 15, c("mint", "#a9d8b8"), "FLOWERS", pink, white),
         (1, -14, 3, 19, c("peach", "#f2b48c"), "PIZZA", red, white), (1, 3, 20, 15, c("aqua", "#8ed0c6"), "ICE CREAM", pink, white),
         (1, 26, 44, 20, c("yellow", "#f4cf73"), "HARDWARE", navy, gold), (1, 44, 62, 15, brick, "MUSIC", gold, white),
         (1, 62, 80, 18, c("lilac", "#c3b1dc"), "TOYS", teal, white)]
    for q in P:
        shop(*q, glass, trim, dark)
    # far end of the street, behind the camera: more town
    B = Batch("ms_far")
    for i, (x, w, h, m) in enumerate(((-38, 24, 18, brick), (-13, 24, 15, P[2][4]), (13, 26, 20, P[5][4]), (40, 26, 16, P[4][4]))):
        B.box((x, 112, h / 2), (w - .3, 18, h), m)
        B.box((x, 102.9, h), (w, 1.2, 1.0), trim)
        for k in (-1, 0, 1):
            B.box((x + k * w * .3, 102.9, 5), (w * .2, .4, 5), glass)
            B.box((x + k * w * .3, 102.9, h - 4), (w * .14, .4, 3.4), glass)
    for x, y, w, d, h, m in ((-62, 20, 30, 40, 14, P[0][4]), (62, 24, 30, 44, 15, P[3][4]), (-64, 68, 30, 34, 17, P[5][4]), (64, 72, 30, 30, 14, P[6][4])):
        B.box((x, y, h / 2), (w, d, h), m)
    pole = mat("ms_pole", "#2f3a44", 0.5)
    bulbm = emit_mat("ms_bulb", "#ffdf9a", 9.0 if night else (6.0 if dusk else 1.6))
    ys = [-12 + 14 * k for k in range(7)]
    for s in (-1, 1):
        for y in ys:                                            # lamp posts carry the string lights
            B.cone((s * 15.4, y, 0.45), 0.5, 0.35, 0.9, pole, 8)
            B.box((s * 15.4, y, 7.0), (0.3, 0.3, 13.2), pole)
            B.cone((s * 15.4, y, 13.4), 0.35, 0.6, 1.0, bulbm, 8)
            B.cone((s * 15.4, y, 14.4), 0.75, 0.1, 0.5, pole, 8)
        for y in (-5, 23 if s > 0 else 7, 37, 65):              # planters
            B.box((s * 16.6, y + 2.5, 1.1), (1.8, 3.4, 1.3), c("pot", "#b5653f"))
    # white fence across the lawn front (left and right of the church path)
    fw = mat("ms_fence", "#fffaf0", 0.6)
    for s in (-1,):
        for k in range(9):
            B.box((s * (6.2 + k * 0.95), -18.6, 1.75), (0.55, 0.2, 3.1), fw)
        for z in (1.2, 2.7):
            B.box((s * 10.0, -18.72, z), (8.4, 0.16, 0.32), fw)
        for x in (5.7, 14.4):
            B.box((s * x, -18.6, 1.9), (0.7, 0.7, 3.8), fw)
    B.build()
    flowers = [blob("fl%d" % i, 0.8, mat("fl%d" % i, h, 0.8), rng, 0.8, 0.25, 2) for i, h in enumerate(("#e2557a", "#f4b43c", "#8c63c7"))]
    for i, f in enumerate(flowers):
        f.location = (16.6, -2.5 + (i - 1), 2.1)
    k = 0
    for s in (-1, 1):
        for y in (-5, 23 if s > 0 else 7, 37, 65):
            for j in (-1, 0, 1):
                k += 1
                inst(flowers[k % 3], (s * 16.6, y + 2.5 + j, 2.1), k * 50)
    # string lights zigzag over the table
    V = Batch("ms_wire")
    bulb = S._link(bpy.data.objects.new("bulb", bpy.data.meshes.new("bulb")))
    bm = bmesh.new()
    for i in range(len(ys) - 1):
        for (xa, ya, xb, yb) in ((-15.4, ys[i], 15.4, ys[i + 1]), (15.4, ys[i], -15.4, ys[i + 1])):
            n, prev = 15, None
            for j in range(n + 1):
                t = j / n
                p = (xa + (xb - xa) * t, ya + (yb - ya) * t, 13.2 - 3.0 * 4 * t * (1 - t) * 0.8)
                if prev:
                    mx = [(p[q] + prev[q]) / 2 for q in range(3)]
                    V.box(mx, (math.dist(p[:2], prev[:2])  , 0.035, 0.035), pole, math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0])))
                if 0 < j < n:
                    g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.15)
                    bmesh.ops.translate(bm, vec=(p[0], p[1], p[2] - 0.2), verts=g["verts"])
                prev = p
    bm.to_mesh(bulb.data)
    bm.free()
    bulb.data.materials.append(bulbm)
    bulb.visible_shadow = False
    V.build(shadows=False)
    if night or dusk:
        for y in (-4, 12, 28, 46, 66):
            S.point((0, y, 10.0), "#ffc980", 900 if night else 900, 2.0)


# ------------------------------------------------------------------ the table
def table(rng):
    wood, cloth = mat("tb_wood", "#8a5632", 0.6), mat("tb_cloth", "#fff6e6", 0.85)
    run = mat("tb_run", "#d9483b", 0.85)
    pal = {n: mat("tb_" + n, h, 0.5) for n, h in dict(
        plate="#fdfdfb", rim="#5aa9c9", bun="#e0a04a", meat="#7a4326", lettuce="#6fb545", fry="#f7c948", box="#d9483b",
        corn="#f6d13d", pie="#d08a3c", crust="#b06a2a", soup="#d8622c", cup="#e8524a", cup2="#3d8fc4", green="#5fa845",
        glass="#bfe3ee", tom="#d63a2f", napkin="#f3b9a0").items()}

    def food(B, x, y, z, kind):
        if kind == 0:                                           # burger
            B.cone((x, y, z), .42, .45, .16, pal["bun"], 12)
            B.cone((x, y, z + .16), .5, .5, .12, pal["meat"], 12)
            B.cone((x, y, z + .28), .54, .5, .06, pal["lettuce"], 9)
            B.cone((x, y, z + .34), .45, .2, .3, pal["bun"], 12)
        elif kind == 1:                                         # fries
            B.box((x, y, z + .3), (.62, .4, .6), pal["box"])
            for k in range(7):
                B.box((x - .24 + .08 * k, y + rng.uniform(-.1, .1), z + .66 + rng.uniform(0, .2)), (.08, .08, .5), pal["fry"])
        elif kind == 2:                                         # corn + greens
            B.box((x - .2, y, z + .13), (.25, .85, .24), pal["corn"], 20)
            B.cone((x + .3, y, z), .3, .15, .25, pal["green"], 7)
        else:                                                   # pasta
            B.cone((x, y, z), .55, .25, .32, pal["fry"], 10)
            B.cone((x, y, z + .3), .28, .1, .16, pal["tom"], 8)

    def module(v):
        B = Batch("table_module%d" % v)
        B.box((0, 4, 2.86), (5.2, 8.0, 0.3), wood)
        B.box((0, 4, 3.03), (5.5, 8.0, 0.06), cloth)
        for s in (-1, 1):
            B.box((s * 2.76, 4, 2.65), (0.06, 8.0, 0.8), cloth)
            B.box((s * 2.2, 4.0, 1.35), (0.45, 0.45, 2.7), wood)
        B.box((0, 4, 3.075), (1.3, 8.0, 0.03), run)
        for i, y in enumerate((2.0, 6.0)):
            for s in (-1, 1):
                x = s * 1.85
                B.cone((x, y, 3.06), .55, .82, .08, pal["rim"], 18)
                B.cone((x, y, 3.09), .5, .7, .07, pal["plate"], 18)
                food(B, x, y, 3.16, (v + i * 2 + (s > 0)) % 4)
                B.cone((x - s * .55, y + 1.25, 3.06), .2, .27, .7, pal["cup"] if (i + v) % 2 else pal["cup2"], 10)
                B.box((x, y - 1.15, 3.075), (.6, .5, .04), pal["napkin"], 12 * s)
        y = 4.0
        if v == 0:                                              # pizza in the middle
            B.cone((0, y, 3.09), 1.25, 1.25, .08, pal["crust"], 20)
            B.cone((0, y, 3.17), 1.08, 1.08, .05, pal["fry"], 20)
            for k in range(6):
                B.cone((.65 * math.cos(k * 1.05), y + .65 * math.sin(k * 1.05), 3.21), .2, .2, .04, pal["tom"], 9)
        elif v == 1:                                            # big salad + pitcher
            B.cone((0, y, 3.09), .6, 1.05, .6, pal["cup2"], 16)
            for k in range(7):
                B.cone((.5 * math.cos(k), y + .5 * math.sin(k), 3.6), .4, .1, .35, pal["green"] if k % 3 else pal["tom"], 6)
            B.cone((0, y + 2.3, 3.09), .42, .36, 1.3, pal["glass"], 12)
        else:                                                   # pie + corn stack
            B.cone((0, y, 3.09), .85, 1.05, .35, pal["crust"], 18)
            B.cone((0, y, 3.42), .95, .5, .18, pal["pie"], 18)
            for k in range(4):
                B.box((0, y + 2 + .25 * k, 3.22 + .12 * (k % 2)), (1.1, .24, .24), pal["corn"], 8 * k)
        return B.build()

    for v in range(3):
        base = module(v)
        for i in range(v, NMOD, 3):
            for ob in base:
                if i == v:
                    ob.location = (0, TY0 + i * MOD, 0)
                else:
                    inst(ob, (0, TY0 + i * MOD, 0))
    E = Batch("table_ends")
    for y in (TY0 - .03, TY0 + NMOD * MOD + .03):
        E.box((0, y, 2.65), (5.5, .06, .8), cloth)
    E.build()
    B = Batch("ms_chair")
    chair_parts(B, mat("ms_chairwood", "#b9773f", 0.55), mat("ms_seat", "#d9a066", 0.6))
    ch = B.build()
    n = 0
    for i in range(NMOD * 2):
        for s in (-1, 1):
            for ob in ch:
                loc, yaw = (s * 4.0, TY0 + 2.0 + i * 4.0, 0), 90 * s
                if n == 0:
                    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(yaw))
                else:
                    inst(ob, loc, yaw)
            n += 1


def chair_parts(B, wood, seat):
    """Dining chair, faces +y, seat top 1.55 (same shape as the empty-chair prop)."""
    B.box((0, 0, 1.42), (2.1, 2.0, 0.26), seat)
    for x in (-.88, .88):
        B.box((x, .82, .65), (.26, .26, 1.3), wood)
        B.box((x, -.88, 2.15), (.28, .26, 4.3), wood)
    for z in (2.35, 3.2, 4.05):
        B.box((0, -.88, z), (1.7, .18, .42), wood)


def build(rng, lk):
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    import street_props
    street_props.register_shapes()
    night = lk["name"] == "night" or bool(lk.get("night") or lk.get("late"))
    dusk = lk["name"] == "dusk" and not night
    rng = random.Random(1301)
    plane("ms_grass", -700, -700, 700, 700, 0.0, S.grass_mat())
    leafs, bark = church(rng, lk, night, dusk)
    street(rng, lk, night, dusk, leafs, bark)
    table(rng)
