"""Icke-destruktiva renderingsalternativ för det befintliga dialogprojektet."""

import sys


def select_gpu(scene, prefs, backend):
    """Behåll originalets Cycles-kvalitet och välj bara ett faktiskt grafikkort."""
    if scene.render.engine != "CYCLES":
        raise RuntimeError("Scenen måste redan använda Cycles.")
    try:
        prefs.compute_device_type = backend
    except (TypeError, ValueError) as exc:
        raise RuntimeError(f"Den här Blender-versionen saknar {backend}.") from exc
    devices = prefs.get_devices_for_type(backend)
    card = next((d for d in devices if d.type == backend), None)
    if card is None:
        raise RuntimeError(f"Ingen {backend}-GPU i Blender. Avbryter före rendering.")
    for device in devices:
        device.use = device.id == card.id
    scene.cycles.device = "GPU"
    print(f"BENCH_GPU {backend} {card.name}", flush=True)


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

    mode = sys.argv[-1]
    if mode in ("cuda", "optix"):
        select_gpu(bpy.context.scene, bpy.context.preferences.addons["cycles"].preferences, mode.upper())
    else:
        tune(bpy.context.scene, mode)
