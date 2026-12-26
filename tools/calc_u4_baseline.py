import math

def path_len(pts):
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))

u4_pins = {
    'S1_BT2_SCK':   {'start': (4526.54, -5425.35), 'target': (3805.79, -5949.34), 'via': (3730.0, -5949.34), 'lane_y': -5700.0},
    'S1_BT2_MOSI':  {'start': (4605.28, -5425.35), 'target': (3805.79, -6299.34), 'via': (3750.0, -6299.34), 'lane_y': -5720.0},
    'S1_BT2_MISO':  {'start': (4684.02, -5425.35), 'target': (3805.79, -5999.34), 'via': (3730.0, -5999.34), 'lane_y': -5680.0},
    'S1_BT2_CS_N':  {'start': (4762.76, -5425.35), 'target': (3805.79, -5899.34), 'via': (3750.0, -5899.34), 'lane_y': -5660.0},
    'S1_BT2_READY': {'start': (4841.50, -5425.35), 'target': (3805.79, -6099.34), 'via': (3750.0, -6099.34), 'lane_y': -5640.0},
}

for net, info in u4_pins.items():
    s = info['start']
    v = info['via']
    t = info['target']
    ly = info['lane_y']
    pts = [s, (s[0], ly), (v[0], ly), v, t]
    l = path_len(pts)
    print(f"{net:15s}: direct path length = {l:.1f} mil (Delta to 3050 = {3050.0 - l:.1f} mil)")
