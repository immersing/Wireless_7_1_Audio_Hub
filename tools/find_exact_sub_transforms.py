import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const subComps = {
    1: ['U3', 'U4', 'J_SUB1', 'H1', 'H2'],
    2: ['U6', 'U5', 'J_SUB2', 'H4', 'H3'],
    3: ['U7', 'U8', 'J_SUB3', 'H5', 'H6'],
    4: ['U10', 'U9', 'J_SUB4', 'H8', 'H7']
};
const res = {};
for (const [s, cnames] of Object.entries(subComps)) {
    res[s] = cnames.map(name => {
        const c = comps.find(x => x.designator === name);
        return { des: name, x: c ? c.x : null, y: c ? c.y : null, rot: c ? c.rotation : null };
    });
}
return res;
'''
r = execute(code)['result']

sub1 = r['1']
for s in [2, 3, 4]:
    sub_curr = r[str(s)]
    print(f"\n=== SUB 1 -> SUB {s} ===")
    # Fit [x2, y2] = [x1, y1] @ [[a, b], [c, d]] + [tx, ty]
    # For rigid rotation:
    # Option A: rot = +90: x2 = -y1 + tx, y2 = x1 + ty
    # Option B: rot = -90 (270): x2 = y1 + tx, y2 = -x1 + ty
    # Option C: rot = 180: x2 = -x1 + tx, y2 = -y1 + ty
    # Option D: rot = 0: x2 = x1 + tx, y2 = y1 + ty
    for name, op in [
        ('0 deg', lambda x, y, tx, ty: (x + tx, y + ty)),
        ('90 deg CCW', lambda x, y, tx, ty: (-y + tx, x + ty)),
        ('180 deg', lambda x, y, tx, ty: (-x + tx, -y + ty)),
        ('270 deg (90 CW)', lambda x, y, tx, ty: (y + tx, -x + ty)),
    ]:
        # calculate best tx, ty
        tx_list = []
        ty_list = []
        for i in range(len(sub1)):
            x1, y1 = sub1[i]['x'], sub1[i]['y']
            x2, y2 = sub_curr[i]['x'], sub_curr[i]['y']
            if name == '0 deg':
                tx_list.append(x2 - x1); ty_list.append(y2 - y1)
            elif name == '90 deg CCW':
                tx_list.append(x2 + y1); ty_list.append(y2 - x1)
            elif name == '180 deg':
                tx_list.append(x2 + x1); ty_list.append(y2 + y1)
            elif name == '270 deg (90 CW)':
                tx_list.append(x2 - y1); ty_list.append(y2 + x1)
        tx = sum(tx_list) / len(tx_list)
        ty = sum(ty_list) / len(ty_list)
        max_err = max(math.hypot(op(sub1[i]['x'], sub1[i]['y'], tx, ty)[0] - sub_curr[i]['x'],
                                 op(sub1[i]['x'], sub1[i]['y'], tx, ty)[1] - sub_curr[i]['y'])
                      for i in range(len(sub1)))
        if max_err < 10.0:
            print(f"  MATCH: {name:15s} tx={tx:10.4f}, ty={ty:10.4f}, max_err={max_err:.3f} mil")
            for i in range(len(sub1)):
                pred_x, pred_y = op(sub1[i]['x'], sub1[i]['y'], tx, ty)
                print(f"    {sub1[i]['des']:6s} -> {sub_curr[i]['des']:6s}: act=({sub_curr[i]['x']:.2f}, {sub_curr[i]['y']:.2f}) pred=({pred_x:.2f}, {pred_y:.2f}) diff={math.hypot(pred_x-sub_curr[i]['x'], pred_y-sub_curr[i]['y']):.3f} mil")
