import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const box = { minX: 3400, maxX: 3650, minY: -2850, maxY: -2200 };

const l16 = (tracks || []).filter(t => t.layer === 16 &&
    ((t.startX >= box.minX && t.startX <= box.maxX && t.startY >= box.minY && t.startY <= box.maxY) ||
     (t.endX >= box.minX && t.endX <= box.maxX && t.endY >= box.minY && t.endY <= box.maxY)));

const v = (vias || []).filter(v => v.x >= box.minX && v.x <= box.maxX && v.y >= box.minY && v.y <= box.maxY);

return {
    tracks: l16.map(t => ({ net: t.net, sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY, w: t.lineWidth })),
    vias: v.map(v => ({ net: v.net, x: v.x, y: v.y }))
};
'''
r = execute(code)['result']
print(f"L16 tracks in USB PHY box: {len(r['tracks'])}, vias: {len(r['vias'])}")
for t in r['tracks']:
    print(f"  {t['net']}: ({t['sx']:.1f}, {t['sy']:.1f}) -> ({t['ex']:.1f}, {t['ey']:.1f})")
