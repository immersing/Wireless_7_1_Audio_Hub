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
        x: c.x, y: c.y, rot: c.rotation,
        pads: pads.map(p => ({
            x: p.x, y: p.y,
            w: (p.pad && typeof p.pad[1] === 'number') ? p.pad[1] : 20,
            h: (p.pad && typeof p.pad[2] === 'number') ? p.pad[2] : 20
        }))
    };
}
return res;
'''
r = execute(code, timeout=60)['result']

# Compute bounds in python:
bounds = {}
for des, info in r.items():
    pads = info['pads']
    if not pads:
        # fallback to point
        bounds[des] = {'minX': info['x'] - 20, 'maxX': info['x'] + 20, 'minY': info['y'] - 20, 'maxY': info['y'] + 20}
        continue
    minX = min(p['x'] - p['w']/2 for p in pads)
    maxX = max(p['x'] + p['w']/2 for p in pads)
    minY = min(p['y'] - p['h']/2 for p in pads)
    maxY = max(p['y'] + p['h']/2 for p in pads)
    
    # Silkscreen / courtyard margin: add 15 mil around pads:
    bounds[des] = {
        'minX': minX - 15.0,
        'maxX': maxX + 15.0,
        'minY': minY - 15.0,
        'maxY': maxY + 15.0,
        'cx': info['x'],
        'cy': info['y']
    }

overlaps = []
des_list = sorted(bounds.keys())
for i in range(len(des_list)):
    d1 = des_list[i]
    b1 = bounds[d1]
    for j in range(i + 1, len(des_list)):
        d2 = des_list[j]
        b2 = bounds[d2]
        if not (b1['maxX'] < b2['minX'] or b1['minX'] > b2['maxX'] or b1['maxY'] < b2['minY'] or b1['minY'] > b2['maxY']):
            overlap_w = min(b1['maxX'], b2['maxX']) - max(b1['minX'], b2['minX'])
            overlap_h = min(b1['maxY'], b2['maxY']) - max(b1['minY'], b2['minY'])
            overlaps.append((d1, d2, round(overlap_w, 1), round(overlap_h, 1)))

print(f"Total overlapping component courtyard/outline pairs (with 15 mil margin): {len(overlaps)}")
for d1, d2, ow, oh in overlaps[:30]:
    print(f"  {d1:12s} overlapping {d2:12s}: overlap = {ow} x {oh} mil")
