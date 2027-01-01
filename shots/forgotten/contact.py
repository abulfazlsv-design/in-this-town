"""Constrain the scratching arm against the actual head, hair and cap in head space."""

from mathutils.bvhtree import BVHTree
from motion import ease
from action import channels


def geometry(bone):
    verts, faces = [], []
    for ob in bone.children:
        if ob.type != "MESH" or ob.hide_render:
            continue
        base = len(verts)
        mat = ob.matrix_parent_inverse @ ob.matrix_basis
        verts.extend(mat @ v.co for v in ob.data.vertices)
        faces.extend(tuple(base + i for i in p.vertices) for p in ob.data.polygons)
    return verts, faces


class Contact:
    def __init__(self, a):
        self.head = a["Head"]
        self.arm = a["Shoulder.L"]
        self.shape = BVHTree.FromPolygons(*geometry(self.head))
        self.verts, self.faces = geometry(self.arm)
        self.samples = 0

    def scratch(self, f, phase):
        # The local Y axis reverses when the limb is raised past horizontal.
        rel = self.head.matrix_basis.inverted()

        def touching(roll):
            self.arm.rotation_euler.y = roll
            mat = rel @ self.arm.matrix_basis
            shell = BVHTree.FromPolygons([mat @ v for v in self.verts], self.faces)
            return bool(self.shape.overlap(shell))

        outer, inner = 0.33, -0.55
        if touching(outer) or not touching(inner):
            raise ValueError(
                f"Check hand contact at {f}: {phase}, {touching(outer)}, {touching(inner)}"
            )
        for _ in range(9):
            mid = (outer + inner) * 0.5
            if touching(mid):
                inner = mid
            else:
                outer = mid
        blend = ease((phase - 0.93) / 0.07)
        angle = 0.1 * (1 - blend) + (outer + 0.004) * blend
        if touching(angle):
            raise ValueError(f"Hand crosses hair at {f}")
        channels[self.arm, "rotation_euler"][-1] = (f, tuple(self.arm.rotation_euler))
        self.samples += int(phase == 1)
