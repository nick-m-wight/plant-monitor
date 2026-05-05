# Solar Plant Monitor — Breadboard Wiring Guide

**Phase 1 prototype.** Goal: get all sensors reading and reporting to Home Assistant via MQTT before designing the milled PCB.

---

## Bill of Materials (what you have)

| # | Part | Qty | Notes |
|---|---|---|---|
| 1 | Seeed XIAO ESP32S3 Sense | 1 | Main MCU |
| 2 | Solar panel 3V 200mA | 2 | Wired in **series** = ~6V open circuit |
| 3 | TP4056 charger module (03962A) | 1 | Linear charger with DW01A protection |
| 4 | LiPo battery 1100 mAh | 1 | Single-cell 3.7V nominal |
| 5 | DHT11 temp/humidity module (3-pin) | 1 | Single-wire digital, 3.3V. Has built-in pull-up. |
| 6 | Capacitive soil moisture v1.2 | up to 4 | Analog output |

> **Note:** Using DHT11 for now. If you later upgrade to a BME280 (recommended for outdoor permanent install — better accuracy, longer lifespan), the I2C pins (D4/D5) are reserved and ready.

---

## XIAO ESP32S3 Sense — Pinout Used

```
              ┌─────────────────┐
       3V3 ──┤ 1            14 ├── 5V
       GND ──┤ 2            13 ├── GND
       GND ──┤ 3            12 ├── 3V3 (NC)
   D0/GPIO1 ─┤ 4 (Soil 1)   11 ├── D10/GPIO9   (free)
   D1/GPIO2 ─┤ 5 (Soil 2)   10 ├── D9/GPIO8    (free)
   D2/GPIO3 ─┤ 6 (Soil 3)    9 ├── D8/GPIO7    (Soil sensor VCC switching)
   D3/GPIO4 ─┤ 7 (Soil 4)    8 ├── D7/GPIO44   (free)
                              7 ├── D6/GPIO43  (DHT11 DATA)
                              6 ├── D5/GPIO6   (reserved: future I2C SCL)
                              5 ├── D4/GPIO5   (reserved: future I2C SDA)
              └─────────────────┘
              Battery pads on back: B+ / B−
```

**Pin assignments:**

- DHT11 data: GPIO43 (D6) — single wire digital
- I2C bus (reserved for future BME280 upgrade): SDA=GPIO5 (D4), SCL=GPIO6 (D5)
- Soil moisture analog inputs (ADC1 pins, safe with WiFi on):
  - Soil 1 → GPIO1 (D0/A0)
  - Soil 2 → GPIO2 (D1/A1)
  - Soil 3 → GPIO3 (D2/A2)
  - Soil 4 → GPIO4 (D3/A3)
- Soil sensor power switching → GPIO7 (D8) drives a MOSFET so sensors only draw current during reads (saves significant power)

---

## Power Wiring (most critical section)

```
  Panel 1 (+) ──┐
                ├── (in series) ──── TP4056 IN+
  Panel 1 (−)  Panel 2 (+)
                │
  Panel 2 (−) ──── TP4056 IN−

  TP4056 BAT+ ─── LiPo (+)
  TP4056 BAT− ─── LiPo (−)

  LiPo (+) ─── XIAO B+ pad (back of board)
  LiPo (−) ─── XIAO B− pad (back of board)
```

**Critical safety/setup notes:**

- Wire panels in **series**: panel 1 (−) connects to panel 2 (+). Combined output ~6V at 200mA peak.
- Add a **Schottky diode** (e.g., 1N5819) on the panel + lead before TP4056 IN+ to prevent reverse current at night. Anode toward panel, cathode toward TP4056.
- **Do not plug USB into XIAO while solar is connected** during prototyping — the XIAO has its own onboard LiPo charger that will fight the TP4056. For dev work, either:
  - Use USB only (disconnect solar + battery), or
  - Use solar+battery only (no USB)
- Confirm panel polarity with a multimeter before connecting. Reversed panels can damage the TP4056.

---

## Sensor Wiring

### DHT11 (3-pin module)

The 3-pin module has a built-in 10kΩ pull-up resistor between VCC and DATA, so no external resistor needed.

| DHT11 pin | XIAO pin |
|---|---|
| VCC (or +) | 3V3 |
| DATA (or S) | GPIO43 (D6) |
| GND (or −) | GND |

> Pin order varies by manufacturer — check the silkscreen on the module. Some are labeled S/+/− or VCC/DATA/GND.

### Capacitive Soil Moisture v1.2 (×4)

Each sensor has 3 wires: VCC, GND, AOUT.

Instead of wiring VCC directly to 3V3, route all four VCC lines through a low-side N-channel MOSFET (e.g., 2N7000 or AO3400) so the ESP can power them on only during a read:

```
  3V3 ─── all 4 sensor VCC pins
  GND ─┬─ all 4 sensor GND pins
       └─ MOSFET source
  MOSFET drain ─── (this is the "switched ground" — connect sensor GNDs here instead)
  MOSFET gate ─── GPIO7 (D8) via 220Ω resistor
  10kΩ pull-down from gate to GND
```

Simpler version for breadboard: just wire all VCCs to GPIO7 (D8) directly. The XIAO can source ~20mA per pin and 4 capacitive sensors at ~5mA each = 20mA, right at the edge. **For breadboard testing this is fine; for the milled PCB use the MOSFET.**

Simplified breadboard wiring (good enough for prototype):

| Soil sensor | VCC | GND | AOUT |
|---|---|---|---|
| #1 | GPIO7 (D8) | GND | GPIO1 (D0) |
| #2 | GPIO7 (D8) | GND | GPIO2 (D1) |
| #3 | GPIO7 (D8) | GND | GPIO3 (D2) |
| #4 | GPIO7 (D8) | GND | GPIO4 (D3) |

---

## Bench Test Order (do this once wired)

1. Plug **only USB** into XIAO. Confirm it boots and serial shows ESPHome banner.
2. Confirm DHT11 reading appears (ESPHome logs will print temperature and humidity values every cycle).
3. Touch each capacitive sensor — readings should drop. Dry air ≈ 2.5–3.0V, fully wet ≈ 1.0–1.5V on the analog pin.
4. Disconnect USB. Connect LiPo to B+/B−. Confirm system boots from battery.
5. Disconnect LiPo. Hook up TP4056: solar → IN, LiPo → BAT, then LiPo to XIAO. Cover panel: red LED off. Uncover in sun: red LED on (charging).
6. Confirm MQTT messages arrive in Home Assistant.

---

## Calibration Values (capacitive soil v1.2, typical)

These vary per sensor — measure your own.

- Fully dry (in air): ADC ≈ 3000 (raw 12-bit) / ~2.5V
- Fully wet (cup of water): ADC ≈ 1200 / ~1.0V

Map these in the ESPHome config (already templated in `esphome-config.yaml`).
