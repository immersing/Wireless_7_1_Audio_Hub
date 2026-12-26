import json

with open('tools/user_adjusted_positions.json') as f:
    comps = json.load(f)

sub4_comps = [c for c in comps if c['y'] > -1800]
print("=== SUB 4 COMPONENTS ===")
for c in sorted(sub4_comps, key=lambda x: -x['y']):
    print(f"  {c['des']}: ({c['x']}, {c['y']})")
