import sys, os, json, math
sys.path.insert(0, os.getcwd())

XC = 3500.0
YC = -3500.0

# 1. Main Board Components:
mb_positions = {}

# MCU:
mb_positions['U1'] = {'x': XC, 'y': YC, 'rot': 0}

# MCU Decoupling Caps (around U1: X in [3067, 3933], Y in [-3933, -3067]):
# North edge (Y = -2980):
north_caps = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8']
for i, c in enumerate(north_caps):
    mb_positions[c] = {'x': 3150.0 + i * 100.0, 'y': -2980.0, 'rot': 90}

# South edge (Y = -4020):
south_caps = ['C9', 'C10', 'C14', 'C21', 'C22', 'C23', 'C24', 'C29']
for i, c in enumerate(south_caps):
    mb_positions[c] = {'x': 3150.0 + i * 100.0, 'y': -4020.0, 'rot': 90}

# West edge (X = 2980):
west_caps = ['C30', 'C31', 'C32', 'C33', 'C34', 'C35', 'C36', 'C37']
for i, c in enumerate(west_caps):
    mb_positions[c] = {'x': 2980.0, 'y': -3850.0 + i * 100.0, 'rot': 0}

# East edge (X = 4020):
east_caps = ['C38', 'C39', 'C40', 'C47', 'C48', 'C49', 'C54']
for i, c in enumerate(east_caps):
    mb_positions[c] = {'x': 4020.0, 'y': -3800.0 + i * 100.0, 'rot': 0}

# USB Subsystem:
mb_positions['J1'] = {'x': XC, 'y': -2020.0, 'rot': 180}
mb_positions['D1'] = {'x': XC, 'y': -2250.0, 'rot': 0}
mb_positions['U2'] = {'x': XC, 'y': -2650.0, 'rot': 0}

mb_positions['RCC1']   = {'x': XC - 60.0, 'y': -2150.0, 'rot': 0}
mb_positions['RCC2']   = {'x': XC + 60.0, 'y': -2150.0, 'rot': 0}
mb_positions['F1']     = {'x': XC - 120.0, 'y': -2090.0, 'rot': 0}
mb_positions['RVBUS1'] = {'x': XC - 120.0, 'y': -2230.0, 'rot': 0}
mb_positions['RVBUS2'] = {'x': XC - 120.0, 'y': -2300.0, 'rot': 0}
mb_positions['RVBUS3'] = {'x': XC - 120.0, 'y': -2370.0, 'rot': 0}
mb_positions['CVBUS1'] = {'x': XC - 120.0, 'y': -2440.0, 'rot': 0}

mb_positions['RSH0']   = {'x': XC + 120.0, 'y': -2230.0, 'rot': 0}
mb_positions['RSH1']   = {'x': XC + 120.0, 'y': -2300.0, 'rot': 0}
mb_positions['CSH1']   = {'x': XC + 120.0, 'y': -2370.0, 'rot': 0}
mb_positions['CHSE1']  = {'x': XC + 120.0, 'y': -2440.0, 'rot': 0}
mb_positions['CHSE2']  = {'x': XC + 120.0, 'y': -2510.0, 'rot': 0}

mb_positions['C25'] = {'x': XC - 100.0, 'y': -2590.0, 'rot': 0}
mb_positions['C26'] = {'x': XC - 100.0, 'y': -2710.0, 'rot': 0}
mb_positions['C27'] = {'x': XC + 100.0, 'y': -2590.0, 'rot': 0}
mb_positions['C28'] = {'x': XC + 100.0, 'y': -2710.0, 'rot': 0}

# Connectors:
mb_positions['J_MB1'] = {'x': 4605.0, 'y': -4965.0, 'rot': 0}
mb_positions['J_MB2'] = {'x': 4965.0, 'y': -2395.0, 'rot': 90}
mb_positions['J_MB4'] = {'x': 2395.0, 'y': -2030.0, 'rot': 0}
mb_positions['J_MB3'] = {'x': 2030.0, 'y': -4605.0, 'rot': 90}

# Sector Resistors:
mb_positions['R8']  = {'x': 4540.0, 'y': -4720.0, 'rot': 0}
mb_positions['R9']  = {'x': 4620.0, 'y': -4720.0, 'rot': 0}
mb_positions['R16'] = {'x': 4540.0, 'y': -4780.0, 'rot': 0}
mb_positions['R17'] = {'x': 4620.0, 'y': -4780.0, 'rot': 0}
mb_positions['R24'] = {'x': 4540.0, 'y': -4840.0, 'rot': 0}
mb_positions['R25'] = {'x': 4620.0, 'y': -4840.0, 'rot': 0}
mb_positions['R32'] = {'x': 4540.0, 'y': -4900.0, 'rot': 0}
mb_positions['R33'] = {'x': 4620.0, 'y': -4900.0, 'rot': 0}

mb_positions['R10'] = {'x': 4720.0, 'y': -2460.0, 'rot': 90}
mb_positions['R11'] = {'x': 4720.0, 'y': -2380.0, 'rot': 90}
mb_positions['R18'] = {'x': 4780.0, 'y': -2460.0, 'rot': 90}
mb_positions['R19'] = {'x': 4780.0, 'y': -2380.0, 'rot': 90}
mb_positions['R26'] = {'x': 4840.0, 'y': -2460.0, 'rot': 90}
mb_positions['R27'] = {'x': 4840.0, 'y': -2380.0, 'rot': 90}
mb_positions['R34'] = {'x': 4900.0, 'y': -2460.0, 'rot': 90}
mb_positions['R35'] = {'x': 4900.0, 'y': -2380.0, 'rot': 90}

mb_positions['R14'] = {'x': 2460.0, 'y': -2275.0, 'rot': 0}
mb_positions['R15'] = {'x': 2380.0, 'y': -2275.0, 'rot': 0}
mb_positions['R22'] = {'x': 2460.0, 'y': -2215.0, 'rot': 0}
mb_positions['R23'] = {'x': 2380.0, 'y': -2215.0, 'rot': 0}
mb_positions['R30'] = {'x': 2460.0, 'y': -2155.0, 'rot': 0}
mb_positions['R31'] = {'x': 2380.0, 'y': -2155.0, 'rot': 0}
mb_positions['R38'] = {'x': 2460.0, 'y': -2095.0, 'rot': 0}
mb_positions['R39'] = {'x': 2380.0, 'y': -2095.0, 'rot': 0}

mb_positions['R12'] = {'x': 2275.0, 'y': -4540.0, 'rot': 90}
mb_positions['R13'] = {'x': 2275.0, 'y': -4620.0, 'rot': 90}
mb_positions['R20'] = {'x': 2215.0, 'y': -4540.0, 'rot': 90}
mb_positions['R21'] = {'x': 2215.0, 'y': -4620.0, 'rot': 90}
mb_positions['R28'] = {'x': 2155.0, 'y': -4540.0, 'rot': 90}
mb_positions['R29'] = {'x': 2155.0, 'y': -4620.0, 'rot': 90}
mb_positions['R36'] = {'x': 2095.0, 'y': -4540.0, 'rot': 90}
mb_positions['R37'] = {'x': 2095.0, 'y': -4620.0, 'rot': 90}

# Buffer ICs:
mb_positions['U11'] = {'x': 4250.0, 'y': -3800.0, 'rot': 0}
mb_positions['C50'] = {'x': 4250.0, 'y': -3900.0, 'rot': 0}
mb_positions['U13'] = {'x': 4250.0, 'y': -3550.0, 'rot': 0}
mb_positions['C52'] = {'x': 4250.0, 'y': -3450.0, 'rot': 0}

mb_positions['U12'] = {'x': 2750.0, 'y': -3200.0, 'rot': 0}
mb_positions['C51'] = {'x': 2750.0, 'y': -3100.0, 'rot': 0}
mb_positions['U14'] = {'x': 2750.0, 'y': -3450.0, 'rot': 0}
mb_positions['C53'] = {'x': 2750.0, 'y': -3550.0, 'rot': 0}

# Power Subsystem (SW quadrant):
mb_positions['J2']  = {'x': 2150.0, 'y': -3200.0, 'rot': 0}
mb_positions['D2']  = {'x': 2150.0, 'y': -3320.0, 'rot': 0}

mb_positions['U16'] = {'x': 2450.0, 'y': -3250.0, 'rot': 0}
mb_positions['L1']  = {'x': 2600.0, 'y': -3250.0, 'rot': 0}
mb_positions['R1']  = {'x': 2450.0, 'y': -3320.0, 'rot': 0}
for i, c in enumerate(['C1', 'C2', 'C3', 'C4', 'C5']):
    mb_positions[c] = {'x': 2350.0 + i * 65.0, 'y': -3170.0, 'rot': 0}

mb_positions['U17'] = {'x': 2450.0, 'y': -3750.0, 'rot': 0}
mb_positions['L2']  = {'x': 2600.0, 'y': -3750.0, 'rot': 0}
mb_positions['R2']  = {'x': 2450.0, 'y': -3820.0, 'rot': 0}
for i, c in enumerate(['C8', 'C9', 'C11', 'C12', 'C13']):
    mb_positions[c] = {'x': 2350.0 + i * 65.0, 'y': -3670.0, 'rot': 0}

mb_positions['U18'] = {'x': 2450.0, 'y': -4250.0, 'rot': 0}
mb_positions['L3']  = {'x': 2600.0, 'y': -4250.0, 'rot': 0}
mb_positions['R3']  = {'x': 2450.0, 'y': -4320.0, 'rot': 0}
for i, c in enumerate(['C15', 'C16', 'C17', 'C18', 'C19', 'C20']):
    mb_positions[c] = {'x': 2350.0 + i * 60.0, 'y': -4170.0, 'rot': 0}

mb_positions['L4']  = {'x': 2450.0, 'y': -4400.0, 'rot': 0}

# Crystals and Debug:
mb_positions['Y1']  = {'x': 3050.0, 'y': -3650.0, 'rot': 0}
mb_positions['C41'] = {'x': 3050.0, 'y': -3730.0, 'rot': 0}
mb_positions['C42'] = {'x': 3050.0, 'y': -3800.0, 'rot': 0}

mb_positions['X2']  = {'x': 3950.0, 'y': -2650.0, 'rot': 0}
mb_positions['R4']  = {'x': 3950.0, 'y': -2560.0, 'rot': 0}
mb_positions['R5']  = {'x': 3950.0, 'y': -2500.0, 'rot': 0}
mb_positions['C43'] = {'x': 3950.0, 'y': -2730.0, 'rot': 0}

mb_positions['J3']      = {'x': XC, 'y': -4600.0, 'rot': 0}
mb_positions['SW_BOOT'] = {'x': XC + 300.0, 'y': -4600.0, 'rot': 0}
mb_positions['R7']      = {'x': XC + 300.0, 'y': -4680.0, 'rot': 0}
mb_positions['C45']     = {'x': XC + 300.0, 'y': -4740.0, 'rot': 0}

mb_positions['SW_NRST'] = {'x': XC - 300.0, 'y': -4600.0, 'rot': 0}
mb_positions['R6']      = {'x': XC - 300.0, 'y': -4680.0, 'rot': 0}
mb_positions['C44']     = {'x': XC - 300.0, 'y': -4740.0, 'rot': 0}

mb_positions['C46']     = {'x': XC, 'y': -4700.0, 'rot': 0}
mb_positions['C55']     = {'x': XC - 150.0, 'y': -4700.0, 'rot': 0}

for i, tp in enumerate(['TP1', 'TP2', 'TP3', 'TP4', 'TP5']):
    mb_positions[tp] = {'x': 3400.0 + i * 50.0, 'y': -4800.0, 'rot': 0}

print(f"Total Main Board positions planned: {len(mb_positions)} (target: 137)")

# 2. Sub 1 Components:
sub1_positions = {
    'J_SUB1': {'x': 4605.28, 'y': -5464.72, 'rot': 0},
    'U3':     {'x': 2850.0,  'y': -6000.0,  'rot': 180},
    'U4':     {'x': 4150.0,  'y': -6000.0,  'rot': 180},
    'L5':     {'x': 3400.0,  'y': -6130.0,  'rot': 0},
    'L6':     {'x': 3600.0,  'y': -6130.0,  'rot': 0},
    'R40':    {'x': 3450.0,  'y': -5980.0,  'rot': 0},
    'R41':    {'x': 3450.0,  'y': -5860.0,  'rot': 0},
    'R42':    {'x': 3550.0,  'y': -5980.0,  'rot': 0},
    'R43':    {'x': 3550.0,  'y': -5860.0,  'rot': 0},
    'C56':    {'x': 3350.0,  'y': -5980.0,  'rot': 0},
    'C57':    {'x': 3350.0,  'y': -5860.0,  'rot': 0},
    'C58':    {'x': 3350.0,  'y': -5740.0,  'rot': 0},
    'C59':    {'x': 3350.0,  'y': -5620.0,  'rot': 0},
    'C60':    {'x': 3650.0,  'y': -5980.0,  'rot': 0},
    'C61':    {'x': 3650.0,  'y': -5860.0,  'rot': 0},
    'C62':    {'x': 3650.0,  'y': -5740.0,  'rot': 0},
    'C63':    {'x': 3650.0,  'y': -5620.0,  'rot': 0},
    'H1':     {'x': 3050.0,  'y': -5495.0,  'rot': 0},
    'H2':     {'x': 3950.0,  'y': -5495.0,  'rot': 0},
    'SW1':    {'x': 2350.0,  'y': -6180.0,  'rot': 0},
    'SW2':    {'x': 2350.0,  'y': -5880.0,  'rot': 0},
    'SW3':    {'x': 4650.0,  'y': -6180.0,  'rot': 0},
    'SW4':    {'x': 4650.0,  'y': -5880.0,  'rot': 0},
}
print(f"Total Sub 1 positions: {len(sub1_positions)} (target: 23)")

# Component maps from Sub 1 to Sub 2, 3, 4:
s_maps = {
    2: {
        'U3': 'U6', 'U4': 'U5', 'J_SUB1': 'J_SUB2', 'H1': 'H4', 'H2': 'H3',
        'SW1': 'SW8', 'SW2': 'SW7', 'SW3': 'SW6', 'SW4': 'SW5',
        'L5': 'L8', 'L6': 'L7', 'R40': 'R46', 'R41': 'R47', 'R42': 'R44', 'R43': 'R45',
        'C56': 'C70', 'C57': 'C71', 'C58': 'C68', 'C59': 'C69',
        'C60': 'C66', 'C61': 'C67', 'C62': 'C64', 'C63': 'C65'
    },
    4: {
        'U3': 'U10', 'U4': 'U9', 'J_SUB1': 'J_SUB4', 'H1': 'H8', 'H2': 'H7',
        'SW1': 'SW16', 'SW2': 'SW15', 'SW3': 'SW14', 'SW4': 'SW13',
        'L5': 'L12', 'L6': 'L11', 'R40': 'R54', 'R41': 'R55', 'R42': 'R52', 'R43': 'R53',
        'C56': 'C86', 'C57': 'C87', 'C58': 'C84', 'C59': 'C85',
        'C60': 'C82', 'C61': 'C83', 'C62': 'C80', 'C63': 'C81'
    },
    3: {
        'U3': 'U8', 'U4': 'U7', 'J_SUB1': 'J_SUB3', 'H1': 'H6', 'H2': 'H5',
        'SW1': 'SW12', 'SW2': 'SW11', 'SW3': 'SW10', 'SW4': 'SW9',
        'L5': 'L10', 'L6': 'L9', 'R40': 'R50', 'R41': 'R51', 'R42': 'R48', 'R43': 'R49',
        'C56': 'C78', 'C57': 'C79', 'C58': 'C76', 'C59': 'C77',
        'C60': 'C74', 'C61': 'C75', 'C62': 'C72', 'C63': 'C73'
    }
}

# Rotations:
# Sub 2: +90 deg CCW: x2 = -y1, y2 = x1 - 7000
# Sub 4: 180 deg: x4 = 7000 - x1, y4 = -7000 - y1
# Sub 3: 270 deg (90 CW): x3 = y1 + 7000, y3 = -x1

all_sub_positions = dict(sub1_positions)
for c1, c2 in s_maps[2].items():
    p1 = sub1_positions[c1]
    all_sub_positions[c2] = {
        'x': round(-p1['y'], 2),
        'y': round(p1['x'] - 7000.0, 2),
        'rot': (p1['rot'] + 90) % 360
    }

for c1, c4 in s_maps[4].items():
    p1 = sub1_positions[c1]
    all_sub_positions[c4] = {
        'x': round(7000.0 - p1['x'], 2),
        'y': round(-7000.0 - p1['y'], 2),
        'rot': (p1['rot'] + 180) % 360
    }

for c1, c3 in s_maps[3].items():
    p1 = sub1_positions[c1]
    all_sub_positions[c3] = {
        'x': round(p1['y'] + 7000.0, 2),
        'y': round(-p1['x'], 2),
        'rot': (p1['rot'] + 270) % 360
    }

print(f"Total Sub-board positions planned: {len(all_sub_positions)} (target: 92)")

# Combined:
full_layout = dict(mb_positions)
full_layout.update(all_sub_positions)
print(f"Total Combined components in full layout: {len(full_layout)} (target: 229)")

with open('tools/full_symmetric_layout.json', 'w') as f:
    json.dump(full_layout, f, indent=2)
print("Saved complete layout plan to tools/full_symmetric_layout.json")
