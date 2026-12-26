import math

def round_polygon(vertices, radius, num_arc_points=8):
    """
    Given a list of vertices [(x1,y1), (x2,y2), ...], returns a list of line segments
    [((x1,y1), (x2,y2)), ...] that form a smooth closed polygon with rounded corners.
    """
    n = len(vertices)
    corners = []
    
    for i in range(n):
        v_prev = vertices[(i - 1) % n]
        v_curr = vertices[i]
        v_next = vertices[(i + 1) % n]
        
        # Vectors from curr to prev and curr to next
        d1x = v_prev[0] - v_curr[0]
        d1y = v_prev[1] - v_curr[1]
        len1 = math.hypot(d1x, d1y)
        u1x, u1y = d1x / len1, d1y / len1
        
        d2x = v_next[0] - v_curr[0]
        d2y = v_next[1] - v_curr[1]
        len2 = math.hypot(d2x, d2y)
        u2x, u2y = d2x / len2, d2y / len2
        
        # Dot product
        dot = max(-1.0, min(1.0, u1x * u2x + u1y * u2y))
        theta = math.acos(dot)
        
        # Distance from corner to tangent points
        # Clamp radius if edges are too short
        max_r = min(len1, len2) * 0.45 * math.tan(theta / 2.0)
        eff_r = min(radius, max_r)
        d = eff_r / math.tan(theta / 2.0)
        
        # Tangent points
        t1 = (v_curr[0] + d * u1x, v_curr[1] + d * u1y)
        t2 = (v_curr[0] + d * u2x, v_curr[1] + d * u2y)
        
        # Center of arc
        bisect_x = u1x + u2x
        bisect_y = u1y + u2y
        bisect_len = math.hypot(bisect_x, bisect_y)
        if bisect_len < 1e-6:
            # Straight line or 180 deg
            corners.append([v_curr])
            continue
        bx, by = bisect_x / bisect_len, bisect_y / bisect_len
        center_dist = eff_r / math.sin(theta / 2.0)
        center = (v_curr[0] + center_dist * bx, v_curr[1] + center_dist * by)
        
        # Arc start angle (from center to t1) and end angle (from center to t2)
        ang1 = math.atan2(t1[1] - center[1], t1[0] - center[0])
        ang2 = math.atan2(t2[1] - center[1], t2[0] - center[0])
        
        # Determine sweep direction (cross product of u1 and u2)
        cross = u1x * u2y - u1y * u2x
        # If cross > 0, counterclockwise, else clockwise
        diff = ang2 - ang1
        if cross < 0:
            if diff < 0:
                diff += 2 * math.pi
        else:
            if diff > 0:
                diff -= 2 * math.pi
                
        # Generate arc points from t1 to t2
        arc_pts = []
        for step in range(num_arc_points + 1):
            t = step / float(num_arc_points)
            ang = ang1 + t * diff
            px = center[0] + eff_r * math.cos(ang)
            py = center[1] + eff_r * math.sin(ang)
            arc_pts.append((round(px, 1), round(py, 1)))
            
        corners.append(arc_pts)
        
    # Connect all corners
    full_polygon = []
    for i in range(n):
        pts = corners[i]
        full_polygon.extend(pts)
        
    # Convert polygon points to line segments
    lines = []
    for i in range(len(full_polygon)):
        p1 = full_polygon[i]
        p2 = full_polygon[(i + 1) % len(full_polygon)]
        if p1 != p2:
            lines.append((p1, p2))
            
    return lines

# Test with Main Board square
mb_raw = [(1827, -1827), (5173, -1827), (5173, -5173), (1827, -5173)]
mb_lines = round_polygon(mb_raw, radius=118, num_arc_points=6)
print(f"Main board lines: {len(mb_lines)}")
print("Sample segment:", mb_lines[0])

# Test with Sub 4 trapezoid (Top)
# Near edge: Y = -1710, X: 1827 to 5173
# Far edge: Y = -450, X: 2161.5 to 4838.5
s4_raw = [(2161.5, -450), (4838.5, -450), (5173, -1710), (1827, -1710)]
s4_lines = round_polygon(s4_raw, radius=98, num_arc_points=6)
print(f"Sub 4 trapezoid lines: {len(s4_lines)}")
print("Sample segment:", s4_lines[0])
