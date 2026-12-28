"""Runs inside Blender: everything The First Spot had, plus bending knees and elbows, for Even If."""
import importlib.util
import math
import os
import sys

import bpy

import sets as S

HERE = os.path.dirname(os.path.realpath(__file__))
FS = os.path.join(os.path.dirname(HERE), "first-spot")
sys.path.insert(0, FS)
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
