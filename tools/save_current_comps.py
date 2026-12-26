import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

return {
    comps: (comps || []).map(c => ({
        des: c.designator,
        x: c.x,
        y: c.y,
        rot: c.rotation,
        layer: c.layer
    })),
    tracksCount: (tracks || []).length,
    viasCount: (vias || []).length
};
'''
res = execute(code)['result']
print(f"Components: {len(res['comps'])}, Tracks: {res['tracksCount']}, Vias: {res['viasCount']}")
with open('tools/user_current_state_before_routing.json', 'w') as f:
    json.dump(res['comps'], f, indent=2)
print("Saved tools/user_current_state_before_routing.json")
