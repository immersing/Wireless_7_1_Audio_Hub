import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

pcb_uuid = 'b65c4e9b915d354f'

# 1. Define clean, complete, unfragmented outlines (20 lines total)
# Main Board: 85mm x 85mm (X: 1827..5173, Y: -1827..-5173)
mb_lines = [
    {"x1": 1827, "y1": -1827, "x2": 5173, "y2": -1827},
    {"x1": 5173, "y1": -1827, "x2": 5173, "y2": -5173},
    {"x1": 5173, "y1": -5173, "x2": 1827, "y2": -5173},
    {"x1": 1827, "y1": -5173, "x2": 1827, "y2": -1827}
]

# Sub 4 (TOP): 等腰梯形
# Near edge (Y = -1710): length = 85mm (X: 1827..5173)
# Far edge (Y = -450): length = 68mm (X: 2161.5..4838.5)
s4_lines = [
    {"x1": 2161.5, "y1": -450, "x2": 4838.5, "y2": -450},
    {"x1": 4838.5, "y1": -450, "x2": 5173, "y2": -1710},
    {"x1": 5173, "y1": -1710, "x2": 1827, "y2": -1710},
    {"x1": 1827, "y1": -1710, "x2": 2161.5, "y2": -450}
]

# Sub 1 (BOTTOM): 等腰梯形
# Near edge (Y = -5290): length = 85mm (X: 1827..5173)
# Far edge (Y = -6550): length = 68mm (X: 2161.5..4838.5)
s1_lines = [
    {"x1": 1827, "y1": -5290, "x2": 5173, "y2": -5290},
    {"x1": 5173, "y1": -5290, "x2": 4838.5, "y2": -6550},
    {"x1": 4838.5, "y1": -6550, "x2": 2161.5, "y2": -6550},
    {"x1": 2161.5, "y1": -6550, "x2": 1827, "y2": -5290}
]

# Sub 3 (LEFT): 等腰梯形
# Near edge (X = 1710): length = 85mm (Y: -1827..-5173)
# Far edge (X = 450): length = 68mm (Y: -2161.5..-4838.5)
s3_lines = [
    {"x1": 450, "y1": -2161.5, "x2": 1710, "y2": -1827},
    {"x1": 1710, "y1": -1827, "x2": 1710, "y2": -5173},
    {"x1": 1710, "y1": -5173, "x2": 450, "y2": -4838.5},
    {"x1": 450, "y1": -4838.5, "x2": 450, "y2": -2161.5}
]

# Sub 2 (RIGHT): 等腰梯形
# Near edge (X = 5290): length = 85mm (Y: -1827..-5173)
# Far edge (X = 6550): length = 68mm (Y: -2161.5..-4838.5)
s2_lines = [
    {"x1": 5290, "y1": -1827, "x2": 6550, "y2": -2161.5},
    {"x1": 6550, "y1": -2161.5, "x2": 6550, "y2": -4838.5},
    {"x1": 6550, "y1": -4838.5, "x2": 5290, "y2": -5173},
    {"x1": 5290, "y1": -5173, "x2": 5290, "y2": -1827}
]

clean_lines = mb_lines + s4_lines + s1_lines + s3_lines + s2_lines
print(f"Total clean, unfragmented outline lines: {len(clean_lines)}")

lines_json = json.dumps(clean_lines)

js_code = f'''
await eda.dmt_EditorControl.openDocument('{pcb_uuid}');

// 1. Delete all existing Layer 11 lines and arcs (removes all 120 fragmented corner segments)
const lines = await eda.pcb_PrimitiveLine.getAll();
const outlineLines = (lines || []).filter(l => l.layer === 11);
if (outlineLines.length) {{
    await eda.pcb_PrimitiveLine.delete(outlineLines.map(l => l.primitiveId));
}}
const arcs = await eda.pcb_PrimitiveArc.getAll();
const outlineArcs = (arcs || []).filter(a => a.layer === 11);
if (outlineArcs.length) {{
    await eda.pcb_PrimitiveArc.delete(outlineArcs.map(a => a.primitiveId));
}}

// 2. Create clean, complete 20 lines (Main board + 4 Sub-board trapezoids)
const lineList = {lines_json};
for (const item of lineList) {{
    await eda.pcb_PrimitiveLine.create('', 11, item.x1, item.y1, item.x2, item.y2, 10, false);
}}

await eda.pcb_Document.zoomToBoardOutline();
await eda.pcb_Document.save();
return {{ success: true, count: lineList.length }};
'''

res = execute(js_code)
print("Clean outlines created:", res)
