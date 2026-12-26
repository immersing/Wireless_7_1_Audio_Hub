import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

res = execute('''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const mcuCaps = ['C30','C31','C32','C33','C34','C35','C36','C37','C38','C39','C40','C41','C42','C43','C44','C45','C46','C47','C48','C49','C50','C51'];
return comps.filter(c => mcuCaps.includes(c.designator)).map(c => ({
    des: c.designator,
    pads: c.pads ? c.pads.map(p => ({num: p.padNumber, net: p.net})) : []
}));
''')
for item in sorted(res['result'], key=lambda x: int(x['des'][1:])):
    nets = [p['net'] for p in item['pads'] if p['net'] != 'GND']
    print(f"{item['des']}: {nets}")
