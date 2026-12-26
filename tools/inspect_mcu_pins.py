import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const allPads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of allPads) padMap[p.primitiveId] = p;

const u1 = comps.find(x => x.designator === 'U1');
const pads = (u1.pads || []).map(cp => {
    const p = padMap[u1.primitiveId + cp.primitiveId];
    return {
        pad: cp.padNumber,
        net: p ? p.net : '',
        x: p ? p.x : 0,
        y: p ? p.y : 0
    };
});
return { u1_x: u1.x, u1_y: u1.y, pads };
'''
r = execute(code)['result']
print(f"U1 center: ({r['u1_x']}, {r['u1_y']})")
print(f"Total pads on U1: {len(r['pads'])}")

# Filter to SPI and BT nets:
print("\nSPI and BT nets on U1:")
for p in r['pads']:
    net = p['net']
    if any(k in net for k in ['SPI', 'BT1', 'BT2', 'BT3', 'BT4', 'BT5', 'BT6', 'BT7', 'BT8', 'ULPI']):
        print(f"  pin {p['pad']:3s}: net={net:18s} at ({p['x']:.1f}, {p['y']:.1f})")
