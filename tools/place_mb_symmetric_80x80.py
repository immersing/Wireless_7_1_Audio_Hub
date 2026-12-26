import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# Load the verified zero-overlap 4-way symmetrical layout for Main Board
with open('tools/spacious_decoupled_layout.json') as f:
    full_layout = json.load(f)
with open('tools/mb_component_list.json') as f:
    mb_comps = json.load(f)

mb_layout = {k: full_layout[k] for k in mb_comps if k in full_layout}
print(f"Loaded layout for {len(mb_layout)} Main Board components.")

def apply_mb_layout():
    # 1. Query current components on PCB1
    check_code = '''
    await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    return (comps || []).map(c => ({
        id: c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId,
        des: c.getState_Designator ? c.getState_Designator() : c.designator
    }));
    '''
    res = execute(check_code)
    current_comps = res.get('result', [])
    print(f"Current components on PCB1: {len(current_comps)}")

    if len(current_comps) == 0:
        print("\n[NOTE] No components found on PCB1.")
        print("Please click '设计 -> 更新PCB' (Design -> Update PCB) in the EasyEDA Pro client window to import the components from the schematic first.")
        print("Once imported, run this script again to instantly arrange all 137 components into the perfect 80x80mm 4-way center-symmetrical layout!\n")
        return False

    comp_map = {c['des']: c['id'] for c in current_comps if c.get('des')}

    # 2. Batch update positions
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

    print(f"Matching components to place: {len(updates)} of {len(mb_layout)}")

    update_code = f'''
    await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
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

    res2 = execute(update_code, timeout=120)
    print("Placement Result:", res2)
    return True

if __name__ == "__main__":
    apply_mb_layout()
