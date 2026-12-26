import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('0e2f0deeff3b3b29');
const comps = await eda.sch_PrimitiveComponent.getAll();
const pins = await eda.sch_PrimitivePin ? await eda.sch_PrimitivePin.getAll() : [];
const wires = await eda.sch_PrimitiveWire ? await eda.sch_PrimitiveWire.getAll() : [];

return {
    comps: (comps || []).map(c => ({ des: c.designator, name: c.name, x: c.x, y: c.y })),
    wireCount: (wires || []).length
};
'''
r = execute(code)['result']
print("Page 7 comps:", r['comps'])
print("Wire count:", r['wireCount'])
