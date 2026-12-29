"""Ledhierarki och ögonkontroller från School V2."""

import bpy as b

sc = b.context.scene


def rig(name):
    root = sc.objects[name]
    left, body, right = sorted(root.children, key=lambda x: x.location.x)
    a, head, c = sorted(
        [o for o in body.children if o.type == "EMPTY"], key=lambda x: x.location.x
    )
    return root, body, head, [a, c], [left, right]


def smooth(t, a, z):
    x = min(1, max(0, (t - a) / (z - a)))
    return x * x * (3 - 2 * x)


def arc(t, a, z):
    x = min(1, max(0, (t - a) / (z - a)))
    return 4 * x * (1 - x)


def bump(t, peak, width):
    return smooth(t, peak - width, peak) * (1 - smooth(t, peak, peak + width))


def keys(f, obj, *attrs):
    for attr in attrs:
        obj.keyframe_insert(attr, frame=f)


# Bildrutor är ettbaserade. Styr blicken separat från huvudets trögare rörelse.
def track(t, *points):
    """Kubisk interpolering utan översläng mellan spelade poser."""
    if t <= points[0][0]:
        return points[0][1]
    if t >= points[-1][0]:
        return points[-1][1]

    def velocity(i):
        if i == 0 or i == len(points) - 1:
            return 0
        a, m, z = points[i - 1 : i + 2]
        v = (m[1] - a[1]) / (m[0] - a[0])
        w = (z[1] - m[1]) / (z[0] - m[0])
        return 2 * v * w / (v + w) if v * w > 0 else 0

    i = next(i for i, pt in enumerate(points) if pt[0] >= t)
    a, x = points[i - 1]
    z, y = points[i]
    u = (t - a) / (z - a)
    return (
        x
        + (y - x) * smooth(t, a, z)
        + (z - a) * u * (1 - u) * ((1 - u) * velocity(i - 1) - u * velocity(i))
    )


class Eyes:
    def __init__(self, head):
        self.parts = []
        self.brows = []
        for o in head.children:
            if o.type == "MESH" and o.location.y < -0.65 and 0 < o.location.z < 0.12:
                self.parts.append((o, o.location.copy(), o.scale.copy()))
            if o.type == "CURVE":
                center = o.data.splines[0].bezier_points[1].co.copy()
                if center.y < -0.67:
                    self.brows.append((o, center))
        assert len(self.parts) == 6 and len(self.brows) in (2, 4)

    def act(self, f, gaze, up, opening, lift, tilt, asym):
        for o, base, size in self.parts:
            side = 1 if base.x > 0 else -1
            o.location = base
            if base.y < -0.68:
                o.location.x = side * 0.30 + gaze - (0.035 if base.y < -0.71 else 0)
                o.location.z += up
            o.location.z = 0.043 + opening * (o.location.z - 0.043)
            o.scale.z = size.z * opening
            keys(f, o, "location", "scale")
        for o, c in self.brows:
            side = 1 if c.x > 0 else -1
            lash = abs(c.x) > 0.4
            o.rotation_euler.y = 0 if lash else side * tilt
            o.location = c - o.rotation_euler.to_matrix() @ c
            o.location.z += 0.13 * (opening - 1) if lash else lift + side * asym
            keys(f, o, "location", "rotation_euler")
