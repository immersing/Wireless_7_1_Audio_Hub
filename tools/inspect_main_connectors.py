import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const sockets = comps.filter(c => ['J_MB1', 'J_MB2', 'J_MB3', 'J_MB4'].includes(c.getState_Designator()));

const res = {};
for (const s of sockets) {
    const des = s.getState_Designator();
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(s.getState_PrimitiveId());
    res[des] = {
        x: s.getState_X(),
        y: s.getState_Y(),
        rot: s.getState_Rotation(),
        pins: pins.map(p => ({
            num: parseInt(p.getState_PadNumber()) || p.getState_PadNumber(),
            net: p.getState_Net(),
            x: p.getState_X(),
            y: p.getState_Y()
        })).sort((a,b) => a.num - b.num)
    };
}
return res;
'''

res = execute(code)
data = res['result']
for name in ['J_MB1', 'J_MB2', 'J_MB3', 'J_MB4']:
    info = data.get(name)
    if not info:
        continue
    print(f"\n=== {name} at ({info['x']:.1f}, {info['y']:.1f}, rot={info['rot']:.1f}) ===")
    for p in info['pins']:
        print(f"  Pin {p['num']:2d}: {p['net']}")
