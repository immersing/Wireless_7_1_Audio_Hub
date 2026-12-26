import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({ des: c.designator, x: c.x, y: c.y, rot: c.rotation }));
'''
comps = execute(code)['result']
cmap = {c['des']: c for c in comps}

# Sub 1 -> Sub 4 (Pure Translation in Y by +4960.75):
print("=== TESTING SUB 1 -> SUB 4 TRANSLATION ===")
# Sub 1 -> Sub 4 component mapping:
# U3->U9, U4->U10, J_SUB1->J_SUB4, H1->H7, H2->H8, SW1->SW13, SW2->SW14, SW3->SW15, SW4->SW16...
sub4_pairs = [
    ('U3', 'U9'), ('U4', 'U10'), ('J_SUB1', 'J_SUB4'), ('H1', 'H7'), ('H2', 'H8'),
    ('SW1', 'SW13'), ('SW2', 'SW14'), ('SW3', 'SW15'), ('SW4', 'SW16'),
    ('L5', 'L11'), ('L6', 'L12'),
    ('R40', 'R52'), ('R41', 'R53'), ('R42', 'R54'), ('R43', 'R55'),
    ('C56', 'C80'), ('C57', 'C81'), ('C58', 'C82'), ('C59', 'C83'),
    ('C60', 'C84'), ('C61', 'C85'), ('C62', 'C86'), ('C63', 'C87')
]

max_err_4 = 0.0
for c1_name, c4_name in sub4_pairs:
    c1, c4 = cmap[c1_name], cmap[c4_name]
    pred_x = c1['x']
    pred_y = c1['y'] + 4960.75
    diff = math.hypot(c4['x'] - pred_x, c4['y'] - pred_y)
    if diff > max_err_4: max_err_4 = diff
    # print(f"  {c1_name} -> {c4_name}: actual=({c4['x']:.1f}, {c4['y']:.1f}) pred=({pred_x:.1f}, {pred_y:.1f}) diff={diff:.2f} mil")

print(f"Sub 1 -> Sub 4 max error across ALL 23 components: {max_err_4:.2f} mil")

# Sub 1 -> Sub 2 (Swap X, -Y):
print("\n=== TESTING SUB 1 -> SUB 2 TRANSFORMATION ===")
# J_SUB1: (4605.28, -5464.72) -> J_SUB2: (5464.08, -2394.05)
# Notice: x2 = -y1, y2 = x1 - 7000 roughly.
# Let's find exact dx, dy:
# If x2 = -y1 - 0.64, y2 = -x1 + 2211.23 (or x1 - 6999.33)
sub2_pairs = [
    ('U3', 'U5'), ('U4', 'U6'), ('J_SUB1', 'J_SUB2'), ('H1', 'H3'), ('H2', 'H4'),
    ('SW1', 'SW5'), ('SW2', 'SW6'), ('SW3', 'SW7'), ('SW4', 'SW8'),
    ('L5', 'L7'), ('L6', 'L8'),
    ('R40', 'R44'), ('R41', 'R45'), ('R42', 'R46'), ('R43', 'R47'),
    ('C56', 'C64'), ('C57', 'C65'), ('C58', 'C66'), ('C59', 'C67'),
    ('C60', 'C68'), ('C61', 'C69'), ('C62', 'C70'), ('C63', 'C71')
]
for c1_name, c2_name in sub2_pairs[:5]:
    c1, c2 = cmap[c1_name], cmap[c2_name]
    print(f"  {c1_name}({c1['x']:.1f}, {c1['y']:.1f}) -> {c2_name}({c2['x']:.1f}, {c2['y']:.1f})")
