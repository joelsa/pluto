"""Rebuild the programmer PCB manufacturing set with KiCad 10 and Python 3."""
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
PCB = "pluto-jig.kicad_pcb"
SCH = "pluto-jig.kicad_sch"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts"


def kicad(*args):
    subprocess.run(["kicad-cli", *args], cwd=HERE, check=True)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def parts(work, output):
    kicad("sch", "export", "bom", "--exclude-dnp", "--fields",
          "Reference,Value,Footprint,MPN,LCSC,Datasheet", "-o", output/"parts.csv", SCH)
    kicad("pcb", "export", "pos", "--format", "csv", "--units", "mm",
          "--use-drill-file-origin", "--exclude-dnp", "-o", work/"pos.csv", PCB)
    records = {row["Reference"]: row for row in read(output/"parts.csv")}
    placements = read(work/"pos.csv")
    paste = (work/"pluto-jig-F_Paste.gtp").read_text()
    smt = set(re.findall(r"%TO\.C,([^*]+)\*%", paste))
    if smt != {p["Ref"] for p in placements} or len(smt) != len(placements):
        raise ValueError("Placement data differs from stencil")
    packages = {
        "Capacitor_SMD:C_0805_2012Metric": "0805",
        "Resistor_SMD:R_0805_2012Metric": "0805",
        "Diode_SMD:D_SOD-123": "SOD-123",
    }
    groups, cpl = {}, []
    for pos in placements:
        ref = pos["Ref"]
        row = records[ref]
        package = packages.get(row["Footprint"])
        if pos["Side"] != "top" or not row["LCSC"] or not package:
            raise ValueError(f"Review assembly selection for {ref}")
        groups.setdefault((row["Value"], package, row["LCSC"]), []).append(ref)
        # C81598 and KiCad both place the cathode on the left at zero degrees.
        cpl.append([ref, pos["PosX"], pos["PosY"], "Top", float(pos["Rot"]) % 360])
    write(output/"SMT-BOM.csv", ["Comment","Designator","Footprint","LCSC Part #"],
          [(value, ",".join(refs), pkg, code) for (value,pkg,code),refs in groups.items()])
    write(output/"SMT-CPL.csv", ["Designator","Mid X","Mid Y","Layer","Rotation"], cpl)


def release(work):
    out = work/"production"
    out.mkdir()
    kicad("sch","erc","--exit-code-violations","-o",work/"erc.rpt", SCH)
    kicad("pcb","drc","--refill-zones","--all-track-errors","--schematic-parity",
          "--exit-code-violations","-o",work/"drc.rpt",PCB)
    kicad("pcb","export","gerbers","--layers",LAYERS,"--check-zones",
          "--use-drill-file-origin","-o",work,PCB)
    kicad("pcb","export","drill","--format","excellon","--drill-origin","plot",
          "--excellon-separate-th","-o",work,PCB)
    job = json.loads((work/"pluto-jig-job.gbrjob").read_text())
    files = [entry["Path"] for entry in job["FilesAttributes"]]
    if len(files) != len(LAYERS.split(",")) or job["GeneralSpecs"]["BoardThickness"] != 1.6:
        raise ValueError("Check Gerber layer selection and stackup")
    files.extend(["pluto-jig-NPTH.drl", "pluto-jig-PTH.drl"])
    with zipfile.ZipFile(out/"pluto-jig.zip","w",zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(work/name, name)
    parts(work, out)
    kicad("sch","export","pdf","-o",out/"pluto-jig.pdf", SCH)
    shutil.copytree(out, HERE/"production", dirs_exist_ok=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        release(Path(work))
