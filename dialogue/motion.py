"""Shared V4 easing and alternating planted-foot gait from Hello."""

import itertools
from math import sin, pi


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def curve(f, *keys):
    for (a, x), (b, y) in itertools.pairwise(keys):
        if f <= b:
            return x + (y - x) * ease((f - a) / (b - a))
    return keys[-1][1]


def gait(t, n, length):
    # Half a stride to accelerate and brake. One foot stays locked through each swing.
    t = max(0, min(n, t))
    i = min(n - 1, int(t))
    u = t - i
    d = t - 0.5
    if t < 1:
        d = 0.5 * t * t
    if t > n - 1:
        d = n - 1 - 0.5 * (n - t) ** 2
    p = ease((u - 0.065) / 0.86)
    swing = max(0, i - 1) + (min(i + 1, n - 1) - max(0, i - 1)) * p
    feet = [(length * swing, sin(pi * p), p), (length * i, 0, 0)]
    if i % 2:
        feet.reverse()
    strength = min(1, t, n - t)
    return length * d, feet, strength
