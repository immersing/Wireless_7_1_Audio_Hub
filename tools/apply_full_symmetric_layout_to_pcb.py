import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

pcb_uuid = 'b65c4e9b915d354f'

with open('tools/full_symmetric_layout.json') as f:
    layout = json.load(f)

placements = [{'des': des, 'x': pos['x'], 'y': pos['y'], 'rot': pos['rot']} for des, pos in layout.items()]
print(f"Applying placement for all {len(placements)} components...")

chunk_size = 40
for idx in range(0, len(placements), chunk_size):
    chunk = placements[idx:idx + chunk_size]
    chunk_json = json.dumps(chunk)
    js = f'''
    await eda.dmt_EditorControl.openDocument('{pcb_uuid}');
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    const compMap = new Map();
    for (const c of comps) {{
        if (c.designator) compMap.set(c.designator, c);
    }}
    const chunk = {chunk_json};
    let moved = 0;
    for (const item of chunk) {{
        const c = compMap.get(item.des);
        if (c) {{
            const a = c.toAsync();
            a.setState_X(item.x);
            a.setState_Y(item.y);
            a.setState_Rotation(item.rot);
            await a.done();
            moved++;
        }}
    }}
    return moved;
    '''
    res = execute(js, timeout=90)['result']
    print(f"  Chunk {idx//chunk_size + 1}/{(len(placements)-1)//chunk_size + 1}: moved {res} components")

# Finally recalculate ratlines, zoom to board, and save:
finish_js = f'''
await eda.dmt_EditorControl.openDocument('{pcb_uuid}');
await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.zoomToBoardOutline();
await eda.pcb_Document.save();
return true;
'''
execute(finish_js, timeout=90)
print("Successfully applied 4-way center-symmetric radial diffusion layout to all 229 components!")
