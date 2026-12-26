import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

pcb_uuid = 'b65c4e9b915d354f'

setup_code = f'''
await eda.dmt_EditorControl.openDocument('{pcb_uuid}');

// Clean old lines and pours
const lines = await eda.pcb_PrimitiveLine.getAll();
const outlineLines = (lines || []).filter(l => l.layer === 11);
if (outlineLines.length) {{
    await eda.pcb_PrimitiveLine.delete(outlineLines.map(l => l.primitiveId));
}}
const pours = await eda.pcb_PrimitivePour.getAll();
if (pours && pours.length) {{
    await eda.pcb_PrimitivePour.delete(pours.map(p => p.primitiveId));
}}
const pads = await eda.pcb_PrimitivePad.getAll();
const oldHoles = (pads || []).filter(p => !p.componentDesignator && (p.padNumber === '' || p.padNumber.startsWith('MH')));
if (oldHoles.length) {{
    await eda.pcb_PrimitivePad.delete(oldHoles.map(p => p.primitiveId));
}}
const strings = await eda.pcb_PrimitiveString.getAll();
if (strings && strings.length) {{
    await eda.pcb_PrimitiveString.delete(strings.map(s => s.primitiveId));
}}

await eda.pcb_Layer.setTheNumberOfCopperLayers(4);

// ─── 1. Outlines on Layer 11 ───
// Outer Panel Envelope (178mm x 178mm = 7000 x 7000 mil)
const PW = 7000, PH = 7000;
await eda.pcb_PrimitiveLine.create('', 11, 0, 0, PW, 0, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, PW, 0, PW, -PH, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, PW, -PH, 0, -PH, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 0, -PH, 0, 0, 10, false);

// Main Board (Center: 85mm x 85mm = 3346 x 3346 mil)
// X: 1827 to 5173, Y: -1827 to -5173 (Center: 3500, -3500)
const mx1 = 1827, mx2 = 5173, my1 = -1827, my2 = -5173;
await eda.pcb_PrimitiveLine.create('', 11, mx1, my1, mx2, my1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx2, my1, mx2, my2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx2, my2, mx1, my2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx1, my2, mx1, my1, 10, false);

// Sub 4 (TOP: BT7 & BT8): 68mm x 32mm (2677 x 1260 mil)
// X: 2161 to 4838, Y: -450 to -1710 (Slot to main board: -1710 to -1827 = 117 mil / 3mm)
const s4x1 = 2161, s4x2 = 4838, s4y1 = -450, s4y2 = -1710;
await eda.pcb_PrimitiveLine.create('', 11, s4x1, s4y1, s4x2, s4y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s4x2, s4y1, s4x2, s4y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s4x2, s4y2, s4x1, s4y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s4x1, s4y2, s4x1, s4y1, 10, false);

// Sub 1 (BOTTOM: BT1 & BT2): 68mm x 32mm (2677 x 1260 mil)
// X: 2161 to 4838, Y: -5290 to -6550 (Slot to main board: -5173 to -5290 = 117 mil / 3mm)
const s1x1 = 2161, s1x2 = 4838, s1y1 = -5290, s1y2 = -6550;
await eda.pcb_PrimitiveLine.create('', 11, s1x1, s1y1, s1x2, s1y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s1x2, s1y1, s1x2, s1y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s1x2, s1y2, s1x1, s1y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s1x1, s1y2, s1x1, s1y1, 10, false);

// Sub 3 (LEFT: BT5 & BT6): 32mm x 68mm (1260 x 2677 mil)
// X: 450 to 1710, Y: -2161 to -4838 (Slot to main board: 1710 to 1827 = 117 mil / 3mm)
const s3x1 = 450, s3x2 = 1710, s3y1 = -2161, s3y2 = -4838;
await eda.pcb_PrimitiveLine.create('', 11, s3x1, s3y1, s3x2, s3y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s3x2, s3y1, s3x2, s3y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s3x2, s3y2, s3x1, s3y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s3x1, s3y2, s3x1, s3y1, 10, false);

// Sub 2 (RIGHT: BT3 & BT4): 32mm x 68mm (1260 x 2677 mil)
// X: 5290 to 6550, Y: -2161 to -4838 (Slot to main board: 5173 to 5290 = 117 mil / 3mm)
const s2x1 = 5290, s2x2 = 6550, s2y1 = -2161, s2y2 = -4838;
await eda.pcb_PrimitiveLine.create('', 11, s2x1, s2y1, s2x2, s2y1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s2x2, s2y1, s2x2, s2y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s2x2, s2y2, s2x1, s2y2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, s2x1, s2y2, s2x1, s2y1, 10, false);

// ─── 2. Stamp Holes (0.5mm hole = 20 mil, 1.0mm pitch = 39.4 mil, zero DRC clearance error) ───
// Top break line: Y = -1768
const topBreakHoles = [2600, 2640, 2680, 2720, 4280, 4320, 4360, 4400];
for (let x of topBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', x, -1768, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// Bottom break line: Y = -5231
for (let x of topBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', x, -5231, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// Left break line: X = 1768
const sideBreakHoles = [-2600, -2640, -2680, -2720, -4280, -4320, -4360, -4400];
for (let y of sideBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', 1768, y, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// Right break line: X = 5231
for (let y of sideBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', 5231, y, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// ─── 3. Mounting Holes ───
// Main Board M3 Mounting Holes
await eda.pcb_PrimitivePad.create(12, 'MH1', 1980, -1980, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH2', 5020, -1980, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH3', 1980, -5020, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH4', 5020, -5020, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);

// Sub 4 (Top): corners
await eda.pcb_PrimitivePad.create(12, 'MH_S4A', 2280, -570, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S4B', 4720, -570, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 1 (Bottom): corners
await eda.pcb_PrimitivePad.create(12, 'MH_S1A', 2280, -6430, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S1B', 4720, -6430, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 3 (Left): corners
await eda.pcb_PrimitivePad.create(12, 'MH_S3A', 570, -2280, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S3B', 570, -4720, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 2 (Right): corners
await eda.pcb_PrimitivePad.create(12, 'MH_S2A', 6430, -2280, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S2B', 6430, -4720, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// ─── 4. Silkscreen Labels ───
const alignCenter = 5;
await eda.pcb_PrimitiveString.create(3, 3500, -4900, 'WIRELESS 7.1 AUDIO HUB - MAIN BOARD (85x85mm)', 'Arial', 50, 8, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 3500, -6480, 'SUB 1: BT1 (FL) & BT2 (FR)', 'Arial', 45, 7, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 3500, -520,  'SUB 4: BT7 (SL) & BT8 (SR)', 'Arial', 45, 7, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 520,  -3500, 'SUB 3: BT5 (BL) & BT6 (BR)', 'Arial', 45, 7, alignCenter, 90, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 6480, -3500, 'SUB 2: BT3 (FC) & BT4 (LFE)', 'Arial', 45, 7, alignCenter, 270, false, 0, false, false);

return '4way_setup_done';
'''

execute(setup_code)
print("4-way panel outline built!")
