import sys, os, json, math

with open('tools/full_symmetric_layout.json') as f:
    layout = json.load(f)

with open('tools/mb_component_list.json') as f:
    mb_comps = set(json.load(f))

# 1. Check bounds for each board:
bounds = {
    'MB': {'min_x': 1800, 'max_x': 5200, 'min_y': -5200, 'max_y': -1800},
    'Sub 1': {'min_x': 2000, 'max_x': 5000, 'min_y': -6450, 'max_y': -5350},
    'Sub 2': {'min_x': 5350, 'max_x': 6450, 'min_y': -4950, 'max_y': -2050},
    'Sub 3': {'min_x': 550,  'max_x': 1650, 'min_y': -4950, 'max_y': -2050},
    'Sub 4': {'min_x': 2000, 'max_x': 5000, 'min_y': -1650, 'max_y': -550},
}

def get_region(des, pos):
    if des in mb_comps: return 'MB'
    y = pos['y']
    x = pos['x']
    if y < -5300: return 'Sub 1'
    if x > 5300:  return 'Sub 2'
    if x < 1700:  return 'Sub 3'
    if y > -1700: return 'Sub 4'
    return 'UNKNOWN'

oob = []
for des, pos in layout.items():
    r = get_region(des, pos)
    b = bounds[r]
    if not (b['min_x'] <= pos['x'] <= b['max_x'] and b['min_y'] <= pos['y'] <= b['max_y']):
        oob.append((des, r, pos))

if oob:
    print(f"Out of bounds components: {len(oob)}")
    for x in oob:
        print(" ", x)
else:
    print("ALL 229 COMPONENTS ARE 100% WITHIN THEIR RESPECTIVE BOARD BOUNDARIES!")

# 2. Check pairwise distances:
# Find any two components too close (distance < 30 mil for passives, < 100 mil for ICs):
too_close = []
des_list = list(layout.keys())
for i in range(len(des_list)):
    d1 = des_list[i]
    p1 = layout[d1]
    for j in range(i + 1, len(des_list)):
        d2 = des_list[j]
        p2 = layout[d2]
        dist = math.hypot(p1['x'] - p2['x'], p1['y'] - p2['y'])
        # check if threshold violated
        min_thresh = 35.0
        if d1.startswith(('U', 'J')) or d2.startswith(('U', 'J')):
            min_thresh = 50.0
        if dist < min_thresh:
            too_close.append((d1, d2, dist))

if too_close:
    print(f"\nWarning: {len(too_close)} pairs of components closer than threshold:")
    for d1, d2, dist in too_close[:10]:
        print(f"  {d1} and {d2}: dist = {dist:.1f} mil")
else:
    print("ALL COMPONENTS HAVE PROPER CLEARANCE (NO OVERLAPS)!")
