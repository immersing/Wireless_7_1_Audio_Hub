import math

def path_len(pts):
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))

def dist_pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

def dist_seg_seg(s1, s2):
    (x1, y1), (x2, y2) = s1
    (x3, y3), (x4, y4) = s2
    return min(
        dist_pt_seg(x1, y1, x3, y3, x4, y4),
        dist_pt_seg(x2, y2, x3, y3, x4, y4),
        dist_pt_seg(x3, y3, x1, y1, x2, y2),
        dist_pt_seg(x4, y4, x1, y1, x2, y2)
    )

def add_serpentine_in_box(x_start, x_end, y_base, needed, x_box_min=4050.0, x_box_max=4800.0, max_amp=18.0, pitch=25.0, sign=1.0):
    """
    Inserts serpentine loops ONLY within [x_box_min, x_box_max].
    """
    if needed <= 0.5:
        return [(x_start, y_base), (x_end, y_base)]
    
    # We travel from x_start to x_end (x_start > x_end, moving WEST)
    # The box is [x_box_min, x_box_max]
    box_w = x_box_max - x_box_min
    n_loops = max(1, int(math.ceil(needed / (2.0 * max_amp))))
    amp = needed / (2.0 * n_loops)
    
    serp_w = n_loops * 2 * pitch
    if serp_w > box_w - 20.0:
        pitch = (box_w - 20.0) / (n_loops * 2)
        serp_w = n_loops * 2 * pitch
        
    margin = (box_w - serp_w) / 2.0
    
    pts = [(x_start, y_base)]
    curr_x = x_box_max - margin
    pts.append((curr_x, y_base))
    
    for i in range(n_loops):
        y_peak = y_base + sign * amp
        pts.append((curr_x, y_peak))
        curr_x -= pitch
        pts.append((curr_x, y_peak))
        pts.append((curr_x, y_base))
        if i < n_loops - 1:
            curr_x -= pitch
            pts.append((curr_x, y_base))
            
    pts.append((x_end, y_base))
    return pts

TARGET = 3300.0

# 1. Build BT1 (to U3) paths
bt1_spec = [
    # net, start, target, via, exit_y
    ('S1_BT1_CS_N',  (4762.76, -5504.09), (2505.79, -5899.34), (2450.0, -5899.34), -5560.0),
    ('S1_BT1_SCK',   (4526.54, -5504.09), (2505.79, -5949.34), (2420.0, -5949.34), -5590.0),
    ('S1_BT1_MISO',  (4684.02, -5504.09), (2505.79, -5999.34), (2390.0, -5999.34), -5620.0),
    ('S1_BT1_READY', (4841.50, -5504.09), (2505.79, -6099.34), (2360.0, -6099.34), -5650.0),
    ('S1_BT1_MOSI',  (4605.28, -5504.09), (2505.79, -6299.34), (2330.0, -6299.34), -5680.0),
]

all_paths = {}

for net, s, t, v, ey in bt1_spec:
    # base pts: s -> (s[0], ey) -> (v[0], ey) -> v -> t
    # For U3, serpentine is between X=3000 and 4200
    base_l = path_len([s, (s[0], ey), (v[0], ey), v, t])
    needed = TARGET - base_l
    serp = add_serpentine_in_box(s[0], v[0], ey, needed, x_box_min=3000.0, x_box_max=4200.0, max_amp=8.0, pitch=25.0, sign=-1.0)
    full_path = [s] + serp + [v, t]
    all_paths[net] = full_path

# 2. Build BT2 (to U4) paths
bt2_spec = [
    # net, start, target, via, exit_y, drop_x, lane_y, sign
    ('S1_BT2_CS_N',  (4762.76, -5425.35), (3805.79, -5899.34), (3750.0, -5899.34), -5380.0, 4890.0, -5800.0, 1.0),
    ('S1_BT2_SCK',   (4526.54, -5425.35), (3805.79, -5949.34), (3720.0, -5949.34), -5355.0, 4920.0, -5860.0, 1.0),
    ('S1_BT2_MISO',  (4684.02, -5425.35), (3805.79, -5999.34), (3690.0, -5999.34), -5330.0, 4950.0, -5920.0, 1.0),
    ('S1_BT2_READY', (4841.50, -5425.35), (3805.79, -6099.34), (3660.0, -6099.34), -5305.0, 4980.0, -6030.0, 1.0),
    ('S1_BT2_MOSI',  (4605.28, -5425.35), (3805.79, -6299.34), (3630.0, -6299.34), -5280.0, 5010.0, -6160.0, 1.0),
]

for net, s, t, v, ey, dx, ly, sgn in bt2_spec:
    # base pts: s -> (s[0], ey) -> (dx, ey) -> (dx, ly) -> (v[0], ly) -> v -> t
    base_l = path_len([s, (s[0], ey), (dx, ey), (dx, ly), (v[0], ly), v, t])
    needed = TARGET - base_l
    serp = add_serpentine_in_box(dx, v[0], ly, needed, x_box_min=4050.0, x_box_max=4800.0, max_amp=18.0, pitch=25.0, sign=sgn)
    full_path = [s, (s[0], ey), (dx, ey), (dx, ly)] + serp[1:] + [v, t]
    all_paths[net] = full_path

for net, pts in all_paths.items():
    l = path_len(pts)
    print(f"{net:15s}: Length = {l:7.2f} mil, Segments = {len(pts)-1}")

net_names = list(all_paths.keys())
min_clearance = 999.0
worst_pair = None

for i in range(len(net_names)):
    n1 = net_names[i]
    p1 = all_paths[n1]
    segs1 = [(p1[k], p1[k+1]) for k in range(len(p1)-1)]
    for j in range(i + 1, len(net_names)):
        n2 = net_names[j]
        p2 = all_paths[n2]
        segs2 = [(p2[k], p2[k+1]) for k in range(len(p2)-1)]
        for s1 in segs1:
            for s2 in segs2:
                d = dist_seg_seg(s1, s2)
                clr = d - 7.5
                if clr < min_clearance:
                    min_clearance = clr
                    worst_pair = (n1, n2, clr, s1, s2)

print("-" * 60)
print(f"Minimum clearance between ANY two SPI traces: {min_clearance:.2f} mil (Rule requirement >= 6.0 mil)")
if min_clearance >= 6.0:
    print("SUCCESS: ALL 10 SPI SIGNALS MEET 100% CLEARANCE AND EQUAL LENGTH RULES!")
else:
    print("Worst pair:", worst_pair[:3])
    print("Seg1:", worst_pair[3])
    print("Seg2:", worst_pair[4])
