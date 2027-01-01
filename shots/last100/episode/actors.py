import action, cast
from world import *
from action import key

ROLES = {
    "Kai": ("ffb21f", "482542", "buns"),
    "Prince": ("6c378c", "d49138", "heir"),
    "Bea": ("f45272", "41203b", "varsity"),
    "Jay": ("19adba", "47261e", "runner"),
    "Rue": ("ff8135", "301937", "sport"),
    "Mother": ("b266a7", "653530", "buns"),
    "Doctor": ("f8fdff", "8694aa", "varsity"),
    "Cash": ("f26c36", "402538", "cap"),
    "Kit": ("7482ce", "e38937", "buns"),
    "Finn": ("97c83a", "5a2515", "varsity"),
    "Crowd": ("da253f", "281d27", "cap"),
    "Eli": ("171926", None, "hoodie"),
}


def ensemble(roles=ROLES):
    result = {}
    for n, (color, hair, outfit) in roles.items():
        a = cast.actor(n, color, hair, outfit)
        result[n] = a
        a["size"] = a["root"].scale.x
        for side in ("R", "L"):
            # The old flattened eye stroke extended past both sides of the new pupil.
            for o in a["Eye." + side].children:
                o.hide_render = o.hide_viewport = True
            pupil = a["p" + side]
            for glint in pupil.children:
                glint.visible_shadow = False
            for c in a["Shoulder." + side].children:
                if n in ("Eli", "Prince") and (
                    "Cuff" in c.name or "Sleeve" in c.name and c.name.startswith(n)
                ):
                    c.scale.x *= 1.078
                    c.scale.y *= 1.09
                if n in ("Eli", "Prince") and "Block" in c.name:
                    c.hide_render = c.hide_viewport = True
        if n in ("Jay", "Crowd", "Cash"):
            for o in a["Head"].children:
                if "Sculpted" in o.name and o.location.z > 5.28:
                    o.hide_render = o.hide_viewport = True
                if "Patch" in o.name:
                    o.location.y = -0.83
        if n in ("Mother", "Cash", "Doctor", "Bea", "Finn"):
            hair = hair or "673130"
            for j in (-1, 1):
                if n in ("Mother", "Bea"):
                    orb(j * 0.68, 0.24, 0.68, 0.41, 0.83, 1.79, hair, a["Head"])
                if n == "Doctor":
                    box(
                        j * 0.214,
                        -0.795,
                        0.49,
                        0.39,
                        0.07,
                        0.043,
                        "253653",
                        0.015,
                        p=a["Head"],
                    )
                    box(
                        j * 0.4,
                        -0.78,
                        0.612,
                        0.048,
                        0.066,
                        0.25,
                        "253653",
                        0.02,
                        p=a["Head"],
                    )
                    orb(j * 0.36, -0.53, 1.58, 0.15, 0.13, 0.15, "226582", a["Torso"])
            if n == "Mother":
                orb(0, 0.29, 1.39, 1.3, 1, 0.95, hair, a["Head"])
                for i in range(9):
                    orb(
                        (i - 4) * 0.134,
                        -0.524,
                        1.77 + 0.16 * abs(i - 4) / 4,
                        0.136,
                        0.12,
                        0.136,
                        WHITE,
                        a["Torso"],
                    )
            if n == "Doctor":
                box(0, 0.02, 1.24, 1.56, 1.61, 0.28, "299895", 0.124, p=a["Head"])
                box(0, 0, 1.51, 1.45, 1.49, 0.42, "36aeab", 0.19, p=a["Head"])
                box(0.54, -0.58, 1.16, 0.54, 0.088, 0.7, "47c1bf", p=a["Torso"])
                for w, h in ((0.33, 0.092), (0.09, 0.33)):
                    box(0.54, -0.64, 1.22, w, 0.05, h, WHITE, 0.012, p=a["Torso"])
            if n == "Bea":
                orb(0.26, 0.65, 0.87, 0.96, 0.89, 1.93, hair, a["Head"])
            if n == "Finn":
                box(0, 0, 1.06, 1.54, 1.64, 0.21, "70bb2c", 0.09, p=a["Head"])
        if n == "Eli":
            # Solid white sole, including the original sole shader under the toe.
            for side in ("R", "L"):
                for o in a["Foot." + side].children:
                    for m in o.material_slots:
                        m.link = "OBJECT"
                        m.material = fabric("fafafa")
    result["Crowd"]["surface"] = action.surface(result["Crowd"])
    return result
