import json

with open('tools/user_adjusted_positions.json') as f:
    comps = json.load(f)

comp_map = {c['des']: c for c in comps}

# Boards:
# Sub 1 (Bottom, center roughly 3500, -5900)
# Sub 4 (Top, center roughly 3500, -1100)
# Sub 3 (Left, center roughly 1100, -3500)
# Sub 2 (Right, center roughly 5900, -3500)

print("=== KEY COMPONENT POSITIONS ACROSS THE 4 SUB-BOARDS ===")
groups = [
    ("ESP32 A", ["U3", "U5", "U7", "U9"]),
    ("ESP32 B", ["U4", "U6", "U8", "U10"]),
    ("B2B Conn", ["J_SUB1", "J_SUB2", "J_SUB3", "J_SUB4"]),
    ("UART Header A", ["H1", "H3", "H5", "H7"]),
    ("UART Header B", ["H2", "H4", "H6", "H8"]),
]

for label, des_list in groups:
    print(f"\n{label}:")
    for d in des_list:
        c = comp_map.get(d)
        if c:
            print(f"  {d}: pos=({c['x']}, {c['y']}), rot={c['rot']}")
