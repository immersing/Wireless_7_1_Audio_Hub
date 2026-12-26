import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const subNets = net => {
    if (!net) return null;
    if (net.startsWith('S1_') || net.startsWith('BT1_') || net.startsWith('BT2_')) return 'Sub1';
    if (net.startsWith('S2_') || net.startsWith('BT3_') || net.startsWith('BT4_')) return 'Sub2';
    if (net.startsWith('S3_') || net.startsWith('BT5_') || net.startsWith('BT6_')) return 'Sub3';
    if (net.startsWith('S4_') || net.startsWith('BT7_') || net.startsWith('BT8_')) return 'Sub4';
    return null;
};

const subTracks = (tracks || []).filter(t => [1, 2, 15, 16].includes(t.layer) && subNets(t.net));
const subVias = (vias || []).filter(v => subNets(v.net));

return {
    subTrackCount: subTracks.length,
    subViaCount: subVias.length,
    mainTrackCount: (tracks || []).filter(t => [1, 2, 15, 16].includes(t.layer) && !subNets(t.net)).length,
    mainViaCount: (vias || []).filter(v => !subNets(v.net)).length
};
'''
print('Track partition:', execute(code)['result'])
