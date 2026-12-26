import json
import math

with open('tools/user_adjusted_positions.json', encoding='utf-8') as f:
    comps = json.load(f)

cmap = {c['des']: c for c in comps}

sub1 = ['C56', 'C57', 'C58', 'C59', 'C60', 'C61', 'C62', 'C63', 'H1', 'H2', 'J_SUB1', 'L5', 'L6', 'R40', 'R41', 'R42', 'R43', 'SW1', 'SW2', 'SW3', 'SW4', 'U3', 'U4']
sub2 = ['C64', 'C65', 'C66', 'C67', 'C68', 'C69', 'C70', 'C71', 'H3', 'H4', 'J_SUB2', 'L7', 'L8', 'R44', 'R45', 'R46', 'R47', 'SW5', 'SW6', 'SW7', 'SW8', 'U5', 'U6']
sub3 = ['C72', 'C73', 'C74', 'C75', 'C76', 'C77', 'C78', 'C79', 'H5', 'H6', 'J_SUB3', 'L9', 'L10', 'R48', 'R49', 'R50', 'R51', 'SW9', 'SW10', 'SW11', 'SW12', 'U7', 'U8']
sub4 = ['C80', 'C81', 'C82', 'C83', 'C84', 'C85', 'C86', 'C87', 'H7', 'H8', 'J_SUB4', 'L11', 'L12', 'R52', 'R53', 'R54', 'R55', 'SW13', 'SW14', 'SW15', 'SW16', 'U9', 'U10']

# Let's inspect the bounding box and relative layout of each sub-board
for name, cnames, anchor in [('Sub 1 (Bottom)', sub1, 'J_SUB1'),
                             ('Sub 2 (Right)', sub2, 'J_SUB2'),
                             ('Sub 3 (Left)', sub3, 'J_SUB3'),
                             ('Sub 4 (Top)', sub4, 'J_SUB4')]:
    anc = cmap[anchor]
    xs = [cmap[c]['x'] for c in cnames]
    ys = [cmap[c]['y'] for c in cnames]
    print(f"=== {name} ===")
    print(f"  Anchor {anchor}: ({anc['x']}, {anc['y']}), rot={anc['rot']}")
    print(f"  X span: [{min(xs)}, {max(xs)}] (width={max(xs)-min(xs)})")
    print(f"  Y span: [{min(ys)}, {max(ys)}] (height={max(ys)-min(ys)})")
    
    # Relative to anchor:
    # Let's print out relative coordinates for key components:
    # U, H, SW, L
    for c in cnames:
        dx = cmap[c]['x'] - anc['x']
        dy = cmap[c]['y'] - anc['y']
        rot = cmap[c]['rot']
        # print if key component
        if c.startswith(('U', 'H', 'J', 'SW')):
            print(f"    {c:7s}: dx={dx:+6d}, dy={dy:+6d}, rot={rot:3d}")
