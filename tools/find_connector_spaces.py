import json

with open('tools/user_adjusted_positions.json') as f:
    comps = json.load(f)

def find_open_slots_on_edge(x_range, y_range):
    occupied = []
    for c in comps:
        if x_range[0] <= c['x'] <= x_range[1] and y_range[0] <= c['y'] <= y_range[1]:
            occupied.append((c['des'], c['x'], c['y']))
    return occupied

print("=== BOTTOM BORDER ===")
print("Main (X: 3000..4000, Y: -5150..-4800):", find_open_slots_on_edge((3000, 4000), (-5150, -4800)))
print("Sub1 (X: 3000..4000, Y: -5500..-5300):", find_open_slots_on_edge((3000, 4000), (-5500, -5300)))

print("\n=== TOP BORDER ===")
# Near X=2800..3200 or X=3800..4200
print("Main Left of J1 (X: 2500..3100, Y: -2200..-1850):", find_open_slots_on_edge((2500, 3100), (-2200, -1850)))
print("Sub4 Left of J1 (X: 2500..3100, Y: -1680..-1450):", find_open_slots_on_edge((2500, 3100), (-1680, -1450)))
print("Main Right of J1 (X: 3900..4500, Y: -2200..-1850):", find_open_slots_on_edge((3900, 4500), (-2200, -1850)))
print("Sub4 Right of J1 (X: 3900..4500, Y: -1680..-1450):", find_open_slots_on_edge((3900, 4500), (-1680, -1450)))

print("\n=== ALL LEFT COMPS (X <= 2200) ===")
left_comps = [c for c in comps if c['x'] <= 2200 and -5200 <= c['y'] <= -1800]
for c in sorted(left_comps, key=lambda x: -x['y']):
    print(f"  {c['des']}: ({c['x']}, {c['y']})")

print("\n=== ALL TOP COMPS (Y >= -2200) ===")
top_comps = [c for c in comps if c['y'] >= -2200]
for c in sorted(top_comps, key=lambda x: x['x']):
    print(f"  {c['des']}: ({c['x']}, {c['y']})")
