"""Preview specified frames only. Changes stay in memory."""

import bpy, sys
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1 :]
out = Path(args[0])
out.mkdir(exist_ok=True, parents=True)
s = bpy.context.scene
s.cycles.device = "CPU"
s.render.resolution_percentage = int(args[1])
s.cycles.samples = int(args[2])
s.render.use_persistent_data = True
s.render.image_settings.compression = 8
s.render.image_settings.color_mode = "RGB"
for n in args[3:]:
    s.frame_set(int(n))
    s.render.filepath = str(out / (n + ".png"))
    bpy.ops.render.render(write_still=True)
