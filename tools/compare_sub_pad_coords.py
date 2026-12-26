import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const allPads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compMap = {};
for (const c of comps) compMap[c.primitiveId] = c;

const subPads = { 1: {}, 2: {}, 3: {}, 4: {} };
for (const p of allPads) {
    const net = p.net || '';
    if (net.startsWith('S1_') || net.startsWith('BT1_') || net.startsWith('BT2_')) subPads[1][p.primitiveId] = p;
    else if (net.startsWith('S2_') || net.startsWith('BT3_') || net.startsWith('BT4_')) subPads[2][p.primitiveId] = p;
    else if (net.startsWith('S3_') || net.startsWith('BT5_') || net.startsWith('BT6_')) subPads[3][p.primitiveId] = p;
    else if (net.startsWith('S4_') || net.startsWith('BT7_') || net.startsWith('BT8_')) subPads[4][p.primitiveId] = p;
}
return {
    c1: Object.keys(subPads[1]).length,
    c2: Object.keys(subPads[2]).length,
    c3: Object.keys(subPads[3]).length,
    c4: Object.keys(subPads[4]).length
};
'''
res = execute(code)['result']
print("Pad counts:", res)
