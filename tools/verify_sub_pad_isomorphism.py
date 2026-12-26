import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const allPads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compMap = {};
for (const c of comps) compMap[c.primitiveId] = c;

const subPads = { 1: [], 2: [], 3: [], 4: [] };
for (const p of allPads) {
    const net = p.net || '';
    if (net.startsWith('S1_') || net.startsWith('BT1_') || net.startsWith('BT2_')) subPads[1].push(p);
    else if (net.startsWith('S2_') || net.startsWith('BT3_') || net.startsWith('BT4_')) subPads[2].push(p);
    else if (net.startsWith('S3_') || net.startsWith('BT5_') || net.startsWith('BT6_')) subPads[3].push(p);
    else if (net.startsWith('S4_') || net.startsWith('BT7_') || net.startsWith('BT8_')) subPads[4].push(p);
}
return subPads;
'''
sub_pads = execute(code)['result']

# Net mapping from Sub 1 to Sub 2, 3, 4:
def map_net(net, sub_idx):
    if not net: return ''
    if sub_idx == 2:
        # S1_BT1_* -> S2_BT4_*, S1_BT2_* -> S2_BT3_*
        # BT1_* -> BT4_*, BT2_* -> BT3_*
        # S1_ -> S2_
        res = net.replace('S1_BT1_', 'S2_BT4_').replace('S1_BT2_', 'S2_BT3_')
        res = res.replace('BT1_', 'BT4_').replace('BT2_', 'BT3_')
        res = res.replace('S1_', 'S2_')
        return res
    elif sub_idx == 3:
        # S1_BT1_* -> S3_BT5_*, S1_BT2_* -> S3_BT6_*
        # BT1_* -> BT5_*, BT2_* -> BT6_*
        # S1_ -> S3_
        res = net.replace('S1_BT1_', 'S3_BT5_').replace('S1_BT2_', 'S3_BT6_')
        res = res.replace('BT1_', 'BT5_').replace('BT2_', 'BT6_')
        res = res.replace('S1_', 'S3_')
        return res
    elif sub_idx == 4:
        # S1_BT1_* -> S4_BT8_*, S1_BT2_* -> S4_BT7_*
        # BT1_* -> BT8_*, BT2_* -> BT7_*
        # S1_ -> S4_
        res = net.replace('S1_BT1_', 'S4_BT8_').replace('S1_BT2_', 'S4_BT7_')
        res = res.replace('BT1_', 'BT8_').replace('BT2_', 'BT7_')
        res = res.replace('S1_', 'S4_')
        return res
    return net

for s in [2, 3, 4]:
    print(f"\nChecking Sub 1 -> Sub {s} net mapping...")
    s1_nets = set(p['net'] for p in sub_pads['1'])
    mapped_nets = set(map_net(n, s) for n in s1_nets)
    s_nets = set(p['net'] for p in sub_pads[str(s)])
    diff = mapped_nets.symmetric_difference(s_nets)
    if diff:
        print(f"  Net mismatch: {diff}")
    else:
        print(f"  PERFECT 100% NET ISOMORPHISM! All {len(s_nets)} nets match!")
