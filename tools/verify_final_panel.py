import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const outlineLines = (lines || []).filter(l => l.layer === 11);
const pads = await eda.pcb_PrimitivePad.getAll();
const nets = await eda.pcb_Net.getAll();
const copperLayers = await eda.pcb_Layer.getCopperLayers();

let netSet = new Set();
for (const p of pads) {
    if (p.net) netSet.add(p.net);
}

return {
    compCount: comps.length,
    outlineLineCount: outlineLines.length,
    padCount: pads.length,
    distinctNetsOnPads: netSet.size,
    totalNetsInProject: nets ? nets.length : 0,
    copperLayerCount: copperLayers ? copperLayers.length : 0
};
'''

res = execute(code)['result']
print(json.dumps(res, indent=2, ensure_ascii=False))
