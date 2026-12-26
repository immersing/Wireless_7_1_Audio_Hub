import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
code = '''
const lines = (await eda.pcb_PrimitiveLine.getAll() || []).filter(l => l.net === 'S1_BT1_SCK');
return lines.map(l => ({ sx: l.startX, sy: l.startY, ex: l.endX, ey: l.endY, layer: l.layer }));
'''
r = execute(code)['result']
print(f'Total segments for S1_BT1_SCK: {len(r)}')
for i, l in enumerate(r):
    print(f"{i:2d}: L{l['layer']} ({l['sx']:.2f}, {l['sy']:.2f}) -> ({l['ex']:.2f}, {l['ey']:.2f})")
