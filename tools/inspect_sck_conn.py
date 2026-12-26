import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const sckPads = (pads || []).filter(p => p.net === 'S1_BT1_SCK');
const sckTracks = (tracks || []).filter(t => t.net === 'S1_BT1_SCK');
const sckVias = (vias || []).filter(v => v.net === 'S1_BT1_SCK');

return {
    pads: sckPads.map(p => ({ x: p.x, y: p.y, layer: p.layer, id: p.primitiveId })),
    vias: sckVias.map(v => ({ x: v.x, y: v.y })),
    trackEnds: sckTracks.slice(0, 3).concat(sckTracks.slice(-3)).map(t => ({
        layer: t.layer, sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY
    }))
};
'''
r = execute(code)['result']
print("Pads:", r['pads'])
print("Vias:", r['vias'])
print("Track ends:", r['trackEnds'])
