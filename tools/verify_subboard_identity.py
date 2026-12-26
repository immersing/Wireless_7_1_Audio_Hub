import json, math

with open('tools/user_adjusted_positions.json') as f:
    comps = json.load(f)

comp_map = {c['des']: c for c in comps}

# Sub 1 (Bottom, angle = 0 / 180 deg)
# Sub 2 (Right, angle = 90 / 270 deg)
# Sub 3 (Left, angle = 270 / 90 deg)
# Sub 4 (Top, angle = 0 deg)

# Center of the entire panel is (3500, -3500)
CX, CY = 3500.0, -3500.0

# Subboard component mapping across the 4 boards
# Sub 1 -> Sub 2 -> Sub 3 -> Sub 4
sub_items = [
    # (Sub1, Sub2, Sub3, Sub4)
    ("U3", "U5", "U7", "U9"),
    ("U4", "U6", "U8", "U10"),
    ("J_SUB1", "J_SUB2", "J_SUB3", "J_SUB4"),
    ("H1", "H3", "H5", "H7"),
    ("H2", "H4", "H6", "H8"),
    ("L5", "L7", "L9", "L11"),
    ("L6", "L8", "L10", "L12"),
    ("SW1", "SW5", "SW9", "SW13"),
    ("SW2", "SW6", "SW10", "SW14"),
    ("SW3", "SW7", "SW11", "SW15"),
    ("SW4", "SW8", "SW12", "SW16"),
    ("R40", "R44", "R48", "R52"),
    ("R41", "R45", "R49", "R53"),
    ("R42", "R46", "R50", "R54"),
    ("R43", "R47", "R51", "R55"),
    ("C56", "C64", "C72", "C80"),
    ("C57", "C65", "C73", "C81"),
    ("C58", "C66", "C74", "C82"),
    ("C59", "C67", "C75", "C83"),
    ("C60", "C68", "C76", "C84"),
    ("C61", "C69", "C77", "C85"),
    ("C62", "C70", "C78", "C86"),
    ("C63", "C71", "C79", "C87"),
]

# Check rotational transformation:
# Bottom (Sub 1): (x, y) relative to (CX, CY)
# To map from Sub 1 to Sub 4 (Top, 180 deg rotation):
#   x_rot = -dx, y_rot = -dy
# To map from Sub 1 to Sub 2 (Right, 90 deg CCW rotation or similar):
#   Let's check rotation matrix between boards!

print(f"Total component types mapped: {len(sub_items)} (23 components per sub-board)")

# Let's check Sub 1 coordinates relative to center (3500, -3500)
diffs = []
for d1, d2, d3, d4 in sub_items:
    c1 = comp_map.get(d1)
    c2 = comp_map.get(d2)
    c3 = comp_map.get(d3)
    c4 = comp_map.get(d4)
    if not (c1 and c2 and c3 and c4):
        print(f"Missing component in tuple ({d1}, {d2}, {d3}, {d4})")
        continue

print("All 23 components exist across all 4 sub-boards!")
