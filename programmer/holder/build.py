"""Generate Pluto fixture STLs and the fitted STEP assembly, in millimetres.

Python 3.12, build123d 0.10 and KiCad CLI 10. Run from any directory.
The watch PCB rear face is z=0. +Y points to the MSP-FET connector.
"""
from copy import deepcopy
from pathlib import Path
from math import radians, cos, sin, sqrt
from subprocess import run
from tempfile import TemporaryDirectory
from build123d import (
    Align, Box, Color, Compound, Cylinder, Mesher, Pos, RectangleRounded, RegularPolygon,
    Rot, SlotOverall, export_step, export_stl, extrude, import_step,
)

OUT = Path(__file__).resolve().parent
PCB = OUT.parent / "pluto-jig.kicad_pcb"
WATCH = OUT.parents[1] / "f-91w.kicad_pcb"
# Default settings for the illustrative assembly. Adjust the sliding stops on the print.
FRAME_X, FRAME_Y, FRAME_Z = 26.0, 25.6, 4.0
STANDOFF = 10.60
WATCH_THICKNESS = 0.60
TOP_TRAVEL = 1.25
PROJECTION = STANDOFF - WATCH_THICKNESS + TOP_TRAVEL
REAR_TRAVEL = 1.10
REAR_PILOT = 0.90   # finish to the measured R50 socket OD after printing
POSTS = [(-31, 28), (34, 28), (-34, -28), (34, -28)]
HOLD = [(5.25, 9.65), (0, -10.8)]
TOP = [(-4.50, 11.25), (-2.75, 11.25), (-0.04, 8.40), (-8.93, -7.89)]
# P5, P6, P7 in watch coordinates relative to (58,97). The two lower
# contacts sit on the upper part of each arc to clear the battery clip pads.
RIMS = [(-11.730491, 4.70, -13.6), (-11.733360, -4.90, 47), (11.476990, -5.10, 133)]
REAR = [(x + .8625*cos(radians(a)), y + .8625*sin(radians(a))) for x,y,a in RIMS]
# The fourth lead accepts either a P50 in a removable sleeve or the end of
# an adjustable M3 brass contact below a fitted watch spring.
BUZZER_BORE = (-5.20, -10.54)
PROBE_OFFSET = (.30, .20)
PIEZO = tuple(c+offset for c,offset in zip(BUZZER_BORE, PROBE_OFFSET))
BOSSES = [(-7.99,1.07),(7.782,1.354),(-7.246,-7.846),(-6.552,9.75),
          (6.422,9.681),(6.555,-7.886),(-2.35,-11.37)]
CENTER_BASE = (Align.CENTER, Align.CENTER, Align.MIN)


def rod(d, h):
    return Cylinder(d/2, h, align=CENTER_BASE)


def block(w, h, thick, rad=0):
    if rad:
        return extrude(RectangleRounded(w, h, rad), amount=thick)
    return Box(w, h, thick, align=CENTER_BASE)


def hexagon(af, height):
    return extrude(RegularPolygon(af/sqrt(3), 6), amount=height)


def deck():
    base = Pos(0,0,-6) * block(80,68,6,4)
    for x,y in POSTS:
        base -= Pos(x,y,-7) * rod(3.35,8)
    for ang in range(0,360,90):
        # Four independently adjustable jaws with nuts trapped from below.
        turn = Rot(Z=ang)
        base -= turn * Pos(20.3,0,-.7) * block(18.6,7.65,1.5,.7)
        base -= turn * Pos(20.5,0,-7) * rod(3.4,8)
        base -= turn * Pos(20.5,0,-6.1) * hexagon(5.85,2.7)
    for x,y in REAR:
        base -= Pos(x,y,-7) * rod(REAR_PILOT,8)
        base -= Pos(x,y,-3.0) * rod(1.65,4)
    for x,y in BOSSES:
        # MH7 has a 0.85 mm boss next to the interchangeable contact.
        relief = 1.8 if (x,y) == BOSSES[-1] else 2.6
        base -= Pos(x,y,-2.6) * rod(relief,3)
    base -= Pos(*BUZZER_BORE,-7) * rod(3.30,8)
    # Crystal clearance
    base -= Pos(2.5,-10.2,-3) * block(7.5,2.85,4,.65)
    # One, two and three identification dots beside the contact bores.
    for index,(x,y) in enumerate(REAR,1):
        for j in range(index):
            base -= Pos(x + (2 if x > 0 else -2), y + (j if y>0 else -j), -.55) * rod(.68,1)
    return base


def sleeve():
    # Flange faces the print bed. The flat points to +X (Alarm side).
    part = rod(6.6,1.6) + Pos(0,0,1.6)*rod(3,5.2)
    part -= Pos(3.35,0,-1)*block(2.3,8,4)
    part -= Pos(*PROBE_OFFSET,-1)*rod(REAR_PILOT,9)
    part -= Pos(*PROBE_OFFSET,4.6)*rod(1.65,3)
    return part


def jaw():
    # Origin on the inner stop face. Slot centre range 6 to 9 mm.
    part = Pos(7,0,0) * block(14,7.3,3.8,.7)
    part -= Pos(7.5,0,-1) * extrude(SlotOverall(6.6,3.5),amount=6)
    return part


def spacer():
    part = rod(10,STANDOFF) + Pos(0,0,STANDOFF)*rod(4.8,1.2)
    part -= Pos(0,0,-1)*rod(3.35,STANDOFF+3)
    part -= Pos(0,0,-.1)*rod(7.2,3.25)
    return part


def foot():
    part = rod(11,22) - Pos(0,0,-1)*rod(3.35,24)
    return part - Pos(0,0,-.1)*rod(6.6,3.6)


def gauge():
    # Bare PCB sits over this block. Probes drop through onto a common flat.
    part = block(30,28,PROJECTION,1)
    for x,y in TOP:
        part -= Pos(x,y,-1)*rod(.95,PROJECTION+2)
    for x,y in HOLD:
        part -= Pos(x,y,-1)*rod(3.25,PROJECTION+2)
    return part - Pos(-15,14,-1)*rod(6,PROJECTION+2)


def pcb_model(source, origin):
    with TemporaryDirectory() as tmp:
        step = Path(tmp)/"board.step"
        args = ["--user-origin", origin, "--subst-models"]
        if source == WATCH:
            args.append("--board-only")
        run(["kicad-cli","pcb","export","step",*args,"-o",step,source],check=True)
        model = import_step(step)
    if source == PCB:
        # KiCad supplies the TDK buzzer with 15 mm leads. Cut the installed
        # leads to 1.5 mm below the board, as specified for assembly.
        cutoff = Pos(0,0,-1.535-20)*block(100,100,20)
        installed = []
        for item in model.children:
            if item.label.startswith('Buzzer_TDK_PS1240P02BT'):
                trimmed = item - cutoff
                assert len(trimmed.solids()) == 1
                item = trimmed.solids()[0]
                item.label = 'BZ1 PS1240P02BT'
                item.color = Color('#17212b')
            installed.append(item)
        assert any(p.label.startswith('BZ1 ') for p in installed), 'Check TDK STEP library'
        model = Compound(children=installed)
    return model


def assembly(parts):
    blue, dark, orange, gold = "#254359", "#162934", "#f67f37", "#f2bd50"
    steel, nylon = "#afc0c6", "#f6f1e4"
    items = []

    def add(part, label, colour=None):
        # Separate STEP instances retain unique labels and face colours.
        if len(part.solids()) == 1:
            part = deepcopy(part.solids()[0])
        part.label = label
        if colour:
            part.color = Color(colour)
        items.append(part)
        return part

    add(parts['deck'], 'Deck', blue)
    add(Pos(0,0,STANDOFF+.035)*pcb_model(PCB,"120x90mm"), 'Fixture PCB')
    add(Pos(0,0,.035)*pcb_model(WATCH,"58x97mm"), 'Watch core')
    for i,ang in enumerate(range(0,360,90)):
        opening = (FRAME_Y if i%2 else FRAME_X)/2
        assert 11.5 <= opening <= 14.4
        turn = Rot(Z=ang)
        add(turn*Pos(opening,0,-.7)*parts['jaw'],f'Stop {i+1}',orange)
        screw = rod(3,10) + Pos(0,0,10)*rod(5.5,3)
        add(turn*Pos(20.5,0,-6.9)*screw, f'M3x10 {i+1}',steel)
        add(turn*Pos(20.5,0,-5.8)*(hexagon(5.5,2.4)-rod(3,2.4)), f'Stop nut {i+1}',steel)

    for i,(x,y) in enumerate(POSTS,1):
        add(Pos(x,y,-28)*parts['foot'],f'Foot {i}',dark)
        add(Pos(x,y,0)*parts['spacer'],f'Pilot {i}',blue)

        add(Pos(x,y,-24.5)*rod(3,45),f'M3x45 {i}',steel)
        add(Pos(x,y,-27.5)*rod(5.5,3),f'Head {i}',steel)
        add(Pos(x,y,0)*(hexagon(5.5,2.4)-rod(3,2.4)),f'Foot nut {i}',steel)
        add(Pos(x,y,STANDOFF+1.6)*(rod(9,.8)-rod(3.3,.8)),f'Washer {i}',steel)
        add(Pos(x,y,STANDOFF+2.4)*(rod(9,5)-rod(3,5)),f'Thumb nut {i}',orange)
    for i,(x,y) in enumerate(HOLD,1):
        add(Pos(x,y,FRAME_Z)*rod(3,12),f'Nylon stop {i}',nylon)
        for side,z in enumerate([STANDOFF-2.4,STANDOFF+1.6]):
            add(Pos(x,y,z)*(hexagon(5.5,2.4)-rod(3,2.4)),f'Lock nut {i}.{side}',nylon)
    for i,(x,y) in enumerate(TOP,1):
        add(Pos(x,y,WATCH_THICKNESS)*rod(.48,3.35-TOP_TRAVEL), f'Plunger {i}',gold)
        add(Pos(x,y,WATCH_THICKNESS+3.35-TOP_TRAVEL)*rod(.68,13), f'Barrel {i}',gold)
    add(Pos(*BUZZER_BORE,-7.6)*parts['sleeve'],'Piezo sleeve',orange)
    for i,(x,y) in enumerate(REAR+[PIEZO],1):
        add(Pos(x,y,REAR_TRAVEL-3.55-17.5)*rod(.86,17.5),f'R50 socket {i}',gold)
        add(Pos(x,y,REAR_TRAVEL-3.55)*rod(.48,2.65-REAR_TRAVEL),f'Key stem {i}',gold)
        add(Pos(x,y,-.9)*rod(.9,.9),f'Flat contact {i}',gold)
    # Conceptual glass and frame rails only. Do not use this as a donor model.
    add(Pos(0,-1.1,FRAME_Z-1.0)*block(20.4,10.6,1,.45),'LCD envelope','#adc5aa')
    for i,(x,y) in enumerate(HOLD):
        add(Pos(x,y,.6)*block(5,2.4,FRAME_Z-.6,.2),f'Frame support sketch {i}',nylon)
    # Test every pair with overlapping bounding boxes, including the KiCad
    # STEP solids. Shared contact surfaces are intentional, shared volume isn't.
    boxes = [p.bounding_box() for p in items]
    for i, a in enumerate(items):
        for j, b in enumerate(items[:i]):
            if not all(min(a1,b1) - max(a0,b0) > .0001 for a0,a1,b0,b1 in zip(
                    boxes[i].min, boxes[i].max, boxes[j].min, boxes[j].max)):
                continue
            overlap = a & b
            if overlap is not None and overlap.volume > .001:
                raise ValueError(f'Interference between {a.label} and {b.label}')
    return Compound(children=items, label='Pluto fixture')


def print_plate(parts):
    """Lay out one complete set without slicer-specific settings."""
    plate = Mesher()
    layout = {'deck':[(49,45)], 'gauge':[(110,28)], 'sleeve':[(101,99)],
              'jaw':[(103,51+i*11) for i in range(4)],
              'foot':[(17+i*16,90) for i in range(4)],
              'spacer':[(17+i*16,106) for i in range(4)]}
    for name,locations in layout.items():
        part = parts[name]
        for i,(x,y) in enumerate(locations,1):
            body = Pos(x,y,-part.bounding_box().min.Z)*part
            body.label = f'{name} {i}'
            plate.add_shape(body,linear_deflection=.01,angular_deflection=.08)
    plate.write(OUT/'print-set.3mf')


if __name__ == '__main__':
    print("Rear probe positions (mm)",REAR)
    parts = dict(deck=deck(), jaw=jaw(), foot=foot(), spacer=spacer(), gauge=gauge(),
                 sleeve=sleeve())
    for name,p in parts.items():
        assert p.is_valid and len(p.solids()) == 1, name
        on_bed = Pos(0,0,-p.bounding_box().min.Z)*p
        export_stl(on_bed,OUT/f'{name}.stl',tolerance=.01,angular_tolerance=.08)
    print_plate(parts)
    export_step(assembly(parts),OUT/'fixture.step')
