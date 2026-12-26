import math

def path_len(pts):
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))

def generate_serpentine(x_start, x_end, y_base, needed_extra, amp_max=120.0, pitch=25.0):
    """
    Inserts serpentine loops between x_start and x_end along y_base.
    Returns list of points along the path.
    """
    if needed_extra <= 1.0:
        return [(x_start, y_base), (x_end, y_base)]
    
    # Each loop has 2 vertical legs of length `amp`: adds ~2 * amp extra length.
    # We choose number of loops N and amplitude amp.
    # N * (2 * amp) = needed_extra
    max_loops = int((abs(x_end - x_start) - 20) / pitch)
    if max_loops < 1:
        max_loops = 1
    
    # Calculate required amplitude for N loops:
    # Try N = 1, 2, ... up to max_loops such that amp <= amp_max
    chosen_n = 1
    chosen_amp = needed_extra / 2.0
    for n in range(1, max_loops + 1):
        amp = needed_extra / (2.0 * n)
        if amp <= amp_max:
            chosen_n = n
            chosen_amp = amp
            break
        chosen_n = n
        chosen_amp = amp

    # Generate the points
    pts = [(x_start, y_base)]
    dx_sign = 1 if x_end > x_start else -1
    curr_x = x_start + dx_sign * 10.0
    pts.append((curr_x, y_base))
    
    for i in range(chosen_n):
        y_peak = y_base + (chosen_amp if (i % 2 == 0) else -chosen_amp)
        # 45 degree entry or square with 45 miter
        # Leg up
        pts.append((curr_x, y_peak))
        curr_x += dx_sign * pitch
        pts.append((curr_x, y_peak))
        # Leg down
        pts.append((curr_x, y_base))
        curr_x += dx_sign * pitch
        pts.append((curr_x, y_base))
        
    pts.append((x_end, y_base))
    return pts

# Test it
x1, x2, y0 = 4400.0, 3900.0, -5700.0
needed = 1450.0
pts = generate_serpentine(x1, x2, y0, needed, amp_max=150.0, pitch=30.0)
direct = abs(x2 - x1)
actual = path_len(pts)
print(f"Direct: {direct:.1f}, Actual: {actual:.1f}, Extra: {actual - direct:.1f}, Needed: {needed:.1f}")
