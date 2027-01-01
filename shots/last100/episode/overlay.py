"""Camera-space real type. A stroke behind intact glyphs, no expanded self-intersecting paths."""

import bpy
from mathutils import Vector
from math import exp
import camera
from action import key
from script import balance, TRANSFERS, frame, CUTS
from story import captions
from motion import ease

W, H = camera.W, camera.H


def prepare(plan):
    spans = {}
    for lo, hi, group, idx in (captions(plan) if "meme" in plan else ()):
        if lo <= 450:
            for f in range(lo, hi):
                spans[f] = (group, idx)
    for row in plan["slots"]:
        words = row["text"].split()
        times = row["onsets"]
        lo = 0
        while lo < len(words):
            hi = lo + 1
            while (
                hi < len(words)
                and hi - lo < 3
                and len(" ".join(words[lo : hi + 1])) < 19
                and words[hi - 1][-1] not in ".?,!"
            ):
                hi += 1
            for i in range(lo, hi):
                stop = times[i + 1] if i + 1 < len(times) else frame(row["end"])
                for f in range(times[i], stop):
                    spans[f] = (words[lo:hi], i - lo)
            lo = hi
    return spans


def title(text, color, highlight=None):
    anchor = camera.label(text, color, highlight)
    if "set" not in anchor:
        anchor["set"] = True
        for ob in anchor.children:
            if ob.name.startswith("Edge"):
                ob.data.offset = 0
                ob.data.bevel_depth = 0.046
                ob.data.bevel_resolution = 1
                ob.location.z = -0.077
            ob.data.resolution_u = 5
    return anchor


def track(plan, screen, *, caption_y=0.131, caption_size=0.082):
    spans = prepare(plan)
    previous = {}
    prevset = set()
    cuts = {n for n, _ in CUTS}
    metrics = {"labels": 0, "caption_frames": 0, "max_labels": 0, "omitted": 0}
    widths = {}
    # Pre-create every label for one dependency-graph refresh.
    caps = {}
    tags = {}
    for f, heads in screen.items():
        if f in spans:
            words, i = spans[f]
            j = sum(len(t) + 1 for t in words[:i])
            caps[f] = title(" ".join(words).upper(), "ffffff", (j, j + len(words[i])))
        tags[f] = {}
        for name, (x, y, top, depth) in heads.items():
            n = balance(name, f, plan["events"])
            color = "ff0000" if n == 0 else "ff292b" if n <= 100 else "ffffff"
            tags[f][name] = title(f"{n:,}", color)
    bpy.context.view_layer.update()
    for a in camera.labels.values():
        widths[a] = max(
            max(q[0] for q in c.bound_box) - min(q[0] for q in c.bound_box)
            for c in a.children
        )
    for f, heads in screen.items():
        if f in cuts:
            previous = {}
        used = []
        active = set()
        fresh = {}

        def place(a, x, y, height, limit):
            scale = min(height, limit / max(0.1, widths[a]))
            key(a, "location", f, ((x - 0.5) * W, (y - 0.5) * H, -1))
            key(a, "scale", f, (scale * W,) * 3)
            active.add(a)

        if f in caps:
            place(caps[f], 0.5, caption_y, caption_size, 0.86)
            metrics["caption_frames"] += 1
        for name in sorted(
            heads, key=lambda k: (k not in ("Eli", "Crowd", "Mother"), k)
        ):
            x, y, top, depth = heads[name]
            a = tags[f][name]
            at = plan["events"].get(name, []) + [
                t for t, g, r, _ in TRANSFERS if name in (g, r)
            ]
            dt = min([f - t for t in at if f >= t] + [999])
            # Continuous perspective across dolly moves. Keep the principal
            # characters legible without the old pops at 8 and 15 units.
            near = 1 - ease((depth - 5) / 8)
            far = ease((depth - 13) / 15)
            h = (
                0.079
                + near * (0.029 if name in ("Crowd", "Eli", "Mother") else 0.012)
                - 0.021 * far
            )
            h *= 1 + 0.105 * exp(-dt / 2.5)
            limit = 0.33 + 0.15 * near - 0.101 * far
            half = min(limit, widths[a] * h) / 2 + 0.014
            x = max(half + 0.016, min(1 - half - 0.016, x))
            y = max(0.225, min(0.925, top + 0.047))
            if name in previous:
                u, v = previous[name]
                x = 0.7 * x + 0.3 * u
                y = 0.63 * y + 0.37 * v

            def safe(cx, cy):
                return (
                    half + 0.009 <= cx <= 0.991 - half
                    and 0.2 < cy < 0.956
                    and all(
                        abs(cx - u) > half + w or abs(cy - v) > 0.063
                        for u, v, w in used
                    )
                    and all(
                        abs(cx - u) > half + min(0.19, 0.85 / d)
                        or cy > min(0.91, t) + 0.012
                        or cy < v - min(0.18, 0.75 / d)
                        for actor, (u, v, t, d) in heads.items()
                        if actor != name
                    )
                )

            options = [(x, y)] + [
                (x + dx, y + dy)
                for dy in (0.068, 0.135, -0.067, 0.202, 0, 0.068, 0.135)
                for dx in (0, -0.12, 0.12, -0.24, 0.24)
            ]
            last = previous.get(name, (x, y))
            # Prefer the last free lane instead of switching on each depth tie.
            if name in previous:
                options.extend([(x, last[1]), last])

            def score(pt):
                cx, cy = pt
                return (
                    (cx - x) ** 2
                    + (cy - y) ** 2
                    + 0.75 * ((cx - last[0]) ** 2 + (cy - last[1]) ** 2)
                )

            chosen = next((pt for pt in sorted(options, key=score) if safe(*pt)), None)
            if chosen is None:
                chosen = next(
                    (
                        (cx, cy)
                        for cy in (0.935, 0.862, 0.789, 0.716)
                        for cx in (x, 0.26, 0.74, 0.5)
                        if safe(cx, cy)
                    ),
                    None,
                )
            if chosen is None:
                metrics["omitted"] += 1
                continue
            x, y = chosen
            fresh[name] = (x, y)
            used.append((x, y, half))
            place(a, x, y, h, limit)
        for a in prevset - active:
            key(a, "location", f, (0, 0, 2))
        prevset = active
        previous = fresh
        metrics["labels"] += len(used)
        metrics["max_labels"] = max(metrics["max_labels"], len(used))
    import action

    for a in camera.labels.values():
        samples = action.channels.get((a, "location"))
        if not samples:
            a.location = (0, 0, 2)
        elif samples[0][0] > 1:
            samples.insert(0, (1, (0, 0, 2)))
    return metrics
