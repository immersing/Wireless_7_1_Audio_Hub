import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const targetNames = ['J_MB1', 'J_SUB1', 'J_MB2', 'J_SUB2', 'J_MB3', 'J_SUB3', 'J_MB4', 'J_SUB4'];
const res = {};
for (const c of comps) {
    if (targetNames.includes(c.designator)) {
        const pDetails = [];
        for (const p of c.pads) {
            const padObj = await eda.pcb_PrimitivePad.get(p.primitiveId);
            pDetails.push({
                pad: p.padNumber,
                net: p.net,
                x: padObj ? padObj.x : null,
                y: padObj ? padObj.y : null
            });
        }
        res[c.designator] = {
            x: c.x,
            y: c.y,
            rot: c.rotation,
            pads: pDetails
        };
    }
}
return res;
'''
r = execute(code)
data = r.get('result', {})

for cname in ['J_MB1', 'J_SUB1', 'J_MB2', 'J_SUB2', 'J_MB3', 'J_SUB3', 'J_MB4', 'J_SUB4']:
    info = data.get(cname, {})
    print(f"=== {cname}: pos=({info.get('x')}, {info.get('y')}), rot={info.get('rot')} ===")
    plist = info.get('pads', [])
    for p in plist[:4]:
        print(f"  Pad {p['pad']}: net={p['net']}, pos=({p['x']}, {p['y']})")

