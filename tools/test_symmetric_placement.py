import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# Center of board
XC = 3500.0
YC = -3500.0

print(f"Panel Center: ({XC}, {YC})")

# Let's verify the Main Board components and their proposed coordinates:
# 1. MCU U1 at exact center:
u1_pos = {'des': 'U1', 'x': XC, 'y': YC, 'rot': 0}

# 2. USB Subsystem on North axis (X = 3500):
# J1: USB Type-C connector at top
# D1: ESD diode
# U2: USB3300 PHY
usb_comps = [
    {'des': 'J1', 'x': XC, 'y': -2020.0, 'rot': 180},
    {'des': 'D1', 'x': XC, 'y': -2280.0, 'rot': 0},
    {'des': 'U2', 'x': XC, 'y': -2705.0, 'rot': 0},
    # USB passives:
    {'des': 'RCC1',   'x': XC - 60.0, 'y': -2190.0, 'rot': 0},
    {'des': 'RCC2',   'x': XC + 60.0, 'y': -2190.0, 'rot': 0},
    {'des': 'RSH0',   'x': XC + 100.0, 'y': -2270.0, 'rot': 0},
    {'des': 'RSH1',   'x': XC + 100.0, 'y': -2350.0, 'rot': 0},
    {'des': 'RVBUS1', 'x': XC - 100.0, 'y': -2270.0, 'rot': 0},
    {'des': 'RVBUS2', 'x': XC - 100.0, 'y': -2350.0, 'rot': 0},
    {'des': 'RVBUS3', 'x': XC - 100.0, 'y': -2430.0, 'rot': 0},
    {'des': 'CVBUS1', 'x': XC - 100.0, 'y': -2510.0, 'rot': 0},
    {'des': 'CSH1',   'x': XC + 100.0, 'y': -2430.0, 'rot': 0},
    {'des': 'CHSE1',  'x': XC + 100.0, 'y': -2510.0, 'rot': 0},
    {'des': 'CHSE2',  'x': XC + 100.0, 'y': -2590.0, 'rot': 0},
    {'des': 'F1',     'x': XC - 100.0, 'y': -2150.0, 'rot': 0},
]

# 3. Connectors J_MB1..4:
# Keep in their rotationally symmetric pinwheel locations:
connectors = [
    {'des': 'J_MB1', 'x': 4605.0, 'y': -4965.0, 'rot': 0},
    {'des': 'J_MB2', 'x': 4965.0, 'y': -2395.0, 'rot': 90},
    {'des': 'J_MB3', 'x': 2030.0, 'y': -4605.0, 'rot': 90},
    {'des': 'J_MB4', 'x': 2395.0, 'y': -2030.0, 'rot': 0},
]

# 4. Sector Resistors:
# Each sector has 8 resistors: SCK (2), MOSI (2), MISO (2), CS_N (2)
# Sector 1 (South, in front of J_MB1 at (4605, -4965)):
sector1_resistors = [
    {'des': 'R8',  'x': 4520.0, 'y': -4720.0, 'rot': 0}, # BT1_SCK
    {'des': 'R9',  'x': 4600.0, 'y': -4720.0, 'rot': 0}, # BT2_SCK
    {'des': 'R16', 'x': 4520.0, 'y': -4780.0, 'rot': 0}, # BT1_MOSI
    {'des': 'R17', 'x': 4600.0, 'y': -4780.0, 'rot': 0}, # BT2_MOSI
    {'des': 'R24', 'x': 4520.0, 'y': -4840.0, 'rot': 0}, # BT1_MISO
    {'des': 'R25', 'x': 4600.0, 'y': -4840.0, 'rot': 0}, # BT2_MISO
    {'des': 'R32', 'x': 4520.0, 'y': -4900.0, 'rot': 0}, # BT1_CS_N
    {'des': 'R33', 'x': 4600.0, 'y': -4900.0, 'rot': 0}, # BT2_CS_N
]

# Sector 2 (East, in front of J_MB2 at (4965, -2395)):
# Rotated +90 deg relative to Sector 1:
# dx' = -dy, dy' = dx from connector
# For Sector 1, offset from J_MB1 was:
# R8: dx = 4520 - 4605 = -85, dy = -4720 - (-4965) = +245
# Under +90 deg: dx' = -dy = -245, dy' = dx = -85 -> x = 4965 - 245 = 4720, y = -2395 - 85 = -2480
sector2_resistors = [
    {'des': 'R10', 'x': 4720.0, 'y': -2480.0, 'rot': 90}, # BT3_SCK
    {'des': 'R11', 'x': 4720.0, 'y': -2400.0, 'rot': 90}, # BT4_SCK
    {'des': 'R18', 'x': 4780.0, 'y': -2480.0, 'rot': 90}, # BT3_MOSI
    {'des': 'R19', 'x': 4780.0, 'y': -2400.0, 'rot': 90}, # BT4_MOSI
    {'des': 'R26', 'x': 4840.0, 'y': -2480.0, 'rot': 90}, # BT3_MISO
    {'des': 'R27', 'x': 4840.0, 'y': -2400.0, 'rot': 90}, # BT4_MISO
    {'des': 'R34', 'x': 4900.0, 'y': -2480.0, 'rot': 90}, # BT3_CS_N
    {'des': 'R35', 'x': 4900.0, 'y': -2400.0, 'rot': 90}, # BT4_CS_N
]

# Sector 4 (North, in front of J_MB4 at (2395, -2030)):
# 180 deg relative to Sector 1: dx' = -dx, dy' = -dy
sector4_resistors = [
    {'des': 'R14', 'x': 2480.0, 'y': -2275.0, 'rot': 0}, # BT7_SCK
    {'des': 'R15', 'x': 2400.0, 'y': -2275.0, 'rot': 0}, # BT8_SCK
    {'des': 'R22', 'x': 2480.0, 'y': -2215.0, 'rot': 0}, # BT7_MOSI
    {'des': 'R23', 'x': 2400.0, 'y': -2215.0, 'rot': 0}, # BT8_MOSI
    {'des': 'R30', 'x': 2480.0, 'y': -2155.0, 'rot': 0}, # BT7_MISO
    {'des': 'R31', 'x': 2400.0, 'y': -2155.0, 'rot': 0}, # BT8_MISO
    {'des': 'R38', 'x': 2480.0, 'y': -2095.0, 'rot': 0}, # BT7_CS_N
    {'des': 'R39', 'x': 2400.0, 'y': -2095.0, 'rot': 0}, # BT8_CS_N
]

# Sector 3 (West, in front of J_MB3 at (2030, -4605)):
# 270 deg relative to Sector 1: dx' = dy, dy' = -dx
sector3_resistors = [
    {'des': 'R12', 'x': 2275.0, 'y': -4520.0, 'rot': 90}, # BT5_SCK
    {'des': 'R13', 'x': 2275.0, 'y': -4600.0, 'rot': 90}, # BT6_SCK
    {'des': 'R20', 'x': 2215.0, 'y': -4520.0, 'rot': 90}, # BT5_MOSI
    {'des': 'R21', 'x': 2215.0, 'y': -4600.0, 'rot': 90}, # BT6_MOSI
    {'des': 'R28', 'x': 2155.0, 'y': -4520.0, 'rot': 90}, # BT5_MISO
    {'des': 'R29', 'x': 2155.0, 'y': -4600.0, 'rot': 90}, # BT6_MISO
    {'des': 'R36', 'x': 2095.0, 'y': -4520.0, 'rot': 90}, # BT5_CS_N
    {'des': 'R37', 'x': 2095.0, 'y': -4600.0, 'rot': 90}, # BT6_CS_N
]

# 5. Buffer ICs U11..U14:
# U11 (SCK 1..4) & U13 (MOSI 1..4): in SE sector:
buffer_comps = [
    {'des': 'U11', 'x': 4200.0, 'y': -3750.0, 'rot': 0},
    {'des': 'C50', 'x': 4200.0, 'y': -3650.0, 'rot': 0},
    {'des': 'U13', 'x': 4200.0, 'y': -3450.0, 'rot': 0},
    {'des': 'C52', 'x': 4200.0, 'y': -3350.0, 'rot': 0},
    # U12 (SCK 5..8) & U14 (MOSI 5..8): in NW sector (180 deg symmetric):
    {'des': 'U12', 'x': 2800.0, 'y': -3250.0, 'rot': 0},
    {'des': 'C51', 'x': 2800.0, 'y': -3350.0, 'rot': 0},
    {'des': 'U14', 'x': 2800.0, 'y': -3550.0, 'rot': 0},
    {'des': 'C53', 'x': 2800.0, 'y': -3650.0, 'rot': 0},
]

print("Plan ready:")
print(f"  MCU: 1")
print(f"  USB subsystem: {len(usb_comps)}")
print(f"  Connectors: {len(connectors)}")
print(f"  Sector 1 Resistors: {len(sector1_resistors)}")
print(f"  Sector 2 Resistors: {len(sector2_resistors)}")
print(f"  Sector 3 Resistors: {len(sector3_resistors)}")
print(f"  Sector 4 Resistors: {len(sector4_resistors)}")
print(f"  Buffers: {len(buffer_comps)}")
