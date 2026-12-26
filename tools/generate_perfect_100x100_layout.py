import json

# Center of Main Board
XC, YC = 3500.0, -3500.0

layout = {}

# 1. Central MCU (U1 LQFP-144)
layout["U1"] = {"x": XC, "y": YC, "rot": 0, "layer": 1}

# 2. 4-Way Cardinal B2B Connectors at exact radius R = 1850 mil
R_CONN = 1850.0
layout["J_MB4"] = {"x": XC, "y": YC + R_CONN, "rot": 0, "layer": 1}     # North (0 deg)
layout["J_MB2"] = {"x": XC + R_CONN, "y": YC, "rot": 90, "layer": 1}    # East (90 deg)
layout["J_MB1"] = {"x": XC, "y": YC - R_CONN, "rot": 180, "layer": 1}   # South (180 deg)
layout["J_MB3"] = {"x": XC - R_CONN, "y": YC, "rot": 270, "layer": 1}   # West (270 deg)

# 3. 4 Buffers (U11..U14) and 32 Matching Resistors (R8..R39)
# Buffer at R = 850 mil, Resistors bank at R = 1400 mil
# Generous pitch: 105 mil in X, 120 mil in Y
R_BUF = 850.0
R_RES = 1380.0

# North ray: U14 and R32..R39
layout["U14"] = {"x": XC, "y": YC + R_BUF, "rot": 0, "layer": 1}
res_n = ["R32", "R33", "R34", "R35", "R36", "R37", "R38", "R39"]
for idx, rname in enumerate(res_n):
    col = (idx % 4) - 1.5
    row = idx // 4
    layout[rname] = {"x": XC + col * 105.0, "y": YC + R_RES + row * 120.0, "rot": 90, "layer": 1}

# East ray: U12 and R16..R23
layout["U12"] = {"x": XC + R_BUF, "y": YC, "rot": 90, "layer": 1}
res_e = ["R16", "R17", "R18", "R19", "R20", "R21", "R22", "R23"]
for idx, rname in enumerate(res_e):
    col = (idx % 4) - 1.5
    row = idx // 4
    layout[rname] = {"x": XC + R_RES + row * 120.0, "y": YC + col * 105.0, "rot": 0, "layer": 1}

# South ray: U11 and R8..R15
layout["U11"] = {"x": XC, "y": YC - R_BUF, "rot": 0, "layer": 1}
res_s = ["R8", "R9", "R10", "R11", "R12", "R13", "R14", "R15"]
for idx, rname in enumerate(res_s):
    col = (idx % 4) - 1.5
    row = idx // 4
    layout[rname] = {"x": XC + col * 105.0, "y": YC - R_RES - row * 120.0, "rot": 90, "layer": 1}

# West ray: U13 and R24..R31
layout["U13"] = {"x": XC - R_BUF, "y": YC, "rot": 90, "layer": 1}
res_w = ["R24", "R25", "R26", "R27", "R28", "R29", "R30", "R31"]
for idx, rname in enumerate(res_w):
    col = (idx % 4) - 1.5
    row = idx // 4
    layout[rname] = {"x": XC - R_RES - row * 120.0, "y": YC + col * 105.0, "rot": 0, "layer": 1}

# 4. Decoupling capacitors for U1 LQFP-144 (placed with 105 mil pitch)
north_caps = ["C10", "C14", "C21", "C22", "C23", "C24"]
for idx, cname in enumerate(north_caps):
    offset_x = (idx - 2.5) * 105.0
    layout[cname] = {"x": XC + offset_x, "y": YC + 580.0, "rot": 90, "layer": 1}

south_caps = ["C31", "C25", "C26", "C27", "C28", "C29"]
for idx, cname in enumerate(south_caps):
    offset_x = (idx - 2.5) * 105.0
    layout[cname] = {"x": XC + offset_x, "y": YC - 580.0, "rot": 90, "layer": 1}

west_caps = ["C1", "C2", "C3", "C4", "C5", "C6"]
for idx, cname in enumerate(west_caps):
    offset_y = (idx - 2.5) * 125.0
    layout[cname] = {"x": XC - 580.0, "y": YC + offset_y, "rot": 0, "layer": 1}

east_caps = ["C7", "C8", "C9", "C11", "C12", "C13"]
for idx, cname in enumerate(east_caps):
    offset_y = (idx - 2.5) * 105.0
    layout[cname] = {"x": XC + 580.0, "y": YC + offset_y, "rot": 0, "layer": 1}

# Corner / core caps for U1 (shifted outwards so bounding boxes are 100% disjoint)
layout["C15"] = {"x": XC - 540.0, "y": YC + 540.0, "rot": 45, "layer": 1}
layout["C16"] = {"x": XC + 540.0, "y": YC + 540.0, "rot": 45, "layer": 1}
layout["C17"] = {"x": XC - 540.0, "y": YC - 540.0, "rot": 45, "layer": 1}
layout["C18"] = {"x": XC + 540.0, "y": YC - 540.0, "rot": 45, "layer": 1}
layout["C19"] = {"x": XC - 360.0, "y": YC - 700.0, "rot": 90, "layer": 1}
layout["C20"] = {"x": XC + 360.0, "y": YC - 700.0, "rot": 90, "layer": 1}
layout["C30"] = {"x": XC + 360.0, "y": YC + 700.0, "rot": 90, "layer": 1}

# 5. Crystals
layout["Y1"] = {"x": XC - 820.0, "y": YC - 300.0, "rot": 0, "layer": 1}
layout["CHSE1"] = {"x": XC - 890.0, "y": YC - 420.0, "rot": 90, "layer": 1}
layout["CHSE2"] = {"x": XC - 750.0, "y": YC - 420.0, "rot": 90, "layer": 1}

# 6. NW Corner: USB High Speed Subsystem (Spacious 250 mil separation)
layout["J1"] = {"x": 1850.0, "y": -1850.0, "rot": 135, "layer": 1}
layout["D1"] = {"x": 2200.0, "y": -2050.0, "rot": 90, "layer": 1}
layout["CVBUS1"] = {"x": 1700.0, "y": -2100.0, "rot": 0, "layer": 1}
layout["RVBUS1"] = {"x": 1700.0, "y": -2220.0, "rot": 0, "layer": 1}
layout["RVBUS2"] = {"x": 1700.0, "y": -2340.0, "rot": 0, "layer": 1}
layout["RVBUS3"] = {"x": 1700.0, "y": -2460.0, "rot": 0, "layer": 1}
layout["RCC1"] = {"x": 2150.0, "y": -1700.0, "rot": 0, "layer": 1}
layout["RCC2"] = {"x": 2280.0, "y": -1700.0, "rot": 0, "layer": 1}
layout["U2"] = {"x": 2550.0, "y": -2500.0, "rot": 0, "layer": 1}  # USB3300 ULPI PHY
layout["X2"] = {"x": 2200.0, "y": -2650.0, "rot": 0, "layer": 1}
layout["C32"] = {"x": 2400.0, "y": -2320.0, "rot": 90, "layer": 1}
layout["C33"] = {"x": 2520.0, "y": -2320.0, "rot": 90, "layer": 1}
layout["C34"] = {"x": 2640.0, "y": -2320.0, "rot": 90, "layer": 1}
layout["C35"] = {"x": 2760.0, "y": -2320.0, "rot": 90, "layer": 1}
layout["C36"] = {"x": 2400.0, "y": -2680.0, "rot": 90, "layer": 1}
layout["C37"] = {"x": 2520.0, "y": -2680.0, "rot": 90, "layer": 1}
layout["C38"] = {"x": 2640.0, "y": -2680.0, "rot": 90, "layer": 1}
layout["C39"] = {"x": 2760.0, "y": -2680.0, "rot": 90, "layer": 1}
layout["R6"] = {"x": 2350.0, "y": -2500.0, "rot": 0, "layer": 1}
layout["R7"] = {"x": 2750.0, "y": -2500.0, "rot": 0, "layer": 1}

# 7. NE Corner: Power Supply Subsystem (+3V3_DIG) (Spacious 280 mil separation)
layout["J2"] = {"x": 5100.0, "y": -1900.0, "rot": 0, "layer": 1}
layout["D2"] = {"x": 4820.0, "y": -1900.0, "rot": 0, "layer": 1}
layout["F1"] = {"x": 4540.0, "y": -1900.0, "rot": 0, "layer": 1}
layout["U16"] = {"x": 4450.0, "y": -2300.0, "rot": 0, "layer": 1}
layout["L1"] = {"x": 4750.0, "y": -2300.0, "rot": 0, "layer": 1}
layout["C40"] = {"x": 4250.0, "y": -2200.0, "rot": 90, "layer": 1}
layout["C41"] = {"x": 4250.0, "y": -2320.0, "rot": 90, "layer": 1}
layout["C42"] = {"x": 4950.0, "y": -2200.0, "rot": 90, "layer": 1}
layout["C43"] = {"x": 4950.0, "y": -2320.0, "rot": 90, "layer": 1}
layout["R1"] = {"x": 4450.0, "y": -2500.0, "rot": 0, "layer": 1}
layout["R2"] = {"x": 4580.0, "y": -2500.0, "rot": 0, "layer": 1}

# 8. SW Corner: Power Supply Subsystem (+3V3_BT_A)
layout["U17"] = {"x": 2450.0, "y": -4600.0, "rot": 0, "layer": 1}
layout["L2"] = {"x": 2750.0, "y": -4600.0, "rot": 0, "layer": 1}
layout["C44"] = {"x": 2250.0, "y": -4500.0, "rot": 90, "layer": 1}
layout["C45"] = {"x": 2250.0, "y": -4620.0, "rot": 90, "layer": 1}
layout["C46"] = {"x": 2950.0, "y": -4500.0, "rot": 90, "layer": 1}
layout["C47"] = {"x": 2950.0, "y": -4620.0, "rot": 90, "layer": 1}
layout["R3"] = {"x": 2450.0, "y": -4800.0, "rot": 0, "layer": 1}
layout["R4"] = {"x": 2580.0, "y": -4800.0, "rot": 0, "layer": 1}

# 9. SE Corner: Power Supply Subsystem (+3V3_BT_B) & Debug
layout["U18"] = {"x": 4450.0, "y": -4600.0, "rot": 0, "layer": 1}
layout["L3"] = {"x": 4750.0, "y": -4600.0, "rot": 0, "layer": 1}
layout["C48"] = {"x": 4250.0, "y": -4500.0, "rot": 90, "layer": 1}
layout["C49"] = {"x": 4250.0, "y": -4620.0, "rot": 90, "layer": 1}
layout["C50"] = {"x": 4950.0, "y": -4500.0, "rot": 90, "layer": 1}
layout["C51"] = {"x": 4950.0, "y": -4620.0, "rot": 90, "layer": 1}
layout["R5"] = {"x": 4450.0, "y": -4800.0, "rot": 0, "layer": 1}

# Debug & Reset / Boot
layout["J3"] = {"x": 5000.0, "y": -4900.0, "rot": 90, "layer": 1}
layout["SW_BOOT"] = {"x": 4650.0, "y": -5000.0, "rot": 0, "layer": 1}
layout["SW_NRST"] = {"x": 4400.0, "y": -5000.0, "rot": 0, "layer": 1}

# Remaining filter / bulk caps and inductors (in North corridor at X=3000, Y=-2200)
layout["L4"] = {"x": 3000.0, "y": -2200.0, "rot": 0, "layer": 1}
layout["C52"] = {"x": 2880.0, "y": -2200.0, "rot": 90, "layer": 1}
layout["C53"] = {"x": 2880.0, "y": -2080.0, "rot": 90, "layer": 1}
layout["C54"] = {"x": 2760.0, "y": -2200.0, "rot": 90, "layer": 1}
layout["C55"] = {"x": 2760.0, "y": -2080.0, "rot": 90, "layer": 1}
layout["CSH1"] = {"x": 2300.0, "y": -1750.0, "rot": 0, "layer": 1}
layout["RSH0"] = {"x": 2420.0, "y": -1750.0, "rot": 0, "layer": 1}
layout["RSH1"] = {"x": 2540.0, "y": -1750.0, "rot": 0, "layer": 1}

# Test points TP1..TP5 (spaced cleanly in SE corridor)
for i, tp in enumerate(["TP1", "TP2", "TP3", "TP4", "TP5"]):
    layout[tp] = {"x": 5200.0, "y": -4200.0 - i * 100.0, "rot": 0, "layer": 1}

with open('tools/mb_symmetric_100x100_layout.json', 'w') as f:
    json.dump(layout, f, indent=2)

print(f"Total Main Board components defined: {len(layout)}")
