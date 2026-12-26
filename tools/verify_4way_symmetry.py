import json, math

with open('tools/user_adjusted_positions.json', encoding='utf-8') as f:
    comps = json.load(f)

cmap = {c['des']: c for c in comps}
CX, CY = 3500.0, -3500.0

pairs = [
    # (Sub1, Sub2, Sub4, Sub3)
    ('U3', 'U6', 'U10', 'U7'),
    ('U4', 'U5', 'U9', 'U8'),
    ('J_SUB1', 'J_SUB2', 'J_SUB4', 'J_SUB3'),
    ('H1', 'H4', 'H8', 'H5'),
    ('H2', 'H3', 'H7', 'H6'),
    ('L5', 'L8', 'L12', 'L9'),
    ('L6', 'L7', 'L11', 'L10'),
    ('SW1', 'SW7', 'SW15', 'SW9'),
    ('SW2', 'SW8', 'SW16', 'SW10'),
    ('SW3', 'SW5', 'SW13', 'SW11'),
    ('SW4', 'SW6', 'SW14', 'SW12'),
    ('R40', 'R44', 'R52', 'R48'),
    ('R41', 'R45', 'R53', 'R49'),
    ('R42', 'R46', 'R54', 'R50'),
    ('R43', 'R47', 'R55', 'R51'),
    ('C56', 'C70', 'C86', 'C74'),
    ('C57', 'C71', 'C87', 'C75'),
    ('C58', 'C68', 'C84', 'C72'),
    ('C59', 'C69', 'C85', 'C73'),
    ('C60', 'C66', 'C82', 'C78'),
    ('C61', 'C67', 'C83', 'C79'),
    ('C62', 'C64', 'C80', 'C76'),
    ('C63', 'C65', 'C81', 'C77'),
]

print(f"{'Tuple (Sub1, Sub2, Sub4, Sub3)':32s} | {'Sub2 err':10s} | {'Sub4 err':10s} | {'Sub3 err':10s}")
print("-" * 75)

for d1, d2, d4, d3 in pairs:
    c1 = cmap[d1]
    dx1, dy1 = c1['x'] - CX, c1['y'] - CY
    
    # Sub 2: exp (+90 CCW)
    exp2_x, exp2_y = CX - dy1, CY + dx1
    act2_x, act2_y = cmap[d2]['x'], cmap[d2]['y']
    err2 = math.hypot(act2_x - exp2_x, act2_y - exp2_y)
    
    # Sub 4: exp (+180)
    exp4_x, exp4_y = CX - dx1, CY - dy1
    act4_x, act4_y = cmap[d4]['x'], cmap[d4]['y']
    err4 = math.hypot(act4_x - exp4_x, act4_y - exp4_y)
    
    # Sub 3: exp (+270 CCW)
    exp3_x, exp3_y = CX + dy1, CY - dx1
    act3_x, act3_y = cmap[d3]['x'], cmap[d3]['y']
    err3 = math.hypot(act3_x - exp3_x, act3_y - exp3_y)
    
    err2_str = f"{err2:.1f} mil" if err2 > 0.05 else "0 mil"
    err4_str = f"{err4:.1f} mil" if err4 > 0.05 else "0 mil"
    err3_str = f"{err3:.1f} mil" if err3 > 0.05 else "0 mil"
    
    print(f"{str((d1, d2, d4, d3)):32s} | {err2_str:10s} | {err4_str:10s} | {err3_str:10s}")
