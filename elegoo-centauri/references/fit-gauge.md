# Fit gauge

Read this file when two printed parts must fit each other (a pin in a hole, a lid on a box, a
snap) and the person has not said what clearance their printer needs.

The cad skill's printing check does not judge a fit made after printing, and no single number is
right: the gap that slides on one machine and filament binds on another. Measure it once per
filament, then use the measured number.

## Where the number is kept

`fits.md` at the project's root, written by the agent after the person reports back (the numbers
below show the form, not a measurement):

```text
# Fits measured on this printer (clearance on the diameter, mm)
PLA, 0.4 nozzle, 0.20 mm layers: press 0.1, slide 0.2, loose 0.3   (gauge printed 2026-11-28)
```

Read it before choosing a clearance. Where there is no line for the filament in use, offer the
gauge; if the person would rather not print one, use 0.3 mm on the diameter for a sliding fit as a
first guess (common practice on FDM, no rule's), declare it as a `model.param` so it is one number to change, and say it is a guess.

## The gauge

A plate of holes, each 0.1 mm wider than the last, and one pin. The first hole, beside the notch,
is the pin's own size. About 9 cm3 of plastic for both.

`src/fit_gauge.py`:

```python
import build123d as bd
from cad import model

PIN = model.param("pin", 8.0, min=3, max=20, unit="mm")           # the pin's diameter
STEP = model.param("step", 0.1, min=0.05, max=0.2, unit="mm")     # clearance added per hole
HOLES = model.param("holes", 6, min=3, max=8)                     # first hole is the pin's own size
THICK = model.param("thick", 6.0, min=3, max=12, unit="mm")
PITCH = PIN + 8


@model
def gauge():
    length = HOLES * PITCH
    plate = bd.Pos(length / 2, 0, THICK / 2) * bd.Box(length, PIN + 10, THICK)
    for i in range(HOLES):
        bore = PIN + i * STEP                                      # clearance on the diameter
        plate -= bd.Pos(PITCH * (i + 0.5), 0, THICK / 2) * bd.Cylinder(bore / 2, THICK)
    plate -= bd.Pos(0, 0, THICK / 2) * bd.Box(3, 3, THICK)         # the notch: hole 0 is beside it
    plate.label = "gauge"
    return plate


@model
def pin():
    body = bd.Pos(0, 0, 1) * bd.Cylinder(PIN / 2 + 3, 2)           # a foot, to hold and to stand on
    body += bd.Pos(0, 0, 2 + (THICK + 4) / 2) * bd.Cylinder(PIN / 2, THICK + 4)
    body.label = "pin"
    return body


if __name__ == "__main__":
    gauge()
    pin()
```

```bash
cad run src/fit_gauge.py
cad model export "$GAUGE_ID" gauge.3mf --tolerance 0.02
cad model export "$PIN_ID" pin.3mf --tolerance 0.02
```

`--tolerance 0.02` matters: at the default a hole's facets are coarser than the 0.1 mm steps being
measured. Use it for any export whose fit matters.

## Print and read it

- Print both as modelled (plate flat, pin standing), in the filament and at the layer height the
  real part will use, with no scaling and no hole compensation the real part will not also get.
- The first layers spread and close a hole's mouth, so try the pin from the top face.
- Ask the person for three hole numbers, counting from the notch as 0: the first the pin enters
  with a firm push (press), the first it slides through by hand (slide), the first it drops through
  (loose). Clearance is the hole number times `STEP`.
- Write the line in `fits.md`. A hole printed lying on its side, or a square slot, runs tighter
  than these: add 0.1 mm there until measured.
