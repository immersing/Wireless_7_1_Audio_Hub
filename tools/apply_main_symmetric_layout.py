import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

CX, CY = 3500.0, -3500.0

def rot_pt(x, y, rot, theta_deg):
    rad = math.radians(theta_deg)
    dx = x - CX
    dy = y - CY
    dx_p = dx * math.cos(rad) - dy * math.sin(rad)
    dy_p = dx * math.sin(rad) + dy * math.cos(rad)
    rot_p = (rot + theta_deg) % 360
    return round(CX + dx_p, 1), round(CY + dy_p, 1), round(rot_p, 1)

south = {
    'Uo1': (3612.5, -5000.0, 90.0),
    'Uo2': (3387.5, -5000.0, 270.0),
    'R8':  (3730.0, -5100.0, 0.0),
    'R16': (3730.0, -5000.0, 0.0),
    'R24': (3730.0, -4900.0, 0.0),
    'R32': (3730.0, -4800.0, 0.0),
    'R9':  (3270.0, -4900.0, 180.0),
    'R17': (3270.0, -5000.0, 180.0),
    'R25': (3270.0, -5100.0, 180.0),
    'R33': (3270.0, -5200.0, 180.0),
}

east_mapping = {
    'Uo1': 'Uo3', 'Uo2': 'Uo4',
    'R8': 'R10', 'R16': 'R18', 'R24': 'R26', 'R32': 'R34',
    'R9': 'R11', 'R17': 'R19', 'R25': 'R27', 'R33': 'R35'
}

north_mapping = {
    'Uo1': 'Uo7', 'Uo2': 'Uo8',
    'R8': 'R14', 'R16': 'R22', 'R24': 'R30', 'R32': 'R38',
    'R9': 'R15', 'R17': 'R23', 'R25': 'R31', 'R33': 'R39'
}

west_mapping = {
    'Uo1': 'Uo5', 'Uo2': 'Uo6',
    'R8': 'R12', 'R16': 'R20', 'R24': 'R28', 'R32': 'R36',
    'R9': 'R13', 'R17': 'R21', 'R25': 'R29', 'R33': 'R37'
}

all_targets = {}
for k, v in south.items():
    all_targets[k] = v
for orig, new in east_mapping.items():
    all_targets[new] = rot_pt(*south[orig], 90)
for orig, new in north_mapping.items():
    all_targets[new] = rot_pt(*south[orig], 180)
for orig, new in west_mapping.items():
    all_targets[new] = rot_pt(*south[orig], 270)

# Build JS payload to execute
targets_json = json.dumps(all_targets)

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const targets = {targets_json};

const results = [];
for (const c of (comps || [])) {{
    const des = c.getState_Designator();
    if (targets[des]) {{
        const t = targets[des];
        const primId = c.getState_PrimitiveId();
        await eda.pcb_PrimitiveComponent.modify(primId, {{
            x: t[0],
            y: t[1],
            rotation: t[2]
        }});
        results.push({{ des, x: t[0], y: t[1], rot: t[2] }});
    }}
}}

if (eda.pcb_Document && eda.pcb_Document.save) {{
    await eda.pcb_Document.save();
}}

return {{ modifiedCount: results.length, results }};
'''

res = execute(code, timeout=60)
print(f"Modified {res['result']['modifiedCount']} components on PCB4.")
