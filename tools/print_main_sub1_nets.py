import json

with open('tools/netlist_dump.json', 'r', encoding='utf-8') as f:
    nl = json.load(f)

with open('tools/user_adjusted_positions.json', 'r', encoding='utf-8') as f:
    comps_pos = json.load(f)

comp_board = {}
for c in comps_pos:
    des = c['des']
    x, y = c['x'], c['y']
    if 1827 <= x <= 5173 and -5173 <= y <= -1827:
        comp_board[des] = "Main"
    elif y > -1827:
        comp_board[des] = "Sub4_Top"
    elif y < -5173:
        comp_board[des] = "Sub1_Bottom"
    elif x < 1827:
        comp_board[des] = "Sub3_Left"
    elif x > 5173:
        comp_board[des] = "Sub2_Right"
    else:
        comp_board[des] = "Unknown"

net_pins = {}
for uid, cdata in nl['components'].items():
    des = cdata['props']['Designator']
    b = comp_board.get(des, 'Unknown')
    pim = cdata.get('pinInfoMap', {})
    for p_num, pdata in pim.items():
        net = pdata.get('net')
        if net:
            if net not in net_pins:
                net_pins[net] = []
            net_pins[net].append((des, p_num, b))

print("=== NETS CONNECTING MAIN AND SUB 1 (BOTTOM) ===")
for net, plist in sorted(net_pins.items()):
    boards = set(p[2] for p in plist)
    if 'Main' in boards and 'Sub1_Bottom' in boards:
        print(f"Net: {net}")
        for des, pin, b in plist:
            print(f"   {b}: {des}.{pin}")
