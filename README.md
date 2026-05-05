# Plant Monitor

Solar-powered ESP32S3 plant monitoring station that reports temperature, humidity, atmospheric pressure, and up to 4 soil moisture readings to Home Assistant via MQTT.

## Hardware
- Seeed XIAO ESP32S3 Sense
- 2× 3V 200mA solar panels (series)
- TP4056 (03962A) LiPo charger
- 1100 mAh LiPo battery
- DHT11 temp/humidity (3-pin module, single-wire digital). I2C reserved for future BME280 upgrade.
- 4× capacitive soil moisture v1.2

## Files

- `wiring-guide.md` — breadboard wiring instructions, pinout, bench test procedure
- `esphome-config.yaml` — ESPHome firmware config (flash to XIAO)
- `secrets.yaml.example` — rename to `secrets.yaml` and fill in WiFi/MQTT
- `power-budget.md` — energy math: best/middle/worst case viability

## Project phases

1. ✅ **Phase 1** — breadboard wiring + ESPHome firmware + power budget (this folder)
2. ⏳ **Phase 2** — KiCad schematic + PCB layout for CNC milling
3. ⏳ **Phase 3** — FlatCAM gcode generation + mill the board
4. ⏳ **Phase 4** — enclosure design (Fusion 360 or FreeCAD)

## Quick start

1. Wire up per `wiring-guide.md`
2. Install ESPHome: `pip install esphome`
3. Copy `secrets.yaml.example` to `secrets.yaml`, fill in values
4. Flash: `esphome run esphome-config.yaml`
5. Watch Home Assistant for auto-discovered entities
