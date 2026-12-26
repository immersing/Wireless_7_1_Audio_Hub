import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const targetPadIds = [
    'ced0417d6403e8ffe45', // U2.30
    'ced0417d6403e8ffe40', // U2.25
    '7796c2e4b787d2a5e390', // U1.84
    '75aa89d0b42b999ae14', // C32.2
    '7796c2e4b787d2a5e345', // U1.39
    '7796c2e4b787d2a5e358'  // U1.52
];

const targetPads = (pads || []).filter(p => targetPadIds.includes(p.primitiveId));
const p3v3Tracks = (tracks || []).filter(t => t.net === '+3V3_DIG');
const p3v3Vias = (vias || []).filter(v => v.net === '+3V3_DIG');

return {
    targets: targetPads.map(p => ({ id: p.primitiveId, x: p.x, y: p.y, layer: p.layer })),
    tracks: p3v3Tracks.map(t => ({ sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY, layer: t.layer })),
    vias: p3v3Vias.map(v => ({ x: v.x, y: v.y }))
};
'''
r = execute(code)['result']
print(f"Found {len(r['targets'])} targets.")
for t in r['targets']:
    px, py = t['x'], t['y']
    # find closest track endpoint or via
    best_d = 999
    best_obj = None
    for tr in r['tracks']:
        if tr['layer'] == t['layer']:
            d1 = math.hypot(tr['sx'] - px, tr['sy'] - py)
            d2 = math.hypot(tr['ex'] - px, tr['ey'] - py)
            if d1 < best_d and d1 > 0.1:
                best_d = d1; best_obj = ('track_s', tr['sx'], tr['sy'])
            if d2 < best_d and d2 > 0.1:
                best_d = d2; best_obj = ('track_e', tr['ex'], tr['ey'])
    for v in r['vias']:
        d = math.hypot(v['x'] - px, v['y'] - py)
        if d < best_d and d > 0.1:
            best_d = d; best_obj = ('via', v['x'], v['y'])
    print(f"Pad ({px:.2f}, {py:.2f}) -> closest {best_obj}: dist={best_d:.2f} mil")
