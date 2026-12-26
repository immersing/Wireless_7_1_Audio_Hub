import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// Delete existing S1_BT1_SCK lines and via:
const lines = (await eda.pcb_PrimitiveLine.getAll() || []).filter(l => l.net === 'S1_BT1_SCK');
const vias = (await eda.pcb_PrimitiveVia.getAll() || []).filter(v => v.net === 'S1_BT1_SCK');
await eda.pcb_PrimitiveLine.delete(lines.map(l => l.primitiveId));
await eda.pcb_PrimitiveVia.delete(vias.map(v => v.primitiveId));

// Get exact pad coordinates:
const pads = (await eda.pcb_PrimitivePad.getAll() || []).filter(p => p.net === 'S1_BT1_SCK');
const pStart = pads.find(p => p.layer === 12);
const pEnd = pads.find(p => p.layer === 1);

const vx = 2420.0;
const vy = pEnd.y;

// Create via with exact vy:
await eda.pcb_PrimitiveVia.create('S1_BT1_SCK', vx, vy, 12, 24, undefined, undefined, undefined, false);

// Segment 1 on L16: from exact pStart to (pStart.x, -5590)
await eda.pcb_PrimitiveLine.create('S1_BT1_SCK', 16, pStart.x, pStart.y, pStart.x, -5590, 7.5, false);

// Segment 2 on L16: from (pStart.x, -5590) to (vx, -5590)
await eda.pcb_PrimitiveLine.create('S1_BT1_SCK', 16, pStart.x, -5590, vx, -5590, 7.5, false);

// Segment 3 on L16: from (vx, -5590) to exact via (vx, vy)
await eda.pcb_PrimitiveLine.create('S1_BT1_SCK', 16, vx, -5590, vx, vy, 7.5, false);

// Segment 4 on L1: from exact via (vx, vy) to exact pEnd (pEnd.x, pEnd.y)
await eda.pcb_PrimitiveLine.create('S1_BT1_SCK', 1, vx, vy, pEnd.x, pEnd.y, 7.5, false);

await eda.pcb_Document.save();

// Check DRC on S1_BT1_SCK:
const drcRes = await eda.pcb_Drc.check(true, false, true);
const connErr = (drcRes || []).find(r => r.name === 'Connection Error');
const list = connErr ? connErr.list : [];
const sck = list.find(x => x.name === 'S1_BT1_SCK');
return { sckErr: sck ? sck.count : 0 };
'''
r = execute(code)['result']
print("DRC SCK error after exact pad connection:", r)
