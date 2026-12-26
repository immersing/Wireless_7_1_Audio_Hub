import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('0e2f0deeff3b3b29');
const comps = await eda.sch_PrimitiveComponent.getAll();
const u3 = comps.find(c => c.designator === 'U3');
const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(u3.primitiveId);
return (pins || []).map(p => ({
    pin: p.pinNumber,
    name: p.name,
    net: p.net,
    x: p.x,
    y: p.y
}));
'''
r = execute(code)['result']
for p in r:
    if p.get('net'):
        print(f"Pin {p['pin']:2s} ({p['name']:12s}): net = {p['net']}")
