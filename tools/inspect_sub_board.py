import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b7b1a4bb2069f4e7');

const comps = await eda.pcb_PrimitiveComponent.getAll();
const compList = (comps || []).map(c => ({
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation(),
    layer: c.getState_Layer()
}));

const pads = await eda.pcb_PrimitivePad.getAll();
const padList = (pads || []).map(p => ({
    id: p.getState_PrimitiveId(),
    num: p.getState_PadNumber(),
    net: p.getState_Net(),
    x: p.getState_X(),
    y: p.getState_Y(),
    layer: p.getState_Layer()
}));

return { compList, padList };
'''

res = execute(code)
comps = res['result']['compList']
pads = res['result']['padList']

print(f"Total components on Sub-board: {len(comps)}")
print(f"Total pads on Sub-board: {len(pads)}")

# Check pad-to-pad collision between different nets
pad_collisions = []
for i in range(len(pads)):
    for j in range(i + 1, len(pads)):
        p1 = pads[i]
        p2 = pads[j]
        if p1['layer'] == p2['layer'] or p1['layer'] == 11:
            dx = p1['x'] - p2['x']
            dy = p1['y'] - p2['y']
            dist = (dx**2 + dy**2)**0.5
            if dist < 12.0:  # < 12 mil
                if p1['net'] and p2['net'] and p1['net'] != p2['net']:
                    pad_collisions.append((p1, p2, dist))

print(f"Pad collisions (dist < 12 mil, different net): {len(pad_collisions)}")
for p1, p2, dist in pad_collisions:
    print(f"  Conflict: ({p1['num']}|{p1['net']}) vs ({p2['num']}|{p2['net']}) dist={dist:.1f}mil at ({p1['x']:.1f}, {p1['y']:.1f})")

# Component Symmetry Analysis
# Pairing:
# U3 <-> U4
# H1 <-> H2
# SW1 <-> SW3, SW2 <-> SW4
# L5 <-> L6
# R40 <-> R42, R41 <-> R43
# C56 <-> C60, C57 <-> C61, C58 <-> C62, C59 <-> C63
# J_SUB1 (self-symmetric)
pairs = [
    ('U3', 'U4'),
    ('H1', 'H2'),
    ('SW1', 'SW3'),
    ('SW2', 'SW4'),
    ('L5', 'L6'),
    ('R40', 'R42'),
    ('R41', 'R43'),
    ('C56', 'C60'),
    ('C57', 'C61'),
    ('C58', 'C62'),
    ('C59', 'C63')
]

comp_map = {c['des']: c for c in comps}

print("\n=== Symmetry Analysis (Pairs) ===")
centers = []
for des1, des2 in pairs:
    c1 = comp_map.get(des1)
    c2 = comp_map.get(des2)
    if c1 and c2:
        cx = (c1['x'] + c2['x']) / 2.0
        cy = (c1['y'] + c2['y']) / 2.0
        rot_diff = (c2['rot'] - c1['rot']) % 360
        centers.append((cx, cy))
        print(f"{des1:4s} ({c1['x']:7.1f}, {c1['y']:7.1f}, {c1['rot']:5.1f}deg) <---> {des2:4s} ({c2['x']:7.1f}, {c2['y']:7.1f}, {c2['rot']:5.1f}deg) | Center: ({cx:7.1f}, {cy:7.1f}) | RotDiff: {rot_diff:5.1f}deg")

jsub = comp_map.get('J_SUB1')
if jsub:
    print(f"J_SUB1 position: ({jsub['x']:7.1f}, {jsub['y']:7.1f}, {jsub['rot']:5.1f}deg)")

code_pins = '''
await eda.dmt_EditorControl.openDocument('b7b1a4bb2069f4e7');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const j = comps.find(c => c.getState_Designator() === 'J_SUB1');
const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(j.getState_PrimitiveId());
return pins.map(p => ({
    num: p.getState_PadNumber(),
    net: p.getState_Net(),
    x: p.getState_X(),
    y: p.getState_Y()
}));
'''
res_pins = execute(code_pins)
pins = res_pins.get('result', [])
if pins:
    xs = [p['x'] for p in pins]
    ys = [p['y'] for p in pins]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    print(f"\nJ_SUB1 Pad Center: ({cx:.2f}, {cy:.2f})")
    print(f"J_SUB1 Pad X span: [{min(xs):.1f}, {max(xs):.1f}], Y span: [{min(ys):.1f}, {max(ys):.1f}]")
    for p in sorted(pins, key=lambda x: int(x['num'])):
        print(f"  Pin {int(p['num']):2d}: ({p['x']:7.1f}, {p['y']:7.1f}) - {p['net']}")

if centers:
    avg_cx = sum(c[0] for c in centers) / len(centers)
    avg_cy = sum(c[1] for c in centers) / len(centers)
    print(f"\nAverage center of symmetry of paired components: ({avg_cx:.2f}, {avg_cy:.2f})")
    max_dev_x = max(abs(c[0] - avg_cx) for c in centers)
    max_dev_y = max(abs(c[1] - avg_cy) for c in centers)
    print(f"Max deviation from center: dX={max_dev_x:.2f} mil, dY={max_dev_y:.2f} mil")
