import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const drcRes = await eda.pcb_Drc.check(true, true, true);
const clr = (drcRes || []).find(r => r.name === 'Clearance Error');
if (!clr) return [];
const res = [];
for (const sub of (clr.list || [])) {
    for (const item of (sub.list || [])) {
        res.push({
            type: sub.name,
            obj1: item.obj1 ? (item.obj1.suffix || item.obj1.typeName) : '',
            obj2: item.obj2 ? (item.obj2.suffix || item.obj2.typeName) : '',
            pos: item.pos,
            dist: item.explanation ? item.explanation.param : null
        });
    }
}
return res;
'''
errors = execute(code, timeout=60)['result']
print(f"Total clearance errors: {len(errors)}")

# Group by pairs of components:
comp_pairs = {}
for e in errors:
    # extract designator from suffix like "(+3V3_DIG): U1_52" or "(GND): C1_1"
    import re
    m1 = re.search(r':\s*([A-Za-z0-9_]+)_', e['obj1'])
    m2 = re.search(r':\s*([A-Za-z0-9_]+)_', e['obj2'])
    c1 = m1.group(1) if m1 else e['obj1']
    c2 = m2.group(1) if m2 else e['obj2']
    pair = tuple(sorted([c1, c2]))
    comp_pairs[pair] = comp_pairs.get(pair, 0) + 1

print("\nColliding component pairs:")
for pair, count in sorted(comp_pairs.items(), key=lambda x: x[1], reverse=True):
    print(f"  {pair[0]:15s} <--> {pair[1]:15s}: {count} clearance violations")
