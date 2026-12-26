import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();

const box = { minX: 3350, maxX: 3700, minY: -2850, maxY: -2200 };

const localPads = (pads || []).filter(p => p.x >= box.minX && p.x <= box.maxX && p.y >= box.minY && p.y <= box.maxY);
const localTracks = (tracks || []).filter(t => [1, 16].includes(t.layer) && 
    ((t.startX >= box.minX && t.startX <= box.maxX && t.startY >= box.minY && t.startY <= box.maxY) ||
     (t.endX >= box.minX && t.endX <= box.maxX && t.endY >= box.minY && t.endY <= box.maxY)));

return {
    pads: localPads.map(p => ({ net: p.net, x: p.x, y: p.y, layer: p.layer })),
    tracks: localTracks.map(t => ({ net: t.net, layer: t.layer, sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY }))
};
'''
res = execute(code)['result']
print(f"Local pads: {len(res['pads'])}, tracks: {len(res['tracks'])}")
for t in res['tracks']:
    print(f"  L{t['layer']} Net {t['net']}: ({t['sx']:.1f}, {t['sy']:.1f}) -> ({t['ex']:.1f}, {t['ey']:.1f})")
