import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
async function checkBoard(uuid) {
    await eda.dmt_EditorControl.openDocument(uuid);
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    const list = [];
    for (let c of (comps || [])) {
        const id = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
        const des = c.getState_Designator ? c.getState_Designator() : c.designator;
        const x = c.getState_X ? c.getState_X() : c.x;
        const y = c.getState_Y ? c.getState_Y() : c.y;
        const rot = c.getState_Rotation ? c.getState_Rotation() : c.rotation;
        const layer = c.getState_Layer ? c.getState_Layer() : c.layer;
        const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id);
        const pinCoords = (pins || []).map(p => ({
            num: p.getState_Number ? p.getState_Number() : p.number,
            x: p.getState_X ? p.getState_X() : p.x,
            y: p.getState_Y ? p.getState_Y() : p.y,
            w: p.getState_Width ? p.getState_Width() : 40,
            h: p.getState_Height ? p.getState_Height() : 40
        }));
        list.push({ des, x, y, rot, layer, pinCoords });
    }
    return list;
}

const mainComps = await checkBoard('027b6b7444b161e0');
const subComps = await checkBoard('b7b1a4bb2069f4e7');
return { mainComps, subComps };
'''

res = execute(code, timeout=60)
data = res.get('result', {})
main_comps = data.get('mainComps', [])
sub_comps = data.get('subComps', [])
print(f"Main comps: {len(main_comps)}")
print(f"Sub comps: {len(sub_comps)}")

def check_overlaps(comps, board_name):
    print(f"\n--- Checking {board_name} ---")
    overlaps = []
    for i in range(len(comps)):
        c1 = comps[i]
        p1 = c1['pinCoords']
        if not p1:
            continue
        xs1 = [p['x'] for p in p1]
        ys1 = [p['y'] for p in p1]
        bbox1 = (min(xs1) - 15, max(xs1) + 15, min(ys1) - 15, max(ys1) + 15)
        for j in range(i + 1, len(comps)):
            c2 = comps[j]
            if c1['layer'] != c2['layer']:
                continue
            p2 = c2['pinCoords']
            if not p2:
                continue
            xs2 = [p['x'] for p in p2]
            ys2 = [p['y'] for p in p2]
            bbox2 = (min(xs2) - 15, max(xs2) + 15, min(ys2) - 15, max(ys2) + 15)
            # Check bbox overlap
            if not (bbox1[1] < bbox2[0] or bbox1[0] > bbox2[1] or bbox1[3] < bbox2[2] or bbox1[2] > bbox2[3]):
                # Now check exact pad-pad distance
                min_pad_dist = 999999
                for pad1 in p1:
                    for pad2 in p2:
                        dx = pad1['x'] - pad2['x']
                        dy = pad1['y'] - pad2['y']
                        dist = (dx*dx + dy*dy)**0.5
                        if dist < min_pad_dist:
                            min_pad_dist = dist
                overlaps.append({
                    'c1': c1['des'],
                    'c2': c2['des'],
                    'min_pad_dist': round(min_pad_dist, 1),
                    'c1_pos': (c1['x'], c1['y']),
                    'c2_pos': (c2['x'], c2['y'])
                })
    print(f"Total overlapping pairs: {len(overlaps)}")
    for o in overlaps:
        print(f"  Overlap: {o['c1']} and {o['c2']}, min pad dist: {o['min_pad_dist']} mil, pos1: {o['c1_pos']}, pos2: {o['c2_pos']}")
    return overlaps

check_overlaps(main_comps, "MAIN_BOARD")
check_overlaps(sub_comps, "SUB_BOARD")
