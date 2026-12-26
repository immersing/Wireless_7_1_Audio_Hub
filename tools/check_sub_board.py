import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

code = '''
await eda.dmt_EditorControl.activateDocument('ad2edd37337d9701@1361ff43d7ccc45817ceaaab10337bf42e5bc39265c73d2827665c5762cf0c64');

const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const pours = await eda.pcb_PrimitivePour.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const outlineLines = (lines || []).filter(l => l.layer === 11).map(l => ({
    x1: l.startX, y1: l.startY, x2: l.endX, y2: l.endY
}));

const pourList = (pours || []).map(p => ({
    id: p.primitiveId, name: p.pourName, layer: p.layer, net: p.net
}));

const compList = (comps || []).map(c => ({
    des: c.designator,
    name: c.name,
    x: c.x,
    y: c.y,
    rot: c.rotation,
    id: c.primitiveId
}));

return {
    outlineLines,
    pours: pourList,
    totalComps: compList.length,
    components: compList,
    mountingHoles: (pads || []).filter(p => p.padNumber && p.padNumber.startsWith('MH')).map(p => ({
        id: p.padNumber, x: p.x, y: p.y
    }))
};
'''

res = execute(code)
print(json.dumps(res['result'], indent=2, ensure_ascii=False))
