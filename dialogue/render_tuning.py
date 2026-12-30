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
    # Retain geometry between frames and use faster lossless PNG compression.
    scene.render.use_persistent_data = True
    scene.render.image_settings.compression = 8
    return card.name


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


def configure(scene, mode, prefs):
    if mode in ("cuda", "optix"):
        return select_gpu(scene, prefs, mode.upper())
    if mode == "cpu":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        return "CPU"
    if mode == "eevee":
        from cloud_gpu import probe

        devices = list(probe())
        nvidia = [d for d in devices if "NVIDIA" in d.get("vendor", "").upper()]
        if not nvidia or len(nvidia) != len(devices):
            raise RuntimeError(f"Kräver NVIDIA EGL med OpenGL 4.3. Hittade {devices}")
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = 16
        scene.eevee.use_shadows = True
        return nvidia[0]["renderer"]
    tune(scene, mode)
    return "legacy"


if __name__ == "__main__":
    import bpy
    import json
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from eli import require_eli

    require_eli(bpy.context.scene)
    mode = sys.argv[-1]
    sc = bpy.context.scene
    device = configure(sc, mode, bpy.context.preferences.addons["cycles"].preferences)
    print(
        "TOWN_RENDER "
        + json.dumps(
            dict(
                renderer=mode,
                engine=sc.render.engine,
                device=device,
                samples=(
                    sc.eevee.taa_render_samples
                    if mode == "eevee"
                    else sc.cycles.samples
                ),
                bounces=None if mode == "eevee" else sc.cycles.max_bounces,
                persistent_data=sc.render.use_persistent_data,
                png_compression=sc.render.image_settings.compression,
                view=sc.view_settings.view_transform,
                resolution=[sc.render.resolution_x, sc.render.resolution_y],
                resolution_percent=sc.render.resolution_percentage,
            )
        ),
        flush=True,
    )
