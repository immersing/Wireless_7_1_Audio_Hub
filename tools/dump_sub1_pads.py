import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();
const s1Des = ['C56','C57','C58','C59','C60','C61','C62','C63','H1','H2','J_SUB1','L5','L6','R40','R41','R42','R43','SW1','SW2','SW3','SW4','U3','U4'];
const s1Comps = (comps||[]).filter(c => s1Des.includes(c.designator));

const padList = [];
for (const c of s1Comps) {
    const cp = (pads||[]).filter(p => p.primitiveId.startsWith(c.primitiveId));
    for (const p of cp) {
        padList.push({
            des: c.designator,
            pin: p.padNumber,
            net: p.net,
            x: p.x,
            y: p.y,
            layer: p.layer,
            width: p.width,
            height: p.height
        });
    }
}
return padList;
'''
pads = execute(code)['result']
with open('tools/sub1_all_pads.json', 'w') as f:
    json.dump(pads, f, indent=2)
print(f"Dumped {len(pads)} pads of Sub 1 to tools/sub1_all_pads.json")
