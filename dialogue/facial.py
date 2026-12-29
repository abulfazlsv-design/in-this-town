"""Formnycklar för Rhubarb. Samma topologi i varje munform."""

from math import sin, cos, pi, sqrt
import bpy as b
from performance import smooth

# Halvbredd, halvhöjd, rundning, mungipor, synliga tänder, synlig tunga.
SHAPES = {
    "X": (0.223, 0.021, 0.63, 0.04, 0, 0),
    "A": (0.212, 0.029, 0.55, -0.009, 0, 0),
    "B": (0.262, 0.073, 0.49, 0.022, 0.56, 0.05),
    "C": (0.264, 0.124, 0.68, 0.036, 0.34, 0.30),
    "D": (0.222, 0.167, 0.75, 0, 0.19, 0.38),
    "E": (0.163, 0.141, 0.96, 0.006, 0.10, 0.26),
    "F": (0.105, 0.092, 1, 0.006, 0, 0.08),
    "G": (0.208, 0.066, 0.57, 0, 0.79, 0),
    "H": (0.237, 0.104, 0.75, 0.023, 0.24, 0.68),
}
# Ögonöppning, brynens höjd, lutning, asymmetri, huvudlutning.
MOODS = {
    "calm": (1, 0, 0, 0, 0),
    "curious": (1.09, 0.044, -0.13, -0.049, 0.14),
    "proud": (0.83, -0.025, 0.26, 0.038, -0.12),
    "doubt": (0.68, -0.042, 0.17, -0.094, 0.20),
    "sheepish": (0.94, 0.018, -0.35, 0.052, -0.15),
    "surprise": (1.22, 0.079, -0.18, 0.012, -0.09),
    "amused": (0.71, 0.02, -0.14, 0.028, 0.1),
    "angry": (0.76, -0.07, 0.42, 0.008, -0.11),
}


def surface(shape, layer):
    w, h, curve, smile, teeth, tongue = shape
    points = []
    for i in range(33):
        a = (i - 16) / 16
        x = a * w
        # Två höjder per kolumn. Tänder och tunga hålls inom läppkonturen.
        half = h * max(0, 1 - abs(a) ** (2 / curve)) ** 0.5
        z = -0.257 + smile * a * a
        top = z + half
        bottom = z - half
        if layer == 1:
            bottom = top - 1.6 * half * teeth
        elif layer == 2:
            top = bottom + 1.65 * half * tongue * (1 - 0.64 * a * a)
        y = -0.687 + 0.012 * a * a - 0.005 * layer
        points.extend([(x, y, bottom), (x, y, top)])
    return points


class Mouth:
    def __init__(self, head, name):
        old = [
            o
            for o in head.children
            if o.type == "MESH" and o.location.y < -0.65 and o.location.z < -0.21
        ]
        assert len(old) == (3 if name == "Kim" else 2)
        for o in old:
            o.hide_render = o.hide_viewport = True
        self.layers = []
        for layer, color in enumerate(("40142B", "FFF6E6", "FF6583")):
            mesh = b.data.meshes.new(f"{name}.mouth.{layer}")
            mesh.from_pydata(
                surface(SHAPES["X"], layer),
                [],
                [(i, i + 2, i + 3, i + 1) for i in range(0, 64, 2)],
            )
            mesh.materials.append(b.data.materials[color])
            obj = b.data.objects.new(mesh.name, mesh)
            b.context.collection.objects.link(obj)
            obj.parent = head
            obj.shape_key_add(name="X")
            for symbol, shape in SHAPES.items():
                if symbol == "X":
                    continue
                key = obj.shape_key_add(name=symbol)
                for v, co in zip(key.data, surface(shape, layer)):
                    v.co = co
            self.layers.append(obj)

    def set(self, f, weights, energy):
        for obj in self.layers:
            for k in obj.data.shape_keys.key_blocks[1:]:
                k.value = weights.get(k.name, 0)
                k.keyframe_insert("value", frame=f)
            # Justera öppningen runt munnen, inte runt huvudets mittpunkt.
            obj.scale.z = 1 + energy * 0.55 * sum(weights.get(v, 0) for v in "BCDEH")
            obj.location.z = 0.257 * (obj.scale.z - 1)
            obj.keyframe_insert("scale", frame=f)
            obj.keyframe_insert("location", frame=f)
