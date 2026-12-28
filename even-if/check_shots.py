"""Builds every shot without drawing it: python check_shots.py [ids]  Prints problems with feet (sinking, sliding, legs too short)."""
import sys, time, io, contextlib
from concurrent.futures import ProcessPoolExecutor
import shots, rig


def one(k):
    t = time.time()
    try:
        S = shots.SHOTS[k]()
        out = "%-5s %6.2f-%6.2f" % (k, S.t0, S.t1)
        n = 0
        for p in S.P:
            b = p.bake(24, S.N)
            f = io.StringIO()
            with contextlib.redirect_stdout(f):
                flo = p.floor * p.s
                for q in b:
                    pass
                lo, sl = rig.check(p.name, p.s, b)
            if p.name in S.check:
                bad = [] if lo - flo > -.03 else ["LOW %.2f" % (lo - flo)]
                bad += ["SLIDE %.2f" % sl] if sl > .03 else []
                ov = max(q[2]["over"] for q in b)
                bad += ["REACH %.2f" % ov] if ov > .06 else []
                if bad:
                    out += "\n      %s: %s | %s" % (p.name, " ".join(bad), f.getvalue().strip()[10:])
            else:
                n += 1
        return out + "  +%d crowd, %d far  (%.0fs)" % (n, sum(len(e["people"]) for e in S.fx if e["kind"] == "mass"), time.time() - t), (k, S.t0, S.t1)
    except Exception:
        import traceback
        return k + " FAILED\n" + traceback.format_exc()[-900:], None


if __name__ == "__main__":
    ks = sys.argv[1:] or list(shots.SHOTS)
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(one, ks))
    print(*[r[0] for r in R], sep="\n")
    T = [r[1] for r in R if r[1]]
    for a, b in zip(T, T[1:]):
        if len(ks) > 1 and not sys.argv[1:] and abs(a[2] - b[1]) > 1e-6:
            print("GAP between", a, b)
