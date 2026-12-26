import sys, os, json, time
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

with open('tools/spacious_decoupled_layout.json') as f:
    layout = json.load(f)

print(f"Loaded Spacious layout for {len(layout)} components.")

items = [{'des': k, 'x': v['x'], 'y': v['y'], 'rot': v['rot'], 'layer': v.get('layer', 1)} for k, v in layout.items()]
batch_size = 35
total_batches = (len(items) + batch_size - 1) // batch_size

for b_idx in range(total_batches):
    chunk = items[b_idx * batch_size : (b_idx + 1) * batch_size]
    print(f"Applying batch {b_idx + 1}/{total_batches} ({len(chunk)} components)...")
    
    js_chunk = json.dumps(chunk)
    code = f'''
    await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    const map = {{}};
    for (const c of comps) map[c.designator] = c;
    
    const chunk = {js_chunk};
    for (const item of chunk) {{
        const c = map[item.des];
        if (c) {{
            const a = c.toAsync();
            a.setState_Layer(item.layer);
            a.setState_X(item.x);
            a.setState_Y(item.y);
            a.setState_Rotation(item.rot);
            await a.done();
        }}
    }}
    return chunk.length;
    '''
    res = execute(code, timeout=60)
    if 'error' in res and res['error']:
        print(f"Error in batch {b_idx + 1}: {res['error']}")
        sys.exit(1)
    print(f"  Batch {b_idx + 1} completed successfully.")

print("All batches applied. Recalculating ratlines and framing board...")
finish_code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.zoomToBoardOutline();
return true;
'''
execute(finish_code, timeout=60)
print("SUCCESS: Spacious layout successfully applied to EasyEDA PCB!")
