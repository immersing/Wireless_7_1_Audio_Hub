import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const sub1Nets = ['S1_BT1_SCK','S1_BT1_MOSI','S1_BT1_MISO','S1_BT1_CS_N','S1_BT1_READY',
                  'S1_BT2_SCK','S1_BT2_MOSI','S1_BT2_MISO','S1_BT2_CS_N','S1_BT2_READY'];

const spiTracks = (tracks||[]).filter(t => sub1Nets.includes(t.net));
const spiVias = (vias||[]).filter(v => sub1Nets.includes(v.net));

return {
    tracks: spiTracks.map(t => ({
        net: t.net,
        layer: t.layer,
        width: t.lineWidth,
        sx: t.startX,
        sy: t.startY,
        ex: t.endX,
        ey: t.endY
    })),
    vias: spiVias.map(v => ({
        net: v.net,
        x: v.x,
        y: v.y,
        hole: v.holeRadius * 2,
        diameter: v.diameter
    }))
};
'''
data = execute(code)['result']
print(f"Sub 1 SPI Tracks: {len(data['tracks'])}, Vias: {len(data['vias'])}")
by_net = {}
for t in data['tracks']:
    by_net.setdefault(t['net'], []).append(t)

for net, tlist in sorted(by_net.items()):
    layers = set(t['layer'] for t in tlist)
    widths = set(t['width'] for t in tlist)
    print(f"  {net:15s}: {len(tlist)} segments, layers={layers}, widths={widths}")
