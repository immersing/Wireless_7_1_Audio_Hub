import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compList = (comps || []).map(c => ({{
    des: c.getState_Designator(),
    device: c.getState_DeviceTitle ? c.getState_DeviceTitle() : '',
    footprint: c.getState_FootprintTitle ? c.getState_FootprintTitle() : '',
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation(),
    layer: c.getState_Layer()
}}));

return {{ totalComps: compList.length, compList }};
'''

res = execute(code)
data = res['result']
print(f"Total components on PCB4: {data['totalComps']}")

# Let's see all components starting with J, P, H, or anything connector-like
conns = [c for c in data['compList'] if c['des'].startswith('J') or c['des'].startswith('P') or c['des'].startswith('H')]
print("\nConnectors on PCB4:")
for c in sorted(conns, key=lambda x: x['des']):
    print(f"  {c['des']:10s}: footprint={c['footprint']:25s} pos=({c['x']:7.1f}, {c['y']:7.1f}) rot={c['rot']:5.1f} layer={c['layer']}")

# Also let's list all designators on PCB4
print("\nAll designators on PCB4:")
des_list = sorted([c['des'] for c in data['compList']])
print(", ".join(des_list))
