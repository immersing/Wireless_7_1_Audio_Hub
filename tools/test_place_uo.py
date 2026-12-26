import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

# Socket pairs:
# Pair 1 (South): Uo1 at (3612.5, -5000.0, rot=90), Uo2 at (3387.5, -5000.0, rot=270)
# Pair 2 (East):  Uo3 at (5000.0, -3387.5, rot=180), Uo4 at (5000.0, -3612.5, rot=0)
# Pair 3 (West):  Uo5 at (2000.0, -3612.5, rot=0), Uo6 at (2000.0, -3387.5, rot=180)
# Pair 4 (North): Uo7 at (3387.5, -2000.0, rot=270), Uo8 at (3612.5, -2000.0, rot=90)

uo_targets = {
    'Uo1': {'x': 3612.5, 'y': -5000.0, 'rot': 90.0},
    'Uo2': {'x': 3387.5, 'y': -5000.0, 'rot': 270.0},
    'Uo3': {'x': 5000.0, 'y': -3387.5, 'rot': 180.0},
    'Uo4': {'x': 5000.0, 'y': -3612.5, 'rot': 0.0},
    'Uo5': {'x': 2000.0, 'y': -3612.5, 'rot': 0.0},
    'Uo6': {'x': 2000.0, 'y': -3387.5, 'rot': 180.0},
    'Uo7': {'x': 3387.5, 'y': -2000.0, 'rot': 270.0},
    'Uo8': {'x': 3612.5, 'y': -2000.0, 'rot': 90.0},
}

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const existing = comps.filter(c => !c.getState_Designator().startsWith('Uo')).map(c => ({{
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation()
}}));

return {{ existing }};
'''
res = execute(code)
existing = res['result']['existing']

# Check distance between proposed Uo positions and existing components
conflicts = []
for des_uo, uo in uo_targets.items():
    for ex in existing:
        dx = abs(uo['x'] - ex['x'])
        dy = abs(uo['y'] - ex['y'])
        dist = (dx**2 + dy**2)**0.5
        if dist < 400.0:  # within 400 mil
            conflicts.append((des_uo, ex['des'], dist, ex['x'], ex['y']))

print(f"Conflicts / nearby components (< 400 mil): {len(conflicts)}")
for c in conflicts:
    print(f"  {c[0]} is near {c[1]} (dist={c[2]:.1f} mil, at {c[3]}, {c[4]})")
