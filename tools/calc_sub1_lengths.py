import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const tracks = await eda.pcb_PrimitiveLine.getAll();
const copperTracks = (tracks || []).filter(l => [1, 2, 15, 16].includes(l.layer));

const netLengths = {};
for (const t of copperTracks) {
    if (!t.net) continue;
    const len = Math.hypot(t.endX - t.startX, t.endY - t.startY);
    netLengths[t.net] = (netLengths[t.net] || 0) + len;
}
return netLengths;
'''
lens = execute(code)['result']

print("=== SUB 1 NET TRACE LENGTHS ===")
u3_nets = ['S1_BT1_SCK', 'S1_BT1_MOSI', 'S1_BT1_MISO', 'S1_BT1_CS_N', 'S1_BT1_READY']
u4_nets = ['S1_BT2_SCK', 'S1_BT2_MOSI', 'S1_BT2_MISO', 'S1_BT2_CS_N', 'S1_BT2_READY']

print(f"{'U3 (Module 1, Left)':20s} Length (mil) | {'U4 (Module 2, Right)':20s} Length (mil) | Difference (mil)")
print("-" * 75)
for n3, n4 in zip(u3_nets, u4_nets):
    l3 = lens.get(n3, 0)
    l4 = lens.get(n4, 0)
    diff = abs(l3 - l4)
    print(f"{n3:20s} {l3:10.1f} mil | {n4:20s} {l4:10.1f} mil | {diff:10.1f} mil ({diff*0.0254:.2f} mm)")
