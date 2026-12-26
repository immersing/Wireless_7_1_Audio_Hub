import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const ulpiRouted = [
    'MCU_ULPI_CLK', 'MCU_ULPI_NXT', 'MCU_ULPI_D0', 'MCU_ULPI_D1', 'MCU_ULPI_D6', 'MCU_ULPI_D7'
];

const tr = (tracks || []).filter(t => ulpiRouted.includes(t.net));
const vi = (vias || []).filter(v => ulpiRouted.includes(v.net));

return {
    tracks: tr.map(t => ({ net: t.net, layer: t.layer, sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY })),
    vias: vi.map(v => ({ net: v.net, x: v.x, y: v.y }))
};
'''
res = execute(code)['result']
print(f"Routed ULPI tracks: {len(res['tracks'])}, vias: {len(res['vias'])}")
by_net = {}
for t in res['tracks']:
    by_net.setdefault(t['net'], []).append(t)

for net, segs in sorted(by_net.items()):
    print(f"\nNet {net}: {len(segs)} segments")
    for s in segs:
        print(f"  L{s['layer']}: ({s['sx']:.1f}, {s['sy']:.1f}) -> ({s['ex']:.1f}, {s['ey']:.1f})")

print("\nVias:")
for v in res['vias']:
    print(f"  {v['net']}: ({v['x']:.1f}, {v['y']:.1f})")
