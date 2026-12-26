import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

code = '''
// 1. Delete all copper pour borders (removes the "extra boxes")
const pours = await eda.pcb_PrimitivePour.getAll();
if (pours && pours.length) {
    await eda.pcb_PrimitivePour.delete(pours.map(p => p.primitiveId));
}

// 2. Delete leftover ESP components and sub-board headers from PCB_MAIN
const comps = await eda.pcb_PrimitiveComponent.getAll();
const deleteDes = [
    'U9', 'U10', 'L11', 'L12', 
    'C80', 'C81', 'C82', 'C83', 'C84', 'C85', 'C86', 'C87',
    'R52', 'R53', 'R54', 
    'SW13', 'SW14', 'SW15',
    'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8'
];
const toDelete = comps.filter(c => deleteDes.includes(c.designator));
if (toDelete.length) {
    await eda.pcb_PrimitiveComponent.delete(toDelete.map(c => c.primitiveId));
}

// 3. Re-position components that had overlap/proximity issues
const compMap = new Map();
const remainingComps = await eda.pcb_PrimitiveComponent.getAll();
for (let c of remainingComps) {
    if (c.designator) compMap.set(c.designator, c);
}

const adjustments = [
    // U17 Power Output Section (keep completely within X = 1350~1500, Y = -2450~-2750)
    {des: 'C10', x: 1400, y: -2500, rot: 0},
    {des: 'C11', x: 1400, y: -2600, rot: 0},
    {des: 'C12', x: 1400, y: -2700, rot: 0},
    {des: 'TP2', x: 1400, y: -2850, rot: 0},

    // MCU Analog Filtering Section (X = 1650 ~ 1800, Y = -2450 ~ -2750)
    {des: 'L4',  x: 1650, y: -2600, rot: 90},
    {des: 'C44', x: 1780, y: -2520, rot: 0},
    {des: 'C45', x: 1780, y: -2680, rot: 0},
    {des: 'C49', x: 1780, y: -2420, rot: 0},
    {des: 'C50', x: 1780, y: -2780, rot: 0},

    // MCU Left VDD Decoupling (X = 1950, Y = -2300 ~ -2900)
    {des: 'C36', x: 1950, y: -2350, rot: 90},
    {des: 'C37', x: 1950, y: -2500, rot: 90},
    {des: 'C38', x: 1950, y: -2700, rot: 90},

    // VDDUSB / VBAT
    {des: 'C46', x: 1950, y: -2200, rot: 90},

    // NRST & BOOT (spread out with plenty of clearance)
    {des: 'C51', x: 1950, y: -2900, rot: 90},
    {des: 'R6',  x: 1800, y: -2900, rot: 0},
    {des: 'SW_NRST', x: 1600, y: -2900, rot: 0}
];

let adjusted = 0;
for (let adj of adjustments) {
    let c = compMap.get(adj.des);
    if (c) {
        await eda.pcb_PrimitiveComponent.modify(c.primitiveId, {
            x: adj.x,
            y: adj.y,
            rotation: adj.rot
        });
        adjusted++;
    }
}

// 4. Save and zoom to outline
await eda.pcb_Document.save();
await eda.pcb_Document.zoomToBoardOutline();

return {
    deletedPours: pours.length,
    deletedExtras: toDelete.length,
    adjustedCount: adjusted,
    totalRemainingComps: (await eda.pcb_PrimitiveComponent.getAll()).length
};
'''

res = execute(code)
print(json.dumps(res['result'], indent=2, ensure_ascii=False))
