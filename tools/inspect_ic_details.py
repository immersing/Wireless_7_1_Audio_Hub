import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const target = ['U1', 'U2', 'U11', 'U12', 'U13', 'U14', 'U16', 'U17', 'U18'];
return comps.filter(c => target.includes(c.designator)).map(c => ({
    des: c.designator,
    name: c.name,
    other: c.otherProperty,
    pads: (c.pads || []).map(p => ({ pad: p.padNumber, net: p.net }))
}));
'''
r = execute(code)['result']
for x in r:
    nets = sorted(set(p['net'] for p in x['pads'] if p['net']))
    print(f"\n{x['des']}: name={x['name']} other={x['other']}")
    print(f"  Nets: {nets[:10]}")
