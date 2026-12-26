import sys, os, time, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute, get_windows

def run_rebuild():
    # 1. Wait for window connection
    print("Checking EDA window connection...")
    for _ in range(15):
        wins = get_windows()
        if wins.get('count', 0) > 0:
            print(f"Connected! Active window: {wins.get('activeWindowId')}")
            break
        time.sleep(1)
    else:
        print("ERROR: No EDA window connected. Please click 'RUN API Gateway' in EasyEDA Pro to connect.")
        return False

    # 2. Get project & PCB info
    init_code = '''
    const proj = await eda.dmt_Project.getCurrentProjectInfo();
    const mainBoard = proj.data.find(b => b.name === 'MAIN_BOARD');
    return {
        hasPcb: !!mainBoard.pcb,
        pcbUuid: mainBoard.pcb ? mainBoard.pcb.uuid : null
    };
    '''
    res = execute(init_code).get('result', {})
    pcb_uuid = res.get('pcbUuid')
    
    if not pcb_uuid:
        print("Creating PCB under MAIN_BOARD...")
        create_code = '''
        const pcbUuid = await eda.dmt_Pcb.createPcb('MAIN_BOARD');
        await new Promise(r => setTimeout(r, 1500));
        return pcbUuid;
        '''
        pcb_uuid = execute(create_code).get('result')
        print(f"Created PCB with UUID: {pcb_uuid}")

    # 3. Open PCB & Import changes from schematic
    print("Opening PCB and importing changes from schematic...")
    import_code = f'''
    await eda.dmt_EditorControl.openDocument('{pcb_uuid}');
    await new Promise(r => setTimeout(r, 1000));
    await eda.pcb_Document.importChanges();
    await new Promise(r => setTimeout(r, 2000));
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    return {{ compCount: comps.length }};
    '''
    res = execute(import_code).get('result', {})
    print(f"Imported components count: {res.get('compCount')}")

    # 4. Build panel outline, slots, stamp holes and mounting holes
    print("Building panel outline (180x180mm), 5 board outlines, 40 stamp holes...")
    outline_code = f'''
    await eda.dmt_EditorControl.openDocument('{pcb_uuid}');
    
    // Clean old lines and pours
    const lines = await eda.pcb_PrimitiveLine.getAll();
    const outlineLines = (lines || []).filter(l => l.layer === 11);
    if (outlineLines.length) {{
        await eda.pcb_PrimitiveLine.delete(outlineLines.map(l => l.primitiveId));
    }}
    const pours = await eda.pcb_PrimitivePour.getAll();
    if (pours && pours.length) {{
        await eda.pcb_PrimitivePour.delete(pours.map(p => p.primitiveId));
    }}

    // Set 4 copper layers
    await eda.pcb_Layer.setTheNumberOfCopperLayers(4);

    const W = 7087, H = 7087;
    // Outer frame
    await eda.pcb_PrimitiveLine.create('', 11, 0, 0, W, 0, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, W, 0, W, -H, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, W, -H, 0, -H, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, 0, -H, 0, 0, 10, false);

    // Main Board (100mm x 100mm = 3937 x 3937 mil)
    const mx1 = 1575, mx2 = 5512, my1 = -1575, my2 = -5512;
    await eda.pcb_PrimitiveLine.create('', 11, mx1, my1, mx2, my1, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, mx2, my1, mx2, my2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, mx2, my2, mx1, my2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, mx1, my2, mx1, my1, 10, false);

    // Sub-board 4 (Top: BT7 & BT8, 68x35mm)
    const s4x1 = 2205, s4x2 = 4882, s4y1 = -118, s4y2 = -1496;
    await eda.pcb_PrimitiveLine.create('', 11, s4x1, s4y1, s4x2, s4y1, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s4x2, s4y1, s4x2, s4y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s4x2, s4y2, s4x1, s4y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s4x1, s4y2, s4x1, s4y1, 10, false);

    // Sub-board 1 (Bottom: BT1 & BT2, 68x35mm)
    const s1x1 = 2205, s1x2 = 4882, s1y1 = -5591, s1y2 = -6969;
    await eda.pcb_PrimitiveLine.create('', 11, s1x1, s1y1, s1x2, s1y1, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s1x2, s1y1, s1x2, s1y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s1x2, s1y2, s1x1, s1y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s1x1, s1y2, s1x1, s1y1, 10, false);

    // Sub-board 3 (Left: BT5 & BT6, 35x68mm)
    const s3x1 = 118, s3x2 = 1496, s3y1 = -2205, s3y2 = -4882;
    await eda.pcb_PrimitiveLine.create('', 11, s3x1, s3y1, s3x2, s3y1, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s3x2, s3y1, s3x2, s3y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s3x2, s3y2, s3x1, s3y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s3x1, s3y2, s3x1, s3y1, 10, false);

    // Sub-board 2 (Right: BT3 & BT4, 35x68mm)
    const s2x1 = 5591, s2x2 = 6969, s2y1 = -2205, s2y2 = -4882;
    await eda.pcb_PrimitiveLine.create('', 11, s2x1, s2y1, s2x2, s2y1, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s2x2, s2y1, s2x2, s2y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s2x2, s2y2, s2x1, s2y2, 10, false);
    await eda.pcb_PrimitiveLine.create('', 11, s2x1, s2y2, s2x1, s2y1, 10, false);

    // 40 Stamp holes (Mouse Bites)
    const topHoles = [2740, 2770, 2800, 2830, 2860, 4240, 4270, 4300, 4330, 4360];
    for (let x of topHoles) {{
        await eda.pcb_PrimitivePad.create(12, '', x, -1535, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
    }}
    for (let x of topHoles) {{
        await eda.pcb_PrimitivePad.create(12, '', x, -5551, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
    }}
    const sideHoles = [-2740, -2770, -2800, -2830, -2860, -4240, -4270, -4300, -4330, -4360];
    for (let y of sideHoles) {{
        await eda.pcb_PrimitivePad.create(12, '', 1535, y, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
    }}
    for (let y of sideHoles) {{
        await eda.pcb_PrimitivePad.create(12, '', 5551, y, 0, ['ELLIPSE', 24, 24], '', ['ROUND', 24], 0, 0, 0, false, 0);
    }}

    // Main Board M3 Mounting Holes
    await eda.pcb_PrimitivePad.create(12, 'MH1', 1750, -1750, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH2', 5337, -1750, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH3', 1750, -5337, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH4', 5337, -5337, 0, ['ELLIPSE', 236, 236], 'GND', ['ROUND', 126], 0, 0, 0, true, 0);

    // Sub-board M3 Mounting Holes
    await eda.pcb_PrimitivePad.create(12, 'MH_S1A', 2280, -6890, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S1B', 4800, -6890, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S4A', 2280, -190, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S4B', 4800, -190, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S3A', 190, -2280, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S3B', 190, -4800, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S2A', 6890, -2280, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);
    await eda.pcb_PrimitivePad.create(12, 'MH_S2B', 6890, -4800, 0, ['ELLIPSE', 200, 200], 'GND', ['ROUND', 106], 0, 0, 0, true, 0);

    // Silkscreen labels
    const alignCenter = 5;
    await eda.pcb_PrimitiveString.create(3, 3543, -4800, 'WIRELESS 7.1 AUDIO HUB - MAIN BOARD', 'Arial', 60, 10, alignCenter, 0, false, 0, false, false);
    await eda.pcb_PrimitiveString.create(3, 3543, -6850, 'SUB 1: BT1 (FL) & BT2 (FR)', 'Arial', 50, 8, alignCenter, 0, false, 0, false, false);
    await eda.pcb_PrimitiveString.create(3, 3543, -200,  'SUB 4: BT7 (SL) & BT8 (SR)', 'Arial', 50, 8, alignCenter, 0, false, 0, false, false);
    await eda.pcb_PrimitiveString.create(3, 220,  -3543, 'SUB 3: BT5 (BL) & BT6 (BR)', 'Arial', 50, 8, alignCenter, 90, false, 0, false, false);
    await eda.pcb_PrimitiveString.create(3, 6860, -3543, 'SUB 2: BT3 (FC) & BT4 (LFE)', 'Arial', 50, 8, alignCenter, 270, false, 0, false, false);

    return 'outline_done';
    '''
    execute(outline_code)
    print("Panel outline and mechanical geometry built!")

    # 5. Place all 221 components
    print("Placing all 221 components into panel...")
    from tools.place_all_components import placements
    chunk_size = 50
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
        for (const item of chunk) {{
            const c = compMap.get(item.des);
            if (c) {{
                const a = c.toAsync();
                a.setState_X(item.x);
                a.setState_Y(item.y);
                a.setState_Rotation(item.rot);
                await a.done();
            }}
        }}
        return 'batch_done';
        '''
        execute(js)

    # 6. Zoom fit and save
    print("Zooming to fit and saving document...")
    finish_code = f'''
    await eda.dmt_EditorControl.openDocument('{pcb_uuid}');
    if (eda.pcb_Document && eda.pcb_Document.zoomToFit) {{
        await eda.pcb_Document.zoomToFit();
    }}
    if (eda.pcb_Document && eda.pcb_Document.saveCurrentDocument) {{
        await eda.pcb_Document.saveCurrentDocument();
    }}
    return 'saved';
    '''
    execute(finish_code)
    print("REBUILD COMPLETE AND SAVED SUCCESSFULLY!")
    return True

if __name__ == "__main__":
    run_rebuild()
