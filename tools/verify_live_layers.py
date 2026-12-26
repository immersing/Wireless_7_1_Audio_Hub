import sys, os, json, math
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
    res[c.designator] = {
        x: c.x, y: c.y, rot: c.rotation, layer: c.layer,
        pads: pads.map(p => ({
            x: p.x, y: p.y, layer: p.layer,
            w: (p.pad && typeof p.pad[1] === 'number') ? p.pad[1] : 20,
            h: (p.pad && typeof p.pad[2] === 'number') ? p.pad[2] : 20
        }))
    };
}
return res;
'''
r = execute(code, timeout=60)['result']

l1_cnt = sum(1 for v in r.values() if v['layer'] == 1)
l2_cnt = sum(1 for v in r.values() if v['layer'] == 2)
print(f"Total live components: {len(r)} (Layer 1 Top: {l1_cnt}, Layer 2 Bottom: {l2_cnt})")

# Collision check per layer:
for target_layer in [1, 2]:
    layer_name = "TOP" if target_layer == 1 else "BOTTOM"
    layer_comps = {k: v for k, v in r.items() if v['layer'] == target_layer}
    bounds = {}
    for des, info in layer_comps.items():
        pads = info['pads']
        if not pads:
            bounds[des] = {'minX': info['x'] - 20, 'maxX': info['x'] + 20, 'minY': info['y'] - 20, 'maxY': info['y'] + 20}
            continue
        minX = min(p['x'] - p['w']/2 for p in pads)
        maxX = max(p['x'] + p['w']/2 for p in pads)
        minY = min(p['y'] - p['h']/2 for p in pads)
        maxY = max(p['y'] + p['h']/2 for p in pads)
        bounds[des] = {'minX': minX - 15.0, 'maxX': maxX + 15.0, 'minY': minY - 15.0, 'maxY': maxY + 15.0}

    overlaps = []
    des_list = sorted(bounds.keys())
    for i in range(len(des_list)):
        d1 = des_list[i]
        b1 = bounds[d1]
        for j in range(i + 1, len(des_list)):
            d2 = des_list[j]
            b2 = bounds[d2]
            if not (b1['maxX'] < b2['minX'] or b1['minX'] > b2['maxX'] or b1['maxY'] < b2['minY'] or b1['minY'] > b2['maxY']):
                ow = round(min(b1['maxX'], b2['maxX']) - max(b1['minX'], b2['minX']), 1)
                oh = round(min(b1['maxY'], b2['maxY']) - max(b1['minY'], b2['minY']), 1)
                overlaps.append((d1, d2, ow, oh))

    print(f"LIVE Layer {target_layer} ({layer_name}): {len(layer_comps)} components, {len(overlaps)} overlaps")
    for d1, d2, ow, oh in overlaps:
        print(f"  {d1:12s} - {d2:12s}: {ow} x {oh} mil")
