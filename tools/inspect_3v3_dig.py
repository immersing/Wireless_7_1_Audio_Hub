import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const p3v3Pads = (pads || []).filter(p => p.net === '+3V3_DIG');
const p3v3Tracks = (tracks || []).filter(t => t.net === '+3V3_DIG');
const p3v3Vias = (vias || []).filter(v => v.net === '+3V3_DIG');

return {
    padCount: p3v3Pads.length,
    trackCount: p3v3Tracks.length,
    viaCount: p3v3Vias.length,
    pads: p3v3Pads.map(p => ({ x: p.x, y: p.y, layer: p.layer, id: p.primitiveId }))
};
'''
r = execute(code)['result']
print(f"+3V3_DIG: {r['padCount']} pads, {r['trackCount']} tracks, {r['viaCount']} vias")
