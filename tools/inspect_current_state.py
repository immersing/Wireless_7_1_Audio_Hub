import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({
    des: c.designator,
    x: c.x,
    y: c.y,
    rot: c.rotation
}));
'''
curr = execute(code)['result']
print(f"Current PCB has {len(curr)} components.")

with open('tools/user_adjusted_positions_separated.json') as f:
    target = json.load(f)

curr_dict = {c['des']: c for c in curr}
diffs = []
for t in target:
    des = t['des']
    if des in curr_dict:
        c = curr_dict[des]
        dx = c['x'] - t['x']
        dy = c['y'] - t['y']
        drot = c['rot'] - t['rot']
        if abs(dx) > 0.1 or abs(dy) > 0.1 or abs(drot) > 0.1:
            diffs.append((des, dx, dy, drot, t, c))

print(f"Total diffs: {len(diffs)}")
for d in diffs[:10]:
    print(f"{d[0]}: dx={d[1]:.2f}, dy={d[2]:.2f}, drot={d[3]:.2f}")
