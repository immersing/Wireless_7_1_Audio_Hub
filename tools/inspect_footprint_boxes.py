import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const allPads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of allPads) padMap[p.primitiveId] = p;

const res = {};
for (const c of comps) {
    const pads = (c.pads || []).map(cp => padMap[c.primitiveId + cp.primitiveId]).filter(Boolean);
    if (pads.length === 0) continue;
    const xs = pads.map(p => p.x);
    const ys = pads.map(p => p.y);
    const minX = Math.min(...xs), maxX = Math.max(...xs);
    const minY = Math.min(...ys), maxY = Math.max(...ys);
    res[c.designator] = {
        cx: c.x, cy: c.y,
        w: Math.round(maxX - minX),
        h: Math.round(maxY - minY),
        padCount: pads.length
    };
}
return res;
'''
boxes = execute(code, timeout=60)['result']
print(f"Computed bounding boxes for {len(boxes)} components.")

key_comps = ['U1', 'U2', 'U11', 'U12', 'U13', 'U14', 'U16', 'U17', 'U18', 'J1', 'J2', 'J3', 'J_MB1', 'Y1', 'X2', 'D1', 'D2', 'L1', 'SW_BOOT', 'SW_NRST', 'R8', 'C1', 'TP1']
for k in key_comps:
    if k in boxes:
        print(f"  {k:8s}: pad span = {boxes[k]['w']} x {boxes[k]['h']} mil ({boxes[k]['padCount']} pads)")
