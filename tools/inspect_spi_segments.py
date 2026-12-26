import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
const sub1Nets = ['S1_BT1_SCK','S1_BT1_MOSI','S1_BT1_MISO','S1_BT1_CS_N','S1_BT1_READY',
                  'S1_BT2_SCK','S1_BT2_MOSI','S1_BT2_MISO','S1_BT2_CS_N','S1_BT2_READY'];

const subTracks = (tracks||[]).filter(t => sub1Nets.includes(t.net));
return subTracks.map(t => ({
    net: t.net,
    layer: t.layer,
    w: t.lineWidth,
    sx: t.startX, sy: t.startY,
    ex: t.endX, ey: t.endY
}));
'''
tracks = execute(code)['result']
by_net = {}
for t in tracks:
    by_net.setdefault(t['net'], []).append(t)

for net, segs in sorted(by_net.items()):
    print(f"\n=== {net} ({len(segs)} segments) ===")
    for s in segs:
        print(f"  L{s['layer']:2d} W={s['w']:2.0f}: ({s['sx']:7.2f}, {s['sy']:7.2f}) -> ({s['ex']:7.2f}, {s['ey']:7.2f})")
