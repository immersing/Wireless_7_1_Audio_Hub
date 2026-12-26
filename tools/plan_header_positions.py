import json

with open('tools/user_adjusted_positions.json') as f:
    comps = json.load(f)

comp_map = {c['des']: c for c in comps}

print("=== SUB 1 (BOTTOM: U3, U4) ===")
for d in ['U3', 'U4', 'H2', 'SW1', 'SW2', 'SW3', 'SW4']:
    c = comp_map.get(d)
    if c:
        print(f"  {d}: ({c['x']}, {c['y']}), rot={c['rot']}")

print("\n=== SUB 2 (RIGHT: U5, U6) ===")
for d in ['U5', 'U6', 'H4', 'SW5', 'SW6', 'SW7', 'SW8']:
    c = comp_map.get(d)
    if c:
        print(f"  {d}: ({c['x']}, {c['y']}), rot={c['rot']}")

print("\n=== SUB 3 (LEFT: U7, U8) ===")
for d in ['U7', 'U8', 'H6', 'SW9', 'SW10', 'SW11', 'SW12']:
    c = comp_map.get(d)
    if c:
        print(f"  {d}: ({c['x']}, {c['y']}), rot={c['rot']}")

print("\n=== SUB 4 (TOP: U9, U10) ===")
for d in ['U9', 'U10', 'H8', 'SW13', 'SW14', 'SW15', 'SW16']:
    c = comp_map.get(d)
    if c:
        print(f"  {d}: ({c['x']}, {c['y']}), rot={c['rot']}")
