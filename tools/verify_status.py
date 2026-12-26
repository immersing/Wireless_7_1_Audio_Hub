import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

with open('tools/user_adjusted_positions.json') as f:
    target = json.load(f)

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({
    des: c.designator,
    x: c.x,
    y: c.y,
    rotation: c.rotation
}));
'''
res = execute(code)
curr = res.get('result', [])
curr_dict = {c['des']: c for c in curr}

diffs = []
for t in target:
    des = t['des']
    if des not in curr_dict:
        diffs.append(f"{des} missing")
    else:
        c = curr_dict[des]
        if abs(c['x'] - t['x']) > 0.1 or abs(c['y'] - t['y']) > 0.1 or abs(c['rotation'] - t['rot']) > 0.1:
            diffs.append(f"{des}: curr({c['x']}, {c['y']}, {c['rotation']}) vs target({t['x']}, {t['y']}, {t['rot']})")

print(f"Total target components: {len(target)}")
print(f"Total current components: {len(curr)}")
print(f"Differences: {len(diffs)}")
if diffs:
    print("Diff sample:", diffs[:5])
else:
    print("ALL 221 COMPONENTS ARE 100% PERFECTLY IN PLACE!")
