import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
return {
    lines: (lines || []).map(l => ({ id: l.primitiveId, layer: l.layer, net: l.net, sx: l.startX, sy: l.startY, ex: l.endX, ey: l.endY, w: l.lineWidth })),
    vias: (vias || []).map(v => ({ id: v.primitiveId, net: v.net, x: v.x, y: v.y, hd: v.holeDiameter, d: v.diameter }))
};
'''
data = execute(code)['result']
with open('tools/pcb_routes_backup_before_step1.json', 'w', encoding='utf-8') as f:
    json.dump(data, f)
print(f"Backed up {len(data['lines'])} lines and {len(data['vias'])} vias to tools/pcb_routes_backup_before_step1.json!")
