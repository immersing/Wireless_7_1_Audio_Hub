import sys, os, json, math

with open('tools/inspect_footprint_boxes.py') as f:
    pass

XC = 3500.0
YC = -3500.0

layout = {}

# 1. MCU U1 (Center):
layout['U1'] = {'x': XC, 'y': YC, 'rot': 0}

# 2. MCU Decoupling Capacitors (clearing U1's 850x850 pad span: X in [3075, 3925], Y in [-3925, -3075]):
# North edge: Y = -2880 (195 mil above U1 pads)
north_caps = ['C10', 'C14', 'C21', 'C22', 'C23', 'C24', 'C29', 'C30']
for i, c in enumerate(north_caps):
    layout[c] = {'x': 3150.0 + i * 100.0, 'y': -2880.0, 'rot': 90}

# South edge: Y = -4120 (195 mil below U1 pads)
south_caps = ['C31', 'C32', 'C33', 'C34', 'C35', 'C36', 'C37', 'C38']
for i, c in enumerate(south_caps):
    layout[c] = {'x': 3150.0 + i * 100.0, 'y': -4120.0, 'rot': 90}

# West edge: X = 2880 (195 mil left of U1 pads)
west_caps = ['C39', 'C40', 'C47', 'C48', 'C49', 'C54', 'C55']
for i, c in enumerate(west_caps):
    layout[c] = {'x': 2880.0, 'y': -3800.0 + i * 100.0, 'rot': 0}

# East edge: X = 4120 (195 mil right of U1 pads)
east_caps = ['C6', 'C7']
for i, c in enumerate(east_caps):
    layout[c] = {'x': 4120.0, 'y': -3600.0 + i * 120.0, 'rot': 0}

# 3. Crystal Y1 (HSE):
# Pins 23/24 of U1 are at bottom-left (around X=3150, Y=-4125):
layout['Y1']  = {'x': 2750.0, 'y': -4000.0, 'rot': 0}
layout['C41'] = {'x': 2630.0, 'y': -3950.0, 'rot': 0}
layout['C42'] = {'x': 2630.0, 'y': -4050.0, 'rot': 0}

# 4. USB Subsystem (North centerline):
# J1 at (3500, -2020), span X in [3330, 3670], Y in [-2117, -1922]
layout['J1'] = {'x': XC, 'y': -2020.0, 'rot': 180}
# Outside J1 X span:
layout['F1']   = {'x': 3150.0, 'y': -2050.0, 'rot': 0}
layout['RCC1'] = {'x': 3150.0, 'y': -2150.0, 'rot': 0}
layout['RCC2'] = {'x': 3850.0, 'y': -2150.0, 'rot': 0}

# ESD D1:
layout['D1'] = {'x': XC, 'y': -2300.0, 'rot': 0}

# VBUS / Shield passives:
layout['RVBUS1'] = {'x': 3250.0, 'y': -2280.0, 'rot': 0}
layout['RVBUS2'] = {'x': 3250.0, 'y': -2360.0, 'rot': 0}
layout['RVBUS3'] = {'x': 3250.0, 'y': -2440.0, 'rot': 0}
layout['CVBUS1'] = {'x': 3250.0, 'y': -2520.0, 'rot': 0}

layout['RSH0']   = {'x': 3750.0, 'y': -2280.0, 'rot': 0}
layout['RSH1']   = {'x': 3750.0, 'y': -2360.0, 'rot': 0}
layout['CSH1']   = {'x': 3750.0, 'y': -2440.0, 'rot': 0}
layout['CHSE1']  = {'x': 3750.0, 'y': -2520.0, 'rot': 0}
layout['CHSE2']  = {'x': 3750.0, 'y': -2600.0, 'rot': 0}

# USB PHY U2: span X in [3405, 3595], Y in [-2745, -2555]
layout['U2'] = {'x': XC, 'y': -2650.0, 'rot': 0}
# PHY decoupling caps placed with 120 mil margin:
layout['C25'] = {'x': 3280.0, 'y': -2680.0, 'rot': 0}
layout['C26'] = {'x': 3280.0, 'y': -2760.0, 'rot': 0}
layout['C27'] = {'x': 3720.0, 'y': -2680.0, 'rot': 0}
layout['C28'] = {'x': 3720.0, 'y': -2760.0, 'rot': 0}

# Oscillator X2 for PHY:
layout['X2']  = {'x': 3950.0, 'y': -2650.0, 'rot': 0}
layout['R4']  = {'x': 3950.0, 'y': -2530.0, 'rot': 0}
layout['R5']  = {'x': 3950.0, 'y': -2450.0, 'rot': 0}
layout['C43'] = {'x': 3950.0, 'y': -2750.0, 'rot': 0}

# 5. Connectors:
layout['J_MB1'] = {'x': 4605.0, 'y': -4965.0, 'rot': 0}
layout['J_MB2'] = {'x': 4965.0, 'y': -2395.0, 'rot': 90}
layout['J_MB4'] = {'x': 2395.0, 'y': -2030.0, 'rot': 0}
layout['J_MB3'] = {'x': 2030.0, 'y': -4605.0, 'rot': 90}

# 6. Sector Resistors (with >= 110 mil column spacing and >= 70 mil row spacing):
# Sector 1 (South):
layout['R8']  = {'x': 4550.0, 'y': -4550.0, 'rot': 0}
layout['R9']  = {'x': 4660.0, 'y': -4550.0, 'rot': 0}
layout['R16'] = {'x': 4550.0, 'y': -4620.0, 'rot': 0}
layout['R17'] = {'x': 4660.0, 'y': -4620.0, 'rot': 0}
layout['R24'] = {'x': 4550.0, 'y': -4690.0, 'rot': 0}
layout['R25'] = {'x': 4660.0, 'y': -4690.0, 'rot': 0}
layout['R32'] = {'x': 4550.0, 'y': -4760.0, 'rot': 0}
layout['R33'] = {'x': 4660.0, 'y': -4760.0, 'rot': 0}

# Sector 2 (East):
layout['R10'] = {'x': 4550.0, 'y': -2450.0, 'rot': 90}
layout['R11'] = {'x': 4550.0, 'y': -2340.0, 'rot': 90}
layout['R18'] = {'x': 4620.0, 'y': -2450.0, 'rot': 90}
layout['R19'] = {'x': 4620.0, 'y': -2340.0, 'rot': 90}
layout['R26'] = {'x': 4690.0, 'y': -2450.0, 'rot': 90}
layout['R27'] = {'x': 4690.0, 'y': -2340.0, 'rot': 90}
layout['R34'] = {'x': 4760.0, 'y': -2450.0, 'rot': 90}
layout['R35'] = {'x': 4760.0, 'y': -2340.0, 'rot': 90}

# Sector 4 (North):
layout['R14'] = {'x': 2450.0, 'y': -2450.0, 'rot': 0}
layout['R15'] = {'x': 2340.0, 'y': -2450.0, 'rot': 0}
layout['R22'] = {'x': 2450.0, 'y': -2380.0, 'rot': 0}
layout['R23'] = {'x': 2340.0, 'y': -2380.0, 'rot': 0}
layout['R30'] = {'x': 2450.0, 'y': -2310.0, 'rot': 0}
layout['R31'] = {'x': 2340.0, 'y': -2310.0, 'rot': 0}
layout['R38'] = {'x': 2450.0, 'y': -2240.0, 'rot': 0}
layout['R39'] = {'x': 2340.0, 'y': -2240.0, 'rot': 0}

# Sector 3 (West):
layout['R12'] = {'x': 2450.0, 'y': -4550.0, 'rot': 90}
layout['R13'] = {'x': 2450.0, 'y': -4660.0, 'rot': 90}
layout['R20'] = {'x': 2380.0, 'y': -4550.0, 'rot': 90}
layout['R21'] = {'x': 2380.0, 'y': -4660.0, 'rot': 90}
layout['R28'] = {'x': 2310.0, 'y': -4550.0, 'rot': 90}
layout['R29'] = {'x': 2310.0, 'y': -4660.0, 'rot': 90}
layout['R36'] = {'x': 2240.0, 'y': -4550.0, 'rot': 90}
layout['R37'] = {'x': 2240.0, 'y': -4660.0, 'rot': 90}

# 7. Buffer ICs U11..U14 (side-by-side with 250 mil X separation and caps offset):
layout['U11'] = {'x': 4300.0, 'y': -3700.0, 'rot': 0}
layout['C50'] = {'x': 4300.0, 'y': -3900.0, 'rot': 0}
layout['U13'] = {'x': 4600.0, 'y': -3700.0, 'rot': 0}
layout['C52'] = {'x': 4600.0, 'y': -3900.0, 'rot': 0}

layout['U12'] = {'x': 2700.0, 'y': -3300.0, 'rot': 0}
layout['C51'] = {'x': 2700.0, 'y': -3100.0, 'rot': 0}
layout['U14'] = {'x': 2400.0, 'y': -3300.0, 'rot': 0}
layout['C53'] = {'x': 2400.0, 'y': -3100.0, 'rot': 0}

# 8. Power Subsystem (SW quadrant: X in [1950, 2600], Y in [-4450, -2900]):
layout['J2']  = {'x': 2050.0, 'y': -3000.0, 'rot': 0}
layout['D2']  = {'x': 2050.0, 'y': -3150.0, 'rot': 0}

# U16 (+3V3_DIG):
layout['U16'] = {'x': 2400.0, 'y': -2950.0, 'rot': 0}
layout['L1']  = {'x': 2550.0, 'y': -2950.0, 'rot': 0}
layout['R1']  = {'x': 2400.0, 'y': -3050.0, 'rot': 0}
# C1 is bulk 201 mil long:
layout['C1']  = {'x': 2700.0, 'y': -2950.0, 'rot': 90}
layout['C2']  = {'x': 2300.0, 'y': -2850.0, 'rot': 0}
layout['C3']  = {'x': 2420.0, 'y': -2850.0, 'rot': 0}
layout['C4']  = {'x': 2540.0, 'y': -2850.0, 'rot': 0}
layout['C5']  = {'x': 2660.0, 'y': -2850.0, 'rot': 0}

# U17 (+3V3_BT_A):
layout['U17'] = {'x': 2400.0, 'y': -3650.0, 'rot': 0}
layout['L2']  = {'x': 2550.0, 'y': -3650.0, 'rot': 0}
layout['R2']  = {'x': 2400.0, 'y': -3750.0, 'rot': 0}
layout['C8']  = {'x': 2700.0, 'y': -3650.0, 'rot': 90}
layout['C9']  = {'x': 2300.0, 'y': -3550.0, 'rot': 0}
layout['C11'] = {'x': 2420.0, 'y': -3550.0, 'rot': 0}
layout['C12'] = {'x': 2540.0, 'y': -3550.0, 'rot': 0}
layout['C13'] = {'x': 2660.0, 'y': -3550.0, 'rot': 0}

# U18 (+3V3_BT_B):
layout['U18'] = {'x': 2400.0, 'y': -4250.0, 'rot': 0}
layout['L3']  = {'x': 2550.0, 'y': -4250.0, 'rot': 0}
layout['R3']  = {'x': 2400.0, 'y': -4350.0, 'rot': 0}
layout['C15'] = {'x': 2700.0, 'y': -4250.0, 'rot': 90}
layout['C16'] = {'x': 2300.0, 'y': -4150.0, 'rot': 0}
layout['C17'] = {'x': 2420.0, 'y': -4150.0, 'rot': 0}
layout['C18'] = {'x': 2540.0, 'y': -4150.0, 'rot': 0}
layout['C19'] = {'x': 2660.0, 'y': -4150.0, 'rot': 0}
layout['C20'] = {'x': 2780.0, 'y': -4150.0, 'rot': 0}
layout['L4']  = {'x': 2550.0, 'y': -4350.0, 'rot': 0}

# 9. Debug & Buttons:
layout['J3']      = {'x': XC, 'y': -4600.0, 'rot': 0}
layout['SW_BOOT'] = {'x': XC + 350.0, 'y': -4600.0, 'rot': 0}
layout['R7']      = {'x': XC + 350.0, 'y': -4720.0, 'rot': 0}
layout['C45']     = {'x': XC + 350.0, 'y': -4800.0, 'rot': 0}

layout['SW_NRST'] = {'x': XC - 350.0, 'y': -4600.0, 'rot': 0}
layout['R6']      = {'x': XC - 350.0, 'y': -4720.0, 'rot': 0}
layout['C44']     = {'x': XC - 350.0, 'y': -4800.0, 'rot': 0}

layout['C46']     = {'x': XC - 150.0, 'y': -4750.0, 'rot': 0}

# Test Points:
for i, tp in enumerate(['TP1', 'TP2', 'TP3', 'TP4', 'TP5']):
    layout[tp] = {'x': 3300.0 + i * 100.0, 'y': -4900.0, 'rot': 0}

# Sub-boards (Sub 1, 2, 3, 4) - 100% 0 errors:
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

layout.update(sub1_positions)
for c1, c2 in s_maps[2].items():
    p1 = sub1_positions[c1]
    layout[c2] = {'x': round(-p1['y'], 2), 'y': round(p1['x'] - 7000.0, 2), 'rot': (p1['rot'] + 90) % 360}

for c1, c4 in s_maps[4].items():
    p1 = sub1_positions[c1]
    layout[c4] = {'x': round(7000.0 - p1['x'], 2), 'y': round(-7000.0 - p1['y'], 2), 'rot': (p1['rot'] + 180) % 360}

for c1, c3 in s_maps[3].items():
    p1 = sub1_positions[c1]
    layout[c3] = {'x': round(p1['y'] + 7000.0, 2), 'y': round(-p1['x'], 2), 'rot': (p1['rot'] + 270) % 360}

print(f"Total layout components: {len(layout)}")
with open('tools/tuned_layout.json', 'w') as f:
    json.dump(layout, f, indent=2)
print("Saved tuned layout to tools/tuned_layout.json")
