import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 1. Fetch relative pad offsets for all 23 Sub Board components
code = '''
await eda.dmt_EditorControl.openDocument('b7b1a4bb2069f4e7');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const rel_data = {};
for (let c of (comps || [])) {
    const des = c.getState_Designator ? c.getState_Designator() : c.designator;
    const cx = c.getState_X ? c.getState_X() : c.x;
    const cy = c.getState_Y ? c.getState_Y() : c.y;
    const crot = c.getState_Rotation ? c.getState_Rotation() : c.rotation;
    const id = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id);
    rel_data[des] = (pins || []).map(p => ({
        num: p.getState_Number ? p.getState_Number() : p.number,
        dx: (p.getState_X ? p.getState_X() : p.x) - cx,
        dy: (p.getState_Y ? p.getState_Y() : p.y) - cy,
        w: p.getState_Width ? p.getState_Width() : 40,
        h: p.getState_Height ? p.getState_Height() : 40
    }));
}
return rel_data;
'''

res = execute(code)
pad_offsets = res.get('result', {})
print(f"Retrieved pad offsets for {len(pad_offsets)} components.")

with open('tools/sub_pad_offsets.json', 'w') as f:
    json.dump(pad_offsets, f, indent=2)

# Proposed spacious 85mm x 40mm Sub Board layout (Center = 3500, -3500)
# Sub Board X in [1827, 5173], Y in [-4287, -2713]
test_layout = {
    # 14-pin mating connector (center bottom)
    "J_SUB1": {"x": 3500.0, "y": -4150.0, "rot": 0, "layer": 1},
    
    # Dual ESP32 modules (Antennas facing outward)
    # rot=270 for U3, rot=90 for U4
    "U3": {"x": 2600.0, "y": -3450.0, "rot": 270, "layer": 1},
    "U4": {"x": 4400.0, "y": -3450.0, "rot": 90, "layer": 1},
    
    # Power filter inductors (near connector)
    "L5": {"x": 3280.0, "y": -4050.0, "rot": 0, "layer": 1},
    "L6": {"x": 3720.0, "y": -4050.0, "rot": 0, "layer": 1},
    
    # Decoupling caps arranged vertically in the spacious central corridor
    "C56": {"x": 3320.0, "y": -3880.0, "rot": 0, "layer": 1},
    "C60": {"x": 3680.0, "y": -3880.0, "rot": 0, "layer": 1},
    "C57": {"x": 3320.0, "y": -3740.0, "rot": 0, "layer": 1},
    "C61": {"x": 3680.0, "y": -3740.0, "rot": 0, "layer": 1},
    "C58": {"x": 3320.0, "y": -3600.0, "rot": 0, "layer": 1},
    "C62": {"x": 3680.0, "y": -3600.0, "rot": 0, "layer": 1},
    "C59": {"x": 3320.0, "y": -3460.0, "rot": 0, "layer": 1},
    "C63": {"x": 3680.0, "y": -3460.0, "rot": 0, "layer": 1},
    
    # Pull-up resistors
    "R40": {"x": 3420.0, "y": -3740.0, "rot": 90, "layer": 1},
    "R42": {"x": 3580.0, "y": -3740.0, "rot": 90, "layer": 1},
    "R41": {"x": 3420.0, "y": -3600.0, "rot": 90, "layer": 1},
    "R43": {"x": 3580.0, "y": -3600.0, "rot": 90, "layer": 1},
    
    # Reset & Boot buttons along the top corridor (completely above ESP32)
    "SW1": {"x": 2600.0, "y": -2880.0, "rot": 0, "layer": 1},
    "SW3": {"x": 4400.0, "y": -2880.0, "rot": 0, "layer": 1},
    "SW2": {"x": 2250.0, "y": -2880.0, "rot": 0, "layer": 1},
    "SW4": {"x": 4750.0, "y": -2880.0, "rot": 0, "layer": 1},
    
    # Debug UART headers on outer wings
    "H1": {"x": 1980.0, "y": -3450.0, "rot": 90, "layer": 1},
    "H2": {"x": 5020.0, "y": -3450.0, "rot": 90, "layer": 1}
}

# Verify collision mathematically
comps = list(test_layout.keys())
overlaps = []
for i in range(len(comps)):
    c1 = comps[i]
    pos1 = test_layout[c1]
    pads1 = pad_offsets.get(c1, [])
    # Abs pads
    abs_p1 = [(pos1['x'] + p['dx'], pos1['y'] + p['dy']) for p in pads1]
    if not abs_p1: continue
    xs1 = [p[0] for p in abs_p1]
    ys1 = [p[1] for p in abs_p1]
    bbox1 = (min(xs1) - 15, max(xs1) + 15, min(ys1) - 15, max(ys1) + 15)
    for j in range(i + 1, len(comps)):
        c2 = comps[j]
        pos2 = test_layout[c2]
        pads2 = pad_offsets.get(c2, [])
        abs_p2 = [(pos2['x'] + p['dx'], pos2['y'] + p['dy']) for p in pads2]
        if not abs_p2: continue
        xs2 = [p[0] for p in abs_p2]
        ys2 = [p[1] for p in abs_p2]
        bbox2 = (min(xs2) - 15, max(xs2) + 15, min(ys2) - 15, max(ys2) + 15)
        if not (bbox1[1] < bbox2[0] or bbox1[0] > bbox2[1] or bbox1[3] < bbox2[2] or bbox1[2] > bbox2[3]):
            min_dist = 999999
            for p1 in abs_p1:
                for p2 in abs_p2:
                    d = ((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)**0.5
                    if d < min_dist:
                        min_dist = d
            overlaps.append((c1, c2, min_dist))

print(f"\nCalculated overlaps with new 85x40mm layout: {len(overlaps)}")
for o in overlaps:
    print(f"  Overlap {o[0]} - {o[1]}: min dist = {o[2]:.1f} mil")

if len(overlaps) == 0:
    print("\n>>> ZERO OVERLAPS ON SUB BOARD! PERFECT SPACING! <<<")
