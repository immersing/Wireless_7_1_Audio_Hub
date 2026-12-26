import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const allPads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of allPads) padMap[p.primitiveId] = p;

const targets = ['U11', 'U12', 'U13', 'U14'];
const res = {};
for (const des of targets) {
    const c = comps.find(x => x.designator === des);
    res[des] = (c.pads || []).map(cp => {
        const p = padMap[c.primitiveId + cp.primitiveId];
        return { pad: cp.padNumber, net: p ? p.net : '' };
    });
}
return res;
'''
r = execute(code)['result']
for des, plist in r.items():
    print(f"\n=== {des} (74LVC125) ===")
    for p in plist:
        print(f"  pin {p['pad']:2s}: {p['net']}")
