import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// 1. Add M3 mounting holes for all 4 sub-boards
// Sub 1 (Bottom): outer corners
await eda.pcb_PrimitivePad.create(12, 'MH_S1A', 2280, -6890, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S1B', 4800, -6890, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 4 (Top): outer corners
await eda.pcb_PrimitivePad.create(12, 'MH_S4A', 2280, -190, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S4B', 4800, -190, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 3 (Left): outer corners
await eda.pcb_PrimitivePad.create(12, 'MH_S3A', 190, -2280, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S3B', 190, -4800, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// Sub 2 (Right): outer corners
await eda.pcb_PrimitivePad.create(12, 'MH_S2A', 6890, -2280, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
await eda.pcb_PrimitivePad.create(12, 'MH_S2B', 6890, -4800, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

// 2. Add Silkscreen Labels (Layer 3: TopSilkscreen)
const alignCenter = 5; // EPCB_PrimitiveStringAlignMode.CENTER
await eda.pcb_PrimitiveString.create(3, 3543, -4800, 'WIRELESS 7.1 AUDIO HUB - MAIN BOARD', 'Arial', 60, 10, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 3543, -6850, 'SUB 1: BT1 (FL) & BT2 (FR)', 'Arial', 50, 8, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 3543, -200,  'SUB 4: BT7 (SL) & BT8 (SR)', 'Arial', 50, 8, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 220,  -3543, 'SUB 3: BT5 (BL) & BT6 (BR)', 'Arial', 50, 8, alignCenter, 90, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 6860, -3543, 'SUB 2: BT3 (FC) & BT4 (LFE)', 'Arial', 50, 8, alignCenter, 270, false, 0, false, false);

return 'sub_holes_and_labels_added';
'''

res = execute(code)
print(json.dumps(res, indent=2, ensure_ascii=False))
