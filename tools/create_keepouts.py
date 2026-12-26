import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 12 Keepout regions: 4 border barriers + 8 antenna keepouts
keepouts = [
    # 4 Border barriers (multi-layer NO_WIRES and NO_POURS)
    {"name": "Barrier_Bottom", "x": 3500, "y": -5231.5, "w": 3000, "h": 80},
    {"name": "Barrier_Top",    "x": 3500, "y": -1768.5, "w": 3000, "h": 80},
    {"name": "Barrier_Right",  "x": 5231.5, "y": -3500, "w": 80,   "h": 3000},
    {"name": "Barrier_Left",   "x": 1768.5, "y": -3500, "w": 80,   "h": 3000},

    # 8 ESP32 Antenna keepouts
    {"name": "Antenna_U3",  "x": 2850, "y": -6200, "w": 320, "h": 180},
    {"name": "Antenna_U4",  "x": 4150, "y": -6200, "w": 320, "h": 180},
    {"name": "Antenna_U9",  "x": 2850, "y": -800,  "w": 320, "h": 180},
    {"name": "Antenna_U10", "x": 4150, "y": -800,  "w": 320, "h": 180},
    {"name": "Antenna_U5",  "x": 6200, "y": -2850, "w": 180, "h": 320},
    {"name": "Antenna_U6",  "x": 6200, "y": -4150, "w": 180, "h": 320},
    {"name": "Antenna_U7",  "x": 800,  "y": -2850, "w": 180, "h": 320},
    {"name": "Antenna_U8",  "x": 800,  "y": -4150, "w": 180, "h": 320},
]

keepouts_json = json.dumps(keepouts)

code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// 1. Remove any old keepouts created by our script
const oldRegions = await eda.pcb_PrimitiveRegion.getAll();
const toDelete = (oldRegions || []).filter(r => r.name && (r.name.startsWith('Barrier_') || r.name.startsWith('Antenna_')));
if (toDelete.length > 0) {{
    await eda.pcb_PrimitiveRegion.delete(toDelete.map(r => r.primitiveId));
}}

// 2. Create the 12 keepout regions on MULTI layer (layer 12)
const list = {keepouts_json};
const created = [];
for (const k of list) {{
    const poly = eda.pcb_MathPolygon.createPolygon(['R', k.x, k.y, k.w, k.h, 0, 0]);
    // ruleType: [5, 7] = [NO_WIRES, NO_POURS]
    const reg = await eda.pcb_PrimitiveRegion.create(12, poly, [5, 7], k.name, 10, true);
    if (reg) created.push({{ name: k.name, id: reg.primitiveId }});
}}

// 3. Save document
await eda.pcb_Document.save();

return {{ deletedCount: toDelete.length, createdCount: created.length, regions: created }};
'''

res = execute(code)
print("Keepout creation result:", res['result'])
