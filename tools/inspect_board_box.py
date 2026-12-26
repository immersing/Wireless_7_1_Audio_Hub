import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const lines = await eda.pcb_PrimitiveLine.getAll();
const outline = (lines || []).filter(l => l.layer === 11);
return outline.map(l => ({ sx: l.startX, sy: l.startY, ex: l.endX, ey: l.endY }));
'''
outline = execute(code)['result']
print(f"Total layer 11 lines: {len(outline)}")

min_x = min(min(l['sx'], l['ex']) for l in outline)
max_x = max(max(l['sx'], l['ex']) for l in outline)
min_y = min(min(l['sy'], l['ey']) for l in outline)
max_y = max(max(l['sy'], l['ey']) for l in outline)

print(f"Overall Board Box: X in [{min_x:.1f}, {max_x:.1f}], Y in [{min_y:.1f}, {max_y:.1f}]")

sub1_lines = [l for l in outline if l['sy'] < -5200 or l['ey'] < -5200]
print(f"Sub 1 outline lines: {len(sub1_lines)}")
s1_min_x = min(min(l['sx'], l['ex']) for l in sub1_lines)
s1_max_x = max(max(l['sx'], l['ex']) for l in sub1_lines)
s1_min_y = min(min(l['sy'], l['ey']) for l in sub1_lines)
s1_max_y = max(max(l['sy'], l['ey']) for l in sub1_lines)
print(f"Sub 1 Box: X in [{s1_min_x:.1f}, {s1_max_x:.1f}], Y in [{s1_min_y:.1f}, {s1_max_y:.1f}]")
