import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const s1Des = ['C56','C57','C58','C59','C60','C61','C62','C63','H1','H2','J_SUB1','L5','L6','R40','R41','R42','R43','SW1','SW2','SW3','SW4','U3','U4'];
const s1Comps = comps.filter(c => s1Des.includes(c.designator));

const s1Pads = [];
for (const c of s1Comps) {
    const cp = pads.filter(p => p.primitiveId.startsWith(c.primitiveId));
    for (const p of cp) {
        if (p.net) {
            s1Pads.push({ des: c.designator, pin: p.padNumber, net: p.net, x: p.x, y: p.y });
        }
    }
}

// Group pads by net:
const netMap = {};
for (const p of s1Pads) {
    if (!netMap[p.net]) netMap[p.net] = [];
    netMap[p.net].push(p);
}

return netMap;
'''
net_map = execute(code)['result']
print(f"Total nets on Sub 1: {len(net_map)}")
for net, plist in sorted(net_map.items()):
    des_pins = [f"{p['des']}.{p['pin']}" for p in plist]
    print(f"  {net:15s} ({len(plist)} pads): {', '.join(des_pins)}")
