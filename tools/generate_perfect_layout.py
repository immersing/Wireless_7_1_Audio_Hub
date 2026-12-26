import sys, os, json, math

# Load relative pad offsets to compute accurate rotated bounding boxes
with open('tools/component_footprint_pad_offsets.json') as f:
    offsets = json.load(f)

def get_box(des, x, y, rot, margin=15.0):
    info = offsets[des]
    pads = info['pads']
    rad = rot * math.pi / 180.0
    cosA = math.cos(rad)
    sinA = math.sin(rad)
    xs, ys = [], []
    for p in pads:
        px = x + p['ux'] * cosA - p['uy'] * sinA
        py = y + p['ux'] * sinA + p['uy'] * cosA
        if rot % 180 == 90:
            pw, ph = p['ph'], p['pw']
        else:
            pw, ph = p['pw'], p['ph']
        xs.extend([px - pw/2, px + pw/2])
        ys.extend([py - ph/2, py + ph/2])
    
    minX = min(xs) if xs else x - 20
    maxX = max(xs) if xs else x + 20
    minY = min(ys) if ys else y - 20
    maxY = max(ys) if ys else y + 20
    
    return {
        'minX': minX - margin,
        'maxX': maxX + margin,
        'minY': minY - margin,
        'maxY': maxY + margin,
        'cx': x, 'cy': y
    }

XC = 3500.0
YC = -3500.0

layout = {}

# 1. MCU U1
layout['U1'] = {'x': XC, 'y': YC, 'rot': 0}

# 2. MCU Decoupling Capacitors
north_caps = ['C10', 'C14', 'C21', 'C22', 'C23', 'C24', 'C29', 'C30']
for i, c in enumerate(north_caps):
    layout[c] = {'x': 3150.0 + i * 100.0, 'y': -2880.0, 'rot': 90}

south_caps = ['C31', 'C32', 'C33', 'C34', 'C35', 'C36', 'C37', 'C38']
for i, c in enumerate(south_caps):
    layout[c] = {'x': 3150.0 + i * 100.0, 'y': -4120.0, 'rot': 90}

west_caps = ['C39', 'C40', 'C47', 'C48', 'C49', 'C54', 'C55']
for i, c in enumerate(west_caps):
    layout[c] = {'x': 2880.0, 'y': -3800.0 + i * 100.0, 'rot': 0}

east_caps = ['C6', 'C7']
for i, c in enumerate(east_caps):
    layout[c] = {'x': 4120.0, 'y': -3600.0 + i * 120.0, 'rot': 0}

# 3. Crystal Y1 (HSE):
layout['Y1']  = {'x': 2750.0, 'y': -3960.0, 'rot': 0}
layout['C41'] = {'x': 2550.0, 'y': -3900.0, 'rot': 0}
layout['C42'] = {'x': 2550.0, 'y': -4020.0, 'rot': 0}

# 4. USB Subsystem
layout['J1'] = {'x': XC, 'y': -2020.0, 'rot': 180}
layout['F1']   = {'x': 3150.0, 'y': -2050.0, 'rot': 0}
layout['RCC1'] = {'x': 3150.0, 'y': -2150.0, 'rot': 0}
layout['RCC2'] = {'x': 3850.0, 'y': -2150.0, 'rot': 0}

layout['D1'] = {'x': XC, 'y': -2300.0, 'rot': 0}

layout['RVBUS1'] = {'x': 3250.0, 'y': -2280.0, 'rot': 0}
layout['RVBUS2'] = {'x': 3250.0, 'y': -2360.0, 'rot': 0}
layout['RVBUS3'] = {'x': 3250.0, 'y': -2440.0, 'rot': 0}
layout['CVBUS1'] = {'x': 3250.0, 'y': -2520.0, 'rot': 0}

layout['RSH0']   = {'x': 3750.0, 'y': -2280.0, 'rot': 0}
layout['RSH1']   = {'x': 3750.0, 'y': -2360.0, 'rot': 0}
layout['CSH1']   = {'x': 3750.0, 'y': -2440.0, 'rot': 0}
layout['CHSE1']  = {'x': 3750.0, 'y': -2520.0, 'rot': 0}
layout['CHSE2']  = {'x': 3750.0, 'y': -2600.0, 'rot': 0}

# USB PHY U2:
layout['U2'] = {'x': XC, 'y': -2650.0, 'rot': 0}
layout['C25'] = {'x': 3280.0, 'y': -2680.0, 'rot': 0}
layout['C26'] = {'x': 3280.0, 'y': -2760.0, 'rot': 0}
layout['C27'] = {'x': 3720.0, 'y': -2680.0, 'rot': 0}
layout['C28'] = {'x': 3720.0, 'y': -2760.0, 'rot': 0}

# Oscillator X2 for PHY:
layout['X2']  = {'x': 3960.0, 'y': -2630.0, 'rot': 0}
layout['R4']  = {'x': 3960.0, 'y': -2500.0, 'rot': 0}
layout['R5']  = {'x': 3960.0, 'y': -2420.0, 'rot': 0}
layout['C43'] = {'x': 3960.0, 'y': -2780.0, 'rot': 0}

# 5. Connectors:
layout['J_MB1'] = {'x': 4605.0, 'y': -4965.0, 'rot': 0}
layout['J_MB2'] = {'x': 4965.0, 'y': -2395.0, 'rot': 90}
layout['J_MB4'] = {'x': 2395.0, 'y': -2030.0, 'rot': 0}
layout['J_MB3'] = {'x': 2030.0, 'y': -4605.0, 'rot': 90}

# 6. Sector Resistors (Clean 150 mil column pitch, 80 mil row pitch):
# Sector 1 (South):
layout['R8']  = {'x': 4530.0, 'y': -4550.0, 'rot': 0}
layout['R9']  = {'x': 4680.0, 'y': -4550.0, 'rot': 0}
layout['R16'] = {'x': 4530.0, 'y': -4630.0, 'rot': 0}
layout['R17'] = {'x': 4680.0, 'y': -4630.0, 'rot': 0}
layout['R24'] = {'x': 4530.0, 'y': -4710.0, 'rot': 0}
layout['R25'] = {'x': 4680.0, 'y': -4710.0, 'rot': 0}
layout['R32'] = {'x': 4530.0, 'y': -4790.0, 'rot': 0}
layout['R33'] = {'x': 4680.0, 'y': -4790.0, 'rot': 0}

# Sector 2 (East):
layout['R10'] = {'x': 4550.0, 'y': -2470.0, 'rot': 90}
layout['R11'] = {'x': 4550.0, 'y': -2320.0, 'rot': 90}
layout['R18'] = {'x': 4630.0, 'y': -2470.0, 'rot': 90}
layout['R19'] = {'x': 4630.0, 'y': -2320.0, 'rot': 90}
layout['R26'] = {'x': 4710.0, 'y': -2470.0, 'rot': 90}
layout['R27'] = {'x': 4710.0, 'y': -2320.0, 'rot': 90}
layout['R34'] = {'x': 4790.0, 'y': -2470.0, 'rot': 90}
layout['R35'] = {'x': 4790.0, 'y': -2320.0, 'rot': 90}

# Sector 4 (North):
layout['R14'] = {'x': 2470.0, 'y': -2450.0, 'rot': 0}
layout['R15'] = {'x': 2320.0, 'y': -2450.0, 'rot': 0}
layout['R22'] = {'x': 2470.0, 'y': -2370.0, 'rot': 0}
layout['R23'] = {'x': 2320.0, 'y': -2370.0, 'rot': 0}
layout['R30'] = {'x': 2470.0, 'y': -2290.0, 'rot': 0}
layout['R31'] = {'x': 2320.0, 'y': -2290.0, 'rot': 0}
layout['R38'] = {'x': 2470.0, 'y': -2210.0, 'rot': 0}
layout['R39'] = {'x': 2320.0, 'y': -2210.0, 'rot': 0}

# Sector 3 (West):
layout['R12'] = {'x': 2450.0, 'y': -4530.0, 'rot': 90}
layout['R13'] = {'x': 2450.0, 'y': -4680.0, 'rot': 90}
layout['R20'] = {'x': 2370.0, 'y': -4530.0, 'rot': 90}
layout['R21'] = {'x': 2370.0, 'y': -4680.0, 'rot': 90}
layout['R28'] = {'x': 2290.0, 'y': -4530.0, 'rot': 90}
layout['R29'] = {'x': 2290.0, 'y': -4680.0, 'rot': 90}
layout['R36'] = {'x': 2210.0, 'y': -4530.0, 'rot': 90}
layout['R37'] = {'x': 2210.0, 'y': -4680.0, 'rot': 90}

# 7. Buffer ICs U11..U14:
layout['U11'] = {'x': 4300.0, 'y': -3700.0, 'rot': 0}
layout['C50'] = {'x': 4300.0, 'y': -3920.0, 'rot': 0}
layout['U13'] = {'x': 4600.0, 'y': -3700.0, 'rot': 0}
layout['C52'] = {'x': 4600.0, 'y': -3920.0, 'rot': 0}

layout['U12'] = {'x': 2700.0, 'y': -3300.0, 'rot': 0}
layout['C51'] = {'x': 2700.0, 'y': -3080.0, 'rot': 0}
layout['U14'] = {'x': 2400.0, 'y': -3300.0, 'rot': 0}
layout['C53'] = {'x': 2400.0, 'y': -3080.0, 'rot': 0}

# 8. Power Subsystem (SW quadrant: X in [1950, 2750], Y in [-4450, -2800]):
layout['J2']  = {'x': 1980.0, 'y': -2800.0, 'rot': 0}
layout['D2']  = {'x': 1980.0, 'y': -2950.0, 'rot': 0}

# U16 (+3V3_DIG):
layout['U16'] = {'x': 2400.0, 'y': -2920.0, 'rot': 0}
layout['L1']  = {'x': 2560.0, 'y': -2920.0, 'rot': 0}
layout['R1']  = {'x': 2220.0, 'y': -2920.0, 'rot': 0}
layout['C1']  = {'x': 2760.0, 'y': -2800.0, 'rot': 90}
layout['C2']  = {'x': 2240.0, 'y': -2780.0, 'rot': 0}
layout['C3']  = {'x': 2360.0, 'y': -2780.0, 'rot': 0}
layout['C4']  = {'x': 2520.0, 'y': -2780.0, 'rot': 0}
layout['C5']  = {'x': 2640.0, 'y': -2780.0, 'rot': 0}

# U17 (+3V3_BT_A):
layout['U17'] = {'x': 2400.0, 'y': -3650.0, 'rot': 0}
layout['L2']  = {'x': 2560.0, 'y': -3650.0, 'rot': 0}
layout['R2']  = {'x': 2240.0, 'y': -3650.0, 'rot': 0}
layout['C8']  = {'x': 2740.0, 'y': -3650.0, 'rot': 90}
layout['C9']  = {'x': 2240.0, 'y': -3510.0, 'rot': 0}
layout['C11'] = {'x': 2360.0, 'y': -3510.0, 'rot': 0}
layout['C12'] = {'x': 2520.0, 'y': -3510.0, 'rot': 0}
layout['C13'] = {'x': 2640.0, 'y': -3510.0, 'rot': 0}

# U18 (+3V3_BT_B):
layout['U18'] = {'x': 2400.0, 'y': -4250.0, 'rot': 0}
layout['L3']  = {'x': 2560.0, 'y': -4250.0, 'rot': 0}
layout['R3']  = {'x': 2240.0, 'y': -4250.0, 'rot': 0}
layout['C15'] = {'x': 2740.0, 'y': -4250.0, 'rot': 90}
layout['C16'] = {'x': 2240.0, 'y': -4110.0, 'rot': 0}
layout['C17'] = {'x': 2360.0, 'y': -4110.0, 'rot': 0}
layout['C18'] = {'x': 2500.0, 'y': -4110.0, 'rot': 0}
layout['C19'] = {'x': 2620.0, 'y': -4110.0, 'rot': 0}
layout['C20'] = {'x': 2740.0, 'y': -4110.0, 'rot': 0}
layout['L4']  = {'x': 2560.0, 'y': -4370.0, 'rot': 0}

# 9. Debug & Buttons:
layout['J3']      = {'x': XC, 'y': -4550.0, 'rot': 0}
layout['SW_BOOT'] = {'x': XC + 350.0, 'y': -4550.0, 'rot': 0}
layout['R7']      = {'x': XC + 350.0, 'y': -4690.0, 'rot': 0}
layout['C45']     = {'x': XC + 350.0, 'y': -4780.0, 'rot': 0}

layout['SW_NRST'] = {'x': XC - 350.0, 'y': -4550.0, 'rot': 0}
layout['R6']      = {'x': XC - 350.0, 'y': -4690.0, 'rot': 0}
layout['C44']     = {'x': XC - 350.0, 'y': -4780.0, 'rot': 0}

layout['C46']     = {'x': XC, 'y': -4750.0, 'rot': 0}

# Test Points (Y = -4920):
for i, tp in enumerate(['TP1', 'TP2', 'TP3', 'TP4', 'TP5']):
    layout[tp] = {'x': 3220.0 + i * 140.0, 'y': -4920.0, 'rot': 0}

# 10. Sub-board 1:
sub1_positions = {
    'J_SUB1': {'x': 4605.28, 'y': -5464.72, 'rot': 0},
    'U3':     {'x': 2850.0,  'y': -6000.0,  'rot': 180},
    'U4':     {'x': 4150.0,  'y': -6000.0,  'rot': 180},
    'L5':     {'x': 3380.0,  'y': -6180.0,  'rot': 90},
    'L6':     {'x': 3620.0,  'y': -6180.0,  'rot': 90},
    'R40':    {'x': 3440.0,  'y': -5980.0,  'rot': 90},
    'R41':    {'x': 3440.0,  'y': -5840.0,  'rot': 90},
    'R42':    {'x': 3560.0,  'y': -5980.0,  'rot': 90},
    'R43':    {'x': 3560.0,  'y': -5840.0,  'rot': 90},
    'C56':    {'x': 3320.0,  'y': -6000.0,  'rot': 90},
    'C57':    {'x': 3320.0,  'y': -5860.0,  'rot': 90},
    'C58':    {'x': 3320.0,  'y': -5720.0,  'rot': 90},
    'C59':    {'x': 3320.0,  'y': -5580.0,  'rot': 90},
    'C60':    {'x': 3680.0,  'y': -6000.0,  'rot': 90},
    'C61':    {'x': 3680.0,  'y': -5860.0,  'rot': 90},
    'C62':    {'x': 3680.0,  'y': -5720.0,  'rot': 90},
    'C63':    {'x': 3680.0,  'y': -5580.0,  'rot': 90},
    'H1':     {'x': 2950.0,  'y': -5450.0,  'rot': 0},
    'H2':     {'x': 4050.0,  'y': -5450.0,  'rot': 0},
    'SW1':    {'x': 2250.0,  'y': -6180.0,  'rot': 0},
    'SW2':    {'x': 2250.0,  'y': -5880.0,  'rot': 0},
    'SW3':    {'x': 4750.0,  'y': -6180.0,  'rot': 0},
    'SW4':    {'x': 4750.0,  'y': -5880.0,  'rot': 0},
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

print(f"Generated layout with {len(layout)} components.")

# Collision check with margin 15.0 mil:
boxes = {des: get_box(des, p['x'], p['y'], p['rot'], margin=15.0) for des, p in layout.items()}
overlaps = []
des_list = sorted(boxes.keys())
for i in range(len(des_list)):
    d1 = des_list[i]
    b1 = boxes[d1]
    for j in range(i+1, len(des_list)):
        d2 = des_list[j]
        b2 = boxes[d2]
        if not (b1['maxX'] < b2['minX'] or b1['minX'] > b2['maxX'] or b1['maxY'] < b2['minY'] or b1['minY'] > b2['maxY']):
            ow = round(min(b1['maxX'], b2['maxX']) - max(b1['minX'], b2['minX']), 1)
            oh = round(min(b1['maxY'], b2['maxY']) - max(b1['minY'], b2['minY']), 1)
            overlaps.append((d1, d2, ow, oh))

print(f"Total overlapping pairs (margin 15.0 mil): {len(overlaps)}")
for d1, d2, ow, oh in overlaps:
    print(f"  {d1:12s} - {d2:12s}: {ow} x {oh} mil")

if len(overlaps) == 0:
    with open('tools/perfect_zero_overlap_layout.json', 'w') as f:
        json.dump(layout, f, indent=2)
    print("SUCCESS: 0 overlaps! Saved to tools/perfect_zero_overlap_layout.json")
