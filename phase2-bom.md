# Phase 2 — Bill of Materials

All through-hole components. KiCad library references included for fast schematic capture.

## Active components

| Qty | Part | KiCad Symbol | KiCad Footprint | Where to buy | Notes |
|---|---|---|---|---|---|
| 1 | XIAO ESP32-C3 module | `MCU_Module:Seeed_Studio_XIAO_ESP32-C3` (or generic 14-pin module) | 2× `Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical` | Already have | Mounts in 2 sockets |
| 1 | TP4056 03962A module | Custom (or label-only symbol) | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | Already have | Mounts on 4-pin header |
| 1 | 2N7000 N-MOSFET | `Device:Q_NMOS_GSD` | `Package_TO_SOT_THT:TO-92_Inline` | DigiKey, Amazon | TO-92 through-hole |
| 1 | 1N5819 Schottky diode | `Device:D_Schottky` | `Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal` | DigiKey, Amazon | DO-41 through-hole |
| 1 | DHT11 module (3-pin) | Custom 3-pin connector | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | Already have | Mounts on 3-pin male header |

## Passives

| Qty | Part | Value | KiCad Symbol | KiCad Footprint | Notes |
|---|---|---|---|---|---|
| 1 | Resistor | 220Ω 1/4W | `Device:R` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | R1 — MOSFET gate resistor |
| 1 | Resistor | 10kΩ 1/4W | `Device:R` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | R2 — MOSFET gate pull-down |
| 2 | Resistor | 100kΩ 1/4W | `Device:R` | Same as above | R3, R4 — battery voltage divider 2:1 |
| 1 | Resistor | 1kΩ 1/4W (optional) | `Device:R` | Same as above | LED current limit (optional) |
| 1 | LED 3mm (optional) | red or green | `Device:LED` | `LED_THT:LED_D3.0mm` | Power indicator (optional) |

## Connectors

| Qty | Part | KiCad Symbol | KiCad Footprint | Notes |
|---|---|---|---|---|
| 2 | 1×7 female pin socket header (2.54mm) | `Connector_Generic:Conn_01x07` | `Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical` | XIAO socket (left + right rows) |
| 1 | 1×4 male pin header (2.54mm) | `Connector_Generic:Conn_01x04` | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | TP4056 module mounting |
| 4 | 1×3 male pin header (2.54mm) | `Connector_Generic:Conn_01x03` | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | DHT11 + 3 soil sensors |
| 1 | 2-pin screw terminal block (5.08mm) | `Connector_Generic:Conn_01x02` | `TerminalBlock:TerminalBlock_bornier-2_P5.08mm` | Solar panel input |
| 1 | JST PH 2-pin (or 2-pin terminal) | `Connector:Conn_01x02_Pin` | `Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal` | LiPo battery |
| 1 | 1×2 male pin header (2.54mm) | `Connector_Generic:Conn_01x02` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | J10 — RST_BTN header (wire to XIAO RST pad) |
| 1 | Tactile pushbutton | `Switch:SW_Push` | `Button_Switch_THT:SW_PUSH_6mm_H4.3mm` | SW1 — wake/reset button |

## Hardware

| Qty | Part | Notes |
|---|---|---|
| 4 | M3 standoffs | Mounting holes in PCB corners |
| 4 | M3 screws | For standoffs |

## Materials for milling

| Qty | Part | Notes |
|---|---|---|
| 1 | Copper-clad FR4 board | 1.6mm thick, single-sided. Cut to ~70×80mm to give margin for cutout |
| 1 | 30° V-bit (0.1mm tip) | For trace isolation |
| 1 | 0.8mm drill bit | Through-hole component drilling |
| 1 | 3.2mm drill bit | Mounting holes |
| 1 | 2mm flat end mill | Board outline cutout |
| - | Double-sided tape or vacuum hold-down | Securing copper-clad to CNC bed |

## Already in your kit (from Phase 1)

| Item | Purpose |
|---|---|
| XIAO ESP32-C3 | Main MCU |
| TP4056 03962A | LiPo charger |
| 1100mAh LiPo battery | Power |
| 2× 3V 200mA solar panels | Energy harvest |
| DHT11 module | Temp/humidity |
| 3× capacitive soil v1.2 | Moisture |

## Estimated cost (everything you don't already have)

- Resistors, MOSFET, diode: ~$2-3 from Amazon/AliExpress for whole assortment packs
- Connectors and headers: ~$5 if you buy a bundle
- Copper-clad PCB: ~$10 for 5-pack on Amazon
- CNC bits if you don't have them: ~$15-25 for V-bit + drill bits + end mill set

**Total estimate: $20-40 for parts you don't already own.**

## Where to buy

- **DigiKey / Mouser**: highest quality, best for individual components
- **Amazon**: fastest shipping, decent quality, "kit" packs of resistors/headers/MOSFETs
- **AliExpress**: cheapest, slow shipping (2-4 weeks)
- **LCSC**: great prices, ships from China but reasonable times

## Sanity-check shopping list before ordering

If buying everything fresh, here's a single Amazon search list:

- "2N7000 TO-92 N-channel MOSFET pack"
- "1N5819 Schottky diode pack"
- "1/4W resistor assortment kit through-hole"
- "2.54mm female pin header socket 1x40 strip" (you'll cut to size)
- "2.54mm male pin header 1x40 strip" (you'll cut to size)
- "5.08mm 2-pin screw terminal block"
- "JST PH 2-pin connector with cable"
- "single-sided copper-clad PCB 1.6mm 70x100mm 5-pack"

These shopping searches will get you everything. Single MOSFET + diode + resistor packs cost ~$10 each but give you 50+ pieces — worth it for future projects.
