"""Blender side building blocks: shapes, colours, light, camera, and a face with real eyes, lids, brows and a mouth that moves.
World rule: people face +y, the camera stands on the +y side looking back, so +x is on the LEFT of the picture. Angles in degrees."""
import math, os, sys
HERE = os.path.dirname(os.path.realpath(__file__)); ROOT = os.path.dirname(HERE)
os.environ.setdefault("TSE", os.path.join(ROOT, "town-story-engine"))
for p in ("/opt/tse/venv/lib/python3.13/site-packages",): sys.path.append(p)
for p in (os.path.join(ROOT, "town-story-engine", "blender"), os.path.join(ROOT, "even-if"), HERE): sys.path.insert(0, p)
import bpy, bmesh
import numpy as np, cv2
from mathutils import Matrix, Vector
cv2.setNumThreads(1)
from rig import Rx, Ry, Rz, smooth, keys, bump, noise
r_ = math.radians
TEX = os.path.join(HERE, "out", "tex"); os.makedirs(TEX, exist_ok=True)


# ------------------------------------------------------------------ colour
def lin(h):
    if not isinstance(h, str): return tuple(h[:3])
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c)


_m = {}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()


def mat(c="#ffffff", rough=.6, emit=0., tex=None, vcol=False, spec=.3, both=None, alpha=None):
    """One plain material: a colour, a picture (tex), or the colours stored on the points (vcol)."""
    k = (c, rough, emit, tex, vcol, spec, alpha)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(str(len(_m))); m.use_nodes = True; nt = m.node_tree
    if emit and not tex and alpha is None:
        nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(c), 1); e.inputs[1].default_value = emit
        o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; _m[k] = m; return m
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*lin(c), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    if tex:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(tex, check_existing=True); n.extension = "REPEAT"; nt.links.new(n.outputs[0], b.inputs["Base Color"])
    if vcol:
        n = nt.nodes.new("ShaderNodeAttribute"); n.attribute_name = "Col"; nt.links.new(n.outputs[0], b.inputs["Base Color"])
    if alpha is not None: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*lin(c), 1); b.inputs["Emission Strength"].default_value = emit; m.cycles.emission_sampling = "NONE"
    _m[k] = m; return m


# ------------------------------------------------------------------ objects
def _link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None: ob.parent = parent
    return ob


def M4(loc=(0, 0, 0), rot=None, scale=1.):
    """4x4 from a place, a turn (x, y, z degrees or a 3x3) and a size."""
    R = np.eye(3) if rot is None else np.array(rot, float) if np.ndim(rot) == 2 else Rz(r_(rot[2])) @ Ry(r_(rot[1])) @ Rx(r_(rot[0]))
    m = np.eye(4); m[:3, :3] = R * np.broadcast_to(np.array(scale, float), (3,))[None]; m[:3, 3] = loc; return m


def tf(ob, loc=(0, 0, 0), rot=None, scale=1.): ob.matrix_basis = Matrix(M4(loc, rot, scale).tolist()); return ob
def setm(ob, M): ob.matrix_basis = Matrix(np.asarray(M).tolist()); return ob
def grp(parent=None, loc=(0, 0, 0), rot=None, scale=1.): return tf(_link(bpy.data.objects.new("g", None), parent), loc, rot, scale)
def hide(ob, v=True):
    ob.hide_render = v
    for c in ob.children: hide(c, v)
def noshadow(ob): ob.visible_shadow = False; return ob


def mesh(V, F, m, smooth_=True, parent=None, uv=None, col=None, loc=(0, 0, 0), rot=None, scale=1.):
    me = bpy.data.meshes.new("m"); me.from_pydata(np.asarray(V, float).tolist(), [], [list(map(int, f)) for f in F])
    if uv is not None:
        l = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", l); me.uv_layers.new(name="U").data.foreach_set("uv", np.asarray(uv, float)[l].ravel())
    if col is not None:
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[np.asarray(col, float), np.ones(len(V))].ravel())
    me.materials.append(m); me.polygons.foreach_set("use_smooth", [smooth_] * len(me.polygons)); me.update()
    return tf(_link(bpy.data.objects.new("m", me), parent), loc, rot, scale)


def gridfaces(R, C, wrap=False, flip=False):
    i, j = np.meshgrid(np.arange(R - 1), np.arange(C if wrap else C - 1), indexing="ij"); a, b, c, d = i * C + j, i * C + (j + 1) % C, (i + 1) * C + (j + 1) % C, (i + 1) * C + j
    q = np.stack([a, b, c, d], -1).reshape(-1, 4); return q[:, ::-1] if flip else q


class Sheet:
    """A grid of points that gets new places on every picture: cloth, water, tubes."""
    def __init__(self, R, C, m, wrap=False, parent=None, smooth_=True, flip=False, uv=(1, 1), col=False):
        u, v = np.meshgrid(np.arange(C) / (C if wrap else C - 1) * uv[0], np.arange(R) / (R - 1) * uv[1])
        self.ob = mesh(np.zeros((R * C, 3)), gridfaces(R, C, wrap, flip), m, smooth_, parent, np.c_[u.ravel(), v.ravel()] if not wrap else None, np.zeros((R * C, 3)) if col else None)
        me = self.ob.data
        if wrap:                                                       # the seam: the last column of squares needs its own picture places
            f = gridfaces(R, C, wrap, False); j = np.stack([f[:, 0] % C, f[:, 0] % C + 1, f[:, 0] % C + 1, f[:, 0] % C], 1) / C * uv[0]; i = np.stack([f[:, 0] // C, f[:, 0] // C, f[:, 0] // C + 1, f[:, 0] // C + 1], 1) / (R - 1) * uv[1]
            if flip: i, j = i[:, ::-1], j[:, ::-1]
            me.uv_layers.new(name="U").data.foreach_set("uv", np.stack([j, i], -1).ravel())
    def set(self, P, col=None):
        me = self.ob.data; me.vertices.foreach_set("co", np.asarray(P, float).ravel())
        if col is not None: c = np.asarray(col, float).reshape(-1, 3); me.color_attributes["Col"].data.foreach_set("color", np.c_[c, np.ones(len(c))].ravel())
        me.update()


def ball(r=1., m=None, parent=None, loc=(0, 0, 0), rot=None, seg=28, squash=(1, 1, 1)):
    a, b = np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, np.pi, seg // 2 + 1); A, B = np.meshgrid(a, b)
    V = np.stack([np.sin(B) * np.cos(A), np.sin(B) * np.sin(A), np.cos(B)], -1) * r * np.array(squash)
    return mesh(V.reshape(-1, 3), gridfaces(len(b), seg, True, True), m, True, parent, None, None, loc, rot)


def dome(r=1., m=None, parent=None, cut=0., seg=32, loc=(0, 0, 0), rot=None):
    """The part of a ball above height cut (in radii)."""
    a, b = np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, math.acos(cut), 10); A, B = np.meshgrid(a, b)
    return mesh((np.stack([np.sin(B) * np.cos(A), np.sin(B) * np.sin(A), np.cos(B)], -1) * r).reshape(-1, 3), gridfaces(10, seg, True, True), m, True, parent, None, None, loc, rot)


def box(size, m, parent=None, loc=(0, 0, 0), rot=None, bev=.08, seg=3, smooth_=True):
    """A box with rounded edges; loc is the middle of it."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); s = np.array(size, float)
    for v in bm.verts: v.co = Vector(np.array(v.co) * s)
    b = min(bev, .49 * s.min())
    if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [smooth_] * len(me.polygons)); me.update()
    return tf(_link(bpy.data.objects.new("b", me), parent), loc, rot)


def lathe(prof, m, parent=None, seg=36, sq=2., loc=(0, 0, 0), rot=None, squash=(1, 1), scale=1., smooth_=True, uv=None):
    """Turned shape from (radius, height) pairs; sq > 2 makes it a rounded square."""
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); q = (np.abs(np.cos(a)) ** sq + np.abs(np.sin(a)) ** sq) ** (-1 / sq)
    V = np.stack([p[:, :1] * q * np.cos(a) * squash[0], p[:, :1] * q * np.sin(a) * squash[1], np.broadcast_to(p[:, 1:], (len(p), seg))], -1)
    if uv:
        s = Sheet(len(p), seg, m, True, parent, smooth_, False, uv); s.set(V); return tf(s.ob, loc, rot, scale)
    return mesh(V.reshape(-1, 3), gridfaces(len(p), seg, True), m, smooth_, parent, None, None, loc, rot, scale)


def frames(P):
    """Side and up directions along a line of points."""
    d = np.gradient(np.asarray(P, float), axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.zeros_like(d); u = np.array([1., 0, 0]) if abs(d[0, 0]) < .8 else np.array([0, 0, 1.])
    for i, t in enumerate(d):
        u = u - t * (u @ t); u /= np.linalg.norm(u) + 1e-9; n[i] = u
    return n, np.cross(d, n)


def tubepts(P, R, seg=12, flat=1.):
    P = np.asarray(P, float); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); n, b = frames(P); R = np.broadcast_to(R, len(P))
    return P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * n[:, None] + flat * np.sin(a)[None, :, None] * b[:, None])


def tube(P, R, m, parent=None, seg=12, flat=1., caps=True, loc=(0, 0, 0), rot=None):
    P = np.asarray(P, float); R = np.array(np.broadcast_to(R, len(P)), float)
    if caps:                                                           # round ends
        a, b = P[0] - P[1], P[-1] - P[-2]; a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); th = np.radians([80, 50, 25])
        P = np.vstack([[P[0] + a * R[0] * math.sin(t) for t in th], P, [P[-1] + b * R[-1] * math.sin(t) for t in th[::-1]]]); R = np.r_[[R[0] * math.cos(t) for t in th], R, [R[-1] * math.cos(t) for t in th[::-1]]]
    return mesh(tubepts(P, R, seg, flat).reshape(-1, 3), gridfaces(len(P), seg, True), m, True, parent, None, None, loc, rot)


def bez(*p, n=16):
    p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]; q = [p[i] + 0 * t for i in range(len(p))]
    while len(q) > 1: q = [a * (1 - t) + b * t for a, b in zip(q, q[1:])]
    return q[0]


def blob(outline, m, thick=.1, parent=None, dome_=.5, loc=(0, 0, 0), rot=None, scale=1.):
    """A soft flat pad from a closed outline in x-z (leaves, fins, puddles): thicker in the middle."""
    o = np.asarray(outline, float); c = o.mean(0); V, k = [], np.array([1, .93, .75, .5, .25, .02]); h = np.sqrt(np.maximum(0, 1 - k ** 2)) * thick
    for s in (1, -1):
        for q, z in zip(k, h): V.append(np.c_[(c + (o - c) * q)[:, 0], np.full(len(o), s * z), (c + (o - c) * q)[:, 1]])
    n, F = len(o), []
    for s in range(2): F.append(gridfaces(len(k), n, True, s == 0) + s * len(k) * n)
    return mesh(np.vstack(V), np.vstack(F), m, True, parent, None, None, loc, rot, scale)


# ------------------------------------------------------------------ a face on a rounded head
class Face:
    """Eyes, lids, brows, mouth and cheeks on an egg-shaped head with radii (rx, ry, rz) looking along +y."""
    def __init__(self, par, rad, skin, eye=.2, az=24, el=18, mel=-14, brow="#2a3a1a", mw=.2, squash=(1, .75, 1.15), cheeks=None, pupil=.52, brow_len=1.0, brow_th=.16, teeth=True, lid=None, line=.016, iris=None):
        self.rad, self.eye, self.az, self.el, self.mel, self.mw, self.sq, self.line = np.array(rad, float), eye, az, el, mel, mw, squash, line
        W, K = mat("#ffffff", .25, spec=.5), mat("#0c0a0c", .25, spec=.6); self.E = []
        for k in (-1, 1):
            p, R = self.at(k * az, el); g = grp(par); w = ball(1, W, g, seg=30); pu = grp(g); q = ball(pupil, K, pu, squash=(1, .32, 1), loc=(0, .88, 0), seg=24)
            if iris: ball(pupil * 1.32, mat(iris, .4), pu, squash=(1, .26, 1), loc=(0, .86, 0), seg=24)
            ball(pupil * .30, mat("#ffffff", .3, emit=1.), pu, loc=(-.18, 1.02, .22), squash=(1, .4, 1), seg=12)
            ld = dome(1.07, lid or skin, g, 0.); lo = dome(1.06, lid or skin, g, 0.); br = tube(bez((-1, 0, -.12), (0, .12, .30), (1, 0, -.12)), [brow_th * (1 - .45 * abs(x)) for x in np.linspace(-1, 1, 16)], mat(brow, .7), par, 10)
            self.E.append((k, g, pu, ld, lo, br, p, R))
        self.brow_len = brow_len; n = 28; self.n = n
        self.mo = Sheet(5, n, mat("#4a1020", .6), True, par); self.to = Sheet(4, n, mat("#e8697a", .5), True, par); self.te = Sheet(3, 14, mat("#ffffff", .3), False, par) if teeth else None
        self.ch = []
        if cheeks:
            for k in (-1, 1): p, R = self.at(k * (az + 17), el - 26); self.ch.append(tf(ball(eye * .62, mat(cheeks, .8), par, squash=(1, .12, .72), seg=18), p, R))

    def at(self, az, el, off=0.):
        a, e = r_(az), r_(el); d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); n = d / self.rad; n /= np.linalg.norm(n)
        yaw, pit = math.atan2(n[0], n[1]), math.asin(n[2]); return d * self.rad + n * off, Rz(-yaw) @ Rx(pit)

    def surf(self, X, Y, off):
        """Places on the head for points X (sideways) and Y (up), measured from the middle of the mouth."""
        a, e = X / self.rad[0], r_(self.mel) + Y / self.rad[2]; d = np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], -1); n = d / self.rad; n /= np.linalg.norm(n, axis=-1, keepdims=True); return d * self.rad + n * off

    def set(self, open_=0., wide=.5, smile=.3, gx=0., gy=0., lid=0., low=0., brow=(0., 0., 0.), wob=0., big=1., skew=0.):
        """open_ 0..1, wide 0 (oo) .. 1 (ee), smile -1..1, gaze gx (+ = toward +x) gy (+ = up), lid 0..1, brow = (raise, slant + = angry, one side higher)."""
        for k, g, pu, ld, lo, br, p, R in self.E:
            e = self.eye * big; tf(g, p - R @ np.array([0, e * self.sq[1] * .35, 0]), R, np.array(self.sq) * e); tf(pu, rot=(gy * 26 - 8, 0, -gx * 30))
            tf(ld, rot=(-(-62 + 152 * max(0, min(1, lid))), 0, 0)); tf(lo, rot=(180 + (-68 + 60 * low), 0, 0))
            up = e * self.sq[2] * (1.30 + .55 * brow[0] + .5 * brow[2] * k); q = p + R @ np.array([0, e * .55, up]); tf(br, q, R @ Ry(r_(-k * 28 * brow[1])), e * 1.02 * self.brow_len)
        t = np.linspace(0, 2 * np.pi, self.n, endpoint=False); o = max(0., open_); w = self.mw * (.62 + .55 * wide) * (1 - .18 * o * (1 - wide)); up, dn = self.line + o * self.mw * (.34 + .12 * (1 - wide)), self.line + o * self.mw * (.95 + .25 * (1 - wide))
        c, s = np.cos(t), np.sin(t); q = np.abs(c) ** (2.4 if smile > 0 else 2)
        X = w * c; Y = np.where(s > 0, up * np.abs(s) ** .7, -dn * np.abs(s) ** .8) + smile * self.mw * .55 * (q - .35) + skew * X + wob * .02 * np.sin(5 * t)
        cy = smile * self.mw * .55 * -.35 - (dn - up) * .4; k = np.array([1, .8, .55, .28, .01])[:, None]
        self.mo.set(self.surf(X * k, cy + (Y - cy) * k, .006 * self.rad[0] + .004)); on = min(1, o * 3.)
        ty = -dn * .62 + smile * self.mw * .55 * -.3; k = np.array([1, .7, .35, .01])[:, None]; self.to.set(self.surf(w * .52 * c * k * on, ty + dn * .30 * s * k * on, .012 * self.rad[0] + .008 if o > .08 else -.05))
        if self.te:
            x = np.linspace(-1, 1, 14) * w * .72; top = np.interp(x, np.r_[X[:self.n // 2 + 1][::-1]], np.r_[Y[:self.n // 2 + 1][::-1]]) - self.line * .8; h = min(1, max(0, o * 2.4 - .25)) * self.mw * .20
            self.te.set(self.surf(np.stack([x, x * .97, x * .95]), np.stack([top, top - h * .6, top - h]), (.012 * self.rad[0] + .010) if h > .002 else -.05))


# ------------------------------------------------------------------ light, sky, camera
LOOK = dict(day=dict(sky=("#bfe4f7", "#5fb2ea", "#2f86d6"), amb=.95, sun=("#fff0d6", 3.6, 48, 35), expo=0.), gold=dict(sky=("#ffe6b4", "#ffcb92", "#9fb4e2"), amb=.88, sun=("#ffcf8c", 3.9, 24, 40), expo=0.),
            storm=dict(sky=("#6d7f94", "#4a5a70", "#333f54"), amb=.95, sun=("#cfe0ff", 1.5, 60, 30), expo=.1), hot=dict(sky=("#ffe9b8", "#ffd27a", "#6fb8e6"), amb=.95, sun=("#fff0c0", 4.6, 58, 25), expo=0.),
            belly=dict(sky=("#8a5a9a", "#5a4a90", "#4a3f80"), amb=.55, sun=("#ffd9e8", .0, 60, 0), expo=.2), below=dict(sky=("#54606e", "#48525f", "#38414c"), amb=.55, sun=("#ffe0b0", .0, 60, 0), expo=.2))


def light(name="day", **kw):
    L = dict(LOOK[name], **kw); sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc, sp, ra = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], ra.inputs[0]); nt.links.new(ra.outputs[0], bg.inputs[0])
    a, b, c = L["sky"]; e = ra.color_ramp.elements; e[0].position, e[0].color = 0., (*lin(a), 1); e[1].position, e[1].color = .75, (*lin(c), 1); q = e.new(.28); q.color = (*lin(b), 1); bg.inputs[1].default_value = L["amb"]
    s = bpy.data.lights.new("sun", "SUN"); s.color, s.energy, s.angle = lin(L["sun"][0]), L["sun"][1], r_(3); ob = _link(bpy.data.objects.new("sun", s)); sun_dir(ob, L["sun"][2], L["sun"][3]); sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = L["expo"]; sc["amb"] = L["amb"]
    f = bpy.data.lights.new("fill", "SUN"); f.color, f.energy, f.angle, f.use_shadow = lin(L.get("fillc", "#fff4e6")), L.get("fill", .75), r_(20), False; fo = _link(bpy.data.objects.new("fill", f)); sun_dir(fo, 12, -18)
    return dict(sun=ob, bg=bg, ramp=ra, L=L, fill=fo)


def sun_dir(ob, elev, az): ob.rotation_euler = (r_(90 - elev), 0, r_(180 - az))           # az + = from the left of the picture


def lamp(loc, c="#ffffff", power=100., size=.5, shadow=True):
    l = bpy.data.lights.new("p", "POINT"); l.color, l.energy, l.shadow_soft_size = lin(c), power, size; l.use_shadow = shadow; ob = _link(bpy.data.objects.new("p", l)); ob.location = loc; return ob


class Cam:
    def __init__(self, fov=36):
        c = bpy.data.cameras.new("c"); self.ob = _link(bpy.data.objects.new("c", c)); self.c = c; c.sensor_fit, c.sensor_height, c.clip_end = "VERTICAL", 24, 2000; bpy.context.scene.camera = self.ob; self.fov(fov)
    def fov(self, v): self.c.lens = 12 / math.tan(r_(v) / 2); self.v = v
    def look(self, pos, at, roll=0., fov=None):
        if fov: self.fov(fov)
        self.pos, self.at_ = np.array(pos, float), np.array(at, float); d = self.at_ - self.pos; q = Vector(d).to_track_quat("-Z", "Y"); self.ob.matrix_world = Matrix.Translation(Vector(self.pos)) @ q.to_matrix().to_4x4() @ Matrix.Rotation(r_(roll), 4, "Z")
        self.R = np.array(self.ob.matrix_world)[:3, :3]
    def xy(self, p):
        """Where a place shows up in the picture: 0..1 from the left, 0..1 from the top."""
        q = self.R.T @ (np.array(p, float) - self.pos); f = 1 / math.tan(r_(self.v) / 2); return .5 + .5 * q[0] / -q[2] * f * 16 / 9, .5 - .5 * q[1] / -q[2] * f


def setup(w, h, samples=4, threads=0):
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; c = sc.cycles; c.device, c.samples = "CPU", samples
    c.use_adaptive_sampling, c.adaptive_threshold, c.use_denoising, c.denoiser, c.denoising_quality, c.denoising_prefilter = True, .1, True, "OPENIMAGEDENOISE", "FAST", "FAST"; c.use_light_tree = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 2, 1, 1, 1, 6; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True; c.pixel_filter_type = "BLACKMAN_HARRIS"
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 97
    if threads: r.threads_mode, r.threads = "FIXED", threads


# ------------------------------------------------------------------ small helpers for timing
def pop(t, a, d=.35, over=1.7):
    """0 before a, springs up past 1 and settles."""
    u = (t - a) / d
    if u <= 0: return 0.
    return 1 - math.exp(-5.5 * u) * math.cos(over * 2 * math.pi * u * .55)
def boing(t, a, amp=.25, f=3.2, d=5.): u = t - a; return 0. if u < 0 else amp * math.exp(-d * u) * math.sin(2 * math.pi * f * u)
def blink(t, k=0., every=3.1):
    u = (t + k * 1.37) % (every + .6 * math.sin(k * 2.1)); return math.sin(math.pi * u / .17) if u < .17 else 0.
