import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 1. Project structure
code = 'const pi = await eda.dmt_Project.getCurrentProjectInfo(); return pi.data;'
data = execute(code)['result']
print("=== PROJECT BOARDS & SCHEMATICS ===")
for i, item in enumerate(data):
    print(f"Item {i}: name={item.get('name')}, type={item.get('itemType')}, uuid={item.get('uuid')}")
    if 'schematic' in item:
        sch = item['schematic']
        print(f"  Schematic: name={sch.get('name')}, uuid={sch.get('uuid')}")
        for p in sch.get('pages', []):
            print(f"    Page: name={p.get('name')}, uuid={p.get('uuid')}")
    if 'pcb' in item:
        pcb = item['pcb']
        print(f"  PCB: name={pcb.get('name')}, uuid={pcb.get('uuid')}")

# 2. PCB Components: Find all H connectors, J connectors, and where they are placed
code2 = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({
    des: c.designator,
    x: c.x,
    y: c.y,
    rot: c.rotation,
    layer: c.layer,
    footprint: c.footprint,
    device: c.device
}));
'''
comps = execute(code2)['result']
print(f"\n=== TOTAL PCB COMPONENTS: {len(comps)} ===")

# Categorize components by board region:
# Main Board: X in [1827, 5173], Y in [-5173, -1827]
# Sub 4 (Top): Y > -1827
# Sub 1 (Bottom): Y < -5173
# Sub 3 (Left): X < 1827
# Sub 2 (Right): X > 5173

board_comps = {"Main": [], "Sub1_Bottom": [], "Sub2_Right": [], "Sub3_Left": [], "Sub4_Top": [], "Other": []}
for c in comps:
    x, y = c['x'], c['y']
    if 1827 <= x <= 5173 and -5173 <= y <= -1827:
        board_comps["Main"].append(c)
    elif y > -1827:
        board_comps["Sub4_Top"].append(c)
    elif y < -5173:
        board_comps["Sub1_Bottom"].append(c)
    elif x < 1827:
        board_comps["Sub3_Left"].append(c)
    elif x > 5173:
        board_comps["Sub2_Right"].append(c)
    else:
        board_comps["Other"].append(c)

for bname, clist in board_comps.items():
    des_list = [c['des'] for c in clist]
    print(f"\n{bname} count: {len(clist)}")
    # Find all headers/connectors starting with H, J, P, CN
    connectors = [d for d in des_list if any(d.startswith(prefix) for prefix in ['H', 'J', 'P', 'CN', 'CON'])]
    print(f"  Connectors in {bname}: {connectors}")
    # Print sample of key ICs
    ics = [d for d in des_list if any(d.startswith(prefix) for prefix in ['U', 'BT', 'ESP', 'STM', 'MCU'])]
    print(f"  Key ICs/Modules in {bname}: {ics}")

# 3. Check all H* components specifically
print("\n=== ALL 'H*' COMPONENTS ===")
h_comps = [c for c in comps if c['des'].startswith('H')]
for hc in sorted(h_comps, key=lambda x: x['des']):
    # determine which board it's on
    x, y = hc['x'], hc['y']
    loc = "Unknown"
    for bname, clist in board_comps.items():
        if any(c['des'] == hc['des'] for c in clist):
            loc = bname
            break
code_pages = '''
const pi = await eda.dmt_Project.getCurrentProjectInfo();
const sch = pi.data && pi.data[0] ? pi.data[0].schematic : null;
return sch && sch.pages ? sch.pages : [];
'''
pages = execute(code_pages).get('result') or []
print(f"\n=== SCHEMATIC PAGES ({len(pages)}) ===")
for p in pages:
    print(f"  Page: {p['name']} ({p['uuid']})")

# 5. Check Nets connecting between boards!
# In PCB, query all nets, and see which nets connect pins of components on Main to Sub1, Sub2, Sub3, Sub4!
code_nets = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const pads = await eda.pcb_PrimitivePad.getAll();
const netPads = {};
for (const p of (pads || [])) {
    if (p.net && p.componentDesignator) {
        if (!netPads[p.net]) netPads[p.net] = [];
        netPads[p.net].push({ des: p.componentDesignator, pin: p.padNumber });
    }
}
return netPads;
'''
net_pads = execute(code_nets)['result']
print(f"\n=== TOTAL NETS IN PCB: {len(net_pads)} ===")

# Map each component to its board
comp_to_board = {}
for bname, clist in board_comps.items():
    for c in clist:
        comp_to_board[c['des']] = bname

# Find nets that connect across boards
cross_board_nets = []
for net_name, plist in net_pads.items():
    boards_involved = set(comp_to_board.get(p['des'], 'Unknown') for p in plist)
    # Exclude purely internal nets
    if len(boards_involved) > 1:
        # Check if this net passes through the headers (H1..H8)
        header_pins = [f"{p['des']}.{p['pin']}" for p in plist if p['des'].startswith('H')]
        non_header_pins = [f"{p['des']}.{p['pin']}" for p in plist if not p['des'].startswith('H')]
        cross_board_nets.append({
            "net": net_name,
            "boards": list(boards_involved),
            "headers": header_pins,
            "non_headers": non_header_pins,
            "has_header": len(header_pins) > 0
        })

print(f"\n=== CROSS-BOARD NETS: {len(cross_board_nets)} ===")
nets_without_headers = [n for n in cross_board_nets if not n['has_header']]
nets_with_headers = [n for n in cross_board_nets if n['has_header']]

print(f"Cross-board nets WITH header: {len(nets_with_headers)}")
print(f"Cross-board nets WITHOUT ANY HEADER (Bypassing connectors!): {len(nets_without_headers)}")

print("\n--- SAMPLE NETS BYPASSING HEADERS ---")
for n in nets_without_headers[:15]:
    print(f"Net '{n['net']}': boards={n['boards']}, non_headers={n['non_headers'][:6]}")

print("\n--- SAMPLE NETS WITH HEADERS ---")
for n in nets_with_headers[:10]:
    print(f"Net '{n['net']}': boards={n['boards']}, headers={n['headers']}, non_headers={n['non_headers'][:6]}")
