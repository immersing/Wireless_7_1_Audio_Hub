import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const target = ['J1', 'J2', 'J3', 'SW_BOOT', 'SW_NRST', 'Y1', 'X2'];
return comps.filter(c => target.includes(c.designator)).map(c => ({
    des: c.designator,
    name: c.name,
    x: c.x,
    y: c.y,
    pads: (c.pads || []).map(p => ({ pad: p.padNumber, net: p.net }))
}));
'''
r = execute(code)['result']
for x in r:
    nets = sorted(set(p['net'] for p in x['pads'] if p['net']))
    print(f"{x['des']:8s}: name={x['name']} at ({x['x']}, {x['y']}) nets={nets}")
