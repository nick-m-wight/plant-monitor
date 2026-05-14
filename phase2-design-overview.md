# Phase 2 — Plant Monitor PCB Design Overview

## Goal

Take the working breadboard prototype and turn it into a custom-milled PCB you can fabricate on your CNC machine, populate with through-hole components, and deploy outdoors with the solar/battery system.

## Design decisions (from your scoping answers)

| Decision | Choice | Why |
|---|---|---|
| Components | Through-hole only | Easy hand-soldering, larger pads survive CNC tolerance |
| XIAO mounting | Female header sockets | Removable for debugging, reusable across projects |
| PCB sides | Single-sided | One milling pass, no flipping/aligning, traces on bottom |
| Soil power | MOSFET-switched (low-side) | Saves ~15mA when not reading, cleaner than GPIO sourcing |

## What's on the board

```
┌──────────────────────────────────────────────────┐
│  PCB (single-sided, ~50mm × 60mm estimate)       │
│                                                  │
│   ┌──────────────┐         ┌─────────────────┐   │
│   │ Solar input  │         │  XIAO ESP32-C3  │   │
│   │ (terminal)   │         │  (in 2× 1×7     │   │
│   └──────┬───────┘         │   socket header)│   │
│          │                 └─┬───┬───┬───┬───┘   │
│   ┌──────▼───────┐           │   │   │   │       │
│   │ 1N5819 diode │           │   │   │   │       │
│   └──────┬───────┘           │   │   │   │       │
│          ▼                   │   │   │   │       │
│   ┌──────────────┐           │   │   │   │       │
│   │ TP4056 module│           │   │   │   │       │
│   │ (1×4 header) │           │   │   │   │       │
│   └─┬───────┬────┘           │   │   │   │       │
│     │       │                │   │   │   │       │
│   ┌─▼──┐ ┌──▼─────┐          │   │   │   │       │
│   │JST │ │battery │          │   │   │   │       │
│   │batt│ │ to     │          │   │   │   │       │
│   │ +/-│ │XIAO B+/-          │   │   │   │       │
│   └────┘ └────────┘          │   │   │   │       │
│                              │   │   │   │       │
│   ┌─────────┐  ┌─────────┐ ┌─▼┐┌▼─┐┌▼─┐┌▼─┐    │
│   │  DHT11  │  │ 2N7000  │ │S1││S2││S3││PWR    │
│   │ (3-pin) │  │ MOSFET  │ │  ││  ││  ││switch │
│   └─────────┘  │  + R's  │ └──┘└──┘└──┘└──┘    │
│                └─────────┘  3-pin sensor headers│
│                                                  │
└──────────────────────────────────────────────────┘
```

## Power section

- **Solar input** → 2-pin terminal block (screw terminal, makes panel attach easy)
- **1N5819 Schottky diode** → DO-41 through-hole, anode toward solar, cathode toward TP4056
- **TP4056 module** → mounted on 1×4 male header pins (the 4-pin side: IN+, IN-, B+, B-)
- **JST PH 2-pin connector** → for the 1100mAh LiPo battery
- **Battery to XIAO B+/B-** → routed traces from JST to XIAO socket pins

Why a separate diode even with TP4056: prevents reverse current at night, also prevents the battery back-discharging through the panel if the TP4056 ever fails.

## Signal section

- **3 soil sensors**: each on a 3-pin male header (3V3-switched, AOUT, GND)
- **DHT11**: 3-pin male header (3V3, DATA, GND)
- **MOSFET soil power switch**: 2N7000 (TO-92) with 220Ω gate resistor and 10kΩ gate pull-down

## Battery monitor (NEW)

Voltage divider on D3/GPIO5 lets the firmware report battery voltage to Home Assistant.

- R3 = 100kΩ (top, VBATT side)
- R4 = 100kΩ (bottom, GND side)
- Tap point → D3/GPIO5 (ADC pin)
- Divider ratio 2:1 → 4.2V battery → 2.1V at ADC (within ESP32-C3 range)
- Firmware uses `multiply: 2.0` filter to recover true VBATT reading
- Quiescent current draw: ~21μA (negligible vs sleep budget)

**Caveat:** D3/GPIO5 is on ADC2, which has WiFi conflicts on ESP32-C3. Readings may be slightly noisy when WiFi is active. Acceptable for battery level — we don't need millivolt precision.

## Wake button (NEW)

Tactile pushbutton wired to the XIAO's RST pad. Pressing it forces a reset/reboot, which wakes the chip from deep sleep and reconnects everything.

- SW1: 6mm tactile pushbutton (through-hole)
- J10: 1×2 male header — one pin → SW1, other pin → GND
- The "RST" pin of J10 needs a wire soldered to the XIAO's RST pad on the BACK of the module
- Pressing SW1 = pulling RST to GND = full chip reset
- Functionally equivalent to power-cycling the device; useful when deployed and you want immediate readings without waiting for the timer

**Why RST instead of a true wake-pin:**

- ESP32-C3's RTC GPIOs that can wake from deep sleep are GPIO0-5
- All of those are already in use (soil sensors + battery monitor)
- RST/EN works for our use case — just causes a full reboot instead of an in-place wake
- Total wake-and-publish cycle is ~5 seconds either way

## MOSFET wiring (low-side switching)

```
        Soil sensor VCC ────── 3V3 (always on)
        Soil sensor AOUT ───── XIAO ADC pin
        Soil sensor GND ──┐
                          │
                          ▼ DRAIN
                       ┌──────┐
   GPIO8 (D8) ─[220Ω]─┤ G    │ 2N7000 N-channel
                       │      │
                  ┌────┤ S    │
                  │    └──────┘
        [10kΩ] ──┤
                  │
                 GND
```

**Logic:**
- GPIO8 HIGH → MOSFET conducts → sensor GND is grounded → sensor works
- GPIO8 LOW → MOSFET open → sensor GND floats → sensor draws ~0mA
- 10kΩ pull-down keeps MOSFET safely off if GPIO is floating (e.g., during boot)

## Constraints for CNC milling

These shape the layout:

- **Trace width:** minimum 0.4mm (16 mil). Wider is better — easier to mill cleanly with a V-bit.
- **Trace clearance:** minimum 0.4mm (16 mil) between traces. Anything tighter risks short circuits from imprecise milling.
- **Drill sizes:** standard 0.8mm for through-hole component pins, 3.2mm for mounting holes
- **Pad size:** at least 1.6mm diameter for through-hole pads (gives margin for slight CNC offset)
- **Single side:** all traces and pads on the BOTTOM layer. Top is bare copper or removed.
- **No vias:** since we're single-sided, jumper wires fill any unavoidable crossings
- **Outline:** keep board rectangular — easier cutout pass on CNC

## Estimated board size

About 50×60mm. Could go smaller if you accept tighter routing, but bigger is safer for CNC margins.

## Files in this Phase 2 set

- `phase2-design-overview.md` — this document
- `phase2-schematic.svg` — visual schematic with all components and connections
- `phase2-bom.md` — bill of materials with KiCad library references and shopping links
- `phase2-kicad-guide.md` — step-by-step: install KiCad, create the project, draw schematic, lay out PCB, export Gerbers
- `phase2-cnc-workflow.md` — converting Gerbers to CNC gcode via FlatCAM, including tool changes and depth settings

## Workflow summary

1. Read `phase2-design-overview.md` (this file)
2. Buy components per `phase2-bom.md`
3. Install KiCad and follow `phase2-kicad-guide.md`
4. Use the schematic SVG as your visual reference
5. Generate Gerbers from KiCad
6. Convert to gcode via `phase2-cnc-workflow.md`
7. Mill PCB on CNC
8. Solder components
9. Plug XIAO in (already flashed!)
10. Verify with same tests we did on breadboard

## What stays the same from breadboard

- Same XIAO ESP32-C3 firmware (no reflash needed)
- Same WiFi/MQTT config
- Same sensor calibration
- Same Home Assistant integration

## What changes from breadboard

- DHT11 should work better (clean PCB connections vs. flaky breadboard)
- MOSFET enables true power switching for solar deployment
- Battery + solar permanently wired
- Enclosure-ready (next phase)
