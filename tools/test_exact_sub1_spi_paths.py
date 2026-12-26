import math

def path_len(pts):
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))

def add_serpentine_to_path(pts, target_len, y_min, y_max, pitch=25.0):
    """
    Takes an initial piecewise linear path `pts`, finds the longest horizontal segment,
    and inserts serpentine meanders within [y_min, y_max] to make total length == target_len.
    """
    curr = path_len(pts)
    needed = target_len - curr
    if needed <= 0.5:
        return pts
    
    # Find longest horizontal segment
    best_idx = -1
    best_len = 0
    for i in range(len(pts) - 1):
        if abs(pts[i][1] - pts[i+1][1]) < 0.1: # horizontal
            seg_l = abs(pts[i+1][0] - pts[i][0])
            if seg_l > best_len:
                best_len = seg_l
                best_idx = i
                
    if best_idx == -1:
        return pts # no horizontal segment
        
    p1 = pts[best_idx]
    p2 = pts[best_idx + 1]
    y_base = p1[1]
    
    # Max amplitude available
    avail_up = y_max - y_base
    avail_down = y_base - y_min
    max_amp = max(20.0, min(avail_up if avail_up > avail_down else avail_down, 120.0))
    sign = 1.0 if avail_up >= avail_down else -1.0
    
    # Calculate loops
    n_loops = max(1, int(math.ceil(needed / (2.0 * max_amp))))
    amp = needed / (2.0 * n_loops)
    
    # Insert loops
    x_start = p1[0]
    x_end = p2[0]
    dx_sign = 1.0 if x_end > x_start else -1.0
    
    # Center the serpentine loops in the segment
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

# Define 5 signals for U3:
u3_configs = {
    'S1_BT1_SCK':   {'start': (4526.54, -5504.09), 'target': (2505.79, -5949.34), 'via': (2430.0, -5949.34), 'lane_y': -5640.0, 'y_min': -5660.0, 'y_max': -5580.0},
    'S1_BT1_MOSI':  {'start': (4605.28, -5504.09), 'target': (2505.79, -6299.34), 'via': (2450.0, -6299.34), 'lane_y': -5660.0, 'y_min': -5680.0, 'y_max': -5600.0},
    'S1_BT1_MISO':  {'start': (4684.02, -5504.09), 'target': (2505.79, -5999.34), 'via': (2430.0, -5999.34), 'lane_y': -5620.0, 'y_min': -5640.0, 'y_max': -5560.0},
    'S1_BT1_CS_N':  {'start': (4762.76, -5504.09), 'target': (2505.79, -5899.34), 'via': (2450.0, -5899.34), 'lane_y': -5600.0, 'y_min': -5620.0, 'y_max': -5540.0},
    'S1_BT1_READY': {'start': (4841.50, -5504.09), 'target': (2505.79, -6099.34), 'via': (2450.0, -6099.34), 'lane_y': -5580.0, 'y_min': -5600.0, 'y_max': -5520.0},
}

# Define 5 signals for U4 (exiting east, down, then west):
u4_configs = {
    'S1_BT2_READY': {'start': (4841.50, -5425.35), 'target': (3805.79, -6099.34), 'via': (3750.0, -6099.34), 'x_drop': 4900.0, 'lane_y': -6099.34, 'y_min': -6200.0, 'y_max': -5950.0},
    'S1_BT2_CS_N':  {'start': (4762.76, -5425.35), 'target': (3805.79, -5899.34), 'via': (3750.0, -5899.34), 'x_drop': 4925.0, 'lane_y': -5899.34, 'y_min': -5990.0, 'y_max': -5750.0},
    'S1_BT2_MISO':  {'start': (4684.02, -5425.35), 'target': (3805.79, -5999.34), 'via': (3730.0, -5999.34), 'x_drop': 4950.0, 'lane_y': -5999.34, 'y_min': -6100.0, 'y_max': -5850.0},
    'S1_BT2_MOSI':  {'start': (4605.28, -5425.35), 'target': (3805.79, -6299.34), 'via': (3750.0, -6299.34), 'x_drop': 4975.0, 'lane_y': -6299.34, 'y_min': -6330.0, 'y_max': -6150.0},
    'S1_BT2_SCK':   {'start': (4526.54, -5425.35), 'target': (3805.79, -5949.34), 'via': (3730.0, -5949.34), 'x_drop': 5000.0, 'lane_y': -5949.34, 'y_min': -6050.0, 'y_max': -5800.0},
}

TARGET = 3050.0
print(f"=== TESTING LENGTH TUNING TO EXACT TARGET {TARGET:.1f} mil ===")
all_results = {}

for net, c in u3_configs.items():
    s, v, t, ly = c['start'], c['via'], c['target'], c['lane_y']
    base_pts = [s, (s[0], ly), (v[0], ly), v, t]
    tuned = add_serpentine_to_path(base_pts, TARGET, c['y_min'], c['y_max'])
    l = path_len(tuned)
    all_results[net] = l
    print(f"{net:15s}: Length = {l:7.2f} mil (Delta = {l - TARGET:+.2f} mil, Segments = {len(tuned)-1})")

for net, c in u4_configs.items():
    s, v, t, xd, ly = c['start'], c['via'], c['target'], c['x_drop'], c['lane_y']
    base_pts = [s, (xd, s[1]), (xd, ly), v, t]
    tuned = add_serpentine_to_path(base_pts, TARGET, c['y_min'], c['y_max'])
    l = path_len(tuned)
    all_results[net] = l
    print(f"{net:15s}: Length = {l:7.2f} mil (Delta = {l - TARGET:+.2f} mil, Segments = {len(tuned)-1})")

lens = list(all_results.values())
max_diff = max(lens) - min(lens)
print("-" * 60)
print(f"Max skew across ALL 10 SPI signals: {max_diff:.3f} mil ({max_diff * 0.0254:.4f} mm)")
