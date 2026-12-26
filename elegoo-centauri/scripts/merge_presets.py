#!/usr/bin/env python3
"""Merge ElegooSlicer's stock presets with the parents they inherit, ready for its command line.

Handed a stock preset file directly, the command line uses only what that file holds and takes
the slicer's own defaults for the rest: wrong speeds, times and temperatures, and 0 g of filament.

  merge_presets.py PROFILES OUT --machine NAME --process NAME --filament NAME [--filament NAME ...]
                   --bed "Cool Plate" | "Textured PEI Plate"

PROFILES is ElegooSlicer's resources/profiles/Elegoo folder. Prints the --load-settings and
--load-filaments arguments to use. Python 3.9 or later, standard library only.
"""
import argparse
import json
import shlex
from pathlib import Path

BEDS = {"Cool Plate": "cool_plate_temp", "Textured PEI Plate": "textured_plate_temp"}


def merge(files, name, seen=()):
    if name in seen or name not in files:
        raise SystemExit(f"error: no such preset, or a preset that inherits itself: {name}")
    own = json.loads(files[name].read_text(encoding="utf-8"))
    parent = own.pop("inherits", "")
    return {**merge(files, parent, (*seen, name)), **own} if parent else own


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("profiles", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--machine", required=True)
    parser.add_argument("--process", required=True)
    parser.add_argument("--filament", required=True, action="append", help="one per slot, in slot order")
    parser.add_argument("--bed", required=True, choices=BEDS, help="the plate side facing up")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    def write(kind, name, target, **extra):
        files = {p.stem: p for p in (args.profiles / kind).rglob("*.json")}
        merged = {**merge(files, name), **extra}
        path = (args.out / target).resolve()
        path.write_text(json.dumps(merged, indent=1), encoding="utf-8")
        return merged, str(path)

    machine, machine_path = write("machine", args.machine, "machine.json",
                                  printer_settings_id=args.machine, curr_bed_type=args.bed)
    process, process_path = write("process", args.process, "process.json", print_settings_id=args.process)
    if args.machine not in process.get("compatible_printers", [args.machine]):
        raise SystemExit(f"error: {args.process} is not a process preset for {args.machine}")
    filaments = []
    for slot, name in enumerate(args.filament, 1):
        filament, path = write("filament", name, f"filament-{slot}.json", filament_settings_id=[name])
        if float(filament.get("filament_density", ["0"])[0]) <= 0:
            raise SystemExit(f"error: {name} has no density after merging")
        if float(filament.get(BEDS[args.bed], ["0"])[0]) <= 0:
            raise SystemExit(f"error: {name} has no bed temperature for {args.bed}")
        filaments.append(path)
    print("--load-settings", shlex.quote(f"{machine_path};{process_path}"),
          "--load-filaments", shlex.quote(";".join(filaments)))


if __name__ == "__main__":
    main()
