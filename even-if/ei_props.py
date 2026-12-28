"""Things people hold, wear and play in Even If, the far-away crowd, the unrolling scroll and the Fourth Man. Runs inside Blender."""
import math
import random

import bpy
import numpy as np

import proplib
import sets as S
from proplib import Kit


def lathe(k, prof, color, n=36, sq=2.0, rough=.5, emit=0.0, at=(0, 0, 0), axis="z", metal=0.0):
    """Turned shape: prof = (radius, height). axis y: height runs forward."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    q = (np.abs(c) ** sq + np.abs(s) ** sq) ** (-1 / sq)
    V = []
    for r, h in prof:
        for i in range(n):
            x, y = r * q[i] * c[i], r * q[i] * s[i]
            V.append((x + at[0], (y if axis == "z" else h) + at[1], (h if axis == "z" else y) + at[2]))
    m = len(prof)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    if axis == "y":
        F = [f[::-1] for f in F]
    me = bpy.data.meshes.new(k.name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    mt = proplib._m(color, rough, emit)
    if metal:
        mt = S.mat("m_" + color, color, rough, emit, .6)
        mt.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
    me.materials.append(mt)
    ob = S._link(bpy.data.objects.new(k.name, me))
    ob.parent = k.root
    return ob


BRASS, BRASS2 = "#e8b23e", "#b97f22"


def trumpet(k):
    """A long straight trumpet, as on the old carvings: mouthpiece at 0, bell at y 4.9 (longer than the Kid is tall)."""
    lathe(k, [(0, -.02), (.15, 0), (.16, .06), (.09, .16), (.075, .3), (.085, 1.5), (.11, 3.0), (.15, 3.9), (.24, 4.4), (.40, 4.72), (.62, 4.9), (.66, 4.92), (.62, 4.93), (.38, 4.74), (.20, 4.4), (0, 4.1)], BRASS, 32, rough=.25, axis="y", metal=.6)
    for y, r in ((.55, .125), (1.65, .135), (2.85, .16), (3.85, .20)):
        lathe(k, [(r - .05, y - .09), (r, y - .07), (r, y + .07), (r - .05, y + .09)], BRASS2, 24, rough=.3, axis="y", metal=.6)


def bowl_shell(k):
    lathe(k, [(0, 0), (.42, 0), (.45, .10), (.70, .30), (.90, .62), (.95, .82), (.99, .86), (.95, .90), (.88, .82), (.80, .6), (.55, .28), (0, .16)], "#b0603a", 40, rough=.7)
    lathe(k, [(.915, .60), (.945, .62), (.965, .72), (.945, .74)], "#f0d8a4", 40, rough=.7)


def bowl(k):
    bowl_shell(k)
    lathe(k, [(0, .70), (.85, .70), (.86, .66)], "#e08a2c", 40, rough=.25)
    rg = random.Random(2)
    for i in range(9):
        a, r = rg.uniform(0, 6.28), rg.uniform(.1, .68)
        k.sphere(.11, (r * math.cos(a), r * math.sin(a), .72), ("#7fae3a", "#f3e0b0", "#c8502c")[i % 3], (1, 1, .6))


def soup_splat(k):
    """Soup on the ground: a few flat round pools."""
    rg = random.Random(6)
    for i in range(13):
        a, r = rg.uniform(0, 6.28), (0 if i == 0 else rg.uniform(.7, 1.9))
        q = 1.15 if i == 0 else rg.uniform(.12, .5)
        k.sphere(q, (r * math.cos(a), r * math.sin(a), .0), "#e08a2c", (1.1, 1, .07), rough=.2)
        if i % 3 == 0:
            k.sphere(.12, (r * .9 * math.cos(a), r * .9 * math.sin(a), .07), ("#7fae3a", "#c8502c")[i % 2], (1, 1, .7))


def soup_wave(k):
    """Soup in the air: a rounded blob with drops."""
    rg = random.Random(3)
    for i in range(16):
        u = i / 15
        k.sphere(.42 * (1 - .6 * u) * rg.uniform(.8, 1.1), (rg.uniform(-.35, .35) * (1 + u), u * 1.5, .5 * math.sin(2.4 * u) + rg.uniform(-.12, .12)), "#e08a2c", rough=.2)
    for i in range(6):
        k.sphere(.1, (rg.uniform(-.6, .6), rg.uniform(.2, 1.8), rg.uniform(.3, .8)), ("#7fae3a", "#c8502c")[i % 2])


def drip(k):
    for x, h in ((-.62, .5), (-.05, .26), (.62, .75)):
        k.sphere(.085, (x, .66, -.06 - h), "#e08a2c", (1, .7, 1.5), rough=.2)
        k.box((.09, .06, h), (x, .66, -h / 2), "#e08a2c", bevel=.03, rough=.2)


def tablet(k):
    k.box((1.35, .20, 1.7), (0, 0, 0), "#c99a66", bevel=.09, rough=.9)
    rg = random.Random(1)
    for i in range(7):
        for j in range(6):
            if i == 6 and j > 2:
                continue
            x, z = -.48 + j * .19 + rg.uniform(-.02, .02), .62 - i * .2
            k.box((.10, .03, .035), (x, .10, z), "#7b5230", rot=(0, rg.choice((0, 0, 60, 90)), 0), bevel=0)
            k.box((.045, .03, .05), (x - .05, .10, z + .01), "#7b5230", rot=(0, 45, 0), bevel=0)


def stylus(k):
    k.cyl(.05, .9, (0, .3, 0), "#e8d3a0", rot=(90, 0, 0), sides=10)


def crown(k):
    """The king's tall cap, the same shape and colors as on his head (cast.py), with its middle at 0."""
    P, G = "#5b2a86", "#f2b92e"
    o = (0, 0, -.38)
    lathe(k, [(.65, .36), (.72, .38), (.72, .60), (.70, .62)], G, 40, 4.4, at=o)
    lathe(k, [(.70, .58), (.67, .75), (.58, 1.10), (.44, 1.45), (.27, 1.75), (.16, 1.90)], P, 40, 3.4, at=o)
    lathe(k, [(.16, 1.90), (.13, 1.98), (.17, 2.05), (.12, 2.15), (0, 2.18)], G, 40, 3.4, at=o)
    lathe(k, [(.60, 1.02), (.625, 1.03), (.58, 1.16), (.555, 1.17)], G, 40, 3.4, at=o)
    lathe(k, [(0, .5), (.66, .5)], "#2c1440", 40, 4.4, at=o)
    for i in range(12):
        a = 2 * math.pi * i / 12
        q = (abs(math.sin(a)) ** 4.4 + abs(math.cos(a)) ** 4.4) ** (-1 / 4.4) * .735
        k.sphere(.065, (q * math.sin(a), q * math.cos(a), .11), P if i % 2 else "#fff3d6")


def fruit(k, raisin):
    lathe(k, [(0, 0), (.5, 0), (.52, .14), (.3, .26), (.34, .36), (.95, .56), (1.02, .66), (.98, .68), (.3, .46), (0, .44)], "#f2b92e", 36, rough=.3, metal=.5)
    rg = random.Random(4)
    n = 60 if raisin else 46
    for i in range(n):
        a, u = i * 2.39996, (i + .5) / n
        r = (.80 if raisin else .72) * math.sqrt(1 - u ** 1.3)
        z = .60 + (.22 if raisin else .62) * u
        c = ("#4a2416", "#5a2f1c", "#3b1b12")[i % 3] if raisin else ("#7a2f9c", "#8a3fae", "#6a2488")[i % 3]
        k.sphere(.085 if raisin else .16, (r * math.cos(a), r * math.sin(a), z), c, (rg.uniform(.9, 1.3), rg.uniform(.7, 1), rg.uniform(.6, .9)) if raisin else (1, 1, 1.05), rough=.7 if raisin else .25)


def raisin(k):
    rg = random.Random(9)
    k.sphere(.15, (0, 0, 0), "#4a2416", (1.25, .9, .95), rough=.6)
    for i in range(7):
        a = 2 * math.pi * i / 7
        k.sphere(.055, (.13 * math.cos(a), .10 * math.sin(a), rg.uniform(-.05, .05)), "#5f331f", (1.2, .8, 1.6), rough=.6)


def stand_table(k):
    k.box((2.0, 2.0, .3), (0, 0, 2.55), "#1f57a6", bevel=.05), k.box((2.1, 2.1, .12), (0, 0, 2.74), "#e9b23c", bevel=.03)
    for x in (-.75, .75):
        for y in (-.75, .75):
            k.box((.28, .28, 2.4), (x, y, 1.2), "#8a5a30", bevel=.05)


def ropes(k):
    """Two turns of rope around the arms and chest (fits a person with the arms down), with a knot in front."""
    for z, w in ((.28, 2.10), (-.34, 2.12), (-.52, 2.12)):
        n, sq, V, F = 72, 7, [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** sq + abs(s) ** sq) ** (-1 / sq)
            nx, ny = c, s
            r = .085 * (1 + .16 * math.cos(9 * a * 4))
            for j in range(9):
                b = 2 * math.pi * j / 9 + a * 18
                V.append(((w * q * c) + r * math.cos(b) * nx, .62 * q * s + r * math.cos(b) * ny, z + r * math.sin(b)))
        for i in range(n):
            for j in range(9):
                F.append((i * 9 + j, ((i + 1) % n) * 9 + j, ((i + 1) % n) * 9 + (j + 1) % 9, i * 9 + (j + 1) % 9))
        me = bpy.data.meshes.new("rope")
        me.from_pydata(V, [], F)
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        me.materials.append(proplib._m("#c79a5b", .95))
        S._link(bpy.data.objects.new("rope", me)).parent = k.root
    for dx, dz, r in ((0, -.43, .19), (-.16, -.36, .12), (.16, -.50, .12)):
        k.sphere(r, (dx, .70, dz), "#b98b4c", (1.1, .7, .9), rough=.95)
    for s in (-1, 1):
        k.box((.13, .11, .7), (s * .17, .70, -.88), "#c79a5b", rot=(0, s * 12, 0), bevel=.05, rough=.95)


# ---------------------------------------------------------------- the Fourth Man: warm light in the shape of a person. No face, no details, ever.
def glow_mat(name, color, strength, edge, alpha, rim=None, light=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    em, tr, mix, lw, p, o = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMath"), N.new("ShaderNodeOutputMaterial")
    em.inputs[0].default_value, em.inputs[1].default_value = S.hexcol(color), strength
    lw.inputs[0].default_value = .5
    s = N.new("ShaderNodeMath")
    s.operation, s.inputs[0].default_value = "SUBTRACT", 1
    L.new(lw.outputs["Facing"], s.inputs[1]), L.new(s.outputs[0], p.inputs[0])
    p.operation, p.inputs[1].default_value = "POWER", edge
    q = N.new("ShaderNodeMath")
    q.operation, q.inputs[1].default_value = "MULTIPLY", alpha
    q.use_clamp = True
    L.new(p.outputs[0], q.inputs[0]), L.new(q.outputs[0], mix.inputs[0]), L.new(tr.outputs[0], mix.inputs[1]), L.new(em.outputs[0], mix.inputs[2]), L.new(mix.outputs[0], o.inputs[0])
    if light:                                                      # only ever adds light: never a grey veil over what is behind it
        ad, w = N.new("ShaderNodeAddShader"), N.new("ShaderNodeMath")
        w.operation, w.inputs[1].default_value = "MULTIPLY", strength
        L.new(q.outputs[0], w.inputs[0]), L.new(w.outputs[0], em.inputs[1])
        L.new(tr.outputs[0], ad.inputs[0]), L.new(em.outputs[0], ad.inputs[1]), L.new(ad.outputs[0], o.inputs[0])
    if rim:                                                        # nearly white in the middle, golden where it turns away: arms and head stay readable
        cr, fl = N.new("ShaderNodeValToRGB"), N.new("ShaderNodeLayerWeight")
        fl.inputs[0].default_value = .5
        e = cr.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = .02, S.hexcol(color), .72, S.hexcol(rim)
        L.new(fl.outputs["Facing"], cr.inputs[0]), L.new(cr.outputs[0], em.inputs[0])
    m["no_haze"] = True
    return m


def light_man(k):
    """Joints: larm, rarm (shoulders), head. Same blocky build as everybody, softly rounded, robe to the ground."""
    core, halo = glow_mat("ei_light", "#fff1c8", 1.14, .8, 1.6, "#ffc04a"), glow_mat("ei_halo", "#ffb84e", .9, 2.4, .5, light=True)
    arm = glow_mat("ei_light_arm", "#fff1c8", 1.14, .25, 3.0, "#ffc04a")       # solid, so a hand on a shoulder reads clearly

    def add(root, prof, sq, sx, sy, at, halo_r, core=core):
        for m, g in ((core, 0), (halo, halo_r)):
            a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
            c, s = np.cos(a), np.sin(a)
            q = (np.abs(c) ** sq + np.abs(s) ** sq) ** (-1 / sq)
            zs = [z for _, z in prof]
            mid, hh = (max(zs) + min(zs)) / 2, (max(zs) - min(zs)) / 2
            V = [(at[0] + (r * sx + (g if r > 0 else 0)) * q[i] * c[i], at[1] + (r * sy + (g if r > 0 else 0)) * q[i] * s[i], at[2] + mid + (z - mid) * (1 + g / hh)) for r, z in prof for i in range(40)]
            F = [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(len(prof) - 1) for i in range(40)]
            me = bpy.data.meshes.new("light")
            me.from_pydata([tuple(map(float, v)) for v in V], [], F)
            me.polygons.foreach_set("use_smooth", [True] * len(F))
            me.materials.append(m)
            ob = S._link(bpy.data.objects.new("light", me))
            ob.parent = root
            ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    R = lambda *p: [(0, p[0][1])] + list(p) + [(0, p[-1][1])]
    add(k.root, R((1.02, .02), (1.09, .1), (1.05, .5), (.98, 1.4), (.93, 2.1), (.99, 2.9), (1.02, 3.6), (.96, 3.9), (.5, 4.04)), 3.4, 1, .56, (0, 0, 0), .34)
    h = k.joint("head", (0, 0, 4.0))
    add(h.root, R((.30, -.02), (.52, .06), (.64, .28), (.66, .7), (.60, 1.02), (.36, 1.2)), 3.0, 1, 1, (0, 0, .02), .3)
    for s, n in ((-1, "larm"), (1, "rarm")):
        j = k.joint(n, (s * 1.36, 0, 3.55))
        add(j.root, R((.30, -1.95), (.42, -1.85), (.48, -1.2), (.45, -.3), (.40, .22), (.2, .36)), 3.0, .95, 1, (0, 0, 0), .13, arm)


PROPS = dict(trumpet=trumpet, bowl=bowl, bowl_empty=bowl_shell, soup_splat=soup_splat, soup_wave=soup_wave, drip=drip, tablet=tablet, stylus=stylus, crown=crown, grapes=lambda k: fruit(k, False), raisins=lambda k: fruit(k, True),
             raisin=raisin, stand_table=stand_table, ropes=ropes)
PUPPETS = dict(light_man=light_man)


# ---------------------------------------------------------------- the long scroll: runs along a path, unrolls to a given length on every picture
def scroll(e, fps):
    """e: path [(y, z)...] at x, width w, length on every frame, roll radius r."""
    P = np.array(e["path"], float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n, w = 260, e["w"]
    s = np.linspace(0, d[-1], n)
    y, z = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
    me = bpy.data.meshes.new("scroll")
    V = [(e["x"] + sx * w / 2, y[i], z[i]) for i in range(n) for sx in (-1, 1)]
    me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)])
    me.materials.append(S.mat("ei_paper", "#f6e6bd", .9))
    ob = S._link(bpy.data.objects.new("scroll", me))
    md = ob.modifiers.new("s", "SOLIDIFY")
    md.thickness = .05
    ink = S.mat("ei_ink", "#6b4426", .9)                           # rows of little wedge marks
    rg, IV, IF, at = random.Random(3), [], [], []
    for k in range(int(d[-1] / .62)):
        c = .5 + k * .62
        for j in range(7):
            if rg.random() < .14:
                continue
            x0, L = e["x"] - w * .39 + j * w * .125, rg.uniform(.13, .24)
            o = len(IV)
            for a, b in ((0, -.09), (L, -.02), (L, .02), (0, .09)):
                IV.append((x0 + a, c + b)), at.append(c)
            IF.append((o, o + 1, o + 2, o + 3))
    mi = bpy.data.meshes.new("ink")
    mi.from_pydata([(x, 0, 0) for x, _ in IV], [], IF)
    mi.materials.append(ink)
    io = S._link(bpy.data.objects.new("ink", mi))
    io.visible_shadow = False
    IV = np.array(IV)
    ny = np.gradient(y, s), np.gradient(z, s)
    rl = bpy.data.objects.new("roll", None)
    bpy.context.scene.collection.objects.link(rl)
    k = Kit("rollkit")
    k.root.parent = rl
    k.cyl(1, w, (0, 0, 0), "#f0dcab", rot=(0, 90, 0), sides=32, rough=.9)
    k.cyl(.35, w + .7, (0, 0, 0), "#a5642a", rot=(0, 90, 0), sides=18)
    for sx in (-1, 1):
        k.sphere(.45, (sx * (w / 2 + .4), 0, 0), "#e9b23c")
    LEN = e["len"]

    def tick(sc, *_):
        q = LEN[max(0, min(len(LEN) - 1, sc.frame_current - 1))]
        ss = np.minimum(s, q)
        co = np.empty((n * 2, 3), np.float32)
        co[:, 0] = [v[0] for v in V]
        co[:, 1] = np.repeat(np.interp(ss, d, P[:, 0]), 2)
        co[:, 2] = np.repeat(np.interp(ss, d, P[:, 1]), 2)
        me.vertices.foreach_set("co", co.ravel()), me.update()
        c = np.minimum(IV[:, 1], q)
        yy, zz = np.interp(c, d, P[:, 0]), np.interp(c, d, P[:, 1])
        gy, gz = np.interp(c, s, ny[0]), np.interp(c, s, ny[1])
        g = np.hypot(gy, gz) + 1e-6
        ci = np.stack([IV[:, 0], yy - .045 * gz / g * np.sign(gy + 1e-9), zz + .045 * np.abs(gy) / g], 1).astype(np.float32)
        mi.vertices.foreach_set("co", ci.ravel()), mi.update()
        r = e["r"] * math.sqrt(max(.05, 1 - .9 * q / d[-1]))
        rl.location = (e["x"], np.interp(q, d, P[:, 0]) + .3 * r, np.interp(q, d, P[:, 1]) + r)
        rl.scale = (1, r, r)
        rl.rotation_euler = (-q / max(.2, r), 0, 0)
    bpy.app.handlers.frame_change_pre.append(tick)
    tick(bpy.context.scene)


# ---------------------------------------------------------------- the crowd in the distance: simple copies in one mesh, moved on every picture
CLOTH = [("#8c6239", "#e8cfa0"), ("#5f7a6b", "#e9dcb4"), ("#b07a4a", "#5a3720"), ("#7d4a3c", "#e7c48f"), ("#c7ad7c", "#7b4f2a"), ("#6d6a8a", "#e6d5a8"), ("#94793a", "#f0e0b0"), ("#4f6b7d", "#e4cf9c"), ("#a65f45", "#f0d9ad"), ("#7f8a5c", "#efe2b8"), ("#b89567", "#6d3f26"), ("#875a6b", "#ecd3a8")]
SKIN = ("#d2a175", "#bf8b61", "#ab7853", "#c9976b", "#b7845c")


def mass(e, fps):
    """e: people [(x, y, yaw, size, look number)], bow: on every frame how far down each one is (0 stands .. 1 hands on the ground)."""
    P, bow = e["people"], np.array(e["bow"], float)
    mats, mi = [], []
    for a, b in CLOTH:
        mats += [S.mat("far_" + a, a, .9), S.mat("far_" + b, b, .9)]
    k0 = len(mats)
    mats += [S.mat("farskin" + c, c, .7) for c in SKIN] + [S.mat("farhair", "#1d1512", .9), S.mat("fareye", "#ffffff", .5), S.mat("farpup", "#161515", .5)]
    hair, eye, pup = k0 + 5, k0 + 6, k0 + 7
    # boxes: part, centre, half size, material; parts: 0 legs, 1 torso, 2 head, 3 arms
    CUBE = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float)
    FC = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    parts, loc, own, F = [], [], [], []
    for i, (x, y, yaw, s, look) in enumerate(P):
        c, t = 2 * (look % 12), 2 * (look % 12) + 1
        sh = 2 * ((look * 5 + 3) % 12)
        sk = k0 + look * 3 % 5
        bx = [(0, (0, 0, 1.0), (.98, .49, .86), c), (0, (0, 0, .30), (1.0, .51, .10), t), (0, (0, .06, .08), (.93, .52, .08), sk),
              (1, (0, 0, 1.0), (1.0, .5, 1.0), c), (1, (0, 0, .16), (1.02, .52, .14), t), (1, (0, 0, 1.72), (1.03, .53, .30), sh if look % 3 else c),
              (2, (0, 0, .52), (.60, .60, .55), sk), (2, (0, -.06, .92), (.68, .66, .26), sh if look % 2 else hair), (2, (0, -.40, .45), (.66, .32, .55), hair)]
        if look % 5 in (0, 1, 3):
            bx.append((2, (0, .52, .16), (.55, .17, .25), hair))
        for sx in (-1, 1):
            bx += [(3, (sx * 1.5, 0, -.42), (.49, .49, .60), sh if look % 3 == 1 else c), (3, (sx * 1.5, 0, -1.40), (.44, .44, .42), sk), (3, (sx * 1.5, 0, -.98), (.50, .50, .07), t),
                   (2, (sx * .27, .61, .56), (.19, .03, .19), eye), (2, (sx * .25, .64, .55), (.07, .03, .07), pup)]
        for p, ce, h, m in bx:
            o = len(loc) * 8
            loc.append(np.array(ce) + CUBE * np.array(h)), parts.append(p), own.append(i)
            F += [tuple(o + q for q in f) for f in FC]
            mi += [m] * 6
    loc, parts, own = np.array(loc), np.array(parts), np.array(own)
    A = np.array([p[:4] for p in P], float)
    me = bpy.data.meshes.new("mass")
    me.from_pydata([(0, 0, 0)] * (len(loc) * 8), [], F)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    S._link(bpy.data.objects.new("mass", me))
    cy, sy = np.cos(np.radians(A[:, 2])), np.sin(np.radians(A[:, 2]))
    ph = np.arange(len(P)) * 1.7

    def rot(v, a):                                                 # tips forward by a
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]
        return np.stack([v[..., 0], v[..., 1] * c + v[..., 2] * s, -v[..., 1] * s + v[..., 2] * c], -1)

    def tick(sc, *_):
        f = max(0, min(len(bow) - 1, sc.frame_current - 1))
        b = bow[f][own]
        t = f / fps
        hip = 2 - 1.22 * np.clip(b * 1.35, 0, 1)
        lean = np.radians(100 * np.clip((b - .22) / .78, 0, 1) ** 1.1 + (1.6 * np.sin(1.5 * t + ph))[own] * (1 - b))
        v = loc.copy()
        q = parts == 0                                             # legs fold: lower and longer from front to back
        v[q, :, 2] *= (hip[q] / 2)[:, None]
        v[q, :, 1] = v[q, :, 1] * (1 + 1.1 * b[q])[:, None] - (.15 * b[q])[:, None]
        q = parts == 1
        w = rot(v[q], lean[q])
        w[..., 2] += hip[q][:, None]
        v[q] = w
        q = parts == 2
        h = v[q].copy()
        h[..., 2] += 2.0
        w = rot(h, lean[q])
        w[..., 2] += hip[q][:, None]
        v[q] = w
        q = parts == 3
        sh = rot(np.broadcast_to(np.array([[0, 0, 1.55]]), (q.sum(), 1, 3)).copy(), lean[q])
        w = rot(v[q], -np.radians(74 * np.clip(b[q] * 1.4, 0, 1)) * 0 - np.radians(50) * np.clip(b[q] * 1.3, 0, 1) + 0 * lean[q])
        v[q] = w + sh + np.stack([0 * hip[q], 0 * hip[q], hip[q]], -1)[:, None]
        v[..., 2] = np.maximum(v[..., 2], .02)
        v *= A[own, 3][:, None, None]
        x = v[..., 0] * cy[own][:, None] - v[..., 1] * sy[own][:, None] + A[own, 0][:, None]
        y = v[..., 0] * sy[own][:, None] + v[..., 1] * cy[own][:, None] + A[own, 1][:, None]
        me.vertices.foreach_set("co", np.stack([x, y, v[..., 2]], -1).astype(np.float32).ravel())
        me.update()
    bpy.app.handlers.frame_change_pre.append(tick)
    tick(bpy.context.scene)


def mlight(p, fps):
    """A lamp that can move and flicker: fr = [(x, y, z, energy)] on every frame."""
    L = bpy.data.lights.new("lamp", "POINT")
    L.color, L.shadow_soft_size = S.hexcol(p["color"])[:3], p.get("radius", 1.0)
    L.use_shadow = p.get("shadow", True)
    ob = S._link(bpy.data.objects.new("lamp", L))
    for i, (x, y, z, e) in enumerate(p["fr"]):
        ob.location, L.energy = (x, y, z), e
        ob.keyframe_insert("location", frame=i + 1), L.keyframe_insert("energy", frame=i + 1)
    return ob


def sunmove(e, fps):
    """The sun crosses the sky: az and elev on every frame."""
    from mathutils import Vector
    s = bpy.data.objects["sun"]
    for i, (az, el) in enumerate(zip(e["az"], e["elev"])):
        a, h = math.radians(az), math.radians(el)
        s.rotation_quaternion = Vector((-math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))).to_track_quat("Z", "Y")
        s.keyframe_insert("rotation_quaternion", frame=i + 1)


def noshadow(e, fps):
    """Things behind the camera that must not darken the picture."""
    for o in bpy.data.objects:
        if any(o.name.startswith(n) for n in e["names"]):
            o.visible_shadow = False
