import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();

const compMap = {};
for (const c of (comps || [])) {
    compMap[c.primitiveId] = c.designator;
}

const targetNets = [
    'USB_DP_PHY', 'USB_DM_PHY',
    'MCU_ULPI_DIR', 'MCU_ULPI_STP', 'MCU_ULPI_D2', 'MCU_ULPI_D3', 'MCU_ULPI_D4', 'MCU_ULPI_D5',
    '+3V3_DIG'
];

const targetPads = [];
for (const p of (pads || [])) {
    if (targetNets.includes(p.net)) {
        let des = '?';
        for (const [cid, cdes] of Object.entries(compMap)) {
            if (p.primitiveId.startsWith(cid)) {
                des = cdes;
                break;
            }
        }
        targetPads.push({
            net: p.net,
            des: des,
            pin: p.padNumber,
            x: p.x,
            y: p.y,
            layer: p.layer
        });
    }
}

return targetPads;
'''
pads = execute(code)['result']
print(f"Total pads found for 9 target nets: {len(pads)}")
by_net = {}
for p in pads:
    by_net.setdefault(p['net'], []).append(p)

for net, plist in sorted(by_net.items()):
    print(f"\nNet {net}: {len(plist)} pads")
    for p in plist:
        print(f"  {p['des']}.{p['pin']} at ({p['x']:.2f}, {p['y']:.2f}) layer {p['layer']}")
