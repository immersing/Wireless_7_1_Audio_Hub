import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

pcb_uuid = 'b65c4e9b915d354f'

fixes = [
    # 1. Test Points (150 mil pitch):
    {'des': 'TP1', 'x': 3100.0, 'y': -4900.0, 'rot': 0},
    {'des': 'TP2', 'x': 3250.0, 'y': -4900.0, 'rot': 0},
    {'des': 'TP3', 'x': 3400.0, 'y': -4900.0, 'rot': 0},
    {'des': 'TP4', 'x': 3550.0, 'y': -4900.0, 'rot': 0},
    {'des': 'TP5', 'x': 3700.0, 'y': -4900.0, 'rot': 0},

    # 2. C1 bulk cap:
    {'des': 'C1',  'x': 2820.0, 'y': -2900.0, 'rot': 90},

    # 3. C42 crystal cap:
    {'des': 'C42', 'x': 2550.0, 'y': -4050.0, 'rot': 0},
    {'des': 'C41', 'x': 2550.0, 'y': -3950.0, 'rot': 0},
]

js = f'''
await eda.dmt_EditorControl.openDocument('{pcb_uuid}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compMap = new Map();
for (const c of comps) {{
    if (c.designator) compMap.set(c.designator, c);
}}
const fixes = {json.dumps(fixes)};
for (const item of fixes) {{
    const c = compMap.get(item.des);
    if (c) {{
        const a = c.toAsync();
        a.setState_X(item.x);
        a.setState_Y(item.y);
        a.setState_Rotation(item.rot);
        await a.done();
    }}
}}
await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.save();
return true;
'''

execute(js, timeout=60)
print("Applied final fixes! Checking DRC clearance...")
