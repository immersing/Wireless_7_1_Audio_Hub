import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
async function getCompPads(docUuid, des) {
    await eda.dmt_EditorControl.openDocument(docUuid);
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    const c = comps.find(x => x.getState_Designator() === des);
    if (!c) return [];
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
    return pins.map(p => ({
        num: p.getState_PadNumber(),
        net: p.getState_Net(),
        x: p.getState_X(),
        y: p.getState_Y()
    })).sort((a,b) => {
        const na = parseInt(a.num) || 0;
        const nb = parseInt(b.num) || 0;
        return na - nb;
    });
}

const jmb1 = await getCompPads('027b6b7444b161e0', 'J_MB1');
const jmb2 = await getCompPads('027b6b7444b161e0', 'J_MB2');
const jsub1 = await getCompPads('b7b1a4bb2069f4e7', 'J_SUB1');

// Also inspect all sub-board components layout
await eda.dmt_EditorControl.openDocument('b7b1a4bb2069f4e7');
const subComps = await eda.pcb_PrimitiveComponent.getAll();
const subLayout = (subComps || []).map(c => ({
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation(),
    layer: c.getState_Layer()
}));

return { jmb1, jmb2, jsub1, subLayout };
'''

res = execute(code, timeout=60)
data = res.get('result', {})

print("=== J_MB1 (Main Board Socket) ===")
for p in data.get('jmb1', []):
    print(f"Pin {p['num']:2s}: Net = {p['net']}")

print("\n=== J_MB2 (Main Board Socket) ===")
for p in data.get('jmb2', []):
    print(f"Pin {p['num']:2s}: Net = {p['net']}")

print("\n=== J_SUB1 (Sub Board Plug) ===")
for p in data.get('jsub1', []):
    print(f"Pin {p['num']:2s}: Net = {p['net']}")

print("\n=== SUB_BOARD Component Positions ===")
for c in sorted(data.get('subLayout', []), key=lambda x: x['des']):
    dx = abs(c['x'] - 3500.0)
    print(f"{c['des']:6s}: X={c['x']:7.1f}, Y={c['y']:7.1f}, rot={c['rot']:5.1f}, layer={c['layer']}, dx={dx:6.1f}")
