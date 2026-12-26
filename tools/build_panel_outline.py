import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

script_code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// 1. Remove all old lines/tracks on Layer 11 (BoardOutline) and extra primitives
const lines = await eda.pcb_PrimitiveLine.getAll();
const outlineLines = (lines || []).filter(l => l.layer === 11);
if (outlineLines.length) {
    await eda.pcb_PrimitiveLine.delete(outlineLines.map(l => l.primitiveId));
}

const pours = await eda.pcb_PrimitivePour.getAll();
if (pours && pours.length) {
    await eda.pcb_PrimitivePour.delete(pours.map(p => p.primitiveId));
}

// 2. Set 4 copper layers
await eda.pcb_Layer.setTheNumberOfCopperLayers(4);

// 3. Define Panel Outlines on Layer 11
// Panel is 180mm x 180mm (7087 x 7087 mil), bounded by (0, 0) to (7087, -7087)
const W = 7087, H = 7087;

// Outer frame of the panel
await eda.pcb_PrimitiveLine.create('', 11, 0, 0, W, 0, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, W, 0, W, -H, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, W, -H, 0, -H, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 0, -H, 0, 0, 10, false);

// Main Board outline in center (100mm x 100mm = 3937 x 3937 mil):
// X: 1575 to 5512, Y: -1575 to -5512
const mx1 = 1575, mx2 = 5512, my1 = -1575, my2 = -5512;
await eda.pcb_PrimitiveLine.create('', 11, mx1, my1, mx2, my1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx2, my1, mx2, my2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx2, my2, mx1, my2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx1, my2, mx1, my1, 10, false);

// Sub-board 4 (Top, BT7 & BT8): 68mm x 35mm (2677 x 1378 mil)
// X: 2205 to 4882, Y: -118 to -1496
const s4x1 = 2205, s4x2 = 4882, s4y1 = -118, s4y2 = -1496;
await eda.pcb_PrimitiveLine.create('', 11, s4x1, s4y1, s4x2, s4y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s4x2, s4y1, s4x2, s4y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s4x2, s4y2, s4x1, s4y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s4x1, s4y2, s4x1, s4y1, 10, false);

// Sub-board 1 (Bottom, BT1 & BT2): 68mm x 35mm (2677 x 1378 mil)
// X: 2205 to 4882, Y: -5591 to -6969
const s1x1 = 2205, s1x2 = 4882, s1y1 = -5591, s1y2 = -6969;
await eda.pcb_PrimitiveLine.create('', 11, s1x1, s1y1, s1x2, s1y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s1x2, s1y1, s1x2, s1y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s1x2, s1y2, s1x1, s1y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s1x1, s1y2, s1x1, s1y1, 10, false);

// Sub-board 3 (Left, BT5 & BT6): 35mm x 68mm (1378 x 2677 mil)
// X: 118 to 1496, Y: -2205 to -4882
const s3x1 = 118, s3x2 = 1496, s3y1 = -2205, s3y2 = -4882;
await eda.pcb_PrimitiveLine.create('', 11, s3x1, s3y1, s3x2, s3y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s3x2, s3y1, s3x2, s3y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s3x2, s3y2, s3x1, s3y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s3x1, s3y2, s3x1, s3y1, 10, false);

// Sub-board 2 (Right, BT3 & BT4): 35mm x 68mm (1378 x 2677 mil)
// X: 5591 to 6969, Y: -2205 to -4882
const s2x1 = 5591, s2x2 = 6969, s2y1 = -2205, s2y2 = -4882;
await eda.pcb_PrimitiveLine.create('', 11, s2x1, s2y1, s2x2, s2y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s2x2, s2y1, s2x2, s2y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s2x2, s2y2, s2x1, s2y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s2x1, s2y2, s2x1, s2y1, 10, false);

// 4. Create Stamp Holes (Mouse Bites) on connecting tabs between Main Board and Sub-boards
// Hole diameter 0.6mm (24 mil), pitch 0.8mm (31 mil)
// Sub 4 (Top): separation slot is Y = -1535 (midpoint between -1496 and -1575)
// Tab 1 at X = 2800, Tab 2 at X = 4300
const topHoles = [2740, 2770, 2800, 2830, 2860, 4240, 4270, 4300, 4330, 4360];
for (let x of topHoles) {
    await eda.pcb_PrimitivePad.create(12, '', x, -1535, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
}

// Sub 1 (Bottom): separation slot is Y = -5551 (midpoint between -5512 and -5591)
const btmHoles = [2740, 2770, 2800, 2830, 2860, 4240, 4270, 4300, 4330, 4360];
for (let x of btmHoles) {
    await eda.pcb_PrimitivePad.create(12, '', x, -5551, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
}

// Sub 3 (Left): separation slot is X = 1535 (midpoint between 1496 and 1575)
const leftHoles = [-2740, -2770, -2800, -2830, -2860, -4240, -4270, -4300, -4330, -4360];
for (let y of leftHoles) {
    await eda.pcb_PrimitivePad.create(12, '', 1535, y, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
}

// Sub 2 (Right): separation slot is X = 5551 (midpoint between 5512 and 5591)
const rightHoles = [-2740, -2770, -2800, -2830, -2860, -4240, -4270, -4300, -4330, -4360];
for (let y of rightHoles) {
    await eda.pcb_PrimitivePad.create(12, '', 5551, y, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
}

// 5. Place Mounting Holes (M3 GND pads) at corners of Main Board and Sub-boards
// Main board corners:
await eda.pcb_PrimitivePad.create(12, 'MH1', 1750, -1750, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH2', 5337, -1750, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH3', 1750, -5337, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH4', 5337, -5337, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);

return 'outline_and_holes_created';
'''

res = execute(script_code)
print(json.dumps(res, indent=2, ensure_ascii=False))
