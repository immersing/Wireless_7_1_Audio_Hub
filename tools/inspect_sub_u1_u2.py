import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB3_TAB = 'b7b1a4bb2069f4e7@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB3_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const u1 = comps.find(c => c.getState_Designator() === 'U1');
const u2 = comps.find(c => c.getState_Designator() === 'U2');
const p1 = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u1.getState_PrimitiveId());
const p2 = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u2.getState_PrimitiveId());

return {{
    u1: p1.map(p => ({{ num: p.getState_PadNumber(), net: p.getState_Net(), x: p.getState_X(), y: p.getState_Y() }})),
    u2: p2.map(p => ({{ num: p.getState_PadNumber(), net: p.getState_Net(), x: p.getState_X(), y: p.getState_Y() }}))
}};
'''
res = execute(code)
print("U1 on PCB3:")
for p in res['result']['u1']:
    print(f"  Pin {p['num']}: {p['net']} at ({p['x']}, {p['y']})")
print("\nU2 on PCB3:")
for p in res['result']['u2']:
    print(f"  Pin {p['num']}: {p['net']} at ({p['x']}, {p['y']})")
