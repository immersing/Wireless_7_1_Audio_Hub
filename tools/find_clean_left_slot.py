import json

with open('tools/user_adjusted_positions.json') as f:
    comps = json.load(f)

# Also include mounting holes
mhs = [
    {'des': 'MH1', 'x': 1980, 'y': -1980},
    {'des': 'MH2', 'x': 5020, 'y': -1980},
    {'des': 'MH3', 'x': 1980, 'y': -5020},
    {'des': 'MH4', 'x': 5020, 'y': -5020},
]
all_objs = comps + mhs

# A 2x7 2.0mm connector is ~550 mil long (along Y if rot=90, along X if rot=0)
# and ~160 mil wide.
def check_box(cx, cy, half_w, half_h):
    conflicts = []
    for c in all_objs:
        if c['des'].startswith('J_MB') or c['des'].startswith('J_SUB'): continue
        if abs(c['x'] - cx) < (half_w + 50) and abs(c['y'] - cy) < (half_h + 50):
            conflicts.append(c['des'])
    return conflicts

print("=== Scanning Left Border Y for Main (cx=2000, hw=100, hh=300) and Sub3 (cx=1575, hw=100, hh=300) ===")
for y in range(-4800, -2200, 100):
    c_mb = check_box(2000, y, 100, 250)
    c_sub = check_box(1575, y, 100, 250)
    print(f"Y={y}: mb_conflicts={c_mb}, sub_conflicts={c_sub}")
