# Phase 2 — KiCad Workflow Guide

Step-by-step from "no KiCad installed" to "Gerber files ready for CNC milling."

## 1. Install KiCad

- Download from https://www.kicad.org/download/
- Pick the Windows x64 installer (~1GB)
- Install with default options (~3GB disk space)
- Launch KiCad — you should see the project manager window

KiCad version 8.x or 9.x should both work. This guide assumes 9.x.

## 2. Create the project

- KiCad → File → New Project
- Name: `plant-monitor`
- Save location: `C:\dev\circuits\plant-monitor\kicad\` (create the kicad subfolder)
- KiCad creates 3 files: `.kicad_pro`, `.kicad_sch`, `.kicad_pcb`

## 3. Draw the schematic

Open the schematic editor (double-click the `.kicad_sch` file in the project manager).

### Place components

Use the schematic SVG as your visual reference. For each component:

- Press **A** to add a symbol
- Search for the symbol name from `phase2-bom.md`
- Place it on the canvas
- Press **R** to rotate, **M** to move, **D** to drag

**Specific symbols to add:**

| Reference | Symbol search term | Notes |
|---|---|---|
| U1 (XIAO) | `Conn_01x07` | Add TWO of these (one for each row of XIAO pins) |
| J1 (Solar) | `Conn_01x02` | Use generic 2-pin |
| D1 | `D_Schottky` | Diode symbol |
| J2 (TP4056) | `Conn_01x04` | 4-pin connector |
| J3 (Battery) | `Conn_01x02` | 2-pin connector |
| J6 (DHT11) | `Conn_01x03` | 3-pin connector |
| J7, J8, J9 (Soil) | `Conn_01x03` | 3-pin connectors (3 of them) |
| J10 (RST header) | `Conn_01x02` | 2-pin header — one pin to SW1, other to GND, plus wire to XIAO RST pad |
| Q1 (MOSFET) | `Q_NMOS_GSD` | N-channel MOSFET |
| R1, R2 | `R` | MOSFET gate resistor (220Ω) and pull-down (10kΩ) |
| R3, R4 | `R` | Battery voltage divider (100kΩ each), tap → D3/GPIO5 |
| SW1 (Wake btn) | `SW_Push` | 6mm tactile pushbutton, wired across J10 |

### Wire components

- Press **W** to start a wire
- Click to start, click again to bend, double-click to end
- Use junction dots (auto-added) at T-intersections

### Add labels (nets)

For complex nets, use named labels instead of long wires:

- Press **L** to add a label
- Name it: `VBATT`, `3V3`, `GND`, `SWGND`, `SOIL_PWR`, `DHT_DATA`, `VBATT_SENSE`, `RST`
- Same name on multiple wires connects them — use this for the battery rail going to XIAO B+/B−
- `VBATT_SENSE` is the tap point between R3/R4 → routes to XIAO D3/GPIO5
- `RST` connects J10 pin 1 to the XIAO RST pad (added as a flying wire after assembly)

### Annotate (assign reference numbers)

- Tools → Annotate Schematic
- Click "Annotate" → KiCad assigns U1, R1, R2, etc. automatically

### Run electrical rules check (ERC)

- Inspect → Electrical Rules Checker
- Click "Run ERC"
- Fix any errors (usually unconnected pins or wrong net names)
- Warnings are OK to ignore for hobby projects

## 4. Assign footprints

Each schematic symbol needs a physical footprint:

- Tools → Assign Footprints
- For each component, double-click and pick the footprint from `phase2-bom.md`
- Common footprints:
  - Resistors: `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal`
  - 1×7 socket: `Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical`
  - 1×3, 1×4 male headers: corresponding `PinHeader_1x03/04_P2.54mm_Vertical`
  - 2N7000: `Package_TO_SOT_THT:TO-92_Inline`
  - 1N5819: `Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal`
  - Screw terminal: `TerminalBlock:TerminalBlock_bornier-2_P5.08mm`
  - Tactile pushbutton (SW1): `Button_Switch_THT:SW_PUSH_6mm_H4.3mm`
- Click "Apply" then "Close"

## 5. Open PCB editor

- File → Switch to PCB Editor
- Tools → Update PCB from Schematic
- Click "Update PCB"
- All your components appear in a pile — you'll arrange them

## 6. Configure PCB design rules (CRITICAL for CNC milling)

- File → Board Setup → Design Rules → Constraints

Set these values for CNC-friendly milling:

| Setting | Value | Why |
|---|---|---|
| Minimum trace width | 0.4mm | V-bit can isolate this cleanly |
| Minimum clearance | 0.4mm | Avoids shorts from milling tolerance |
| Minimum via diameter | (don't use vias) | Single-sided, no vias |
| Minimum hole | 0.5mm | Small enough for any drill |
| Copper fill clearance | 0.4mm | Same reason as trace clearance |

- File → Board Setup → Net Classes
- Increase **Default trace width** to **0.6mm** (24 mil) for safety margin
- Increase **Power trace width** to **0.8mm** (31 mil) for VBATT/GND

## 7. Place components on the PCB

- Press **M** to move a component
- Press **R** to rotate

**Suggested placement** (top-down view, all components on the TOP of the PCB):

```
┌───────────────────────────────────────────────┐
│                                               │
│  J1     D1      J2 (TP4056)    J3 (Batt)      │
│ Solar  Diode                                  │
│                                               │
│                R3  ┐                          │
│                    ├─ VBATT_SENSE → XIAO D3   │
│                R4  ┘                          │
│                                               │
│  ┌─────────────────────┐                      │
│  │     XIAO ESP32-C3   │   J6 (DHT11)         │
│  │  (in 2× sockets)    │                      │
│  └─────────────────────┘   J7 (Soil 1)        │
│                                               │
│   Q1     R1   R2           J8 (Soil 2)        │
│  (MOSFET)                                     │
│                            J9 (Soil 3)        │
│   SW1   J10                                   │
│  (wake) (RST hdr)                             │
│                                               │
└───────────────────────────────────────────────┘
```

- Power section (Solar, Diode, TP4056, Battery) on the left
- Voltage divider (R3, R4) tucked under the power row — short trace to D3/GPIO5
- XIAO socket centered
- Sensor connectors on the right (easy cable routing)
- MOSFET circuit between XIAO and sensors
- Wake button (SW1) + J10 RST header in the bottom-left corner — easy to press through an enclosure cutout, and the flying RST wire to the XIAO has the shortest path

## 8. Set board outline

- Pick the **Edge.Cuts** layer (top right layer selector)
- Press **K** for "Add line"
- Draw a rectangle around your components — about 50×60mm
- Add **4 mounting holes** at corners (M3 hole = 3.2mm drill, place via "Add Footprint" → search "MountingHole_3.2mm")

## 9. Make it single-sided

- File → Board Setup → Layer Setup
- Uncheck the **F.Cu** (front copper) — we're doing single-sided
- Wait — KiCad usually keeps F.Cu enabled but you only route on **B.Cu** (bottom)
- Change all your traces to **B.Cu** when routing

## 10. Route traces

- Pick **B.Cu** as the active layer (bottom dropdown or shortcut)
- Press **X** to start routing a trace
- Click each pad in order, KiCad highlights the connections (rats nest)
- Route everything on B.Cu only
- For unavoidable crossings: use a **0Ω jumper resistor** placed on the TOP — physically a wire you'll add manually after milling

## 11. Add ground plane (optional but nice)

- Pick **B.Cu** layer
- Press **A** → search "PCB Filled Zone"
- Draw a polygon covering the whole board
- Set net to **GND**
- This pours copper everywhere it can, connected to GND
- Reduces noise, looks professional, and makes milling easier (less copper to remove)

## 12. Run DRC (Design Rules Check)

- Inspect → Design Rules Checker
- Click "Run DRC"
- Fix any errors (unrouted nets, clearance violations)

## 13. Generate Gerbers

This is the milling-ready output:

- File → Plot
- Output directory: `C:\dev\circuits\plant-monitor\kicad\gerbers\`
- Plot format: **Gerber**
- Layers to enable:
  - ✅ B.Cu (bottom copper — your traces)
  - ✅ Edge.Cuts (board outline)
  - ✅ B.Mask (silkscreen — optional, helps you identify pads)
  - ❌ F.Cu (don't need front since single-sided)
  - ❌ B.Paste, B.Silkscreen (don't need for milling)
- Click **Plot**

Then in the same dialog: **Generate Drill Files**
- Output to same `gerbers/` folder
- Format: **Excellon** (default)
- Click "Generate Drill File"

You should now have files like:
- `plant-monitor-B_Cu.gbr` (your traces)
- `plant-monitor-Edge_Cuts.gbr` (board outline)
- `plant-monitor.drl` (drill holes)

These go into FlatCAM next.

## Common gotchas

- **Trace too thin to mill cleanly** → increase minimum trace width to 0.6mm
- **Routes won't complete** → add 0Ω jumpers (treat as physical wires) for crossings on single-sided
- **MOSFET pinout wrong** → 2N7000 is D-G-S, but check the symbol — pin 1=D, 2=G, 3=S
- **XIAO pin order** → the two 1×7 sockets need to mirror the actual XIAO board layout

## Reference materials

- KiCad official docs: https://docs.kicad.org/
- Single-sided PCB tutorial: https://forum.kicad.info/ (search "single sided cnc")
- 2N7000 datasheet: https://www.onsemi.com/pdf/datasheet/2n7000-d.pdf

## When you're done

- Save schematic and PCB files
- Commit to git if you want history (`cd C:\dev\circuits && git init && git add . && git commit`)
- Move to `phase2-cnc-workflow.md` for milling
