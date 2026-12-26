import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const allDocs = await eda.dmt_EditorControl.getSplitScreenTree();
const pcb3Tab = allDocs.tabs.find(t => t.title.includes('PCB3'));
if (pcb3Tab) {
    await eda.dmt_EditorControl.activateDocument(pcb3Tab.tabId);
}

const nets = await eda.pcb_Net.getAllNetName();
const powerNets = nets.filter(n => n.includes('3V3') || n.includes('5V') || n.includes('VCC') || n.includes('POWER') || n.includes('GND'));

const comps = await eda.pcb_PrimitiveComponent.getAll();
const compMap = {};
for (const c of comps) {
    const des = c.getState_Designator();
    const cPins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
    for (const cp of cPins) {
        compMap[cp.getState_PrimitiveId()] = {
            des: des,
            num: cp.getState_PadNumber(),
            net: cp.getState_Net()
        };
    }
}

const pads = await eda.pcb_PrimitivePad.getAll();
const res = {};
for (const pn of powerNets) {
    res[pn] = [];
}
for (const p of pads) {
    const net = p.getState_Net();
    if (res[net]) {
        const info = compMap[p.getState_PrimitiveId()] || { des: '?', num: p.getState_PadNumber() };
        res[net].push(info.des + '.' + info.num);
    }
}

return { powerNets, res };
'''

res = execute(code, timeout=60)
data = res['result']['res']
print("=== Power Net Connections on PCB3 ===")
for pn, pins in sorted(data.items()):
    print(f"\nNet: {pn} ({len(pins)} pins):")
    print("  " + ", ".join(sorted(pins)))
