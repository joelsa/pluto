"""Fix rotated footprint placement in Fabrication Toolkit 5.2.0 on KiCad 10."""

import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("process", type=Path, help="Fabrication Toolkit's process.py")
    path = parser.parse_args().process

    # KiCad 10's Duplicate(False) returns a BOARD_ITEM without SetOrientationDegrees.
    old = b"footprint = footprint.Duplicate()"
    new = b"footprint = pcbnew.FOOTPRINT(footprint)"
    source = path.read_bytes()
    if old not in source and new in source:
        print("Fix already applied.")
        return
    if source.count(old) != 1 or new in source:
        raise SystemExit(f"Unexpected footprint copy code in {path}. File unchanged.")
    path.write_bytes(source.replace(old, new))
    print(f"Patched {path}. Restart KiCad to load the fix.")


if __name__ == "__main__":
    main()
