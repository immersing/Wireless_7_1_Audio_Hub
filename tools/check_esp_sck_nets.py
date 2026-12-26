import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();

const res = {};
for (const u of ['U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'U9', 'U10']) {
    const c = comps.find(x => x.designator === u);
    if (!c) continue;
    const cp = (pads || []).filter(p => p.primitiveId.startsWith(c.primitiveId));
    const sckPad = cp.find(p => p.padNumber === '30');
    res[u] = {
        sckNet: sckPad ? sckPad.net : null,
        x: c.x, y: c.y, rot: c.rotation
    };
}
return res;
'''
r = execute(code)['result']
for u, d in sorted(r.items()):
    print(f"{u:4s}: SCK Net = {d['sckNet']:15s} | ({d['x']:.1f}, {d['y']:.1f}) rot={d['rot']}")
