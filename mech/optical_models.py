"""Generate nominal, unmounted KiCad STEP packages using build123d 0.10.

Run this file to rebuild the two optical models in f-91w.3dshapes.
All dimensions are in millimetres. Internal details and colours are illustrative.
Everlight drawing, page 2
https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/ALS-PT19-315C-L177-TR8_V8.pdf
OSRAM drawing, pages 13–14
https://look.ams-osram.com/m/b8aabf0a68aa28/original/LO-Y876.pdf
"""

from pathlib import Path
from build123d import (
    Align,
    Box,
    Color,
    Compound,
    Cylinder,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RectangleRounded,
    export_step,
    extrude,
    fillet,
    import_step,
    loft,
)
from math import isclose

OUT = Path(__file__).resolve().parents[1] / "f-91w.3dshapes"
SILVER = (0.77, 0.78, 0.79)
IVORY = (0.92, 0.89, 0.80)
GOLD = (0.94, 0.72, 0.32)


def block(x, y, z, dx, dy, dz):
    return Pos(x, y, z) * Box(dx, dy, dz, align=(Align.CENTER, Align.CENTER, Align.MIN))


def detail(shape, name, color):
    (shape,) = shape.solids()
    shape.label = name
    shape.color = Color(*color)
    return shape


def save(name, parts, dimensions):
    model = Compound(children=parts, label=name)
    assert model.is_valid
    path = OUT / (name + ".step")
    if not export_step(model, path):
        raise RuntimeError(f"STEP export failed for {path}")
    result = import_step(path)
    assert result.is_valid
    box = result.bounding_box()
    print(name, len(result.solids()), box)
    assert abs(box.min.Z) < 0.00001
    assert all(isclose(v, d, abs_tol=0.00001) for v, d in zip(box.size, dimensions))


def receiver():
    # Everlight ALS-PT19-315C/L177/TR8, Rev. 8 p.2. The bottom collector has a tab.
    base = block(0, 0, 0.04, 1.62, 0.80, 0.10)
    p = [detail(base, "Substrate", (0.85, 0.79, 0.59))]
    for sign, label in ((-1, "1 Collector"), (1, "2 Emitter")):
        foot = block(sign * 0.625, 0, 0, 0.45, 0.70, 0.04)
        if sign < 0:
            foot += block(-0.30, 0, 0, 0.20, 0.30, 0.04)
        end = block(sign * 0.83, 0, 0.04, 0.04, 0.70, 0.10)
        cover = block(sign * 0.725, 0, 0.14, 0.25, 0.70, 0.04)
        p.append(detail(foot + end + cover, label, SILVER))
    p.append(detail(block(0, 0, 0.14, 1.20, 0.80, 0.04), "Ceramic", IVORY))
    marker = Pos(0.69, 0, 0.18) * Cylinder(
        0.075, 0.008, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    p.append(detail(marker, "Emitter mark", (0.025, 0.48, 0.14)))
    # Internal features are illustrative. Keep the nominal 0.6 mm exterior.
    land = block(-0.36, 0, 0.18, 0.48, 0.16, 0.01) + block(-0.15, 0, 0.18, 0.49, 0.47, 0.01)
    p.append(detail(land, "Die attach", GOLD))
    die = block(-0.15, 0, 0.19, 0.40, 0.40, 0.10)
    p.append(detail(die, "Phototransistor", (0.11, 0.14, 0.21)))
    p.append(detail(block(-0.15, 0, 0.29, 0.31, 0.31, 0.003), "Sensor", (0.13, 0.22, 0.45)))
    for sign in (-1, 1):
        finger = Pos(0.42, sign * 0.18, 0.18) * Cylinder(
            0.10, 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        finger += block(0.51, sign * 0.18, 0.18, 0.18, 0.08, 0.01)
        p.append(detail(finger, "Bond pad", GOLD))
    cap = loft(
        [
            Pos(0, 0, z) * RectangleRounded(width, 0.77, 0.05)
            for z, width in ((0.18, 1.20), (0.60, 1.12))
        ],
        ruled=True,
    )
    cap = fillet([e for e in cap.edges() if e.center().Z > 0.5999], 0.030)
    for metal in p[5:]:
        cap -= metal
    p.append(detail(cap, "Clear encapsulant", (0.78, 0.87, 0.92, 0.36)))
    save("Q_Everlight_ALS-PT19-315C", p, (1.70, 0.80, 0.60))


def backlight():
    # OSRAM LO Y876, p.13-14. The window faces -Y in STEP (+Y on the PCB).
    # With the lens facing the viewer the cathode is on the left.
    shell = extrude(
        Polygon(
            [
                (-1.10, -0.60),
                (1.10, -0.60),
                (1.10, 0.20),
                (0.994, 0.60),
                (-0.994, 0.60),
                (-1.10, 0.20),
            ],
            align=None,
        ),
        1.1,
    )
    mouth = loft(
        [
            Plane.XZ.offset(y) * Pos(0, 0.55) * Rectangle(w, h)
            for y, w, h in ((0.02, 1.09, 0.42), (0.60, 1.70, 0.70))
        ],
        ruled=True,
    )
    shell -= mouth
    parts = []
    for sign, name in ((-1, "1 Cathode"), (1, "2 Anode")):
        lead = block(sign * 1.18, 0.09, 0, 0.64, 0.225, 0.5)
        shell -= lead
        parts.append(detail(lead, name, SILVER))
    parts.append(detail(shell, "Reflector", IVORY))
    die = block(0, -0.07, 0.43, 0.24, 0.10, 0.24)
    parts.append(detail(die, "Orange die", (1.0, 0.32, 0.03)))
    parts.append(detail(mouth - die, "Window", (1.0, 0.81, 0.61, 0.38)))
    save("LED_OSRAM_Y876", parts, (3.00, 1.20, 1.10))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    receiver()
    backlight()
