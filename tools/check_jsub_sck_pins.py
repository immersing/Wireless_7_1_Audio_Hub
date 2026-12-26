import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();

const res = {};
for (const j of ['J_SUB1', 'J_SUB2', 'J_SUB3', 'J_SUB4']) {
    const c = comps.find(x => x.designator === j);
    if (!c) continue;
    const cp = (pads || []).filter(p => p.primitiveId.startsWith(c.primitiveId));
    res[j] = cp.map(p => ({ pin: p.padNumber, net: p.net, x: p.x, y: p.y }));
}
return res;
'''
r = execute(code)['result']
for j, plist in sorted(r.items()):
    plist.sort(key=lambda x: int(x['pin']) if x['pin'].isdigit() else 99)
    print(f"\n=== {j} PADS ===")
    for p in plist:
        if 'SCK' in p['net']:
            print(f"  Pin {p['pin']:2s} | {p['net']:15s} | ({p['x']:.1f}, {p['y']:.1f})")
