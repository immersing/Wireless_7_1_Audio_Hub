import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB_MAIN_UUID = "027b6b7444b161e0"
PCB_SUB_UUID = "b7b1a4bb2069f4e7"

# -------------------------------------------------------------
# 1. APPLY MAIN BOARD (100mm x 100mm)
# -------------------------------------------------------------
def apply_main_board():
    print("\n=== Updating MAIN_BOARD (100mm x 100mm) ===")
    with open('tools/mb_symmetric_100x100_layout.json') as f:
        mb_layout = json.load(f)

    # 100mm = 3937 mil. Half-width = 1968.5 mil
    x1, x2 = 3500.0 - 1968.5, 3500.0 + 1968.5
    y1, y2 = -3500.0 + 1968.5, -3500.0 - 1968.5

    code = f'''
    await eda.dmt_EditorControl.openDocument('{PCB_MAIN_UUID}');
    
    // Clear old outline polylines
    const polylines = await eda.pcb_PrimitivePolyline.getAll();
    const outlinePolys = (polylines || []).filter(p => p.layer === 11);
    if (outlinePolys.length) {{
        await eda.pcb_PrimitivePolyline.delete(outlinePolys.map(p => p.primitiveId));
    }}
    
    // Draw 100mm x 100mm outline
    const poly = eda.pcb_MathPolygon.createPolygon([
        {x1}, {y1},
        'L', {x2}, {y1},
        'L', {x2}, {y2},
        'L', {x1}, {y2},
        'L', {x1}, {y1}
    ]);
    const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 10, true);
    await eda.pcb_Layer.setTheNumberOfCopperLayers(4);
    
    // Query components
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    return {{
        outlineId: pl ? pl.getState_PrimitiveId() : null,
        comps: (comps || []).map(c => ({{
            id: c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId,
            des: c.getState_Designator ? c.getState_Designator() : c.designator
        }}))
    }};
    '''
    res = execute(code)
    data = res.get('result', {})
    comps = data.get('comps', [])
    print(f"Main outline created: {data.get('outlineId')}")
    print(f"Found {len(comps)} components on PCB4.")

    comp_map = {c['des']: c['id'] for c in comps if c.get('des')}
    updates = []
    for des, pos in mb_layout.items():
        if des in comp_map:
            updates.append({
                "id": comp_map[des],
                "des": des,
                "x": pos["x"],
                "y": pos["y"],
                "rot": pos["rot"],
                "layer": pos.get("layer", 1)
            })

    print(f"Applying placement for {len(updates)} Main Board components...")
    place_code = f'''
    await eda.dmt_EditorControl.openDocument('{PCB_MAIN_UUID}');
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
    res2 = execute(place_code, timeout=90)
    print("Main Board Placement Result:", res2)


# -------------------------------------------------------------
# 2. APPLY SUB BOARD (85mm x 40mm)
# -------------------------------------------------------------
def apply_sub_board():
    print("\n=== Updating SUB_BOARD (85mm x 40mm) ===")
    # 85mm x 40mm layout
    sub_layout = {
        "J_SUB1": {"x": 3500.0, "y": -4150.0, "rot": 0, "layer": 1},
        "U3": {"x": 2600.0, "y": -3450.0, "rot": 270, "layer": 1},
        "U4": {"x": 4400.0, "y": -3450.0, "rot": 90, "layer": 1},
        "L5": {"x": 3280.0, "y": -4050.0, "rot": 0, "layer": 1},
        "L6": {"x": 3720.0, "y": -4050.0, "rot": 0, "layer": 1},
        "C56": {"x": 3320.0, "y": -3880.0, "rot": 0, "layer": 1},
        "C60": {"x": 3680.0, "y": -3880.0, "rot": 0, "layer": 1},
        "C57": {"x": 3320.0, "y": -3740.0, "rot": 0, "layer": 1},
        "C61": {"x": 3680.0, "y": -3740.0, "rot": 0, "layer": 1},
        "C58": {"x": 3320.0, "y": -3600.0, "rot": 0, "layer": 1},
        "C62": {"x": 3680.0, "y": -3600.0, "rot": 0, "layer": 1},
        "C59": {"x": 3320.0, "y": -3460.0, "rot": 0, "layer": 1},
        "C63": {"x": 3680.0, "y": -3460.0, "rot": 0, "layer": 1},
        "R40": {"x": 3420.0, "y": -3740.0, "rot": 90, "layer": 1},
        "R42": {"x": 3580.0, "y": -3740.0, "rot": 90, "layer": 1},
        "R41": {"x": 3420.0, "y": -3600.0, "rot": 90, "layer": 1},
        "R43": {"x": 3580.0, "y": -3600.0, "rot": 90, "layer": 1},
        "SW1": {"x": 2600.0, "y": -2880.0, "rot": 0, "layer": 1},
        "SW3": {"x": 4400.0, "y": -2880.0, "rot": 0, "layer": 1},
        "SW2": {"x": 2250.0, "y": -2880.0, "rot": 0, "layer": 1},
        "SW4": {"x": 4750.0, "y": -2880.0, "rot": 0, "layer": 1},
        "H1": {"x": 1980.0, "y": -3450.0, "rot": 90, "layer": 1},
        "H2": {"x": 5020.0, "y": -3450.0, "rot": 90, "layer": 1}
    }

    # 85mm = 3346 mil, 40mm = 1575 mil
    x1, x2 = 1827.0, 5173.0
    y1, y2 = -2713.0, -4287.0

    code = f'''
    await eda.dmt_EditorControl.openDocument('{PCB_SUB_UUID}');
    
    // Clear old outline polylines
    const polylines = await eda.pcb_PrimitivePolyline.getAll();
    const outlinePolys = (polylines || []).filter(p => p.layer === 11);
    if (outlinePolys.length) {{
        await eda.pcb_PrimitivePolyline.delete(outlinePolys.map(p => p.primitiveId));
    }}
    
    // Draw 85mm x 40mm outline
    const poly = eda.pcb_MathPolygon.createPolygon([
        {x1}, {y1},
        'L', {x2}, {y1},
        'L', {x2}, {y2},
        'L', {x1}, {y2},
        'L', {x1}, {y1}
    ]);
    const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 10, true);
    await eda.pcb_Layer.setTheNumberOfCopperLayers(4);
    
    // Query components
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    return {{
        outlineId: pl ? pl.getState_PrimitiveId() : null,
        comps: (comps || []).map(c => ({{
            id: c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId,
            des: c.getState_Designator ? c.getState_Designator() : c.designator
        }}))
    }};
    '''
    res = execute(code)
    data = res.get('result', {})
    comps = data.get('comps', [])
    print(f"Sub outline created: {data.get('outlineId')}")
    print(f"Found {len(comps)} components on PCB3.")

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

    print(f"Applying placement for {len(updates)} Sub Board components...")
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
    apply_main_board()
    apply_sub_board()
