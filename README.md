# elegoo-centauri

An agent skill for the Elegoo Centauri Carbon 2 and Centauri 2, with or without the CANVAS multi-colour Combo. It sits beside the [text-to-cad](https://github.com/earthtojake/text-to-cad) plugin and gives your agent the facts text-to-cad leaves out for this printer, so a part designed in chat fits your bed and slices with Elegoo's presets.

text-to-cad models the part and checks whether it will print. Its print hand-off covers Bambu Lab printers, and with no printer named its check assumes a 900 x 600 x 900 mm machine. This skill fills that gap for the Centauri.

## What your agent gains

The printability check reads your bed and nozzle from ElegooSlicer's stock machine preset, so a part too large for a 256 mm cube fails in chat and not at the printer.

The Centauri cannot print in a 10 x 20 mm corner at the front right of the plate. The check ignores that corner, so the skill has the agent compare the part's footprint against it before slicing.

Slicing uses ElegooSlicer's command line with Elegoo's process, machine and filament presets. Elegoo's preset files are incomplete by themselves, and the command line fills the gaps with slow generic defaults without a warning. The skill includes a script that merges them first, so you get Elegoo's own speeds and temperatures and a true weight. The same phone stand went from 6h 29m and 0 g to 2h 13m and 86 g. The agent then reads the G-code to confirm the printer model, bed type and filament density.

For CANVAS prints the agent models 1 labelled, coloured part per colour and exports a single 3MF, which lets you map each object to a slot in ElegooSlicer. You do that step in the app, because the command line drops the colours and separates touching parts. It also keeps colour changes to as few layers as the design allows, so you spend less time and filament on purging.

Fits between printed parts come from a measurement on your own printer. The skill includes a parametric gauge (6 holes in 0.1 mm steps and a pin) and records the result in `fits.md`, so later designs use your clearance and not a guess.

Your agent opens the file in ElegooSlicer and you send the job. The skill tells it not to ask for your access code.

## Install

1. Install ElegooSlicer, then [text-to-cad](https://github.com/earthtojake/text-to-cad) with its own installer. This skill's checks are text-to-cad's `cad` commands, so it does nothing useful without it.

```bash
curl -fsSL https://texttocad.dev/install.sh | sh
```

On Windows, in PowerShell: `irm https://www.texttocad.dev/install.ps1 | iex`. text-to-cad sends usage stats by default; `cad telemetry off` stops that.

2. Copy the `elegoo-centauri` folder into your agent's skills folder. For Claude Code:

```bash
git clone https://github.com/RealDavidArt/elegoo-centauri-skill.git
mkdir -p ~/.claude/skills
cp -r elegoo-centauri-skill/elegoo-centauri ~/.claude/skills/
```

To update an earlier copy, run `git pull` in the clone and repeat the `cp` line. Copies from before December 26, 2026 have the slow-slice problem described above.

Start a new agent session so it picks up the skills, then ask for something like "design a phone stand for my Centauri Carbon 2". If `cad` is missing, the skill tells your agent to stop and offer the install.

## Tested so far

Tested with cad 0.11.18 and ElegooSlicer 1.5.3.5 on Linux, with a macOS slice where noted:

- `cad model dfm --printer` reads 256 x 256 x 256 mm from Elegoo's stock Centauri Carbon 2 machine preset.
- The fit gauge builds, passes the printing check and exports to 3MF. Both files are in `examples/`.
- A phone stand slices with merged presets for the Centauri Carbon 2 and the Centauri 2 at 2h 13m and 86 g, with no errors and no supports.
- The original command, without merging, gives 6h 29m and 0 g on both Linux and macOS.
- A 2-colour part exports as a single 3MF with a named, coloured object per colour. Sliced straight from the command line, it loses the colours and the inlay lands beside its body.

Not yet confirmed:

- A physical print from any of these slices.
- The Windows paths for ElegooSlicer.
- How the ElegooSlicer app maps a 3MF's colours to CANVAS slots when you open it. The skill has you check each one.
- A real Centauri 2. Its presets slice, and Elegoo's files show the 2 models differ in name only.

Issues and corrections from Centauri owners are welcome.

## Credits and license

MIT. The printer numbers come from the presets in [ElegooSlicer](https://github.com/ELEGOO-3D/ElegooSlicer). The skill follows text-to-cad's conventions and runs its `cad` commands. Elegoo and the text-to-cad project do not endorse or maintain this skill.
