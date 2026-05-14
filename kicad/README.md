# KiCad project — Plant Monitor

This subfolder contains the SKIDL Python script that generates the KiCad netlist for the plant monitor PCB.

## How to use

### Step 1 — Install SKIDL

```
py -m pip install skidl
```

SKIDL needs KiCad's symbol libraries on your system. The standard KiCad install puts them in the right place automatically; SKIDL finds them.

### Step 2 — Generate the netlist

```
cd C:\dev\circuits\plant-monitor\kicad
py plant_monitor.py
```

Output: `plant-monitor.net` in this folder.

### Step 3 — Import into KiCad

1. Open KiCad
2. Create a new project here (`File → New Project`, save in this folder)
3. Open the **PCB Editor** (don't bother with the schematic editor)
4. **File → Import → Netlist**
5. Select `plant-monitor.net`
6. Click "Update PCB" — all components appear stacked

### Step 4 — Lay out the PCB

Follow the guide in `../phase2-kicad-guide.md` from "Step 7 — Place components on the PCB" onward. The schematic step is already done by SKIDL.

## What this script generates

- 14 components (matching `../phase2-bom.md`)
- 12 named nets (matching `../phase2-schematic.svg`)
- Footprint assignments for all parts
- A clean, lint-free netlist

## Why no .kicad_sch?

Generating a fully valid KiCad schematic file (`.kicad_sch`) by hand is fragile — the format embeds symbol library data and UUIDs that are easy to corrupt. SKIDL bypasses this entirely: you get a netlist that goes directly into the PCB editor, skipping the schematic capture step.

If you want a visual schematic, the SVG at `../phase2-schematic.svg` serves that role.

## Modifying the design

Edit `plant_monitor.py` in any text editor. To change a value:

```python
R1 = Part("Device", "R", ref="R1", value="220",   # change "220" to new value
          footprint="...")
```

To add a new component:

```python
LED1 = Part("Device", "LED",
            ref="LED1", value="green",
            footprint="LED_THT:LED_D3.0mm")
LED1[1] += v3v3
LED1[2] += some_resistor[1]
```

Re-run the script after edits, re-import the new netlist into KiCad. KiCad's "Update PCB from netlist" will preserve your existing layout for components that haven't changed.

## Troubleshooting

**`ModuleNotFoundError: skidl`** — install with `py -m pip install skidl`

**`ERROR: Can't find footprint`** — KiCad libraries not in standard location. Set `KICAD_SYMBOL_DIR` environment variable to your KiCad library path (e.g., `C:\Program Files\KiCad\9.0\share\kicad\symbols`)

**`ERROR: Can't find part 'X' in library 'Y'`** — wrong library name. KiCad library naming varies between versions. Open KiCad's "Symbol Library Browser" to find the correct library name and update the script.

**ERC warnings about unconnected pins** — expected for the XIAO socket pins we marked NC (not connected). Safe to ignore.
