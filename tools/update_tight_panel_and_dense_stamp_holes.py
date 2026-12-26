import sys, os, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

pcb_uuid = 'b65c4e9b915d354f'

def round_polygon(vertices, radius, num_arc_points=6):
    n = len(vertices)
    corners = []
    
    for i in range(n):
        v_prev = vertices[(i - 1) % n]
        v_curr = vertices[i]
        v_next = vertices[(i + 1) % n]
        
        d1x = v_prev[0] - v_curr[0]
        d1y = v_prev[1] - v_curr[1]
        len1 = math.hypot(d1x, d1y)
        u1x, u1y = d1x / len1, d1y / len1
        
        d2x = v_next[0] - v_curr[0]
        d2y = v_next[1] - v_curr[1]
        len2 = math.hypot(d2x, d2y)
        u2x, u2y = d2x / len2, d2y / len2
        
        dot = max(-1.0, min(1.0, u1x * u2x + u1y * u2y))
        theta = math.acos(dot)
        
        max_r = min(len1, len2) * 0.45 * math.tan(theta / 2.0)
        eff_r = min(radius, max_r)
        d = eff_r / math.tan(theta / 2.0)
        
        t1 = (v_curr[0] + d * u1x, v_curr[1] + d * u1y)
        t2 = (v_curr[0] + d * u2x, v_curr[1] + d * u2y)
        
        bisect_x = u1x + u2x
        bisect_y = u1y + u2y
        bisect_len = math.hypot(bisect_x, bisect_y)
        if bisect_len < 1e-6:
            corners.append([v_curr])
            continue
        bx, by = bisect_x / bisect_len, bisect_y / bisect_len
        center_dist = eff_r / math.sin(theta / 2.0)
        center = (v_curr[0] + center_dist * bx, v_curr[1] + center_dist * by)
        
        ang1 = math.atan2(t1[1] - center[1], t1[0] - center[0])
        ang2 = math.atan2(t2[1] - center[1], t2[0] - center[0])
        
        cross = u1x * u2y - u1y * u2x
        diff = ang2 - ang1
        if cross < 0:
            if diff < 0:
                diff += 2 * math.pi
        else:
            if diff > 0:
                diff -= 2 * math.pi
                
        arc_pts = []
        for step in range(num_arc_points + 1):
            t = step / float(num_arc_points)
            ang = ang1 + t * diff
            px = center[0] + eff_r * math.cos(ang)
            py = center[1] + eff_r * math.sin(ang)
            arc_pts.append((round(px, 1), round(py, 1)))
            
        corners.append(arc_pts)
        
    full_polygon = []
    for i in range(n):
        pts = corners[i]
        full_polygon.extend(pts)
        
    lines = []
    for i in range(len(full_polygon)):
        p1 = full_polygon[i]
        p2 = full_polygon[(i + 1) % len(full_polygon)]
        if p1 != p2:
            lines.append((p1, p2))
            
    return lines

print("1. Generating tight board outlines (No wasteful 178x178 outer carrier)...")

# 1. Main Board (Center 3500, -3500: 85mm x 85mm = 3346 x 3346 mil) with iOS rounded corners (R = 3.0mm = 118 mil)
mb_raw = [(1827, -1827), (5173, -1827), (5173, -5173), (1827, -5173)]
mb_lines = round_polygon(mb_raw, radius=118, num_arc_points=6)

# 2. Sub 4 (TOP: BT7 & BT8): 等腰圆角梯形
# Near edge (Y = -1710): length = 85mm (X: 1827 to 5173)
# Far edge (Y = -450): length = 68mm (X: 2161.5 to 4838.5)
s4_raw = [(2161.5, -450), (4838.5, -450), (5173, -1710), (1827, -1710)]
s4_lines = round_polygon(s4_raw, radius=98, num_arc_points=6)

# 3. Sub 1 (BOTTOM: BT1 & BT2): 等腰圆角梯形
# Near edge (Y = -5290): length = 85mm (X: 1827 to 5173)
# Far edge (Y = -6550): length = 68mm (X: 2161.5 to 4838.5)
s1_raw = [(1827, -5290), (5173, -5290), (4838.5, -6550), (2161.5, -6550)]
s1_lines = round_polygon(s1_raw, radius=98, num_arc_points=6)

# 4. Sub 3 (LEFT: BT5 & BT6): 等腰圆角梯形
# Near edge (X = 1710): length = 85mm (Y: -1827 to -5173)
# Far edge (X = 450): length = 68mm (Y: -2161.5 to -4838.5)
s3_raw = [(450, -2161.5), (1710, -1827), (1710, -5173), (450, -4838.5)]
s3_lines = round_polygon(s3_raw, radius=98, num_arc_points=6)

# 5. Sub 2 (RIGHT: BT3 & BT4): 等腰圆角梯形
# Near edge (X = 5290): length = 85mm (Y: -1827 to -5173)
# Far edge (X = 6550): length = 68mm (Y: -2161.5 to -4838.5)
s2_raw = [(5290, -1827), (6550, -2161.5), (6550, -4838.5), (5290, -5173)]
s2_lines = round_polygon(s2_raw, radius=98, num_arc_points=6)

all_outline_lines = mb_lines + s4_lines + s1_lines + s3_lines + s2_lines
print(f"Total tight board outline segments: {len(all_outline_lines)}")

# 2. Generating dense stamp holes (80 holes total, 0.5mm hole, 0.838mm pitch = 33 mil, zero DRC error)
stamp_holes = []
# Pitch = 33 mil, 10 holes per tab (spanning 297 mil = 7.54 mm per tab, web = 13 mil > 11.8 mil DRC rule)
tab_offsets = [0, 33, 66, 99, 132, 165, 198, 231, 264, 297]

# Top Break Line: Y = -1768.5 (between Y = -1710 and Y = -1827)
# Left tab starting at X = 2560; Right tab starting at X = 4140
for dx in tab_offsets:
    stamp_holes.append({"x": 2560 + dx, "y": -1768.5})
    stamp_holes.append({"x": 4140 + dx, "y": -1768.5})

# Bottom Break Line: Y = -5231.5 (between Y = -5173 and Y = -5290)
for dx in tab_offsets:
    stamp_holes.append({"x": 2560 + dx, "y": -5231.5})
    stamp_holes.append({"x": 4140 + dx, "y": -5231.5})

# Left Break Line: X = 1768.5 (between X = 1710 and X = 1827)
# Top tab starting at Y = -2560; Bottom tab starting at Y = -4140
for dy in tab_offsets:
    stamp_holes.append({"x": 1768.5, "y": -2560 - dy})
    stamp_holes.append({"x": 1768.5, "y": -4140 - dy})

# Right Break Line: X = 5231.5 (between X = 5173 and X = 5290)
for dy in tab_offsets:
    stamp_holes.append({"x": 5231.5, "y": -2560 - dy})
    stamp_holes.append({"x": 5231.5, "y": -4140 - dy})

print(f"Total dense stamp holes: {len(stamp_holes)}")

lines_json = json.dumps([{"x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]} for p1, p2 in all_outline_lines])
holes_json = json.dumps(stamp_holes)

js_code = f'''
await eda.dmt_EditorControl.openDocument('{pcb_uuid}');

// 1. Clean old Layer 11 lines and arcs
const lines = await eda.pcb_PrimitiveLine.getAll();
const outlineLines = (lines || []).filter(l => l.layer === 11);
if (outlineLines.length) {{
    await eda.pcb_PrimitiveLine.delete(outlineLines.map(l => l.primitiveId));
}}
const arcs = await eda.pcb_PrimitiveArc.getAll();
const outlineArcs = (arcs || []).filter(a => a.layer === 11);
if (outlineArcs.length) {{
    await eda.pcb_PrimitiveArc.delete(outlineArcs.map(a => a.primitiveId));
}}

// 2. Clean old stamp holes (unassigned padNumber)
const pads = await eda.pcb_PrimitivePad.getAll();
const oldStampHoles = (pads || []).filter(p => !p.componentDesignator && p.padNumber === '');
if (oldStampHoles.length) {{
    await eda.pcb_PrimitivePad.delete(oldStampHoles.map(p => p.primitiveId));
}}

// 3. Create tight Layer 11 outlines
const lineList = {lines_json};
for (const item of lineList) {{
    await eda.pcb_PrimitiveLine.create('', 11, item.x1, item.y1, item.x2, item.y2, 10, false);
}}

// 4. Create dense stamp holes (0.5mm hole = 20 mil, 30 mil pitch, NPTH)
const holeList = {holes_json};
for (const h of holeList) {{
    await eda.pcb_PrimitivePad.create(12, '', h.x, h.y, 0, ['ELLIPSE', 20, 20], '', ['ROUND', 20], 0, 0, 0, false, 0);
}}

// 5. Silkscreen Labels
const strings = await eda.pcb_PrimitiveString.getAll();
if (strings && strings.length) {{
    await eda.pcb_PrimitiveString.delete(strings.map(s => s.primitiveId));
}}
const alignCenter = 5;
await eda.pcb_PrimitiveString.create(3, 3500, -4900, 'WIRELESS 7.1 AUDIO HUB - MAIN BOARD (85x85mm)', 'Arial', 50, 8, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 3500, -6480, 'SUB 1: BT1 (FL) & BT2 (FR)', 'Arial', 45, 7, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 3500, -520,  'SUB 4: BT7 (SL) & BT8 (SR)', 'Arial', 45, 7, alignCenter, 0, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 520,  -3500, 'SUB 3: BT5 (BL) & BT6 (BR)', 'Arial', 45, 7, alignCenter, 90, false, 0, false, false);
await eda.pcb_PrimitiveString.create(3, 6480, -3500, 'SUB 2: BT3 (FC) & BT4 (LFE)', 'Arial', 45, 7, alignCenter, 270, false, 0, false, false);

await eda.pcb_Document.zoomToBoardOutline();
await eda.pcb_Document.save();
return {{ success: true, holesCreated: holeList.length, linesCreated: lineList.length }};
'''

res = execute(js_code)
print("Execution result:", res)
