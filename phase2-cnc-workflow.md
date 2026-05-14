# Phase 2 — CNC Milling Workflow (FlatCAM)

Convert your KiCad Gerber files into G-code that your CNC sender can run, then mill the PCB.

## Tools you need

- **FlatCAM** (free) — converts Gerbers to G-code
  - Download: http://flatcam.org/ (Windows installer)
  - Open-source, well-supported for PCB milling
- **Your CNC G-code sender** — Candle, UGS, bCNC, or whatever you already use
- **CNC bits:**
  - 30° V-bit, 0.1mm tip — for trace isolation
  - 0.8mm drill bit — for component holes
  - 3.2mm drill bit — for M3 mounting holes
  - 2mm flat end mill — for board cutout

## Material setup

- **Copper-clad FR4**, 1.6mm thickness, single-sided (one copper face)
- Cut to ~70×80mm (gives margin around your 50×60mm board)
- Secure to CNC bed:
  - **Best:** vacuum table (most consistent)
  - **Middle:** double-sided tape (carpet tape works) on a flat sacrificial board
  - **Worst:** clamps at corners (can warp the thin board)

## Workflow overview

```
KiCad Gerbers ──► FlatCAM ──► 4 G-code files ──► CNC Sender ──► Milled PCB
                                  │
                                  ├── 1. Trace isolation (V-bit)
                                  ├── 2. Drill holes (0.8mm)
                                  ├── 3. Mounting holes (3.2mm)
                                  └── 4. Board cutout (2mm endmill)
```

## Step 1 — Open FlatCAM and load Gerbers

- Launch FlatCAM
- File → Open Gerber → select `plant-monitor-B_Cu.gbr`
- File → Open Gerber → select `plant-monitor-Edge_Cuts.gbr`
- File → Open Excellon → select `plant-monitor.drl`

You should see all three layers stacked correctly.

**Important:** in FlatCAM the Gerber appears as it would look from the BOTTOM. Since we routed on B.Cu (bottom), this is correct — your traces should look right-reading. If they appear mirrored, use Tools → Mirror.

## Step 2 — Set up the work coordinate origin

- Click on the bottom-left corner of your board outline in FlatCAM
- Edit → Set Origin Here
- This becomes (0, 0) on your CNC

## Step 3 — Generate trace isolation G-code

This carves grooves around your traces so the copper between them is isolated.

- Right-click the B.Cu Gerber in the project panel → **Iso Geometry**
- Settings:
  - **Tool dia:** 0.2mm (for 30° V-bit at typical milling depth)
  - **Passes:** 2 (cuts twice for cleaner isolation)
  - **Pass overlap:** 0.05mm
  - **Combine passes:** yes
- Click "Generate Geometry"
- Then on the new "Geometry" object:
  - Right-click → **CNC Job**
  - Settings:
    - **Cut Z (depth):** -0.1mm (just shaves the copper, ~35μm thick)
    - **Travel Z:** +1mm (clearance between cuts)
    - **Feed rate:** 200 mm/min (start slow, increase if it looks clean)
    - **Spindle speed:** 12000-15000 RPM
  - Click "Generate"
- Right-click the CNC Job → **Export G-Code** → save as `1_isolation.gcode`

## Step 4 — Generate drill G-code (component holes)

- Right-click the Excellon drill object → **CNC Job**
- Settings:
  - **Cut Z:** -2.0mm (must go through 1.6mm board + 0.4mm safety)
  - **Travel Z:** +3mm
  - **Feed rate:** 100 mm/min (slow for drilling)
  - **Spindle:** 8000-10000 RPM (drilling is slower than routing)
- Click "Generate"
- Export → `2_drill_small.gcode` (for the 0.8mm drill)

**For the M3 mounting holes (3.2mm):**

- In FlatCAM, you may need to filter by drill diameter — look for "Tools" filter when generating
- If your drill file has multiple sizes (you placed both 0.8mm pins AND 3.2mm mounting holes), generate two separate jobs:
  - One for ≤1mm holes (component pins) → use 0.8mm drill bit
  - One for >1mm holes (mounting) → use 3.2mm drill bit
- Export `3_drill_large.gcode`

## Step 5 — Generate board cutout G-code

This separates your finished PCB from the surrounding copper-clad.

- Right-click the Edge.Cuts Gerber → **Cutout**
- Settings:
  - **Tool dia:** 2mm (matches your end mill)
  - **Margin:** 0.5mm (leaves a tiny bit so the board doesn't fall out mid-cut)
  - **Gap size:** 2mm (small tabs holding the board to the surrounding material)
  - **Number of gaps:** 4 (one on each side)
- Click "Generate Geometry"
- Right-click → **CNC Job**
- Settings:
  - **Cut Z:** -1.7mm (slightly more than board thickness)
  - **Multipass:** yes — depth per pass: 0.4mm (4 passes total)
  - **Travel Z:** +3mm
  - **Feed rate:** 300 mm/min
  - **Spindle:** 12000 RPM
- Click "Generate"
- Export → `4_cutout.gcode`

## Step 6 — Run the jobs in order

Load each G-code file into your CNC sender and run them in sequence:

1. **Trace isolation** (1_isolation.gcode) — change to V-bit, set Z=0 by jogging to copper surface
2. **Component drill** (2_drill_small.gcode) — change to 0.8mm drill, re-zero Z
3. **Mounting drill** (3_drill_large.gcode) — change to 3.2mm drill, re-zero Z
4. **Cutout** (4_cutout.gcode) — change to 2mm end mill, re-zero Z

**Critical between each tool change:**
- Stop the spindle, change the bit
- Re-zero Z to the copper surface (touch-off)
- Verify XY zero hasn't drifted (the work hasn't moved)

## Step 7 — Post-mill cleanup

- Snap the board out of the cutout (tabs break easily)
- File the edges smooth
- Use a Scotch-Brite pad on copper traces to deburr
- Inspect with magnification — look for:
  - Trace shorts (copper bridge between traces) → hand-scrape with a knife
  - Trace breaks (V-bit went too deep) → bridge with a tiny solder blob
- Test continuity with a multimeter on critical nets (VBATT, GND, 3V3)

## Settings cheat sheet

| Operation | Bit | Cut depth | Feed rate | Spindle |
|---|---|---|---|---|
| Isolation | 30° V-bit, 0.1mm tip | -0.1mm | 200 mm/min | 12-15k RPM |
| Component drill | 0.8mm | -2.0mm | 100 mm/min | 8-10k RPM |
| Mounting drill | 3.2mm | -2.0mm | 80 mm/min | 6-8k RPM |
| Board cutout | 2mm flat end mill | -1.7mm (multi-pass 0.4mm) | 300 mm/min | 12k RPM |

These are starting points — adjust based on how your specific CNC behaves.

## Troubleshooting

**Traces have copper bridges (shorts):**
- V-bit cut depth too shallow → increase to -0.15mm
- Or do 3 passes instead of 2

**Traces broken or pads damaged:**
- V-bit cut depth too deep → decrease to -0.05mm
- Copper-clad not flat → re-secure to bed

**Drill holes not centered on pads:**
- XY zero drifted between operations
- Re-touch-off at a known reference point

**Board chipping during cutout:**
- Too aggressive feed rate → slow down to 200 mm/min
- Use multi-pass (4 passes of 0.4mm depth) instead of single deep cut

## Phase 2 complete when

- ✅ PCB is milled
- ✅ Components are soldered
- ✅ XIAO plugs into sockets
- ✅ Sensors connect via 3-pin headers
- ✅ Powered up, MQTT publishing same as breadboard

Then **Phase 3 = enclosure design** (Fusion 360 or FreeCAD for the weatherproof box).
