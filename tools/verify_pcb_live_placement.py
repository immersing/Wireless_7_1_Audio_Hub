import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

with open('tools/full_symmetric_layout.json') as f:
    target = json.load(f)

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
return comps.map(c => ({ des: c.designator, x: c.x, y: c.y, rot: c.rotation }));
'''
live = execute(code)['result']
live_map = {c['des']: c for c in live}

max_diff = 0.0
for des, tgt in target.items():
    cur = live_map.get(des)
    if not cur:
        print(f"Missing component on PCB: {des}")
        continue
    diff = math.hypot(cur['x'] - tgt['x'], cur['y'] - tgt['y'])
    if diff > max_diff:
        max_diff = diff

print(f"Live verification of all {len(target)} components:")
print(f"  Maximum deviation from mathematical target: {max_diff:.4f} mil!")

u1 = live_map['U1']
print(f"\nMCU U1 position: ({u1['x']}, {u1['y']}) (Target: (3500, -3500))")

print("\n4 Sub-board Connectors on Main Board:")
for j in ['J_MB1', 'J_MB2', 'J_MB3', 'J_MB4']:
    c = live_map[j]
    r = math.hypot(c['x'] - 3500, c['y'] - (-3500))
    print(f"  {j}: ({c['x']}, {c['y']}) rot={c['rot']} -> Radius from center = {r:.1f} mil")

print("\n4 Buffer ICs:")
for u in ['U11', 'U12', 'U13', 'U14']:
    c = live_map[u]
    print(f"  {u}: ({c['x']}, {c['y']}) rot={c['rot']}")

print("\nSample Resistors in the 4 Sectors:")
print(f"  Sector 1 (South): R8=({live_map['R8']['x']}, {live_map['R8']['y']})")
print(f"  Sector 2 (East):  R10=({live_map['R10']['x']}, {live_map['R10']['y']})")
print(f"  Sector 3 (West):  R12=({live_map['R12']['x']}, {live_map['R12']['y']})")
print(f"  Sector 4 (North): R14=({live_map['R14']['x']}, {live_map['R14']['y']})")

print("\nSub-board ESP32 Modules:")
print(f"  Sub 1 (South): U3=({live_map['U3']['x']}, {live_map['U3']['y']}), U4=({live_map['U4']['x']}, {live_map['U4']['y']})")
print(f"  Sub 2 (East):  U5=({live_map['U5']['x']}, {live_map['U5']['y']}), U6=({live_map['U6']['x']}, {live_map['U6']['y']})")
print(f"  Sub 3 (West):  U7=({live_map['U7']['x']}, {live_map['U7']['y']}), U8=({live_map['U8']['x']}, {live_map['U8']['y']})")
print(f"  Sub 4 (North): U9=({live_map['U9']['x']}, {live_map['U9']['y']}), U10=({live_map['U10']['x']}, {live_map['U10']['y']})")
