"""Runs inside Blender: everything The First Spot had, plus bending knees and elbows, for Even If."""
import importlib.util
import math
import os
import sys

import bpy

import sets as S

HERE = os.path.dirname(os.path.realpath(__file__))
FS = os.path.join(os.path.dirname(HERE), "first-spot")
sys.path[:0] = [HERE, FS]
_s = importlib.util.spec_from_file_location("fs_side", os.path.join(FS, "blender_side.py"))
fs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fs)


def install():
    fs.install()
    old = S.build_effects

    def build_effects(data):
        for e in data.get("effects", []):
            if e["kind"] == "bend":                                # degrees on every frame: elbows forward, knees back
                for part, vals in e["parts"].items():
                    ob = bpy.data.objects["%s_%s" % (e["actor"], part)]
                    ob.rotation_mode = "XYZ"
                    s = 1 if "Forearm" in part else -1
                    last = None
                    for i, v in enumerate(vals):
                        if v == last and i + 1 < len(vals) and vals[i + 1] == v:
                            continue
                        ob.rotation_euler = (s * math.radians(v), 0, 0)
                        ob.keyframe_insert("rotation_euler", frame=i + 1)
                        last = v
        old(data)
    S.build_effects = build_effects


# ---------------------------------------------------------------- soft rounded flames and sparks, worked out again on every picture
def _flame_mat():
    m = bpy.data.materials.new("ei_flame")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    uv, sep, ramp = N.new("ShaderNodeUVMap"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(uv.outputs[0], sep.inputs[0]), L.new(sep.outputs[1], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0, S.hexcol("#ffd873")
    e[1].position, e[1].color = 1, S.hexcol("#ff8a2a")
    k = ramp.color_ramp.elements.new(.45)
    k.color = S.hexcol("#ffae38")
    em, tr, mix, lw, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeOutputMaterial")
    core, mm = N.new("ShaderNodeMix"), N.new("ShaderNodeMath")                      # paler and brighter in the middle, near the bottom
    core.data_type, mm.operation = "RGBA", "MULTIPLY"
    inv = N.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = .95
    L.new(sep.outputs[1], inv.inputs[1])
    L.new(inv.outputs[0], mm.inputs[0]), L.new(mm.outputs[0], core.inputs[0])
    L.new(ramp.outputs[0], core.inputs[6])
    core.inputs[7].default_value = S.hexcol("#fff0b8")
    L.new(core.outputs[2], em.inputs[0])
    em.inputs[1].default_value = 1.05
    lw.inputs[0].default_value = .35
    p, q, sub = N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    sub.operation, p.operation, q.operation = "SUBTRACT", "POWER", "MULTIPLY"      # see-through toward the edge = a soft outline
    sub.inputs[0].default_value = 1
    L.new(lw.outputs["Facing"], sub.inputs[1]), L.new(sub.outputs[0], p.inputs[0])
    p.inputs[1].default_value = 1.1
    L.new(p.outputs[0], q.inputs[0]), L.new(p.outputs[0], mm.inputs[1])
    q.inputs[1].default_value = .85
    L.new(q.outputs[0], mix.inputs[0]), L.new(tr.outputs[0], mix.inputs[1]), L.new(em.outputs[0], mix.inputs[2]), L.new(mix.outputs[0], out.inputs[0])
    m["no_haze"] = True
    return m


def flames(e, fps):
    """e: list of (x, y, height, width, phase), sparks: (count, x0, x1, y0, y1, top)"""
    import numpy as np
    R, C = 26, 20
    v = (1 - np.cos(np.linspace(0, math.pi, R))) / 2             # rings close together at both ends, so the tip is truly round
    prof = np.sqrt(np.clip(1 - (2 * v ** .72 - 1) ** 2, 0, 1)) * (1 - .30 * v)      # a soft drop: round at the bottom and at the tip
    a = np.linspace(0, 2 * math.pi, C, endpoint=False)
    F = [(i * C + j, i * C + (j + 1) % C, (i + 1) * C + (j + 1) % C, (i + 1) * C + j) for i in range(R - 1) for j in range(C)]
    mat, obs = _flame_mat(), []

    def shape(f, t):
        x, y, h, w, ph = f
        hh = h * (1 + .13 * math.sin(5.1 * t + ph) + .08 * math.sin(8.7 * t + 2.3 * ph))
        sway = w * v ** 1.4 * (.46 * np.sin(4.6 * t - 4.2 * v + ph) + .16 * np.sin(7.9 * t - 7 * v + 1.7 * ph))
        rad = w * prof * (1 + .14 * np.sin(6.3 * t - 8 * v + ph))
        P = np.empty((R, C, 3), np.float32)
        P[..., 0] = x + sway[:, None] + rad[:, None] * np.cos(a)
        P[..., 1] = y + .5 * np.roll(sway, 1)[:, None] + rad[:, None] * np.sin(a) * .8
        P[..., 2] = -.05 + hh * v[:, None]
        return P.reshape(-1, 3)
    for f in e["list"]:
        me = bpy.data.meshes.new("flame")
        me.from_pydata(shape(f, 0).tolist(), [], F)
        u = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            u.data[l.index].uv = (.5, float(v[l.vertex_index // C]))
        me.materials.append(mat)
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        ob = S._link(bpy.data.objects.new("flame", me))
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False        # the lamps light the people: no speckle
        obs.append((me, f))
    n, x0, x1, y0, y1, top = e["sparks"]
    import random
    rg, sp = random.Random(5), []
    sm = S.emit_mat("ei_spark", "#ffd27a", 2.2)
    for i in range(n):
        ob = bpy.data.objects.new("spark", None)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rg.uniform(.035, .08))
        ob = bpy.context.object
        ob.data.materials.append(sm)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        sp.append((ob, rg.uniform(x0, x1), rg.uniform(y0, y1), rg.random(), rg.uniform(.10, .2), rg.uniform(0, 6)))

    def tick(sc, *_):
        t = (sc.frame_current - 1) / fps
        for me, f in obs:
            me.vertices.foreach_set("co", shape(f, t).ravel())
            me.update()
        for ob, x, y, p, sp_, ph in sp:
            u = (p + sp_ * t) % 1
            ob.location = (x + .5 * math.sin(1.7 * t + ph), y + .3 * math.sin(1.3 * t + 2 * ph), u * top)
            ob.scale = (max(.01, min(1, 6 * u, 5 * (1 - u))),) * 3
    bpy.app.handlers.frame_change_pre.append(tick)
    tick(bpy.context.scene)


_install = install


def install():
    import ei_props as E
    _install()
    E.proplib.BUILDERS.update(E.PROPS)
    fs.PUPPETS.update(E.PUPPETS)
    old = S.build_effects

    def build_effects(data):
        for e in data.get("effects", []):
            if e["kind"] == "flames":
                flames(e, data["fps"])
            elif e["kind"] in ("mass", "scroll", "sunmove", "noshadow"):
                getattr(E, e["kind"])(e, data["fps"])
        old(data)
    S.build_effects = build_effects
    oldp = S.prop
    S.prop = lambda p, fps=24: E.mlight(p, fps) if p.get("kind") == "mlight" else oldp(p, fps)
