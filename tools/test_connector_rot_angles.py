import math

p1 = (4526.54, -5504.09) # J_SUB1 Pin 5
targets = {
    'J_SUB2': (5503.4, -2472.8),
    'J_SUB3': (1574.9, -4686.1),
    'J_SUB4': (2318.4, -1573.3),
}

def rot(p, deg):
    rad = math.radians(deg)
    dx = p[0] - 3500.0
    dy = p[1] - (-3500.0)
    rx = dx * math.cos(rad) - dy * math.sin(rad)
    ry = dx * math.sin(rad) + dy * math.cos(rad)
    return rx + 3500.0, ry - 3500.0

for name, pt in targets.items():
    print(f"\n--- Testing rotations for {name} ---")
    for deg in [90, -90, 180, 270, -270]:
        rp = rot(p1, deg)
        diff = math.hypot(rp[0] - pt[0], rp[1] - pt[1])
        if diff < 100:
            print(f"  deg={deg:4d}: expected {pt}, got ({rp[0]:.1f}, {rp[1]:.1f}), diff = {diff:.2f} mil")
