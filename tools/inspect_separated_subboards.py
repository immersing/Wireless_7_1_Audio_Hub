import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({
    des: c.designator,
    x: c.x,
    y: c.y,
    rot: c.rotation
}));
'''
comps = execute(code)['result']

# Save new backup
with open('tools/user_adjusted_positions_separated.json', 'w', encoding='utf-8') as f:
    json.dump(comps, f, indent=2)

with open('tools/user_adjusted_positions.json', 'w', encoding='utf-8') as f:
    json.dump(comps, f, indent=2)

cmap = {c['des']: c for c in comps}

print("=== B2B CONNECTORS POSITIONS ===")
for p in [('J_MB1', 'J_SUB1'), ('J_MB2', 'J_SUB2'), ('J_MB3', 'J_SUB3'), ('J_MB4', 'J_SUB4')]:
    mb, sub = p
    c_mb, c_sub = cmap.get(mb), cmap.get(sub)
    print(f"{mb}: ({c_mb['x']}, {c_mb['y']}) <---> {sub}: ({c_sub['x']}, {c_sub['y']})")

print("\n=== SAMPLE IC POSITIONS ===")
for u in ['U1', 'U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'U9', 'U10']:
    c = cmap.get(u)
    print(f"{u:4s}: ({c['x']:5.0f}, {c['y']:5.0f}), rot={c['rot']}")
