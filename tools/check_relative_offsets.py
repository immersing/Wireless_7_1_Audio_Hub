import json

comps = json.load(open('tools/user_current_state_before_routing.json'))
cmap = {c['des']: c for c in comps}

# Anchors: J_SUB1, J_SUB2, J_SUB3, J_SUB4
j1 = cmap['J_SUB1']
j2 = cmap['J_SUB2']
j3 = cmap['J_SUB3']
j4 = cmap['J_SUB4']

print(f"J1: ({j1['x']:.1f}, {j1['y']:.1f}) rot={j1['rot']}")
print(f"J2: ({j2['x']:.1f}, {j2['y']:.1f}) rot={j2['rot']}")
print(f"J3: ({j3['x']:.1f}, {j3['y']:.1f}) rot={j3['rot']}")
print(f"J4: ({j4['x']:.1f}, {j4['y']:.1f}) rot={j4['rot']}")

# Check U3 relative to J1:
u3 = cmap['U3']
dx1, dy1 = u3['x'] - j1['x'], u3['y'] - j1['y']
print(f"\nSub 1 U3 relative to J1: dx={dx1:.2f}, dy={dy1:.2f}")

# Check all ESPs relative to their J_SUB:
for s, j, u_list in [(2, j2, ['U5', 'U6']), (3, j3, ['U7', 'U8']), (4, j4, ['U9', 'U10'])]:
    for u in u_list:
        cu = cmap[u]
        dx, dy = cu['x'] - j['x'], cu['y'] - j['y']
        print(f"Sub {s} {u} relative to J{s}: dx={dx:.2f}, dy={dy:.2f}")
