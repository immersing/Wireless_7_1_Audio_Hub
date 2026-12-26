import json

with open('tools/user_adjusted_positions.json', encoding='utf-8') as f:
    comps = json.load(f)

cmap = {c['des']: c for c in comps}

# Map equivalent components across boards:
# Format: (Sub1, Sub2, Sub3, Sub4)
mapping = [
    # ICs
    ('U3', 'U5', 'U7', 'U9'),
    ('U4', 'U6', 'U8', 'U10'),
    # B2B
    ('J_SUB1', 'J_SUB2', 'J_SUB3', 'J_SUB4'),
    # UART Headers
    ('H1', 'H4', 'H5', 'H8'), # check which header corresponds to which!
    ('H2', 'H3', 'H6', 'H7'),
    # Inductors
    ('L5', 'L8', 'L9', 'L12'),
    ('L6', 'L7', 'L10', 'L11'),
    # Buttons
    ('SW1', 'SW7', 'SW9', 'SW15'),
    ('SW2', 'SW8', 'SW10', 'SW16'),
    ('SW3', 'SW5', 'SW11', 'SW13'),
    ('SW4', 'SW6', 'SW12', 'SW14'),
    # Resistors
    ('R40', 'R44', 'R48', 'R52'),
    ('R41', 'R45', 'R49', 'R53'),
    ('R42', 'R46', 'R50', 'R54'),
    ('R43', 'R47', 'R51', 'R55'),
    # Capacitors
    ('C56', 'C68', 'C72', 'C84'),
    ('C57', 'C69', 'C73', 'C85'),
    ('C58', 'C70', 'C74', 'C86'),
    ('C59', 'C71', 'C75', 'C87'),
    ('C60', 'C64', 'C76', 'C80'),
    ('C61', 'C65', 'C77', 'C81'),
    ('C62', 'C66', 'C78', 'C82'),
    ('C63', 'C67', 'C79', 'C83'),
]

# Let's inspect relative coordinates on each board:
# For Sub 1: anchor is J_SUB1 (4605, -5385). Local X = x - 4605, Local Y = y - (-5385)
# For Sub 4: anchor is J_SUB4 (2395, -1615). Rotated 180 deg: Local X = -(x - 2395), Local Y = -(y - (-1615))
# For Sub 2: anchor is J_SUB2 (5385, -2395). Rotated 90 deg: Local X = -(y - (-2395)), Local Y = x - 5385
# For Sub 3: anchor is J_SUB3 (1615, -4605). Rotated 270 deg: Local X = y - (-4605), Local Y = -(x - 1615)

def local_coords(c, b_idx):
    x, y = c['x'], c['y']
    if b_idx == 1:
        lx = x - 4605
        ly = y - (-5385)
    elif b_idx == 4:
        lx = -(x - 2395)
        ly = -(y - (-1615))
    elif b_idx == 2:
        lx = -(y - (-2395))
        ly = x - 5385
    elif b_idx == 3:
        lx = y - (-4605)
        ly = -(x - 1615)
    return lx, ly

print(f"{'Group':25s} | {'Sub 1 Local (lx, ly)':22s} | {'Sub 2 Local':18s} | {'Sub 3 Local':18s} | {'Sub 4 Local':18s} | Status")
print("-" * 125)

for grp in mapping:
    c1, c2, c3, c4 = cmap[grp[0]], cmap[grp[1]], cmap[grp[2]], cmap[grp[3]]
    l1 = local_coords(c1, 1)
    l2 = local_coords(c2, 2)
    l3 = local_coords(c3, 3)
    l4 = local_coords(c4, 4)
    
    diff2 = max(abs(l2[0] - l1[0]), abs(l2[1] - l1[1]))
    diff3 = max(abs(l3[0] - l1[0]), abs(l3[1] - l1[1]))
    diff4 = max(abs(l4[0] - l1[0]), abs(l4[1] - l1[1]))
    max_err = max(diff2, diff3, diff4)
    
    status = "EXACT (0 mil)" if max_err == 0 else f"Err={max_err} mil"
    print(f"{str(grp):25s} | {str(l1):22s} | {str(l2):18s} | {str(l3):18s} | {str(l4):18s} | {status}")
