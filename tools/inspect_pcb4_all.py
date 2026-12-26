import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
return comps.map(c => ({{
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation(),
    layer: c.getState_Layer()
}}));
'''

res = execute(code)
comps = res['result']
print(f"Total components on PCB4: {len(comps)}")
layer1 = [c for c in comps if c['layer'] == 1]
layer2 = [c for c in comps if c['layer'] == 2]
print(f"Top layer (1): {len(layer1)} comps")
print(f"Bottom layer (2): {len(layer2)} comps")

print("\nKey ICs, Connectors, Inductors on PCB4:")
for c in sorted(comps, key=lambda x: x['des']):
    if c['des'].startswith('U') or c['des'].startswith('J') or c['des'].startswith('L'):
        print(f"  {c['des']:8s}: pos=({c['x']:7.1f}, {c['y']:7.1f}) rot={c['rot']:5.1f} layer={c['layer']}")
