import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

code = '''
await eda.dmt_EditorControl.activateDocument('ad2edd37337d9701@1361ff43d7ccc45817ceaaab10337bf42e5bc39265c73d2827665c5762cf0c64');

// 1. Remove copper pour borders on sub-board to get rid of extra boxes
const pours = await eda.pcb_PrimitivePour.getAll();
if (pours && pours.length) {
    await eda.pcb_PrimitivePour.delete(pours.map(p => p.primitiveId));
}

// 2. Remove old outline lines and recreate 72mm x 45mm board outline
const lines = await eda.pcb_PrimitiveLine.getAll();
const outlineLines = (lines || []).filter(l => l.layer === 11);
if (outlineLines.length) {
    await eda.pcb_PrimitiveLine.delete(outlineLines.map(l => l.primitiveId));
}

const W = 2835; // 72mm
const H = 1772; // 45mm
await eda.pcb_PrimitiveLine.create('', 11, 0, 0, W, 0, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, W, 0, W, -H, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, W, -H, 0, -H, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 0, -H, 0, 0, 10, false);

// 3. Move mounting holes to corners (180, -200) and (2655, -200)
const pads = await eda.pcb_PrimitivePad.getAll();
const mhPads = (pads || []).filter(p => p.padNumber && p.padNumber.startsWith('MH'));
if (mhPads.length) {
    await eda.pcb_PrimitivePad.delete(mhPads.map(p => p.primitiveId));
}
await eda.pcb_PrimitivePad.create(12, 'MH1', 180, -220, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH2', 2655, -220, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// 4. Reposition all components on sub-board with zero overlap
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compMap = new Map();
for (let c of comps) {
    if (c.designator) compMap.set(c.designator, c);
}

const placements = [
    // CN1 20-pin connector at top center
    {des: 'CN1', x: 1417, y: -260, rot: 0},

    // U1 (ESP32-1) left side, IPEX pointing towards bottom
    {des: 'U1',  x: 720,  y: -1050, rot: 180},

    // U2 (ESP32-2) right side, IPEX pointing towards bottom
    {des: 'U2',  x: 2115, y: -1050, rot: 180},

    // Bulk cap C1 directly below CN1 power pins
    {des: 'C1',  x: 1417, y: -580, rot: 0},

    // Decoupling caps for U1 (placed in center corridor, adjacent to U1 pin 2/3)
    {des: 'C2',  x: 1200, y: -800, rot: 90},
    {des: 'C3',  x: 1200, y: -920, rot: 90},
    {des: 'C4',  x: 1200, y: -1040, rot: 90},

    // Decoupling caps for U2 (placed in center corridor, adjacent to U2 pin 2/3)
    {des: 'C5',  x: 1634, y: -800, rot: 90},
    {des: 'C6',  x: 1634, y: -920, rot: 90},
    {des: 'C7',  x: 1634, y: -1040, rot: 90},

    // UART Headers on outer left and right edges
    {des: 'H1',  x: 180,  y: -900,  rot: 90},
    {des: 'H2',  x: 2655, y: -900,  rot: 90}
];

let placed = 0;
for (let p of placements) {
    let c = compMap.get(p.des);
    if (c) {
        await eda.pcb_PrimitiveComponent.modify(c.primitiveId, {
            x: p.x,
            y: p.y,
            rotation: p.rot
        });
        placed++;
    }
}

// 5. Save and zoom
await eda.pcb_Document.save();
await eda.pcb_Document.zoomToBoardOutline();

return {
    removedPours: pours.length,
    newW: W, newH: H,
    repositioned: placed
};
'''

res = execute(code)
print(json.dumps(res['result'], indent=2, ensure_ascii=False))
