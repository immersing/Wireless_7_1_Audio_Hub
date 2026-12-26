import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

with open('tools/pcb_routes_backup_before_step1.json', 'r') as f:
    backup = json.load(f)

b_lines = backup['lines']
b_vias = backup['vias']

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const currentLines = await eda.pcb_PrimitiveLine.getAll();
const currentVias = await eda.pcb_PrimitiveVia.getAll();
return {
    lineIds: currentLines.map(l => l.primitiveId),
    viaIds: currentVias.map(v => v.primitiveId)
};
'''
cur = execute(code)['result']
cur_line_ids = set(cur['lineIds'])
cur_via_ids = set(cur['viaIds'])

missing_mb_lines = [l for l in b_lines if l['id'] not in cur_line_ids and (1800 <= l['sx'] <= 5200 and 1800 <= l['ex'] <= 5200 and -5200 <= l['sy'] <= -1800 and -5200 <= l['ey'] <= -1800)]
missing_mb_vias = [v for v in b_vias if v['id'] not in cur_via_ids and (1800 <= v['x'] <= 5200 and -5200 <= v['y'] <= -1800)]

print(f"Restoring {len(missing_mb_vias)} vias and {len(missing_mb_lines)} lines to Main Board...")

restore_code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

const viasToCreate = {json.dumps(missing_mb_vias)};
for (const v of viasToCreate) {{
    await eda.pcb_PrimitiveVia.create(v.net, v.x, v.y, v.hole, v.diameter, undefined, undefined, undefined, false);
}}

const linesToCreate = {json.dumps(missing_mb_lines)};
for (const l of linesToCreate) {{
    await eda.pcb_PrimitiveLine.create(l.net, l.layer, l.sx, l.sy, l.ex, l.ey, l.w, false);
}}

await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.save();
return {{ restoredVias: viasToCreate.length, restoredLines: linesToCreate.length }};
'''

res = execute(restore_code, timeout=90)['result']
print("Result:", res)
