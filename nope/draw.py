"""blender -b --python draw.py -- <scene files> <shots> <mode> [w] [samples] [threads]
mode: all = every picture of the shot into out/final (skips finished ones); a+b+c = only those moments (0..1 of the shot) into out/look"""
import sys, time, os; sys.path.insert(0, "/home/user/1301Map/nope")
from play import *; import importlib
a = sys.argv[sys.argv.index("--") + 1:]; [importlib.import_module(m) for m in a[0].split(",")]; w = int(a[3]) if len(a) > 3 else 1080; sm = int(a[4]) if len(a) > 4 else 4; th = int(a[5]) if len(a) > 5 else 1; T = {q[0]: q for q in table()}
ALL = sorted(m[:-3] for m in os.listdir(HERE) if m.startswith("scene") and m.endswith(".py"))
for name in a[1].split(","):
    name, _, part = name.partition("@"); n, f0, f1, fn = T[name]; t0 = time.time()
    d = os.path.join(HERE, "out", "final" if a[2] == "all" else "look"); os.makedirs(d, exist_ok=True)
    if a[2] == "all":
        lo, hi = map(int, part.split("-")) if part else (f0, f1); todo = [(f - f0, os.path.join(d, "%05d.jpg" % f)) for f in range(max(lo, f0), min(hi, f1)) if not os.path.exists(os.path.join(d, "%05d.jpg" % f))]
    else: todo = [(min(f1 - f0 - 1, int(float(q) * (f1 - f0))), os.path.join(d, "%s_%s.jpg" % (name, q))) for q in a[2].split("+")]
    if not todo: continue
    try: reset(); s = Shot(n, f0, f1); fn(s)
    except Exception:
        import traceback; traceback.print_exc(); print("FAILED", name); continue
    setup(w, w * 16 // 9, sm, th); t1 = time.time(); r = bpy.context.scene.render
    for i, p in todo:
        try: s.run(i)
        except Exception: import traceback; traceback.print_exc(); print("FAILED", name); break
        q = p[:-4] + ".tmp%d.jpg" % os.getpid(); r.filepath = q; bpy.ops.render.render(write_still=True); os.replace(q, p)
    print("DREW", name, "pictures", len(todo), "build %.1f" % (t1 - t0), "each %.2f" % ((time.time() - t1) / len(todo)), flush=True)
