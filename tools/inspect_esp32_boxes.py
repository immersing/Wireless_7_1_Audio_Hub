import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const uComps = ['U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'U9', 'U10'];
const res = {};
for (const name of uComps) {
    const c = (comps || []).find(x => x.designator === name);
    if (c) {
        const cPads = pads.filter(p => p.primitiveId.startsWith(c.primitiveId));
        const xs = cPads.map(p => p.x);
        const ys = cPads.map(p => p.y);
        res[name] = {
            pos: [c.x, c.y],
            rot: c.rotation,
            padMinX: Math.min(...xs),
            padMaxX: Math.max(...xs),
            padMinY: Math.min(...ys),
            padMaxY: Math.max(...ys),
        };
    }
}
return res;
'''
r = execute(code)['result']
for k, v in r.items():
    print(k, v)
