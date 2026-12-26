import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB3_TAB = 'b7b1a4bb2069f4e7@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB3_TAB}');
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
return compList;
'''

res = execute(code)
compList = res['result']
print(f"Total components on PCB3: {len(compList)}")
for c in sorted(compList, key=lambda x: x['des']):
    print(f"{c['des']:8s}: pos=({c['x']:7.1f}, {c['y']:7.1f}) rot={c['rot']:5.1f} dev={c['device']}")
