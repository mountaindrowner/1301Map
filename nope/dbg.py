import sys; sys.path.insert(0, "/home/user/1301Map/nope")
import scene7; from play import *
T = {q[0]: q for q in table()}; n, a, b, fn = T["26"]; reset(); s = Shot(n, a, b); fn(s); i = int(.3 * s.n); s.run(i); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); H = s.folks[0].spot(i)["head"]; c = np.array(bpy.context.scene.camera.matrix_world.translation)
from collections import Counter
from mathutils import Vector
for z in np.arange(1.35, 2.3, .07):
    r = []
    for x in np.linspace(-.6, .6, 13):
        p = H[0] + H[1] @ np.array([x, 0, z]); d = Vector(p - c).normalized(); ok, l, nn, fi, ob, m = bpy.context.scene.ray_cast(dg, Vector(c), d); r.append((ob.name + "/" + (ob.data.materials[ob.data.polygons[fi].material_index].name if ob.data.materials else "-"), round((l - Vector(c)).length, 1)) if ok else None)
    print("ROW", z, r)
