import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const allPads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of allPads) padMap[p.primitiveId] = p;

const res = {};
for (const c of comps) {
    const pads = (c.pads || []).map(cp => padMap[c.primitiveId + cp.primitiveId]);
    res[c.designator] = {
        name: c.name,
        footprint: c.footprint,
        nets: pads.map(p => p ? p.net : '')
    };
}
return res;
'''
r = execute(code)['result']
with open('tools/mb_component_details.json', 'w') as f:
    json.dump(r, f, indent=2)
print("Saved all component details to tools/mb_component_details.json")
