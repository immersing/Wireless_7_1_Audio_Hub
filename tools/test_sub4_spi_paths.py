import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const pads = await eda.pcb_PrimitivePad.getAll();

const nets = [
    'S4_BT7_SCK','S4_BT7_MOSI','S4_BT7_MISO','S4_BT7_CS_N','S4_BT7_READY',
    'S4_BT8_SCK','S4_BT8_MOSI','S4_BT8_MISO','S4_BT8_CS_N','S4_BT8_READY'
];

const padMap = {};
for (const n of nets) {
    padMap[n] = {};
    for (const p of pads) {
        if (p.net === n) {
            if (p.layer === 12) padMap[n].jsub = { x: p.x, y: p.y };
            else if (p.layer === 1) padMap[n].esp = { x: p.x, y: p.y };
        }
    }
}
return padMap;
'''
pad_map = execute(code)['result']

def path_len(pts):
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))

def add_serpentine_in_box(x_start, x_end, y_base, needed, x_box_min, x_box_max, max_amp=18.0, pitch=25.0, sign=1.0):
    if needed <= 0.5:
        return [(x_start, y_base), (x_end, y_base)]
    box_w = x_box_max - x_box_min
    n_loops = max(1, int(math.ceil(needed / (2.0 * max_amp))))
    amp = needed / (2.0 * n_loops)
    serp_w = n_loops * 2 * pitch
    if serp_w > box_w - 20.0:
        pitch = (box_w - 20.0) / (n_loops * 2)
        serp_w = n_loops * 2 * pitch
    margin = (box_w - serp_w) / 2.0
    dx_sign = 1.0 if x_end > x_start else -1.0
    curr_x = (x_box_max - margin) if dx_sign < 0 else (x_box_min + margin)
    pts = [(x_start, y_base), (curr_x, y_base)]
    for i in range(n_loops):
        y_peak = y_base + sign * amp
        pts.append((curr_x, y_peak))
        curr_x += dx_sign * pitch
        pts.append((curr_x, y_peak))
        pts.append((curr_x, y_base))
        if i < n_loops - 1:
            curr_x += dx_sign * pitch
            pts.append((curr_x, y_base))
    pts.append((x_end, y_base))
    return pts

TARGET = 3300.0

# Sub 4 BT7 config:
# J_SUB4 is at Y ~ -1573, U9 is at X = 3196.65, Y in [-1099, -699]
bt7_cfg = [
    ('S4_BT7_CS_N',  3250.0, -1440.0),
    ('S4_BT7_SCK',   3280.0, -1410.0),
    ('S4_BT7_MISO',  3310.0, -1380.0),
    ('S4_BT7_READY', 3340.0, -1350.0),
    ('S4_BT7_MOSI',  3370.0, -1320.0),
]

# Sub 4 BT8 config:
# J_SUB4 is at Y ~ -1494, U10 is at X = 4496.65, Y in [-1099, -699]
bt8_cfg = [
    ('S4_BT8_CS_N',  4550.0, -1620.0, 2110.0, -1200.0, 1.0),
    ('S4_BT8_SCK',   4580.0, -1645.0, 2080.0, -1140.0, 1.0),
    ('S4_BT8_MISO',  4610.0, -1670.0, 2050.0, -1080.0, 1.0),
    ('S4_BT8_READY', 4640.0, -1695.0, 2020.0, -970.0,  1.0),
    ('S4_BT8_MOSI',  4670.0, -1720.0, 1990.0, -840.0,  1.0),
]

print("Testing Sub 4 BT7 paths:")
for net, vx, ey in bt7_cfg:
    s = (pad_map[net]['jsub']['x'], pad_map[net]['jsub']['y'])
    t = (pad_map[net]['esp']['x'], pad_map[net]['esp']['y'])
    v = (vx, t[1])
    base_pts = [s, (s[0], ey), (vx, ey), v, t]
    base_l = path_len(base_pts)
    needed = TARGET - base_l
    serp = add_serpentine_in_box(s[0], vx, ey, needed, x_box_min=2700.0, x_box_max=3150.0, max_amp=8.0, pitch=25.0, sign=1.0)
    full = [s] + serp + [v, t]
    print(f"  {net:15s}: base={base_l:.1f}, needed={needed:.1f}, full={path_len(full):.1f}")
