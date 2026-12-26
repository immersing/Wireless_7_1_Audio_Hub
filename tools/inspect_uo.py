import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const targetComps = comps.filter(c => {{
    const des = c.getState_Designator();
    return des.startsWith('Uo') || ['J1', 'J2', 'J3'].includes(des);
}});

const res = [];
for (const c of targetComps) {{
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
    res.push({{
        des: c.getState_Designator(),
        footprint: c.getState_FootprintTitle ? c.getState_FootprintTitle() : '',
        device: c.getState_DeviceTitle ? c.getState_DeviceTitle() : '',
        x: c.getState_X(),
        y: c.getState_Y(),
        rot: c.getState_Rotation(),
        layer: c.getState_Layer(),
        pinCount: pins.length,
        pins: pins.map(p => ({{ num: p.getState_PadNumber(), net: p.getState_Net(), x: p.getState_X(), y: p.getState_Y() }}))
    }});
}}
return res;
'''

res = execute(code)
for item in res['result']:
    print(f"=== {item['des']} ({item['device']} | {item['footprint']}) ===")
    print(f"Pos: ({item['x']}, {item['y']}), rot: {item['rot']}, pinCount: {item['pinCount']}")
    for p in item['pins']:
        print(f"  Pin {p['num']}: {p['net']}")
