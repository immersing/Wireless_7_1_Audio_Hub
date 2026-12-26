import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
from tools.verify_clean_spi import all_paths

print("=== APPLYING SUB 1 GOLDEN SPI ROUTES (50 OHM, 3300 MIL EQUAL LENGTH) ===")

# Build lines and vias to create:
lines_to_create = []
vias_to_create = []

# Via positions:
via_map = {
    'S1_BT1_CS_N':  (2450.0, -5899.34),
    'S1_BT1_SCK':   (2420.0, -5949.34),
    'S1_BT1_MISO':  (2390.0, -5999.34),
    'S1_BT1_READY': (2360.0, -6099.34),
    'S1_BT1_MOSI':  (2330.0, -6299.34),
    'S1_BT2_CS_N':  (3750.0, -5899.34),
    'S1_BT2_SCK':   (3720.0, -5949.34),
    'S1_BT2_MISO':  (3690.0, -5999.34),
    'S1_BT2_READY': (3660.0, -6099.34),
    'S1_BT2_MOSI':  (3630.0, -6299.34),
}

for net, pts in all_paths.items():
    # pts has N points.
    # pts[:-1] are on Layer 16 (Bottom)
    # The last point pts[-1] is the target pad on Layer 1 (Top).
    # pts[-2] is the via location!
    vx, vy = via_map[net]
    vias_to_create.append({
        'net': net,
        'x': vx,
        'y': vy,
        'hole': 12,
        'diameter': 24
    })
    # Segments on Layer 16:
    for i in range(len(pts) - 2):
        lines_to_create.append({
            'net': net,
            'layer': 16, # Bottom
            'sx': round(pts[i][0], 2),
            'sy': round(pts[i][1], 2),
            'ex': round(pts[i+1][0], 2),
            'ey': round(pts[i+1][1], 2),
            'w': 7.5 # 50 ohm microstrip
        })
    # Last segment from via to target pad on Layer 1:
    lines_to_create.append({
        'net': net,
        'layer': 1, # Top
        'sx': round(pts[-2][0], 2),
        'sy': round(pts[-2][1], 2),
        'ex': round(pts[-1][0], 2),
        'ey': round(pts[-1][1], 2),
        'w': 7.5
    })

print(f"Prepared {len(lines_to_create)} lines and {len(vias_to_create)} vias.")

code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

const linesData = {json.dumps(lines_to_create)};
const viasData = {json.dumps(vias_to_create)};

let createdLines = 0;
for (const l of linesData) {{
    await eda.pcb_PrimitiveLine.create(l.net, l.layer, l.sx, l.sy, l.ex, l.ey, l.w, false);
    createdLines++;
}}

let createdVias = 0;
for (const v of viasData) {{
    await eda.pcb_PrimitiveVia.create(v.net, v.x, v.y, v.hole, v.diameter, undefined, undefined, undefined, false);
    createdVias++;
}}

await eda.pcb_Document.save();

return {{ lines: createdLines, vias: createdVias }};
'''

res = execute(code, timeout=60)['result']
print("Execution result:", res)
