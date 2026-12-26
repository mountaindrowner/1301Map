"""Runs the Town Story Engine's own renderer, but draws with Cycles on the processor.
For computers with no graphics card: about 10x faster there than the default EEVEE setting."""
import os
import sys

src = os.environ["TSE_RENDER_SCRIPT"]
code = open(src, encoding="utf8").read()
call = "bpy.ops.render.render(animation=True)"
assert code.count(call) == 1, "the engine's render script changed: update cycles_render.py"
code = code.replace(call, '''
scene.render.engine = "CYCLES"
_c = scene.cycles
_c.device = "CPU"
_c.samples = SAMPLES
_c.use_adaptive_sampling, _c.adaptive_threshold = True, 0.1
_c.use_denoising, _c.denoiser = True, "OPENIMAGEDENOISE"
_c.denoising_quality, _c.denoising_prefilter = "FAST", "FAST"
_c.max_bounces, _c.diffuse_bounces, _c.glossy_bounces = 2, 1, 1
_c.transmission_bounces, _c.transparent_max_bounces = 2, 6
_c.caustics_reflective = _c.caustics_refractive = False
scene.render.use_persistent_data = True
''' + call)
exec(compile(code, src, "exec"), {"__name__": "__main__", "__file__": src})
