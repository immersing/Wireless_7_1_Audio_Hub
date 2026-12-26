import json, sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const lines = await eda.pcb_PrimitiveLine.getAll();
const outline = (lines || []).filter(l => l.layer === 10 || l.layer === 19); // board outline
return outline.map(l => ({ layer: l.layer, sx: l.startX, sy: l.startY, ex: l.endX, ey: l.endY }));
'''
outline = execute(code)['result']
print(f"Total outline/keepout lines: {len(outline)}")
# Find lines in Sub 1 area (Y < -5200)
sub1_lines = [l for l in outline if l['sy'] < -5200 or l['ey'] < -5200]
print(f"Lines in Sub 1 area: {len(sub1_lines)}")
for l in sub1_lines[:20]:
    print(f"Layer {l['layer']}: ({l['sx']:.1f}, {l['sy']:.1f}) -> ({l['ex']:.1f}, {l['ey']:.1f})")
