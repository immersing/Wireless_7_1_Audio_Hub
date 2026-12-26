import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const j4 = comps.find(c => c.designator === 'J_SUB4');
const cp = pads.filter(p => p.primitiveId.startsWith(j4.primitiveId));
return cp.map(p => ({ pin: p.padNumber, net: p.net, x: p.x, y: p.y }));
'''
pads = execute(code)['result']
pads.sort(key=lambda x: int(x['pin']) if x['pin'].isdigit() else 99)
print("=== J_SUB4 PADS ===")
for p in pads:
    print(f"Pin {p['pin']:2s} | {p['net']:15s} | ({p['x']:.2f}, {p['y']:.2f})")
