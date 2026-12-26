import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 1. Fetch relative pad offsets for all 137 Main Board components from PCB4
code = '''
await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const rel_data = {};
for (let c of (comps || [])) {
    const des = c.getState_Designator ? c.getState_Designator() : c.designator;
    const cx = c.getState_X ? c.getState_X() : c.x;
    const cy = c.getState_Y ? c.getState_Y() : c.y;
    const id = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id);
    rel_data[des] = (pins || []).map(p => ({
        dx: (p.getState_X ? p.getState_X() : p.x) - cx,
        dy: (p.getState_Y ? p.getState_Y() : p.y) - cy
    }));
}
return rel_data;
'''
res = execute(code, timeout=60)
pad_offsets = res.get('result', {})
print(f"Retrieved pad offsets for {len(pad_offsets)} MB components.")

with open('tools/mb_symmetric_100x100_layout.json') as f:
    layout = json.load(f)

comps = list(layout.keys())
overlaps = []
for i in range(len(comps)):
    c1 = comps[i]
    pos1 = layout[c1]
    pads1 = pad_offsets.get(c1, [])
    abs_p1 = [(pos1['x'] + p['dx'], pos1['y'] + p['dy']) for p in pads1]
    if not abs_p1: continue
    xs1 = [p[0] for p in abs_p1]
    ys1 = [p[1] for p in abs_p1]
    bbox1 = (min(xs1) - 10, max(xs1) + 10, min(ys1) - 10, max(ys1) + 10)
    for j in range(i + 1, len(comps)):
        c2 = comps[j]
        pos2 = layout[c2]
        pads2 = pad_offsets.get(c2, [])
        abs_p2 = [(pos2['x'] + p['dx'], pos2['y'] + p['dy']) for p in pads2]
        if not abs_p2: continue
        xs2 = [p[0] for p in abs_p2]
        ys2 = [p[1] for p in abs_p2]
        bbox2 = (min(xs2) - 10, max(xs2) + 10, min(ys2) - 10, max(ys2) + 10)
        if not (bbox1[1] < bbox2[0] or bbox1[0] > bbox2[1] or bbox1[3] < bbox2[2] or bbox1[2] > bbox2[3]):
            min_dist = 999999
            for p1 in abs_p1:
                for p2 in abs_p2:
                    d = ((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)**0.5
                    if d < min_dist:
                        min_dist = d
            overlaps.append((c1, c2, min_dist))

print(f"Calculated MB overlaps: {len(overlaps)}")
for o in overlaps:
    print(f"  Overlap {o[0]} - {o[1]}: min dist = {o[2]:.1f} mil")

if len(overlaps) == 0:
    print("\n>>> ZERO OVERLAPS ON MAIN BOARD! 100% CLEAN! <<<")
