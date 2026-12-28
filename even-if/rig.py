"""How the people of Even If move. Every pose is worked out from where the FEET are, so a planted foot never slides or sinks.
Units: x, y and foot places are story units; hip and foot lift are in body units (2 = standing with straight legs).
Angles in degrees. yaw 0 faces the camera (+y), yaw + turns to the person's own left."""
import math

import numpy as np

import cast
import faces

r = math.radians
SUB = 8                                                            # steps per picture for the springs


def smooth(u):
    u = max(0., min(1., u))
    return u * u * u * (u * (6 * u - 15) + 10)


def keys(t, *kv, ease=smooth):
    """keys(t, (t0, v0), (t1, v1), ...): glides from value to value."""
    if t <= kv[0][0]:
        return kv[0][1]
    for (a, x), (b, y) in zip(kv, kv[1:]):
        if t <= b:
            u = ease((t - a) / max(1e-6, b - a))
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return kv[-1][1]


def bump(t, a, b, c, d):
    return smooth((t - a) / (b - a)) * (1 - smooth((t - c) / (d - c)))


def noise(t, k, s=1.0):
    return .6 * math.sin(t * 1.9 * s + k * 2.4) + .4 * math.sin(t * 3.1 * s + k * 5.1 + 1)


def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def limb_angles(M):                                                # M = Ry(b) Rz(c) Rx(a), the engine's order for limbs
    c = math.asin(max(-1, min(1, M[1, 0])))
    return math.atan2(-M[1, 2], M[1, 1]), math.atan2(-M[2, 0], M[0, 0]), c


RHO, FLAT = .30, .486 - .30                                        # the sandal: rounded toe and heel, flat in the middle
_H = np.linspace(0, 1.45, 291)                                     # half of the knee bend


def roll(ph):
    """The middle of the sole when the shin leans by ph and the foot rolls over toe (-) or heel (+) without sliding."""
    a = np.abs(ph)
    return -np.sign(ph) * (FLAT * (1 - np.cos(a)) + RHO * (a - np.sin(a))), FLAT * np.sin(a) + RHO * (1 - np.cos(a))


def reach(dy, dx, h=_H):
    """For every knee bend: how high the hip is above the floor when the foot is dy ahead and dx aside. -> heights, lean of hip-to-foot line"""
    g = np.zeros_like(h) + math.asin(max(-.95, min(.95, dy / 2)))
    for _ in range(9):
        g = np.arcsin(np.clip((dy + roll(g - h)[0]) / np.maximum(2 * np.cos(h), .05), -.999, .999))
    L = 2 * np.cos(h) * np.cos(g)
    return np.sqrt(np.maximum(L * L - dx * dx, 1e-4)) + roll(g - h)[1], g


def leg(H, F, psi, s):
    """Hip H, foot place F (world), foot direction psi -> world rotation of the thigh, knee bend, how far it could not reach."""
    d = Rz(-psi) @ (np.array(F) - H) / s
    z, g = reach(d[1], d[0])
    want = -d[2]
    k = int(np.argmax(z))
    if want >= z[k]:                                               # stretched as far as it goes
        h, over = _H[k], want - z[k]
    else:
        j = k + int(np.argmax(z[k:] <= want)) if (z[k:] <= want).any() else len(z) - 1
        h = _H[j - 1] + (_H[j] - _H[j - 1]) * (z[j - 1] - want) / max(1e-9, z[j - 1] - z[j]) if j > k else _H[k]
        over = 0.
    zz, gg = reach(d[1], d[0], np.array([h]))
    g, up = float(gg[0]), float(zz[0])
    ph = g - h
    return Rz(psi) @ Ry(math.atan2(-d[0], max(.2, up - float(roll(ph)[1])))) @ Rx(g + h), 2 * h, over


class Feet:
    """Where each foot is planted, and when it steps."""

    def __init__(self, x, y, yaw, s, w=.5):
        self.s, self.w, self.ev = s, w, {-1: [], 1: []}
        self.start = {k: (*self.at(k, x, y, yaw), yaw) for k in (-1, 1)}

    def at(self, k, x, y, yaw, fwd=0.0):
        a = r(yaw)
        return x + k * self.w * self.s * math.cos(a) - fwd * math.sin(a), y + k * self.w * self.s * math.sin(a) + fwd * math.cos(a)

    def step(self, k, t0, t1, x, y, yaw, lift=.22, fwd=0.0):
        """Foot k (-1 left, 1 right) goes to its place beside (x, y)."""
        self.ev[k].append((t0, t1, (*self.at(k, x, y, yaw, fwd), yaw), lift))

    def walk(self, path, t0, t1, dt, first=-1, lift=.20):
        """path(t) -> x, y, yaw of the body. Each foot lands where the body will pass over it."""
        n, k, sw = max(2, int(round((t1 - t0) / dt))), first, .86
        dt = (t1 - t0) / n
        for i in range(n + 1):
            land = t0 + dt * (i + .55)
            mid = land + dt * .57
            self.step(k, land - sw * dt, land, *path(mid if i < n - 1 else 1e9), lift=lift)
            k = -k

    def get(self, k, t):
        p, planted, z = self.start[k], True, 0.
        for a, b, q, lift in self.ev[k]:
            if t >= b:
                p = q
            elif t > a:
                u = (t - a) / (b - a)
                e = smooth(.08 + u * .92) if u > 0 else 0
                e = (e - smooth(.08)) / (1 - smooth(.08))
                p = tuple(i + (j - i) * e for i, j in zip(p, q))
                z, planted = lift * math.sin(math.pi * u ** .8) ** 1.2, False
                break
            else:
                break
        return p, z, planted


SPRING = dict(las=(2.6, .50), ras=(2.6, .50), lar=(2.6, .55), rar=(2.6, .55), le=(3.4, .55), re=(3.4, .55), nod=(3.6, .62), turn=(3.6, .75), tilt=(3.0, .6), roll=(3.0, .6), twist=(3.0, .6))
BASE = dict(x=0., y=0., yaw=0., hip=None, pitch=0., roll=0., twist=0., nod=0., turn=0., tilt=0., las=0., ras=0., lar=4., rar=4., lat=0., rat=0., le=10., re=10., mood="neutral", mouth="", gx=0., gy=0., lid=0.)


class Person:
    """fn(t) gives any of the BASE values; feet is a Feet (or None: stays where it starts)."""

    def __init__(self, name, avatar, fn, feet, k=0.0, blinks=(), alive=1.0, spring=True, snap=(), floor=0.0):
        self.floor, self._ik = floor, {}
        self.name, self.av, self.fn, self.feet, self.k, self.blinks, self.alive, self.spring, self.snap = name, avatar, fn, feet, k, blinks, alive, spring, snap
        self.s, self.skin = cast.SIZE[avatar], cast.CAST[avatar][1]

    def raw(self, t):
        q = dict(BASE, **self.fn(t))
        a, k = self.alive, self.k                                  # breathing and small weight shifts, always, everybody at their own time
        br = math.sin(t * 1.75 + k)
        q["pitch"] += -.7 * a * br
        q["roll"] += .8 * a * noise(t, k)
        q["nod"] += .7 * a * br + .8 * a * noise(t, k + 2)
        q["tilt"] += 1.1 * a * noise(t, k + 4)
        q["turn"] += 1.6 * a * noise(t, k + 6)
        for n, i in (("las", 1), ("ras", 3)):
            q[n] += 1.8 * a * noise(t, k + i)
        for n, i in (("lar", 1), ("rar", 3)):
            q[n] += 1.0 * a * (1 + br)
        q["_sway"] = .035 * a * noise(t * .7, k + 9)
        for b in self.blinks:
            u = (t - b) / .20
            if 0 <= u < 1:
                q["lid"] = max(q["lid"], min(1., 1.6 * math.sin(math.pi * u)))
        return q

    def bake(self, fps, n):
        st, vel, out, dt = {}, {}, [], 1 / fps / SUB
        for i in range(-int(.5 * fps), n):                         # half a second of run-up, so nothing jerks at the start
            for j in range(SUB):
                q = self.raw((i + j / SUB) / fps if i >= 0 else 0.0)
                if self.spring:
                    for c, (f, z) in SPRING.items():
                        w = 2 * math.pi * f
                        if c not in st:
                            st[c], vel[c] = q[c], 0.
                        vel[c] += (w * w * (q[c] - st[c]) - 2 * z * w * vel[c]) * dt
                        st[c] += vel[c] * dt
            if i >= 0:
                q = self.raw(i / fps)
                q.update(st)
                out.append((i / fps, q))
        if any(q["hip"] is None for _, q in out):                  # hip height smoothed over a few pictures: no bumps in the walk
            hs = np.array([self.pose(t, dict(q), True) for t, q in out])
            w = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2)
            sm = np.convolve(np.pad(hs, 4, "edge"), w / w.sum(), "valid")
            for (t, q), v, m in zip(out, hs, sm):
                q["_hip"] = min(v, m)
        done = []
        for t, q in out:                                           # hands rest ON the floor, never in it
            f = self.pose(t, q)
            for _ in range(40):
                c = corners(f[0], f[1], self.s)
                bad = [a for a, n in (("la", "Left Forearm"), ("ra", "Right Forearm")) if q.get(a + "to") is None and c[n][:, 2].min() < -.004 + self.floor * self.s]
                if not bad:
                    break
                for a in bad:
                    q[a + "s"] += .5
                    q["le" if a == "la" else "re"] += .5
                f = self.pose(t, q)
            done.append(f)
        return done

    def aim(self, q, a, k, tg, T, W, C, ya):
        """Finds shoulder and elbow angles that bring the hand to a place, staying near the pose it was in."""
        e = "le" if a == "la" else "re"
        N = (a + "s", a + "r", a + "t", e)
        base = np.array([q[n] for n in N], float)
        g = Rz(-ya) @ (np.array([tg[0], tg[1], tg[2] - self.floor]) - (C + W @ np.array([0, 0, 1.]) * self.s)) / self.s
        o = T @ np.array([k * 1., 0, .5])

        def palm(v):
            M = Rz(k * r(v[2])) @ Ry(-k * r(v[1])) @ Rx(r(v[0]))
            return o + M @ np.array([k * .5, 0, -.5]) + M @ Rx(r(v[3])) @ np.array([0, 0, -.92])
        key, lam = a, np.array([.0016, .0024, .0020, .0012])
        lo, hi = np.array([-70, -28, -95, 0.]), np.array([195, 100, 95, 142.])
        def solve(v, n):
            for _ in range(n):
                p = palm(v)
                J = np.stack([(palm(v + d) - p) / 2. for d in np.eye(4) * 2.], 1)
                H = J.T @ J + np.diag(lam ** 2)
                v = np.clip(v + np.clip(np.linalg.solve(H, J.T @ (g - p) - lam ** 2 * (v - base)), -22, 22), lo, hi)
            return v, np.linalg.norm(palm(v) - g)
        v, miss = solve(self._ik.get(key, base + np.array([25, 5, 0, 30.])), 14)
        if miss > .15:                                             # stuck: try again from an arm that is already lifted
            for st in ((130, 20, 0, 70), (165, 10, 0, 110), (90, 60, 0, 90)):
                v2, m2 = solve(np.array(st, float), 22)
                if m2 < miss - .1:
                    v, miss = v2, m2
        self._ik[key] = v
        w = tg[3] if len(tg) > 3 else 1.
        for n, b, x in zip(N, base, v):
            q[n] = b + (x - b) * w

    def tall(self, x, y, side, ft):
        """As tall as the legs allow, with the knees just soft."""
        hip = 9.
        for k, (p, z, on) in ft.items():
            d = Rz(-r(p[2])) @ np.array([p[0] - x - side[k][0] * self.s, p[1] - y - side[k][1] * self.s, 0]) / self.s
            hip = min(hip, reach(d[1], d[0])[0].max() + z * (1.6 if not on else 1) - side[k][2])
        return hip - .001

    def pose(self, t, q, only=False):
        s, ya = self.s, r(q["yaw"])
        ft = {k: self.feet.get(k, t) for k in (-1, 1)}
        c, sn = math.cos(ya), math.sin(ya)
        x, y = q["x"] + q["_sway"] * c * s, q["y"] + q["_sway"] * sn * s
        T = Rz(r(q["twist"])) @ Ry(r(q["roll"])) @ Rx(-r(q["pitch"]))
        W = Rz(ya) @ T
        side = {k: Rz(ya) @ T @ np.array([k * .5, 0, 0]) for k in (-1, 1)}
        hip = q["hip"]
        if hip is None:
            hip = q["_hip"] if "_hip" in q else self.tall(x, y, side, ft)
        if only:
            return hip
        js, bend, over, C = {}, {}, 0., np.array([x, y, hip * s])
        for k, n in ((-1, "Left"), (1, "Right")):
            p, z, on = ft[k]
            if q.get("knock"):                                     # knees knocking: the leg turns in and out on its planted heel
                psi, c_ = r(p[2] + k * q["knock"]), np.array([k * .48, -FLAT, 0]) * s
                m = np.array([p[0], p[1], 0]) + Rz(r(p[2])) @ c_ - Rz(psi) @ c_
                p = (m[0], m[1], math.degrees(psi))
            R, kn, ov = leg(C + side[k] * s, (p[0], p[1], z * s), r(p[2]), s)
            js[n + " Leg"] = limb_angles(W.T @ R)
            bend[n + " Shin"] = math.degrees(kn)
            over = max(over, ov if on else 0)
            a = "la" if k < 0 else "ra"
            tg = q.get(a + "to")                                   # a place in the world for this hand: (x, y, z) or (x, y, z, how much)
            if tg is not None and (len(tg) < 4 or tg[3] > .001):
                self.aim(q, a, k, tg, T, W, C, ya)
            A = Rz(-k * -r(q[a + "t"])) @ Ry(-k * r(q[a + "r"])) @ Rx(r(q[a + "s"]))
            js[n + " Arm"] = limb_angles((Rz(r(q["twist"])) @ Ry(r(q["roll"])) @ Rx(-r(q["pitch"]))).T @ A)
            bend[n + " Forearm"] = max(0., q["le" if k < 0 else "re"])
        js["Torso"] = (-r(q["pitch"]), r(q["roll"]), r(q["twist"]))
        js["Head"] = (-r(q["nod"]), r(q["tilt"]), r(q["turn"]))
        up = W @ np.array([0, 0, 1.])
        loc = (x + up[0] * s, y + up[1] * s, hip + up[2] - 3 + self.floor)          # the engine counts height from a standing person
        return dict(loc=loc, yaw=ya, joints={a: [float(v) for v in b] for a, b in js.items()}, face=faces.face(q["mood"], q["mouth"], q["gx"], q["gy"], q["lid"], self.skin), vis=True), bend, dict(over=over, on={k: ft[k][2] for k in ft})


# ---------------------------------------------------------------- the checker: every corner of every body block, on every picture
def corners(fr, bend, s):
    L = np.array([fr["loc"][0], fr["loc"][1], (fr["loc"][2] + 3) * s])
    T = Rz(fr["yaw"]) @ _xyz(fr["joints"]["Torso"])
    out = {"Torso": L + s * _box((0, 0, 0), (1, .5, 1)) @ T.T}
    H = T @ _xyz(fr["joints"]["Head"])
    out["Head"] = L + s * ((np.array([0, 0, 1.]) @ T.T) + _box((0, 0, .5), (.62, .62, .6)) @ H.T)
    for k, n in ((-1, "Left"), (1, "Right")):
        for part, low, piv, cen in (("Arm", "Forearm", (k * 1., 0, .5), (k * .5, 0, -.5)), ("Leg", "Shin", (k * .5, 0, -1.), (0, 0, -1.))):
            a, b, c = fr["joints"]["%s %s" % (n, part)]
            M = T @ Ry(b) @ Rz(c) @ Rx(a)
            o = np.array(piv) @ T.T + np.array(cen) @ M.T
            out[n + " " + part] = L + s * (o + _box((0, 0, .5), (.488, .494, .5)) @ M.T)
            B = M @ Rx(r((1 if part == "Arm" else -1) * bend["%s %s" % (n, low)]))
            out[n + " " + low] = L + s * (o + (_SOLE if part == "Leg" else _box((0, 0, -.5), (.48, .486, .5))) @ B.T)
    return out


def _xyz(e): return Rz(e[2]) @ Ry(e[1]) @ Rx(e[0])
def _box(c, h): return np.array([[c[0] + a * h[0], c[1] + b * h[1], c[2] + d * h[2]] for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)])


_a = np.linspace(0, math.pi / 2, 24)
_SOLE = np.array([[x, sg * (FLAT + RHO * math.sin(a)), -1 + RHO * (1 - math.cos(a))] for x in (-.48, .48) for sg in (-1, 1) for a in _a] + [[x, y, -.3] for x in (-.48, .48) for y in (-.486, .486)])


def check(name, s, baked):
    low, slide, over, jump, prev = (9, ""), (0, ""), 0, (0, ""), None
    for i, (fr, bend, info) in enumerate(baked):
        c = corners(fr, bend, s)
        for p, v in c.items():
            z = v[:, 2].min()
            if z < low[0]:
                low = (z, "%s %.2fs" % (p, i / 24))
        over = max(over, info["over"])
        if prev:
            for k, n in ((-1, "Left Shin"), (1, "Right Shin")):
                if info["on"][k] and prev[1]["on"][k]:
                    a, b = prev[0][n], c[n]
                    j = np.where((a[:, 2] < .02 * s) & (b[:, 2] < .02 * s))[0]
                    if len(j):
                        d = min(np.hypot(*(b[q, :2] - a[q, :2])) for q in j)
                        if d > slide[0]:
                            slide = (d, "%s %.2fs" % (n, i / 24))
            for p in c:
                d = np.abs(c[p] - prev[0][p]).max()
                if d > jump[0]:
                    jump = (d, "%s %.2fs" % (p, i / 24))
        prev = (c, info)
    print("%-10s lowest %.3f (%s)  foot slide %.3f (%s)  out of reach %.3f  fastest %.2f (%s)" % (name, *low, *slide, over, *jump), flush=True)
    return low[0], slide[0]


# ---------------------------------------------------------------- where things are, for props that are held or worn
def spots(fr, bend, s, floor=0.0):
    """World places and directions of the head, chest and both hands: name -> (place, 3x3 rotation)."""
    T = Rz(fr["yaw"]) @ _xyz(fr["joints"]["Torso"])
    L = np.array([fr["loc"][0], fr["loc"][1], floor + (fr["loc"][2] - floor + 3) * s])
    H = T @ _xyz(fr["joints"]["Head"])
    out = dict(chest=(L, T), head=(L + s * T @ np.array([0, 0, 1.]), H))
    for k, n, m in ((-1, "Left", "l"), (1, "Right", "r")):
        a, b, c = fr["joints"][n + " Arm"]
        M = T @ Ry(b) @ Rz(c) @ Rx(a)
        e = T @ np.array([k * 1., 0, .5]) + M @ np.array([k * .5, 0, -.5])
        B = M @ Rx(r(bend[n + " Forearm"]))
        out[m] = (L + s * (e + B @ np.array([0, 0, -.92])), B)
    return out


def euler(R):
    """3x3 -> degrees for Blender's XYZ order."""
    return [math.degrees(v) for v in (math.atan2(R[2, 1], R[2, 2]), -math.asin(max(-1, min(1, R[2, 0]))), math.atan2(R[1, 0], R[0, 0]))]


def along(d, up=(0, 0, 1.)):
    """Rotation that points a thing's +y along d."""
    y = np.array(d, float) / np.linalg.norm(d)
    u = np.array(up, float) if abs(np.dot(y, up)) < .97 else np.array([0, 1., 0])
    x = np.cross(y, u)
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)
