"""Runs the Town Story Engine's own renderer, but draws with Cycles on the processor.
For computers with no graphics card: about 10x faster there than the default EEVEE setting."""
import os
import sys

src = os.environ["TSE_RENDER_SCRIPT"]
code = open(src, encoding="utf8").read()
call = "bpy.ops.render.render(animation=True)"
assert code.count(call) == 1, "the engine's render script changed: update cycles_render.py"
hook = "import sets as bsets  # noqa: E402  (bounce/render/sets.py)"
assert code.count(hook) == 1, "the engine's render script changed: update cycles_render.py"
code = code.replace(hook, hook + '''
if os.environ.get("TSE_PLUGIN"):            # a project's own props, puppets and lights (see first-spot/blender_side.py)
    import importlib.util as _iu
    sys.path[:0] = [os.path.dirname(os.environ["TSE_PLUGIN"]), os.path.join(BOUNCE, "core")]
    _sp = _iu.spec_from_file_location("tse_plugin", os.environ["TSE_PLUGIN"])
    _pl = _iu.module_from_spec(_sp)
    _sp.loader.exec_module(_pl)
    _pl.install()
''')
# pit_guard: someone sitting on the ground (root 1.5 lower) is not standing in a hole
code = code.replace('[2] < -0.08', '[2] < ' + os.environ.get("TSE_PIT", "-1.9"))
code = code.replace(call, '''
scene.render.engine = "CYCLES"
_c = scene.cycles
_c.device = "CPU"
_c.samples = SAMPLES
_c.use_adaptive_sampling, _c.adaptive_threshold = True, 0.1
_c.use_denoising, _c.denoiser = True, "OPENIMAGEDENOISE"
_c.denoising_quality, _c.denoising_prefilter = "FAST", "FAST"
_c.use_light_tree = False                      # nearly twice as fast here, same picture
_c.max_bounces, _c.diffuse_bounces, _c.glossy_bounces = 2, 1, 1
_c.transmission_bounces, _c.transparent_max_bounces = 2, 6
_c.caustics_reflective = _c.caustics_refractive = False
scene.render.use_persistent_data = True
'''  + '''
_pick = os.environ.get("PICK_FRAMES")
if _pick:                                   # only these frames (1-based), for contact sheets and repairs
    _fp = scene.render.filepath
    for _f in map(int, _pick.split(",")):
        scene.frame_set(_f)
        scene.render.filepath = os.path.join(_fp, "%04d" % _f)
        bpy.ops.render.render(write_still=True)
else:
    ''' + call)
exec(compile(code, src, "exec"), {"__name__": "__main__", "__file__": src})
