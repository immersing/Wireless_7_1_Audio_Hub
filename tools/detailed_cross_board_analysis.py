import sys, os, json
sys.path.insert(0, os.getcwd())

with open('tools/netlist_dump.json', 'r', encoding='utf-8') as f:
    nl = json.load(f)

with open('tools/user_adjusted_positions.json', 'r', encoding='utf-8') as f:
    comps_pos = json.load(f)

# Categorize components by board region:
# Main Board: X in [1827, 5173], Y in [-5173, -1827]
# Sub 4 (Top): Y > -1827
# Sub 1 (Bottom): Y < -5173
# Sub 3 (Left): X < 1827
# Sub 2 (Right): X > 5173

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

# Build net -> list of (des, pin, board)
net_to_pins = {}
comp_info = {}

for uid, cdata in nl['components'].items():
    des = cdata['props']['Designator']
    board = comp_board.get(des, "Unknown")
    comp_info[des] = {
        'board': board,
        'name': cdata['props'].get('DeviceName', ''),
        'value': cdata['props'].get('Value', '')
    }
    pim = cdata.get('pinInfoMap', {})
    for pin_num, pdata in pim.items():
        net = pdata.get('net')
        if net:
            if net not in net_to_pins:
                net_to_pins[net] = []
            net_to_pins[net].append({'des': des, 'pin': pin_num, 'board': board})

print(f"Total Unique Nets: {len(net_to_pins)}")

# Analyze H1..H8 specifically
print("\n=== HEADERS H1..H8 ANALYSIS ===")
for h_des in [f"H{i}" for i in range(1, 9)]:
    board = comp_board.get(h_des, 'Unknown')
    pins = []
    for net, plist in net_to_pins.items():
        for p in plist:
            if p['des'] == h_des:
                pins.append((p['pin'], net))
    pins.sort(key=lambda x: int(x[0]) if x[0].isdigit() else x[0])
    print(f"{h_des} (on {board}): {len(pins)} pins")
    for p_num, net in pins:
        print(f"  pin {p_num}: {net}")

# Cross-board nets analysis
cross_nets = {}
for net, plist in net_to_pins.items():
    boards = set(p['board'] for p in plist)
    if len(boards) > 1:
        headers = [f"{p['des']}.{p['pin']}" for p in plist if p['des'].startswith('H')]
        non_headers = [f"{p['des']}.{p['pin']} ({p['board']})" for p in plist if not p['des'].startswith('H')]
        cross_nets[net] = {
            'boards': list(boards),
            'headers': headers,
            'non_headers': non_headers,
            'has_header': len(headers) > 0
        }

print(f"\n=== CROSS BOARD NETS SUMMARY ===")
print(f"Total cross-board nets: {len(cross_nets)}")
bypassing = {k: v for k, v in cross_nets.items() if not v['has_header']}
with_hdr = {k: v for k, v in cross_nets.items() if v['has_header']}
print(f"Nets WITH header: {len(with_hdr)}")
print(f"Nets WITHOUT header (Directly crossing!): {len(bypassing)}")

print("\n--- ALL NETS WITHOUT HEADERS (BYPASSING) ---")
for k, v in sorted(bypassing.items()):
    print(f"Net: {k}")
    print(f"  Boards involved: {v['boards']}")
    print(f"  Pins: {v['non_headers']}")

print("\n--- ALL NETS WITH HEADERS ---")
for k, v in sorted(with_hdr.items()):
    print(f"Net: {k}")
    print(f"  Boards involved: {v['boards']}")
    print(f"  Headers: {v['headers']}")
    print(f"  Other pins: {v['non_headers']}")
