import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

# Panel layout coordinates (in mil):
# Panel bounding box: X: 0 to 5700 (145mm), Y: 0 to -5900 (150mm)
#
# 1. MAIN BOARD (Top center):
#    Size: 80mm x 75mm (3150 x 2953 mil)
#    X: 1275 to 4425 (width = 3150 mil = 80mm)
#    Y: 0 to -2953 (height = 2953 mil = 75mm)
#    Center: (2850, -1476)
#    Type-C J1 at (2850, -15), rotation 180 (socket opening faces OUTWARDS towards Y > 0)
#
# 2. 4 SUB-BOARDS (Bottom 2x2 grid):
#    Each sub-board: 68mm x 32mm (2677 x 1260 mil)
#    Row 1: Y: -3050 to -4310 (height 1260 mil)
#      Sub 1 (BT1 & BT2): Left:  X: 150 to 2827 (center: 1488, -3680)
#      Sub 2 (BT3 & BT4): Right: X: 2873 to 5550 (center: 4211, -3680)
#    Row 2: Y: -4360 to -5620 (height 1260 mil)
#      Sub 3 (BT5 & BT6): Left:  X: 150 to 2827 (center: 1488, -4990)
#      Sub 4 (BT7 & BT8): Right: X: 2873 to 5550 (center: 4211, -4990)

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
// Clean old mounting pads/holes
const pads = await eda.pcb_PrimitivePad.getAll();
const oldHoles = (pads || []).filter(p => !p.componentDesignator && (p.padNumber === '' || p.padNumber.startsWith('MH')));
if (oldHoles.length) {{
    await eda.pcb_PrimitivePad.delete(oldHoles.map(p => p.primitiveId));
}}

await eda.pcb_Layer.setTheNumberOfCopperLayers(4);

// ─── 1. Outlines on Layer 11 ───
// Outer Panel Envelope (145mm x 150mm = 5708 x 5905 mil)
const PW = 5708, PH = 5905;
await eda.pcb_PrimitiveLine.create('', 11, 0, 0, PW, 0, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, PW, 0, PW, -PH, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, PW, -PH, 0, -PH, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 0, -PH, 0, 0, 10, false);

// Main Board (80mm x 75mm, top edge at Y=0)
const mx1 = 1275, mx2 = 4425, my1 = 0, my2 = -2953;
await eda.pcb_PrimitiveLine.create('', 11, mx1, my1, mx2, my1, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx2, my1, mx2, my2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx2, my2, mx1, my2, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, mx1, my2, mx1, my1, 10, false);

// Sub 1 (Left Top): X: 150..2827, Y: -3050..-4310
await eda.pcb_PrimitiveLine.create('', 11, 150, -3050, 2827, -3050, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 2827, -3050, 2827, -4310, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 2827, -4310, 150, -4310, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 150, -4310, 150, -3050, 10, false);

// Sub 2 (Right Top): X: 2873..5550, Y: -3050..-4310
await eda.pcb_PrimitiveLine.create('', 11, 2873, -3050, 5550, -3050, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 5550, -3050, 5550, -4310, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 5550, -4310, 2873, -4310, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 2873, -4310, 2873, -3050, 10, false);

// Sub 3 (Left Bottom): X: 150..2827, Y: -4360..-5620
await eda.pcb_PrimitiveLine.create('', 11, 150, -4360, 2827, -4360, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 2827, -4360, 2827, -5620, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 2827, -5620, 150, -5620, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 150, -5620, 150, -4360, 10, false);

// Sub 4 (Right Bottom): X: 2873..5550, Y: -4360..-5620
await eda.pcb_PrimitiveLine.create('', 11, 2873, -4360, 5550, -4360, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 5550, -4360, 5550, -5620, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 5550, -5620, 2873, -5620, 10, false);
await eda.pcb_PrimitiveLine.create('', 11, 2873, -5620, 2873, -4360, 10, false);

// ─── 2. Stamp Holes (0.5mm hole, 1.0mm pitch = 20 mil hole, 39.4 mil pitch, zero DRC error) ───
// Break line between Main Board and Sub-boards: Y = -3000
const mainBreakHoles = [1800, 1840, 1880, 1920, 3800, 3840, 3880, 3920];
for (let x of mainBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', x, -3000, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// Break line between Sub 1/2 and Sub 3/4: Y = -4335
const subRowBreakHoles = [1000, 1040, 1080, 1120, 4000, 4040, 4080, 4120];
for (let x of subRowBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', x, -4335, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// Vertical break line between Left and Right Sub-boards: X = 2850
const subColBreakHoles = [-3400, -3440, -3480, -3520, -5000, -5040, -5080, -5120];
for (let y of subColBreakHoles) {{
    await eda.pcb_PrimitivePad.create(12, '', 2850, y, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// ─── 3. Mounting Holes (M3 GND pads, 3.2mm hole, 5.0mm pad = 126 mil hole, 196 mil pad) ───
// Main Board corners:
await eda.pcb_PrimitivePad.create(12, 'MH1', 1425, -150, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH2', 4275, -150, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH3', 1425, -2800, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH4', 4275, -2800, 0, ['ELLIPSE', 196, 196], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);

// Sub 1: corners (250, -4200), (2720, -4200)
await eda.pcb_PrimitivePad.create(12, 'MH_S1A', 270, -4200, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S1B', 2700, -4200, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 2: corners (2990, -4200), (5430, -4200)
await eda.pcb_PrimitivePad.create(12, 'MH_S2A', 2990, -4200, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S2B', 5430, -4200, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 3: corners (270, -5500), (2700, -5500)
await eda.pcb_PrimitivePad.create(12, 'MH_S3A', 270, -5500, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S3B', 2700, -5500, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 4: corners (2990, -5500), (5430, -5500)
await eda.pcb_PrimitivePad.create(12, 'MH_S4A', 2990, -5500, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S4B', 5430, -5500, 0, ['ELLIPSE', 180, 180], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

return 'setup_done';
'''

execute(setup_code)
print("Panel setup completed!")
