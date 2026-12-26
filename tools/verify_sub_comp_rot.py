import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
return (comps || []).map(c => ({ des: c.designator, x: c.x, y: c.y, rot: c.rotation }));
'''
comps = execute(code)['result']
comp_map = {c['des']: c for c in comps}

# Pairs between Sub 1 and other subs:
# Sub 1: U3, U4, J_SUB1, H1, H2, SW1..4, L5..6, R40..43, C56..63
# Sub 2: U5, U6, J_SUB2, H3, H4, SW5..8, L7..8, R44..47, C64..71
# Sub 4: U9, U10, J_SUB4, H7, H8, SW13..16, L11..12, R52..55, C80..87
# Sub 3: U7, U8, J_SUB3, H5, H6, SW9..12, L9..10, R48..51, C72..79

def rotate(x, y, deg):
    rad = math.radians(deg)
    dx = x - 3500.0
    dy = y - (-3500.0)
    rx = dx * math.cos(rad) - dy * math.sin(rad)
    ry = dx * math.sin(rad) + dy * math.cos(rad)
    return rx + 3500.0, ry - 3500.0

print("Testing rotational symmetry of components:")
for des1, des2, deg in [('U3', 'U5', 90), ('U4', 'U6', 90), ('J_SUB1', 'J_SUB2', 90),
                       ('U3', 'U9', 180), ('U4', 'U10', 180), ('J_SUB1', 'J_SUB4', 180),
                       ('U3', 'U7', 270), ('U4', 'U8', 270), ('J_SUB1', 'J_SUB3', 270)]:
    c1 = comp_map[des1]
    c2 = comp_map[des2]
    expected_x, expected_y = rotate(c1['x'], c1['y'], deg)
    diff = math.hypot(c2['x'] - expected_x, c2['y'] - expected_y)
    print(f"  {des1} -> {des2} (deg={deg}): diff = {diff:.2f} mil")
