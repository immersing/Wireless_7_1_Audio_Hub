import math

def path_len(pts):
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))

u3_pins = {
    'S1_BT1_SCK':   {'start': (4526.54, -5504.09), 'target': (2505.79, -5949.34), 'via': (2430.0, -5949.34), 'lane_y': -5640.0},
    'S1_BT1_MOSI':  {'start': (4605.28, -5504.09), 'target': (2505.79, -6299.34), 'via': (2450.0, -6299.34), 'lane_y': -5660.0},
    'S1_BT1_MISO':  {'start': (4684.02, -5504.09), 'target': (2505.79, -5999.34), 'via': (2430.0, -5999.34), 'lane_y': -5620.0},
    'S1_BT1_CS_N':  {'start': (4762.76, -5504.09), 'target': (2505.79, -5899.34), 'via': (2450.0, -5899.34), 'lane_y': -5600.0},
    'S1_BT1_READY': {'start': (4841.50, -5504.09), 'target': (2505.79, -6099.34), 'via': (2450.0, -6099.34), 'lane_y': -5580.0},
}

for net, info in u3_pins.items():
    s = info['start']
    v = info['via']
    t = info['target']
    ly = info['lane_y']
    # Direct Manhattan path with 45 degree bevels or 90
    pts = [s, (s[0], ly), (v[0], ly), v, t]
    l = path_len(pts)
    print(f"{net:15s}: direct path length = {l:.1f} mil")
