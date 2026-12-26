import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB_SUB_UUID = "b7b1a4bb2069f4e7"

with open('tools/sub_symmetric_layout.json') as f:
    sub_layout = json.load(f)

print(f"Loaded {len(sub_layout)} components for Sub Board layout.")

def setup_sub_board():
    # 1. Open document & Draw 65mm x 25mm board outline
    x1, x2 = 2220, 4780
    y1, y2 = -3008, -3992
    
    draw_code = f'''
    await eda.dmt_EditorControl.openDocument('{PCB_SUB_UUID}');
    
    // Clear any existing outline polylines
    const polylines = await eda.pcb_PrimitivePolyline.getAll();
    const outlinePolys = (polylines || []).filter(p => p.layer === 11);
    if (outlinePolys.length) {{
        await eda.pcb_PrimitivePolyline.delete(outlinePolys.map(p => p.primitiveId));
    }}
    
    // Draw 65mm x 25mm outline centered at (3500, -3500)
    const poly = eda.pcb_MathPolygon.createPolygon([
        {x1}, {y1},
        'L', {x2}, {y1},
        'L', {x2}, {y2},
        'L', {x1}, {y2},
        'L', {x1}, {y1}
    ]);
    const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 10, true);
    await eda.pcb_Layer.setTheNumberOfCopperLayers(4);
    
    // Get all components on PCB3
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    return {{
        outlineId: pl ? pl.getState_PrimitiveId() : null,
        comps: (comps || []).map(c => ({{
            id: c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId,
            des: c.getState_Designator ? c.getState_Designator() : c.designator
        }}))
    }};
    '''
    res = execute(draw_code)
    data = res.get('result', {})
    comps = data.get('comps', [])
    print(f"Outline created: {data.get('outlineId')}")
    print(f"Found {len(comps)} components on Sub Board PCB.")
    
    comp_map = {c['des']: c['id'] for c in comps if c.get('des')}
    
    updates = []
    for des, pos in sub_layout.items():
        if des in comp_map:
            updates.append({
                "id": comp_map[des],
                "des": des,
                "x": pos["x"],
                "y": pos["y"],
                "rot": pos["rot"],
                "layer": pos.get("layer", 1)
            })
        else:
            print(f"Warning: {des} not found on PCB3!")
            
    print(f"Applying placement for {len(updates)} components...")
    
    place_code = f'''
    await eda.dmt_EditorControl.openDocument('{PCB_SUB_UUID}');
    const updates = {json.dumps(updates)};
    let placed = 0;
    for (let u of updates) {{
        try {{
            await eda.pcb_PrimitiveComponent.modify(u.id, {{
                x: u.x,
                y: u.y,
                rotation: u.rot,
                layer: u.layer
            }});
            placed++;
        }} catch(e) {{}}
    }}
    await eda.pcb_Document.zoomToBoardOutline();
    await eda.pcb_Document.save();
    return {{ placed, total: updates.length }};
    '''
    res2 = execute(place_code, timeout=60)
    print("Sub Board Placement Result:", res2)

if __name__ == "__main__":
    setup_sub_board()
