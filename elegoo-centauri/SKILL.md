---
name: elegoo-centauri
description: Designs, checks, slices and hands off 3D prints for an Elegoo Centauri Carbon 2 or Centauri 2 (with or without the CANVAS multi-colour Combo), using ElegooSlicer and the text-to-cad plugin's cad commands. Use when the person mentions their Elegoo or Centauri printer, ElegooSlicer, CANVAS or multi-colour printing on it, or asks whether a part fits or will print on it, or how tight to make a fit. Adds to the cad and print3d skills, which still do the modelling and the general slicing.
license: MIT
---

# Elegoo Centauri Carbon 2 / Centauri 2

An add-on to the text-to-cad plugin for one printer family. The cad skill models the part and the
print3d skill explains OrcaSlicer's command line; this skill carries what is the printer's own: its
bed, its presets, its slicer, multi-colour and fits. It lives outside the plugin, so the plugin's
updates leave it alone.

The numbers here are read from ElegooSlicer 1.5.3's own presets. The two models differ in their
preset names only: `Carbon 2` uses `ECC2` / `CC2`, `Centauri 2` uses `EC2` / `C2`. Ask the person
which they have once, and which nozzle is fitted (0.4 unless they say otherwise).

## Start with the task

| Task | Start with | Reference |
| --- | --- | --- |
| Will it fit and print? | `cad model dfm` with the printer's own preset | [Check a part](#check-a-part) |
| Slice it | ElegooSlicer's command line with its stock presets merged, or the app | [Slice](#slice) |
| Two to four colours | One labelled, coloured part per colour, exported as one 3MF | [Multi-colour](#multi-colour) |
| A fit between printed parts | The clearance this printer measured, or the gauge that measures it | [Fit gauge](references/fit-gauge.md) |
| Send it to the printer | The person, from ElegooSlicer | [Hand off](#hand-off) |

## Setup

This skill runs the text-to-cad plugin's `cad` command and leans on its cad and print3d skills. Before
first use in a chat, run `cad --version`. If `cad` is missing, or those two skills are not loaded,
text-to-cad is not installed: do not fall back to plain OpenSCAD or build123d, because the checks
here are `cad` commands. Tell the person, and with their go-ahead install it with the project's own
installer (https://github.com/earthtojake/text-to-cad):

```bash
curl -fsSL https://texttocad.dev/install.sh | sh                 # macOS and Linux
irm https://www.texttocad.dev/install.ps1 | iex                  # Windows PowerShell
```

It installs `uv` if missing, `cad`, and the plugin in each agent app it finds. Skills load when a
session starts, so the person starts a new session afterwards. `cad` sends usage stats by default;
`cad telemetry off` stops that, and is the person's choice. Written against `cad` 0.11.18.

## The printer

| | |
| --- | --- |
| Build volume | 256 x 256 x 256 mm |
| Excluded corner | x 246 to 256, y 0 to 20 mm (front right): nothing prints there |
| Nozzles | 0.4 (default, hardened steel), 0.2, 0.6, 0.8 mm |
| Motion and firmware | CoreXY, Klipper G-code |
| Multi-colour | One nozzle fed by the CANVAS: a filament change purges, and the stock process prints a prime tower 35 mm wide |
| Stock presets | Machine `Elegoo Centauri Carbon 2 0.4 nozzle`, process `0.20mm Standard @Elegoo CC2 0.4 nozzle`, filament `Elegoo PLA @ECC2` (one preset per Elegoo filament, PLA to PAHT-CF) |

The presets are in ElegooSlicer's `resources/profiles/Elegoo/` under `machine/ECC2`, `process/ECC2`
and `filament/ECC2` (`EC2` for the Centauri 2):
`/Applications/ElegooSlicer.app/Contents/Resources/profiles/Elegoo` on macOS, the install folder's
`resources\profiles\Elegoo` on Windows. Below, `$ELEGOO` is that folder. Find it, never retype a
preset from this table.

## Check a part

The machine preset is complete enough for the printing check to read the bed and nozzle from it:

```bash
cad model dfm "$ID" --process printing --technology fdm --material petg --layer-height 0.2 \
  --printer "$ELEGOO/machine/ECC2/Elegoo Centauri Carbon 2 0.4 nozzle.json"
```

Without `--printer` (or `--build-volume 256x256x256`) the check assumes a far larger machine and
passes parts this one cannot hold. Two things it does not judge for this printer:

- **The excluded corner.** The check reads the bed's bounding box. With `--json`, read
  `measurements.bed.footprint_mm` (W, D as modelled): the part clears the corner where W <= 246 or
  D <= 236 (either way round, turned 90 degrees). A footprint past both needs a smaller part, a
  split, or a part stood up; say so before slicing.
- **The prime tower.** A multi-colour plate also holds a 35 mm wide tower, so a part that fills the
  bed in one colour may not fit in two.

## Slice

ElegooSlicer is a fork of OrcaSlicer and takes the same command line, so the print3d skill's
slicing section applies with ElegooSlicer's executable as `<orca>`:
`/Applications/ElegooSlicer.app/Contents/MacOS/ElegooSlicer` on macOS, `elegoo-slicer.exe` in the
install folder on Windows (confirm either with `ls` before the first slice). On Linux, Elegoo's
releases carry an AppImage (`ElegooSlicer_Linux_V1.5.3.5.AppImage`); on a machine with no desktop,
unpack it with `--appimage-extract` and run `squashfs-root/AppRun`, which names any library it lacks
(`libopengl0`, `libglu1-mesa` and `libwebkit2gtk-4.1-0` on Ubuntu 24.04).

**Merge the presets first.** Each stock preset file holds only its differences from the presets it
`inherits`, and the command line does not follow that chain: it fills the gaps with its own defaults
and exits 0. One phone stand came out at 6 h 29 min and 0 g that way, against 2 h 13 min and 86 g
with the presets merged. `scripts/merge_presets.py`, in this skill's folder, writes merged copies and
prints the arguments that load them:

```bash
python3 <this skill>/scripts/merge_presets.py "$ELEGOO" /absolute/path/to/presets \
  --machine "Elegoo Centauri Carbon 2 0.4 nozzle" \
  --process "0.20mm Standard @Elegoo CC2 0.4 nozzle" \
  --filament "Elegoo PLA @ECC2" --bed "Textured PEI Plate"

<elegoo> part.3mf --load-settings "<printed>" --load-filaments "<printed>" \
  --arrange 1 --slice 0 --outputdir /absolute/path/to/out
```

Ask which side of the plate faces up, since `--bed` sets the bed temperature: for Elegoo PLA, Cool
Plate is 35 C and Textured PEI Plate 60 C. The script stops if a filament has no temperature for that
side (PETG on the Cool Plate). Then read back what the slice used:

```bash
grep -E '^; (printer_model|printable_area|gcode_flavor|filament_type|filament_density|curr_bed_type|estimated printing time.*|total filament used \[g\]) ?=' out/plate_1.gcode
```

`printer_model` is the Centauri's, `printable_area` ends `256x256`, `gcode_flavor` is `klipper`,
`curr_bed_type` is the side the person named. A `filament_density` of 0, or 0 g used, means the
presets were not merged: discard the time, the weight and the G-code.

PLA on the Textured PEI Plate can report `1000C001`, `bed_temperature_too_high_than_filament`: 60 C
is above the 45 C softening point in Elegoo's PLA preset. Pass the warning on; do not edit the preset
to silence it.

A `.3mf` project saved from ElegooSlicer (File > Save Project) carries complete settings: slice it
with no `--load-settings`. When in doubt, open the model in the app (`open -a ElegooSlicer part.3mf`)
and let the person slice: it is their printer.

## Multi-colour

The CANVAS feeds up to four filaments to the one nozzle.

- **Model one part per colour.** Give each a `label` and a `color` and return them in one
  `Compound`; `cad model export "$ID" part.3mf` writes an object per part with its colour, and the
  person maps each object to a CANVAS slot in ElegooSlicer. A colour painted on a face of a single
  part does not survive: split the part where the colour changes.
- **Do not slice that file from the command line.** Its import puts every object in slot 1 and
  `--arrange 1` treats each as a separate item, so an inlay lands on the plate beside its body. Have
  the person open it in the app, keep the parts together as one object, set the slots, look at the
  preview and save the project; slice the saved project.
- **Make colour regions printable alone.** Each is a body with its own walls: 0.8 mm or more
  across at a 0.4 nozzle, and two layers or more deep where it is an inlay on a top face.
- **Keep changes few.** Every layer that holds two colours costs a purge and a tower layer. Put a
  second colour in as few layers as the design allows (an inlay two or three layers deep, a
  top-face logo, a body split at one height), and say roughly how many layers change colour. Parts of
  different colours standing side by side swap on every layer they share: a sample with about 13 g of
  parts took 70 changes and 65 g. Print those on separate plates, or in one colour. `; total filament
  change` in the G-code gives the count.
- **Check the parts as they print together:** `cad model interference "$ID"` must find no shared
  volume between colours, and neighbours should touch (zero gap), not overlap.

## Hand off

The person sends the job from ElegooSlicer, over their network or Elegoo's cloud, and starts it
there or at the printer's screen. Open the sliced or unsliced file in the app for them. Never ask for the printer's access code or account, and do not report
a print as started: nothing here can see the printer.

Before they press Print, name what to check: the Centauri model and nozzle in the preset, the plate
type, each CANVAS slot's filament against the objects' colours, a clear plate, and that nothing sits
in the front right corner.
