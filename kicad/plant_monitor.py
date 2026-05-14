"""
SKIDL schematic generator for the Plant Monitor PCB.

This script builds the entire circuit programmatically and produces:
  - plant-monitor.net  (KiCad netlist — import into PCB editor)

Run:
    pip install skidl
    python plant_monitor.py

In KiCad:
    Open the PCB editor  →  File  →  Import  →  Netlist
    Select plant-monitor.net  →  components appear, ready to lay out

Schematic reference: see ../phase2-schematic.svg
BOM reference:        see ../phase2-bom.md
"""

from skidl import Part, Net, generate_netlist, ERC, set_default_tool, KICAD8

# Tell SKIDL to target KiCad (default — but explicit is good)
set_default_tool(KICAD8)

# ============================================================
# Named nets
# Same name = connected, exactly like the labels in the SVG schematic
# ============================================================
vbatt       = Net("VBATT")
v3v3        = Net("3V3")
gnd         = Net("GND")
swgnd       = Net("SWGND")
solar_hot   = Net("SOLAR_HOT")

soil_1      = Net("SOIL_1")
soil_2      = Net("SOIL_2")
soil_3      = Net("SOIL_3")
dht_data    = Net("DHT_DATA")
soil_pwr    = Net("SOIL_PWR")
vbat_sense  = Net("VBAT_SENSE")
rst         = Net("RST")

# ============================================================
# Components
# ============================================================

# --- POWER SECTION ---

# J1: Solar input (2-pin terminal block)
J1 = Part("Connector_Generic", "Conn_01x02",
          ref="J1", value="Solar_In",
          footprint="TerminalBlock:TerminalBlock_bornier-2_P5.08mm")

# D1: Schottky diode for reverse-current protection
D1 = Part("Device", "D_Schottky",
          ref="D1", value="1N5819",
          footprint="Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal")

# J2: TP4056 module mount (4-pin male header)
J2 = Part("Connector_Generic", "Conn_01x04",
          ref="J2", value="TP4056_Module",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical")
# J2 pinout: 1=IN+, 2=IN-, 3=B+, 4=B-

# J3: LiPo battery (JST PH 2-pin)
J3 = Part("Connector", "Conn_01x02_Pin",
          ref="J3", value="LiPo_Batt",
          footprint="Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal")

# --- XIAO ESP32-C3 (2× 1×7 socket headers) ---

# J4: Left row of XIAO socket (D0-D6 pins, top to bottom)
J4 = Part("Connector_Generic", "Conn_01x07",
          ref="J4", value="XIAO_Left",
          footprint="Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical")
# J4 pinout: 1=D0/GPIO2, 2=D1/GPIO3, 3=D2/GPIO4, 4=D3/GPIO5,
#            5=D4/GPIO6, 6=D5/GPIO7, 7=D6/GPIO21

# J5: Right row of XIAO socket (5V/GND/3V3/D10-D7, top to bottom)
J5 = Part("Connector_Generic", "Conn_01x07",
          ref="J5", value="XIAO_Right",
          footprint="Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical")
# J5 pinout: 1=5V (NC), 2=GND, 3=3V3, 4=D10 (NC),
#            5=D9 (NC), 6=D8/GPIO8, 7=D7 (NC)

# --- SENSORS ---

# J6: DHT11 (3-pin: VCC, DATA, GND)
J6 = Part("Connector_Generic", "Conn_01x03",
          ref="J6", value="DHT11",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical")

# J7-J9: Soil moisture sensors (3-pin: VCC, AOUT, GND)
J7 = Part("Connector_Generic", "Conn_01x03",
          ref="J7", value="Soil_1",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical")
J8 = Part("Connector_Generic", "Conn_01x03",
          ref="J8", value="Soil_2",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical")
J9 = Part("Connector_Generic", "Conn_01x03",
          ref="J9", value="Soil_3",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical")

# --- MOSFET POWER SWITCH ---

Q1 = Part("Device", "Q_NMOS_GSD",
          ref="Q1", value="2N7000",
          footprint="Package_TO_SOT_THT:TO-92_Inline")

R1 = Part("Device", "R",
          ref="R1", value="220",
          footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
R2 = Part("Device", "R",
          ref="R2", value="10k",
          footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")

# --- BATTERY VOLTAGE DIVIDER ---

R3 = Part("Device", "R",
          ref="R3", value="100k",
          footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
R4 = Part("Device", "R",
          ref="R4", value="100k",
          footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")

# --- WAKE BUTTON ---

SW1 = Part("Switch", "SW_Push",
           ref="SW1", value="WakeButton",
           footprint="Button_Switch_THT:SW_PUSH_6mm_H4.3mm")

J10 = Part("Connector_Generic", "Conn_01x02",
           ref="J10", value="RST_BTN",
           footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical")
# J10 pinout: 1=RST (wire to XIAO RST pad on back), 2=GND

# ============================================================
# Wire it up — connect components to nets
# ============================================================

# Power section
J1[1] += solar_hot      # Solar+
J1[2] += gnd            # Solar−  (with diode in series)
# Note: Diode D1 sits between J1[1] and SOLAR_HOT in physical layout.
# In netlist terms we model it as: solar input goes through D1 to TP4056.
# Cleanest model: solar input net is the diode anode side, SOLAR_HOT is cathode.
solar_in = Net("SOLAR_IN")  # internal net between J1 and D1
J1[1] += solar_in
solar_in += D1[1]       # anode (no stripe)
D1[2] += solar_hot      # cathode (stripe) → TP4056 IN+

# TP4056
J2[1] += solar_hot      # IN+
J2[2] += gnd            # IN−
J2[3] += vbatt          # B+
J2[4] += gnd            # B−

# Battery
J3[1] += vbatt          # +
J3[2] += gnd            # −

# XIAO LEFT row (J4): D0/D1/D2 → soil sensors, D3 → battery sense, D6 → DHT11
J4[1] += soil_1         # D0/GPIO2
J4[2] += soil_2         # D1/GPIO3
J4[3] += soil_3         # D2/GPIO4
J4[4] += vbat_sense     # D3/GPIO5
# J4[5] D4/GPIO6 — NC
# J4[6] D5/GPIO7 — NC
J4[7] += dht_data       # D6/GPIO21

# XIAO RIGHT row (J5)
# J5[1] 5V — NC (XIAO regulator handles power)
J5[2] += gnd            # GND
J5[3] += v3v3           # 3V3 (sensor supply)
# J5[4] D10 — NC
# J5[5] D9 — NC
J5[6] += soil_pwr       # D8/GPIO8 → MOSFET gate
# J5[7] D7 — NC

# DHT11
J6[1] += v3v3           # VCC
J6[2] += dht_data       # DATA
J6[3] += gnd            # GND

# Soil sensors (VCC always on, GND switched via MOSFET)
J7[1] += v3v3           # Soil 1 VCC
J7[2] += soil_1         # Soil 1 AOUT
J7[3] += swgnd          # Soil 1 GND
J8[1] += v3v3
J8[2] += soil_2
J8[3] += swgnd
J9[1] += v3v3
J9[2] += soil_3
J9[3] += swgnd

# MOSFET — low-side switching: drain → SWGND, source → GND, gate via R1 → SOIL_PWR
gate = Net("MOSFET_GATE")
soil_pwr += R1[1]
R1[2] += gate
gate += Q1[2]           # gate
Q1[1] += swgnd          # drain → switched ground rail
Q1[3] += gnd            # source
gate += R2[1]           # 10kΩ pull-down on gate
R2[2] += gnd

# Battery voltage divider
vbatt += R3[1]
R3[2] += vbat_sense
vbat_sense += R4[1]
R4[2] += gnd

# Wake button
J10[1] += rst           # RST → goes externally to XIAO RST pad
J10[2] += gnd
SW1[1] += rst
SW1[2] += gnd

# ============================================================
# Sanity check + generate output
# ============================================================
ERC()
generate_netlist(file_="plant-monitor.net")
print("Netlist generated: plant-monitor.net")
print("Import this into KiCad PCB Editor: File → Import → Netlist")
