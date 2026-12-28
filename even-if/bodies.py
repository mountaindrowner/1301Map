"""Blocky bodies with knees and elbows, clothes painted all the way around, and simple caps, hair and beards.
Everything is painted by where a point sits on the body, so trims, belts and shawls line up on every side."""
import json
import math
import os
import shutil
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.realpath(__file__))
ENG = os.environ.get("TSE", os.path.join(os.path.dirname(HERE), "town-story-engine"))
A = os.path.join(ENG, "assets", "avatars_classic")
FACES = os.path.join(ENG, "assets", "generated", "faces")
PX, SS = 170, 2                                                    # texture pixels per stud, and extra sharpness while painting


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


# ------------------------------------------------------------------ shapes (x right, y up, front is -z)
SOLE = .30


def outline(y0, y1, top="flat", bottom="flat", hz=.5, r=.07):
    """Side view of a box, front to back, with small rounded corners, or a half circle where a joint is."""
    p, n = [], []

    def arc(cy, cz, rad, a0, a1, k):
        for a in np.linspace(a0, a1, k):
            n.append((math.sin(a), math.cos(a))), p.append((cy + rad * math.sin(a), cz + rad * math.cos(a)))
    q = math.pi / 2
    if top == "flat":
        arc(y1 - r, hz - r, r, 0, q, 5), arc(y1 - r, -hz + r, r, q, 2 * q, 5)
    else:
        arc(y1, 0, hz, 0, 2 * q, 15)
    if bottom == "flat":
        arc(y0 + r, -hz + r, r, 2 * q, 3 * q, 5), arc(y0 + r, hz - r, r, 3 * q, 4 * q, 5)
    elif bottom == "sole":                                         # rounded toe and heel, so a step can roll (SOLE is also in rig.py)
        arc(y0 + SOLE, -hz + SOLE, SOLE, 2 * q, 3 * q, 9), arc(y0 + SOLE, hz - SOLE, SOLE, 3 * q, 4 * q, 9)
    else:
        arc(y0, 0, hz, 2 * q, 4 * q, 15)
    p.append(p[0]), n.append(n[0])
    return np.array(p), np.array(n)


def patches(hx, y0, y1, r=.07, **kw):
    """Three patches (around the side, left cap, right cap): grids of points and normals."""
    p, n = outline(y0, y1, r=r, **kw)
    rows = [(-1, a) for a in np.linspace(math.pi / 2, 0, 5)] + [(1, a) for a in np.linspace(0, math.pi / 2, 5)]
    G, N = [], []
    for s, a in rows:
        q = p - n * (r * (1 - math.cos(a)))
        G.append(np.c_[np.full(len(q), s * (hx - r + r * math.sin(a))), q])
        N.append(np.c_[np.full(len(q), s * math.sin(a)), n * math.cos(a)])
    out = [(np.array(G), np.array(N))]
    e = p - n * r
    for s in (-1, 1):                                              # flat ends: a fan of triangles
        out.append((s * hx, e, s))
    return out


def grid_mesh(P):
    """Joins patches into one mesh with a texture layout. -> verts, normals, uvs, faces, layout, (w, h)"""
    V, N, U, F, L = [], [], [], [], []
    size = []
    for q in P:
        if len(q) == 2:
            w = np.linalg.norm(np.diff(q[0], axis=1), axis=2).max(0).sum()
            h = np.linalg.norm(np.diff(q[0], axis=0), axis=2).max(1).sum()
        else:
            h, w = np.ptp(q[1], axis=0)
        size.append((int(w * PX) + 2, int(h * PX) + 2))
    W, y = max(s[0] for s in size) + 8, 4
    H = sum(s[1] for s in size) + 8 * len(size)

    def tri(a, b, c, n):
        A_, B_, C_ = (np.array(V[k]) for k in (a, b, c))
        F.append([a, b, c] if np.dot(np.cross(B_ - A_, C_ - A_), n) > 0 else [a, c, b])
    for q, (w, h) in zip(P, size):
        o = len(V)
        if len(q) == 2:
            g, n = q
            a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=1), axis=2).max(0))]
            b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=2).max(1))]
            a, b = a / a[-1], b / b[-1]
            R, C = g.shape[:2]
            for i in range(R):
                for j in range(C):
                    V.append(g[i, j].tolist()), N.append(n[i, j].tolist()), U.append([(4 + a[j] * (w - 1) + .5) / W, (y + b[i] * (h - 1) + .5) / H])
            for i in range(R - 1):
                for j in range(C - 1):
                    k = [o + i * C + j, o + i * C + j + 1, o + (i + 1) * C + j + 1, o + (i + 1) * C + j]
                    m = np.array(N[k[0]]) + N[k[2]]
                    tri(k[0], k[1], k[2], m), tri(k[0], k[2], k[3], m)
            L.append(("grid", g, n, a, b, 4, y, w, h))
        else:
            x, e, s = q
            lo = e.min(0)
            sp = np.maximum(np.ptp(e, axis=0), 1e-6)
            pts = np.vstack([[(e[:, 0].min() + e[:, 0].max()) / 2, 0], e])
            for yy, zz in pts:
                V.append([x, yy, zz]), N.append([s, 0, 0]), U.append([(4 + (zz - lo[1]) / sp[1] * (w - 1) + .5) / W, (y + (yy - lo[0]) / sp[0] * (h - 1) + .5) / H])
            for i in range(1, len(pts) - 1):
                if np.linalg.norm(pts[i] - pts[i + 1]) > 1e-6:
                    tri(o, o + i, o + i + 1, np.array([s, 0, 0]))
            L.append(("flat", x, lo, sp, s, 4, y, w, h))
        y += h + 8
    return V, N, U, F, L, (W, H)


def paint_texture(L, size, centre, fn, path):
    """fn(X, H, D, N) -> colours. X to their right, H above the ground, D toward the front."""
    W, Ht = size
    im = np.zeros((Ht, W, 3), np.float32)
    for q in L:
        x0, y0, w, h = q[-4:]
        sa, sb = (np.arange(w * SS) + .5) / (w * SS), (np.arange(h * SS) + .5) / (h * SS)
        if q[0] == "grid":
            _, g, n, a, b = q[:5]

            def grid(q):
                t = np.stack([np.stack([np.interp(sa, a, q[i, :, k]) for k in range(3)], -1) for i in range(len(b))])
                i = np.clip(np.searchsorted(b, sb) - 1, 0, len(b) - 2)
                f = ((sb - b[i]) / np.maximum(b[i + 1] - b[i], 1e-9)).clip(0, 1)[:, None, None]
                return t[i] * (1 - f) + t[i + 1] * f
            P, Nn = grid(g) + np.array(centre), grid(n)
        else:
            _, x, lo, sp, s = q[:5]
            zz, yy = np.meshgrid(lo[1] + sa * sp[1], lo[0] + sb * sp[0])
            P = np.stack([np.full(zz.shape, x), yy, zz], -1) + np.array(centre)
            Nn = np.zeros(P.shape)
            Nn[..., 0] = s
        c = fn(P[..., 0], P[..., 1] + 3, -P[..., 2], Nn)
        c = cv2.resize(c.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
        im[y0:y0 + h, x0:x0 + w] = c
        im[y0 - 4:y0, x0:x0 + w], im[y0 + h:y0 + h + 4, x0:x0 + w] = c[:1], c[-1:]
        im[y0:y0 + h, :4], im[y0:y0 + h, x0 + w:x0 + w + 4] = c[:, :1], c[:, -1:]
    cv2.imwrite(path, im[..., ::-1].clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------------ hats, hair and beards
class Mesh:
    def __init__(self, pal):
        self.pal, self.V, self.N, self.U, self.F = pal, [], [], [], []
        self.names = list(pal)

    def uv(self, c):
        return [(self.names.index(c) + .5) / len(self.names), .5]

    def grid(self, P, col, wrap=False, N=None):
        """P: rows x columns x 3. col: one colour, or fn(row, column) -> colour."""
        R, C = P.shape[:2]
        for i in range(R - 1):
            for j in range(C if wrap else C - 1):
                q = [P[i, j], P[i, (j + 1) % C], P[i + 1, (j + 1) % C], P[i + 1, j]]
                o = len(self.V)
                self.V += [v.tolist() for v in q]
                if N is None:
                    n = np.cross(q[1] - q[3], q[2] - q[0])
                    n = n / (np.linalg.norm(n) + 1e-9)
                    self.N += [n.tolist()] * 4
                else:
                    self.N += [N[i, j].tolist(), N[i, (j + 1) % C].tolist(), N[i + 1, (j + 1) % C].tolist(), N[i + 1, j].tolist()]
                self.U += [self.uv(col(i, j) if callable(col) else col)] * 4
                t = np.cross(q[1] - q[3], q[2] - q[0])
                self.F += [[o, o + 1, o + 2], [o, o + 2, o + 3]] if np.dot(t, np.array(self.N[-4:]).sum(0)) >= 0 else [[o, o + 2, o + 1], [o, o + 3, o + 2]]

    def lathe(self, prof, col, square=4.0, sx=1.0, sz=1.0, at=(0, 0, 0), n=48, lean=(0, 0)):
        """Round (or rounded-square) shape from a list of (radius, height). lean moves the top sideways."""
        prof = np.array(prof, float)
        P, N = np.zeros((len(prof), n, 3)), np.zeros((len(prof), n, 3))
        d = np.gradient(prof, axis=0)
        h0, h1 = prof[:, 1].min(), prof[:, 1].max()
        for i, (r, h) in enumerate(prof):
            k = ((h - h0) / max(h1 - h0, 1e-6)) ** 2
            for j in range(n):
                a = 2 * math.pi * j / n
                c, s = math.cos(a), math.sin(a)
                q = (abs(c) ** square + abs(s) ** square) ** (-1 / square)
                P[i, j] = at[0] + r * q * c * sx + lean[0] * k, at[1] + h, at[2] + r * q * s * sz + lean[1] * k
                m = np.array([math.copysign(abs(c) ** (square - 1), c) * d[i, 1], -d[i, 0], math.copysign(abs(s) ** (square - 1), s) * d[i, 1]])
                m[[0, 2]] *= 1 / max(1e-6, math.hypot(abs(c) ** (square - 1), abs(s) ** (square - 1)))
                N[i, j] = m / (np.linalg.norm(m) + 1e-9)
        mid = P.reshape(-1, 3).mean(0)
        if ((P - mid) * N).sum() < 0:
            N = -N
        self.grid(P, col, True, N)

    def ball(self, c, r, col, n=12, m=8, scale=(1, 1, 1)):
        c = np.array(c, float)
        P, N = np.zeros((m + 1, n, 3)), np.zeros((m + 1, n, 3))
        for i in range(m + 1):
            for j in range(n):
                a, b = 2 * math.pi * j / n, math.pi * i / m
                d = np.array([math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)])
                P[i, j], N[i, j] = c + d * r * np.array(scale), d
        self.grid(P, col, True, N)


def on_head(az, r=.63, sq=5.0):
    """Point around the head, az 0 = front, + = their right."""
    s, c = math.sin(az), math.cos(az)
    q = (abs(s) ** sq + abs(c) ** sq) ** (-1 / sq)
    return r * q * s, -r * q * c


def step(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def beard(m, length=.12, col="hair", col2="hair2", rows=0, thick=.07, wide=.44):
    """Along the jaw from ear to ear, below the mouth. rows > 0 adds bands of curls, as on the carvings."""
    az = np.radians(np.linspace(-104, 104, 61))
    T = np.linspace(0, 1, 15)
    P = np.zeros((len(T) + 1, len(az), 3))
    for j, a in enumerate(az):
        x, z = on_head(a, .60)
        side = max(step(abs(x), .27, .50), 0)
        top = -.425 + side * .30 + step(-abs(z), -.55, -.1) * .30 * (side > .9)
        low = -.60 - length * (1 - step(abs(x), wide - .06, wide + .10)) + .10 * step(-abs(z), -.5, 0) * (side > .9)
        for i, t in enumerate(T):
            y = top + (low - top) * t
            k = .60 + .022 + thick * (1 - .85 * step(abs(math.degrees(a)), 48, 88)) * math.sin(math.pi * min(1, .12 + t * .8)) + (.012 if (j // 2) % 2 else 0)
            q = on_head(a, k)
            P[i, j] = q[0], y, q[1]
        q = on_head(a, .50)
        P[-1, j] = q[0] * .96, low + .01, q[1]
    m.grid(P[:, ::-1], lambda i, j: col2 if (j // 2) % 2 else col)
    for k in range(rows):
        y = -.52 - (length + .02) * (k + .5) / rows
        for i in range(9):
            x = (i - 4) * wide / 4.2
            m.ball((x, y, -.74), .066, col if (i + k) % 2 else col2, 9, 6)


def hair_back(m, col="hair", col2="hair2", low=-.45, curls=True):
    """Hair behind the ears that ends in rows of curls at the neck, as on the carvings."""
    az = np.radians(np.linspace(82, 278, 49))
    P = np.zeros((9, len(az), 3))
    for j, a in enumerate(az):
        side = step(math.cos(a), -.35, .10)
        for i in range(9):
            t = i / 8
            y = .50 - t * (.50 - (low + side * .40))
            q = on_head(a, .652 + .05 * t * (1 - side) + (.010 if j % 2 else 0))
            P[i, j] = q[0], y, q[1]
    m.grid(P[:, ::-1], lambda i, j: col2 if (j // 2) % 2 else col)
    if curls:
        for k in range(3):
            for i in range(8):
                m.ball(((i - 3.5) * .16, low + .10 - .13 * k, .70 - .02 * k), .098, col if (i + k) % 2 else col2, 9, 6)


def curly(m, seed=1, r=.13, low=.22, col="hair", col2="hair2", n=230):
    """Short curly hair: a shell plus many small curls."""
    m.lathe([(.60, .40), (.655, .46), (.66, .56), (.63, .65), (.45, .71), (.0, .73)], col, 5)
    rng = np.random.default_rng(seed)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        q = math.sqrt(1 - y * y)
        d = np.array([q * math.cos(a), y, q * math.sin(a)])
        k = (np.abs(d) ** 5).sum() ** (-1 / 5)
        p = d * k * .62
        front = p[2] < -.30
        if p[1] < (.41 if front else (low if p[2] < .1 else -.28)):
            continue
        m.ball(p + [0, .02, 0], float(rng.uniform(r * .85, r * 1.15)), col if rng.random() < .6 else col2, 9, 6)


def long_hair(m, col="hair", col2="hair2", low=-1.0):
    m.lathe([(.60, .36), (.65, .44), (.66, .56), (.63, .65), (.45, .71), (.0, .73)], col, 5)
    hair_back(m, col, col2, low, curls=False)


def head_shawl(m, col, trim):
    """A shawl over the hair, open at the face, falling to the shoulders."""
    az = np.radians(np.linspace(-296, 296 - 180, 3))[:0]
    P, R = [], 16
    for i in range(R + 1):
        t = i / R
        row = []
        for a in np.radians(np.linspace(38 + 14 * (1 - t), 322 - 14 * (1 - t), 57)):
            y = .60 - t * 1.42
            q = on_head(a, .69 + .16 * step(t, .55, 1) + (.012 if t > .3 else 0) * math.cos(26 * a))
            row.append((q[0], y, q[1]))
        P.append(row)
    m.grid(np.array(P)[:, ::-1], lambda i, j: trim if (i >= R - 1 or j < 2 or j > 53) else col)
    m.lathe([(.60, .40), (.70, .43), (.71, .56), (.68, .68), (.50, .75), (.0, .78)], col, 4.6)
    m.lathe([(.705, .40), (.73, .42), (.73, .49), (.705, .51)], trim, 4.6)


# ------------------------------------------------------------------ put a person together
def person(name, paint, skin, pal, head, face="neutral"):
    """paint(part, X, H, D, N) -> colours for every point of the body."""
    d = os.path.join(A, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    src = json.load(open(os.path.join(A, "remy", "avatar.json")))
    js = dict(name=name, rig="R6", height=1.0, parts={}, accessories=[])
    h = dict(src["parts"]["Head"], color=(rgb(skin) / 255).tolist())
    shutil.copyfile(os.path.join(FACES, face + ".png"), os.path.join(d, "face.png"))

    def build(part, key, spec, cen):
        V, N, U, F, L, size = grid_mesh(spec)
        f = "limb_%s.png" % key
        paint_texture(L, size, cen, lambda X, H, D, Nn: paint(part, X, H, D, Nn), os.path.join(d, f))
        return dict(verts=V, normals=N, uvs=U, faces=F), f
    g, f = build("Torso", "torso", patches(1.0, -1, 1), (0, 0, 0))
    js["parts"]["Torso"] = dict(center=[0, 0, 0], pivot=[0, 0, 0], parent=None, texture=f, **g)
    js["parts"]["Head"] = h
    k = 9000
    for part, cx, cy, px, py, low in (("Left Arm", -1.5, 0, -1, .5, "Left Forearm"), ("Right Arm", 1.5, 0, 1, .5, "Right Forearm"),
                                      ("Left Leg", -.5, -2, -.5, -1, "Left Shin"), ("Right Leg", .5, -2, .5, -1, "Right Shin")):
        c = (cx, cy, 0)
        g, f = build(part, part.replace(" ", "").lower(), patches(.488, 0, 1, bottom="round", hz=.494), c)
        js["parts"][part] = dict(center=list(c), pivot=[px, py, 0], parent="Torso", texture=f, **g)
        g, f = build(part, low.replace(" ", "").lower(), patches(.48, -1, 0, top="round", hz=.486, bottom="sole" if "Shin" in low else "flat"), c)
        k += 1
        js["accessories"].append(dict(id=k, name=low, part=part, texture=f, tint=[1., 1., 1.], **g))
    m = Mesh({n: rgb(c) for n, c in pal.items()})
    head(m)
    im = np.zeros((8, 16 * len(m.names), 3), np.uint8)
    for i, n in enumerate(m.names):
        im[:, i * 16:i * 16 + 16] = m.pal[n][::-1]
    cv2.imwrite(os.path.join(d, "acc.png"), im)
    if m.V:
        js["accessories"].append(dict(id=k + 1, name="Head things", part="Head", texture="acc.png", tint=[1., 1., 1.], verts=m.V, normals=m.N, uvs=m.U, faces=m.F))
    json.dump(js, open(os.path.join(d, "avatar.json"), "w"))
    return name
