import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 1. Query all components from active PCB
code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({
    des: c.designator,
    x: c.x,
    y: c.y,
    rot: c.rotation,
    layer: c.layer,
    footprint: c.footprint,
    device: c.device
}));
'''
res = execute(code)
current_comps = res.get('result', [])
print(f"Total components on PCB: {len(current_comps)}")

# Save the latest user positions immediately to a new backup and update user_adjusted_positions.json
with open('tools/user_adjusted_positions_latest.json', 'w', encoding='utf-8') as f:
    json.dump(current_comps, f, indent=2)

with open('tools/user_adjusted_positions.json', 'w', encoding='utf-8') as f:
    json.dump(current_comps, f, indent=2)

print("Saved latest component positions to tools/user_adjusted_positions.json!")

# Categorize components by board region:
# Main Board: X in [1827, 5173], Y in [-5173, -1827]
# Sub 4 (Top): Y > -1827
# Sub 1 (Bottom): Y < -5173
# Sub 3 (Left): X < 1827
# Sub 2 (Right): X > 5173

board_comps = {"Main": [], "Sub1_Bottom": [], "Sub2_Right": [], "Sub3_Left": [], "Sub4_Top": [], "Other": []}
for c in current_comps:
    x, y = c['x'], c['y']
    if 1827 <= x <= 5173 and -5173 <= y <= -1827:
        board_comps["Main"].append(c)
    elif y > -1827:
        board_comps["Sub4_Top"].append(c)
    elif y < -5173:
        board_comps["Sub1_Bottom"].append(c)
    elif x < 1827:
        board_comps["Sub3_Left"].append(c)
    elif x > 5173:
        board_comps["Sub2_Right"].append(c)
    else:
        board_comps["Other"].append(c)

for bname, clist in board_comps.items():
    print(f"\n{bname} count: {len(clist)}")
    des_list = sorted([c['des'] for c in clist])
    print(f"  Components: {des_list}")
