"""Generate and cross-check Pluto's single-board production files with KiCad 10."""

import csv
import json
import math
import re
import shutil
import subprocess
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCH = "f-91w.kicad_sch"
PCB = "f-91w.kicad_pcb"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,F.Paste,Edge.Cuts"


def kicad(*args):
    subprocess.run(["kicad-cli", *args], cwd=ROOT, check=True)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def assembly(tmp, fab, gerbers):
    fields = "Reference,Value,Footprint,Manufacturer,MPN,LCSC,JLCPCB,Assembly,Datasheet"
    kicad("sch", "export", "bom", "--exclude-dnp", "--fields", fields,
          "--labels", fields.replace("Reference", "Designator"),
          "-o", fab / "parts.csv", SCH)
    kicad("pcb", "export", "pos", "--format", "csv", "--units", "mm",
          "--use-drill-file-origin", "--exclude-dnp", "-o", tmp / "pos.csv", PCB)

    groups = defaultdict(list)
    smt = set()
    for part in read_csv(fab / "parts.csv"):
        ref = part["Designator"]
        if part["Assembly"] == "SMT":
            if not re.fullmatch(r"C\d+", part["LCSC"]):
                raise ValueError(f"{ref} has no LCSC part number")
            smt.add(ref)
        elif part["Assembly"] != "Hand":
            raise ValueError(f"Unknown assembly method for {ref}")
        groups[tuple(part[k] for k in ("Value", "Footprint", "Manufacturer", "MPN",
                                       "LCSC", "Assembly"))].append(ref)

    bom, kitspace = [], []
    for (value, footprint, maker, mpn, lcsc, method), refs in groups.items():
        name = footprint.split(":")[-1]
        package = {"Texas_RGC0064B": "VQFN-64-EP(9x9)", "R_0402": "0402",
                   "C_0402": "0402"}.get("_".join(name.split("_")[:2]), name)
        if name == "Q_Everlight_ALS-PT19-315C":
            package = "0603"
        if method == "SMT":
            bom.append((value, ",".join(refs), package, lcsc))
        if lcsc or refs == ["BT1"]:
            kitspace.append((", ".join(refs), len(refs), f"{value} {package}", maker, mpn, lcsc))

    placements = read_csv(tmp / "pos.csv")
    placed = {row["Ref"] for row in placements}
    paste = (gerbers / "f-91w-F_Paste.gtp").read_text()
    stencilled = set(re.findall(r"%TO\.C,([^*]+)\*%", paste))
    if smt != placed or smt != stencilled or len(placements) != len(smt):
        raise ValueError(f"Check BOM vs CPL {smt ^ placed} and paste {smt ^ stencilled}")
    if any(row["Side"] != "top" for row in placements):
        raise ValueError("Review layer selection for double-sided assembly")
    # Positive rotation is counterclockwise. C51315135's EasyEDA pad 1 is at
    # lower right at zero degrees, opposite KiCad's SOT-523 library footprint.
    offsets = {ref: 180 for _, refs, _, code in bom if code == "C51315135"
               for ref in refs.split(",")}
    cpl = [(p["Ref"], p["PosX"], p["PosY"], "Top",
            f'{(float(p["Rot"]) + offsets.get(p["Ref"], 0)) % 360:g}') for p in placements]
    write_csv(fab / "BOM.csv", ["Comment", "Designator", "Footprint", "LCSC Part #"], bom)
    write_csv(fab / "CPL.csv", ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"], cpl)
    write_csv(tmp / "1-click-bom.csv", ["References", "Qty", "Description",
                                       "Manufacturer", "MPN", "LCSC"], kitspace)
    print(f"{len(bom)} order lines, {len(smt)} placements matched to paste and CPL")


def mask_gap(x, y, polygon):
    """Distance to a closed mask opening in mm, including its interior."""
    inside = False
    gap = math.inf
    for (a, b), (c, d) in zip(polygon, polygon[1:] + polygon[:1]):
        dx, dy = c - a, d - b
        if not (dx or dy):
            continue
        if (b > y) != (d > y) and x < a + dx * (y - b) / dy:
            inside = not inside
        t = ((x - a)*dx + (y - b)*dy) / (dx*dx + dy*dy)
        t = max(0, min(1, t))
        gap = min(gap, math.hypot(x - a - t*dx, y - b - t*dy))
    return 0 if inside else gap


def check_plugging(gerbers):
    """Measure finished plot data, including the rounding of Excellon hits."""
    drill = (gerbers / "f-91w-PTH.drl").read_text()
    tools = dict(re.findall(r"^(T\d+)C([\d.]+)$", drill, re.M))
    holes = []
    for line in drill.splitlines():
        if line in tools:
            diameter = float(tools[line])
        elif line.startswith("X"):
            x, y = map(float, line[1:].split("Y"))
            holes.append((x, y, diameter))
    if "METRIC" not in drill or Counter(h[2] for h in holes) != {0.2: 46, 0.3: 9, 0.9: 1, 1.45: 3}:
        raise ValueError("Check plated drill sizes and the via counts in the CAM instructions")
    for face, suffix in (("F", "gts"), ("B", "gbs")):
        mask = (gerbers / f"f-91w-{face}_Mask.{suffix}").read_text()
        # KiCad 10 emits these two mask plots as solid polygon regions.
        if ("%FSLAX46Y46*%" not in mask or "%MOMM*%" not in mask or
                any(token in mask for token in ("D03*", "G02*", "G03*", "%LPC*%"))):
            raise ValueError("Review mask format before checking via clearance")
        openings = []
        for region in re.findall(r"G36\*(.*?)G37\*", mask, re.S):
            points = re.findall(r"X(-?\d+)Y(-?\d+)D0[12]\*", region)
            if len(points) < 3 or region.count("D02*") != 1:
                raise ValueError("Expected one polygon per opening")
            openings.append([(int(x)/1e6, int(y)/1e6) for x, y in points])
        gap, x, y = min((mask_gap(x, y, p) - d/2, x, y) for x, y, d in holes
                        if d <= 0.3 for p in openings)
        print(f"{face}.Mask minimum via drill clearance {gap:.4f} mm")
        if gap < 0.35:
            raise ValueError(f"{face}.Mask too close for ink plugging at drill X{x} Y{y}")


def fabrication(tmp, gerbers):
    kicad("pcb", "export", "gerbers", "--layers", LAYERS, "--use-drill-file-origin",
          "--check-zones", "-o", gerbers, PCB)
    kicad("pcb", "export", "drill", "--format", "excellon", "--drill-origin", "plot",
          "--excellon-separate-th", "-o", gerbers, PCB)
    job = json.loads((gerbers / "f-91w-job.gbrjob").read_text())
    spec = job["GeneralSpecs"]
    if spec["BoardThickness"] != 0.6 or spec["Finish"] != "ENIG" or not spec["Castellated"]:
        raise ValueError("Review stackup and castellation settings")
    files = [gerbers / item["Path"] for item in job["FilesAttributes"]]
    if len(files) != len(LAYERS.split(",")):
        raise ValueError("Unexpected Gerber layer count")
    for kind in ("PTH", "NPTH"):
        drill = gerbers / f"f-91w-{kind}.drl"
        files.append(drill)
        data = drill.read_text()
        print(kind, len(re.findall(r"^X", data, re.M)), "drill hits")
    check_plugging(gerbers)
    with zipfile.ZipFile(tmp / "output.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.name)


def main():
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        fab = tmp / "fabrication"
        gerbers = tmp / "output"
        fab.mkdir()
        gerbers.mkdir()
        kicad("sch", "erc", "--exit-code-violations", "-o", tmp / "erc.rpt", SCH)
        kicad("pcb", "drc", "--schematic-parity", "--refill-zones", "--all-track-errors",
              "--exit-code-violations", "-o", tmp / "drc.rpt", PCB)
        fabrication(tmp, gerbers)
        assembly(tmp, fab, gerbers)
        kicad("sch", "export", "pdf", "-o", tmp / "f-91w.pdf", SCH)
        for folder in (fab, gerbers):
            shutil.copytree(folder, ROOT / folder.name, dirs_exist_ok=True)
        for name in ("1-click-bom.csv", "output.zip", "f-91w.pdf"):
            shutil.copyfile(tmp / name, ROOT / name)


if __name__ == "__main__":
    main()
