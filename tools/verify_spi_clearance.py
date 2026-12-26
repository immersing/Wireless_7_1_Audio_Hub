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
    # If they intersect or overlap
    return min(
        dist_pt_seg(x1, y1, x3, y3, x4, y4),
        dist_pt_seg(x2, y2, x3, y3, x4, y4),
        dist_pt_seg(x3, y3, x1, y1, x2, y2),
        dist_pt_seg(x4, y4, x1, y1, x2, y2)
    )

def add_serpentine_to_path(pts, target_len, y_min, y_max, pitch=25.0):
    curr = path_len(pts)
    needed = target_len - curr
    if needed <= 0.5:
        return pts
    
    best_idx = -1
    best_len = 0
    for i in range(len(pts) - 1):
        if abs(pts[i][1] - pts[i+1][1]) < 0.1:
            seg_l = abs(pts[i+1][0] - pts[i][0])
            if seg_l > best_len:
                best_len = seg_l
                best_idx = i
                
    if best_idx == -1:
        return pts
        
    p1 = pts[best_idx]
    p2 = pts[best_idx + 1]
    y_base = p1[1]
    
    avail_up = y_max - y_base
    avail_down = y_base - y_min
    max_amp = max(20.0, min(avail_up if avail_up > avail_down else avail_down, 80.0))
    sign = 1.0 if avail_up >= avail_down else -1.0
    
    n_loops = max(1, int(math.ceil(needed / (2.0 * max_amp))))
    amp = needed / (2.0 * n_loops)
    
    x_start = p1[0]
    x_end = p2[0]
    dx_sign = 1.0 if x_end > x_start else -1.0
    
    serp_width = n_loops * 2 * pitch
    margin = (best_len - serp_width) / 2.0
    if margin < 10.0:
        pitch = (best_len - 20.0) / (n_loops * 2)
        margin = 10.0
        
    new_pts = pts[:best_idx + 1]
    curr_x = x_start + dx_sign * margin
    new_pts.append((curr_x, y_base))
    
    for i in range(n_loops):
        y_peak = y_base + sign * amp
        new_pts.append((curr_x, y_peak))
        curr_x += dx_sign * pitch
        new_pts.append((curr_x, y_peak))
        new_pts.append((curr_x, y_base))
        if i < n_loops - 1:
            curr_x += dx_sign * pitch
            new_pts.append((curr_x, y_base))
            
    new_pts.append((x_end, y_base))
    new_pts.extend(pts[best_idx + 2:])
    return new_pts

# Staggered via X positions so vertical drops NEVER intersect:
u3_configs = {
    'S1_BT1_CS_N':  {'start': (4762.76, -5504.09), 'target': (2505.79, -5899.34), 'via': (2450.0, -5899.34), 'lane_y': -5580.0, 'y_min': -5590.0, 'y_max': -5560.0},
    'S1_BT1_SCK':   {'start': (4526.54, -5504.09), 'target': (2505.79, -5949.34), 'via': (2420.0, -5949.34), 'lane_y': -5605.0, 'y_min': -5620.0, 'y_max': -5595.0},
    'S1_BT1_MISO':  {'start': (4684.02, -5504.09), 'target': (2505.79, -5999.34), 'via': (2390.0, -5999.34), 'lane_y': -5630.0, 'y_min': -5645.0, 'y_max': -5620.0},
    'S1_BT1_READY': {'start': (4841.50, -5504.09), 'target': (2505.79, -6099.34), 'via': (2360.0, -6099.34), 'lane_y': -5655.0, 'y_min': -5670.0, 'y_max': -5645.0},
    'S1_BT1_MOSI':  {'start': (4605.28, -5504.09), 'target': (2505.79, -6299.34), 'via': (2330.0, -6299.34), 'lane_y': -5680.0, 'y_min': -5695.0, 'y_max': -5670.0},
}

u4_configs = {
    'S1_BT2_CS_N':  {'start': (4762.76, -5425.35), 'target': (3805.79, -5899.34), 'via': (3750.0, -5899.34), 'x_drop': 4900.0, 'lane_y': -5899.34, 'y_min': -5930.0, 'y_max': -5870.0},
    'S1_BT2_SCK':   {'start': (4526.54, -5425.35), 'target': (3805.79, -5949.34), 'via': (3720.0, -5949.34), 'x_drop': 4930.0, 'lane_y': -5949.34, 'y_min': -5980.0, 'y_max': -5920.0},
    'S1_BT2_MISO':  {'start': (4684.02, -5425.35), 'target': (3805.79, -5999.34), 'via': (3690.0, -5999.34), 'x_drop': 4960.0, 'lane_y': -5999.34, 'y_min': -6030.0, 'y_max': -5970.0},
    'S1_BT2_READY': {'start': (4841.50, -5425.35), 'target': (3805.79, -6099.34), 'via': (3660.0, -6099.34), 'x_drop': 4990.0, 'lane_y': -6099.34, 'y_min': -6130.0, 'y_max': -6070.0},
    'S1_BT2_MOSI':  {'start': (4605.28, -5425.35), 'target': (3805.79, -6299.34), 'via': (3630.0, -6299.34), 'x_drop': 5020.0, 'lane_y': -6299.34, 'y_min': -6330.0, 'y_max': -6270.0},
}

TARGET = 3200.0
all_paths = {}

for net, c in u3_configs.items():
    s, v, t, ly = c['start'], c['via'], c['target'], c['lane_y']
    base_pts = [s, (s[0], ly), (v[0], ly), v, t]
    all_paths[net] = add_serpentine_to_path(base_pts, TARGET, c['y_min'], c['y_max'])

for net, c in u4_configs.items():
    s, v, t, xd, ly = c['start'], c['via'], c['target'], c['x_drop'], c['lane_y']
    base_pts = [s, (xd, s[1]), (xd, ly), v, t]
    all_paths[net] = add_serpentine_to_path(base_pts, TARGET, c['y_min'], c['y_max'])

for net, pts in all_paths.items():
    l = path_len(pts)
    print(f"{net:15s}: Length = {l:.2f} mil, Segments = {len(pts)-1}")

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
                # ignore endpoints if close to connectors
                d = dist_seg_seg(s1, s2)
                clr = d - 7.5
                if clr < min_clearance:
                    min_clearance = clr
                    worst_pair = (n1, n2, clr)

print("-" * 60)
print(f"Minimum clearance between ANY two SPI traces: {min_clearance:.2f} mil (Rule requirement >= 6.0 mil)")
