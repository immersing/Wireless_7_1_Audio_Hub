import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const subNets = net => {
    if (!net) return false;
    if (net.startsWith('S1_') || net.startsWith('BT1_') || net.startsWith('BT2_')) return true;
    if (net.startsWith('S2_') || net.startsWith('BT3_') || net.startsWith('BT4_')) return true;
    if (net.startsWith('S3_') || net.startsWith('BT5_') || net.startsWith('BT6_')) return true;
    if (net.startsWith('S4_') || net.startsWith('BT7_') || net.startsWith('BT8_')) return true;
    return false;
};

// Also check bounding box of subboards:
const isSubRegion = (x, y) => {
    // Main board is roughly X in [1800, 5200], Y in [-5200, -1800]
    return (y < -5200 || y > -1800 || x < 1800 || x > 5200);
};

const subTracksToDelete = (tracks || []).filter(t => [1, 2, 15, 16].includes(t.layer) && (subNets(t.net) || isSubRegion(t.startX, t.startY)));
const subViasToDelete = (vias || []).filter(v => subNets(v.net) || isSubRegion(v.x, v.y));

if (subTracksToDelete.length > 0) {
    await eda.pcb_PrimitiveLine.delete(subTracksToDelete.map(t => t.primitiveId));
}
if (subViasToDelete.length > 0) {
    await eda.pcb_PrimitiveVia.delete(subViasToDelete.map(v => v.primitiveId));
}

await eda.pcb_Document.save();

return {
    deletedTracks: subTracksToDelete.length,
    deletedVias: subViasToDelete.length
};
'''
res = execute(code)['result']
print("Deleted sub-board tracks and vias:", res)
