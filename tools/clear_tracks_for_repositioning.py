import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// Delete all copper lines on layers 1, 2, 15, 16:
const lines = await eda.pcb_PrimitiveLine.getAll();
const copperLines = (lines || []).filter(l => [1, 2, 15, 16].includes(l.layer));
if (copperLines.length > 0) {
    await eda.pcb_PrimitiveLine.delete(copperLines.map(l => l.primitiveId));
}

// Delete all vias:
const vias = await eda.pcb_PrimitiveVia.getAll();
if (vias.length > 0) {
    await eda.pcb_PrimitiveVia.delete(vias.map(v => v.primitiveId));
}

await eda.pcb_Document.save();
return {
    deletedLines: copperLines.length,
    deletedVias: vias.length
};
'''
r = execute(code)['result']
print("Cleared old routing tracks and vias:", r)
