"""Icke-destruktiva renderingsalternativ för det befintliga dialogprojektet."""

import sys


def tune(scene, mode):
    if mode == "reference":
        return
    if mode in ("eevee4", "eevee2"):
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        ee = scene.eevee
        ee.taa_render_samples = 4 if mode == "eevee4" else 2
        ee.use_shadows = True
        ee.shadow_resolution_scale = 0.5
        ee.shadow_step_count = 4
        ee.shadow_pool_size = "128"
        return
    levels = {"cycles1": 1, "cycles2": 2, "cycles3": 3, "fast60": 1, "cull": 1}
    c = scene.cycles
    c.samples = levels[mode]
    scene.render.engine = "CYCLES"
    if mode in ("fast60", "cull"):
        c.max_bounces = 3
    else:
        c.max_bounces = 2
        c.glossy_bounces = 1
    if mode == "cull":
        scene.render.use_simplify = True
        c.use_camera_cull = True
        c.camera_cull_margin = 0.25
        for o in scene.objects:
            if o.type == "MESH" and not o.parent:
                o.cycles.use_camera_cull = True
    c.use_adaptive_sampling = False
    scene.render.use_persistent_data = True
    scene.render.image_settings.compression = 8
    scene.render.image_settings.color_mode = "RGB"


if __name__ == "__main__":
    import bpy

    tune(bpy.context.scene, sys.argv[-1])
