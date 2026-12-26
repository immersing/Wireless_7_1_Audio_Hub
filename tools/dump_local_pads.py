import json

pads = json.load(open('tools/sub1_all_pads.json'))
sub1_spi = ['S1_BT1_SCK','S1_BT1_MOSI','S1_BT1_MISO','S1_BT1_CS_N','S1_BT1_READY',
            'S1_BT2_SCK','S1_BT2_MOSI','S1_BT2_MISO','S1_BT2_CS_N','S1_BT2_READY']

local_nets = {}
for p in pads:
    if p['net'] not in sub1_spi:
        local_nets.setdefault(p['net'], []).append(p)

for net, plist in sorted(local_nets.items()):
    print(f"\nNet {net} ({len(plist)} pads):")
    for p in plist:
        print(f"  {p['des']}.{p['pin']:2s} at ({p['x']:7.2f}, {p['y']:7.2f}) layer {p['layer']}")
