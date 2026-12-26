import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'
CX, CY = 3500.0, -3500.0

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compList = (comps || []).map(c => ({{
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation(),
    layer: c.getState_Layer()
}}));

const pads = await eda.pcb_PrimitivePad.getAll();
const padList = (pads || []).map(p => ({{
    id: p.getState_PrimitiveId(),
    num: p.getState_PadNumber(),
    net: p.getState_Net(),
    x: p.getState_X(),
    y: p.getState_Y(),
    layer: p.getState_Layer()
}}));

return {{ compList, padList }};
'''

res = execute(code, timeout=60)
comps = res['result']['compList']
pads = res['result']['padList']

print(f"Total components on PCB4: {len(comps)}")
print(f"Total pads on PCB4: {len(pads)}")

# 1. Pad collision check
pad_collisions = []
for i in range(len(pads)):
    for j in range(i + 1, len(pads)):
        p1 = pads[i]
        p2 = pads[j]
        # Check layer compatibility (layer 12 is Multi-Layer, hits both top and bottom)
        if p1['layer'] == p2['layer'] or p1['layer'] == 12 or p2['layer'] == 12:
            dx = p1['x'] - p2['x']
            dy = p1['y'] - p2['y']
            dist = (dx**2 + dy**2)**0.5
            if dist < 12.0:  # < 12 mil
                if p1['net'] and p2['net'] and p1['net'] != p2['net']:
                    pad_collisions.append((p1, p2, dist))

print(f"\nPad collisions (different nets, dist < 12 mil): {len(pad_collisions)}")
for c in pad_collisions[:10]:
    print(f"  Conflict: {c[0]['net']} vs {c[1]['net']} dist={c[2]:.1f}mil at ({c[0]['x']}, {c[0]['y']})")

# 2. Symmetry check of the 4 socket clusters
comp_map = {c['des']: c for c in comps}
directions = {
    'South (CH1 & CH2)': {'headers': ('Uo1', 'Uo2'), 'resistors': [('R24', 'R25'), ('R32', 'R33')]},
    'East  (CH3 & CH4)': {'headers': ('Uo3', 'Uo4'), 'resistors': [('R26', 'R27'), ('R34', 'R35')]},
    'West  (CH5 & CH6)': {'headers': ('Uo5', 'Uo6'), 'resistors': [('R28', 'R29'), ('R36', 'R37')]},
    'North (CH7 & CH8)': {'headers': ('Uo7', 'Uo8'), 'resistors': [('R30', 'R31'), ('R38', 'R39')]},
}

print("\n=== Socket Cluster Geometric Details ===")
for dname, ddata in directions.items():
    h1, h2 = ddata['headers']
    c1, c2 = comp_map[h1], comp_map[h2]
    pair_cx = (c1['x'] + c2['x']) / 2.0
    pair_cy = (c1['y'] + c2['y']) / 2.0
    dist_to_center = ((pair_cx - CX)**2 + (pair_cy - CY)**2)**0.5
    h_spacing = ((c1['x'] - c2['x'])**2 + (c1['y'] - c2['y'])**2)**0.5
    print(f"\n{dname}:")
    print(f"  Center: ({pair_cx:7.1f}, {pair_cy:7.1f}) | Radius to STM32: {dist_to_center:7.1f} mil")
    print(f"  Headers: {h1} pos=({c1['x']:7.1f}, {c1['y']:7.1f}, rot={c1['rot']:5.1f}) <---> {h2} pos=({c2['x']:7.1f}, {c2['y']:7.1f}, rot={c2['rot']:5.1f}) | Spacing={h_spacing:5.1f}mil")
    for r1_name, r2_name in ddata['resistors']:
        r1, r2 = comp_map[r1_name], comp_map[r2_name]
        r_cx = (r1['x'] + r2['x']) / 2.0
        r_cy = (r1['y'] + r2['y']) / 2.0
        print(f"    Resistors: {r1_name:3s} ({r1['x']:7.1f}, {r1['y']:7.1f}) <-> {r2_name:3s} ({r2['x']:7.1f}, {r2['y']:7.1f}) | Center=({r_cx:7.1f}, {r_cy:7.1f})")
