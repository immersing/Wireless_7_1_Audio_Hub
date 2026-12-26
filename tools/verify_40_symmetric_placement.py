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

all_proposed = {}
for k, v in south.items():
    all_proposed[k] = v
for orig, new in east_mapping.items():
    all_proposed[new] = rot_pt(*south[orig], 90)
for orig, new in north_mapping.items():
    all_proposed[new] = rot_pt(*south[orig], 180)
for orig, new in west_mapping.items():
    all_proposed[new] = rot_pt(*south[orig], 270)

# Query existing other components from PCB4
code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const other = comps.filter(c => {{
    const des = c.getState_Designator();
    return !des.startsWith('Uo') && !(des.startsWith('R') && parseInt(des.slice(1)) >= 8 && parseInt(des.slice(1)) <= 39);
}}).map(c => ({{
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y()
}}));

return {{ other }};
'''
res = execute(code)
other_comps = res['result']['other']

# Check collisions
collisions = []
all_keys = list(all_proposed.keys())

# 1. Check among proposed 40 components
for i in range(len(all_keys)):
    for j in range(i + 1, len(all_keys)):
        k1 = all_keys[i]
        k2 = all_keys[j]
        p1 = all_proposed[k1]
        p2 = all_proposed[k2]
        dist = ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5
        # min clearance: resistor-resistor 50 mil, header-header 200 mil, header-resistor 80 mil
        min_allowed = 200.0 if (k1.startswith('Uo') and k2.startswith('Uo')) else (80.0 if (k1.startswith('Uo') or k2.startswith('Uo')) else 50.0)
        if dist < min_allowed:
            collisions.append((k1, k2, dist, f"internal (<{min_allowed})"))

# 2. Check proposed vs existing other components
for k, p in all_proposed.items():
    min_req = 150.0 if k.startswith('Uo') else 60.0
    for oc in other_comps:
        dist = ((p[0] - oc['x'])**2 + (p[1] - oc['y'])**2)**0.5
        if dist < min_req:
            collisions.append((k, oc['des'], dist, f"vs other (<{min_req})"))

print(f"Total proposed components: {len(all_proposed)}")
print(f"Total existing other components: {len(other_comps)}")
print(f"Total collisions detected: {len(collisions)}")
for c in collisions:
    print(f"  Conflict: {c[0]} vs {c[1]}, dist={c[2]:.1f} mil, reason={c[3]}")
