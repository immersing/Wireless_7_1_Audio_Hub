import json
import math

with open('tools/user_adjusted_positions.json', encoding='utf-8') as f:
    comps = json.load(f)

cmap = {c['des']: c for c in comps}
CX, CY = 3500.0, -3500.0

def get_rotated(c1, angle_deg):
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    dx = c1['x'] - CX
    dy = c1['y'] - CY
    rx = round(CX + dx * cos_a - dy * sin_a)
    ry = round(CY + dx * sin_a + dy * cos_a)
    rrot = int((c1['rot'] + angle_deg) % 360)
    return rx, ry, rrot

sub1_des = [
    'C56', 'C57', 'C58', 'C59', 'C60', 'C61', 'C62', 'C63',
    'H1', 'H2', 'J_SUB1', 'L5', 'L6',
    'R40', 'R41', 'R42', 'R43',
    'SW1', 'SW2', 'SW3', 'SW4',
    'U3', 'U4'
]

targets = [
    ('Sub 2 (Right)', 90),
    ('Sub 4 (Top)', 180),
    ('Sub 3 (Left)', 270)
]

for bname, angle in targets:
    print(f"==================================================")
    print(f"Testing {bname} with rotation {angle} deg")
    print(f"==================================================")
    matched = 0
    mismatches = []
    matches = []
    for d1 in sub1_des:
        c1 = cmap[d1]
        rx, ry, rrot = get_rotated(c1, angle)
        best_match = None
        best_dist = 999999
        for c in comps:
            dist = math.hypot(c['x'] - rx, c['y'] - ry)
            if dist < best_dist:
                best_dist = dist
                best_match = c
        rot_err = (best_match['rot'] - rrot) % 360
        if best_dist < 5.0 and rot_err == 0:
            matched += 1
            matches.append((d1, best_match['des'], best_dist, best_match['rot'], rrot))
        else:
            mismatches.append((d1, best_match['des'], best_dist, rx, ry, rrot, best_match['x'], best_match['y'], best_match['rot']))

    print(f"Result: {matched}/{len(sub1_des)} fully matched.")
    if mismatches:
        print("Mismatches / details:")
        for m in mismatches:
            d1, matched_des, dist, exp_x, exp_y, exp_rot, act_x, act_y, act_rot = m
            print(f"  {d1} (exp at {exp_x},{exp_y}, rot={exp_rot}): closest is {matched_des} at ({act_x},{act_y}, rot={act_rot}), dist={dist:.2f} mil, rot_diff={(act_rot - exp_rot)%360} deg")
    else:
        print("All 23 components match 100% in position and rotation!")
    print()
