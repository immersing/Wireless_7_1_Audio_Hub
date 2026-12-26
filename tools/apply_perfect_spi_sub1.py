import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// 1. Get exact pad coordinates for Sub 1 SPI nets:
const pads = await eda.pcb_PrimitivePad.getAll();
const spiNets = [
    'S1_BT1_SCK','S1_BT1_MOSI','S1_BT1_MISO','S1_BT1_CS_N','S1_BT1_READY',
    'S1_BT2_SCK','S1_BT2_MOSI','S1_BT2_MISO','S1_BT2_CS_N','S1_BT2_READY'
];

// Delete any existing lines and vias for these nets:
const oldLines = (await eda.pcb_PrimitiveLine.getAll() || []).filter(l => spiNets.includes(l.net));
const oldVias = (await eda.pcb_PrimitiveVia.getAll() || []).filter(v => spiNets.includes(v.net));
if (oldLines.length > 0) await eda.pcb_PrimitiveLine.delete(oldLines.map(l => l.primitiveId));
if (oldVias.length > 0) await eda.pcb_PrimitiveVia.delete(oldVias.map(v => v.primitiveId));

const padMap = {};
for (const p of (pads || [])) {
    if (spiNets.includes(p.net)) {
        if (!padMap[p.net]) padMap[p.net] = {};
        if (p.layer === 12) padMap[p.net].jsub = { x: p.x, y: p.y };
        else if (p.layer === 1) padMap[p.net].esp = { x: p.x, y: p.y };
    }
}
return padMap;
'''
pad_map = execute(code)['result']
print("Extracted exact pad coordinates:", json.dumps(pad_map, indent=2))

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

bt1_cfg = [
    # net, via_x, exit_y
    ('S1_BT1_CS_N',  2450.0, -5560.0),
    ('S1_BT1_SCK',   2420.0, -5590.0),
    ('S1_BT1_MISO',  2390.0, -5620.0),
    ('S1_BT1_READY', 2360.0, -5650.0),
    ('S1_BT1_MOSI',  2330.0, -5680.0),
]

bt2_cfg = [
    # net, via_x, exit_y, drop_x, lane_y, sign
    ('S1_BT2_CS_N',  3750.0, -5380.0, 4890.0, -5800.0, 1.0),
    ('S1_BT2_SCK',   3720.0, -5355.0, 4920.0, -5860.0, 1.0),
    ('S1_BT2_MISO',  3690.0, -5330.0, 4950.0, -5920.0, 1.0),
    ('S1_BT2_READY', 3660.0, -5305.0, 4980.0, -6030.0, 1.0),
    ('S1_BT2_MOSI',  3630.0, -5280.0, 5010.0, -6160.0, 1.0),
]

lines_to_create = []
vias_to_create = []

# Generate BT1 paths:
for net, vx, ey in bt1_cfg:
    p_start = pad_map[net]['jsub']
    p_end = pad_map[net]['esp']
    vy = p_end['y']
    s = (p_start['x'], p_start['y'])
    t = (p_end['x'], p_end['y'])
    v = (vx, vy)
    
    # Base path: s -> (s[0], ey) -> (vx, ey) -> v -> t
    base_pts = [s, (s[0], ey), (vx, ey), v, t]
    base_l = path_len(base_pts)
    needed = TARGET - base_l
    serp = add_serpentine_in_box(s[0], vx, ey, needed, x_box_min=3000.0, x_box_max=4200.0, max_amp=8.0, pitch=25.0, sign=-1.0)
    full_path = [s] + serp + [v, t]
    
    # Segments on L16:
    for i in range(len(full_path) - 2):
        lines_to_create.append({
            'net': net, 'layer': 16,
            'sx': full_path[i][0], 'sy': full_path[i][1],
            'ex': full_path[i+1][0], 'ey': full_path[i+1][1],
            'w': 7.5
        })
    # Via:
    vias_to_create.append({'net': net, 'x': vx, 'y': vy, 'hole': 12, 'diameter': 24})
    # Segment on L1 from via to target pad:
    lines_to_create.append({
        'net': net, 'layer': 1,
        'sx': vx, 'sy': vy,
        'ex': t[0], 'ey': t[1],
        'w': 7.5
    })

# Generate BT2 paths:
for net, vx, ey, dx, ly, sgn in bt2_cfg:
    p_start = pad_map[net]['jsub']
    p_end = pad_map[net]['esp']
    vy = p_end['y']
    s = (p_start['x'], p_start['y'])
    t = (p_end['x'], p_end['y'])
    v = (vx, vy)
    
    # Base path: s -> (s[0], ey) -> (dx, ey) -> (dx, ly) -> (vx, ly) -> v -> t
    base_pts = [s, (s[0], ey), (dx, ey), (dx, ly), (vx, ly), v, t]
    base_l = path_len(base_pts)
    needed = TARGET - base_l
    serp = add_serpentine_in_box(dx, vx, ly, needed, x_box_min=4050.0, x_box_max=4800.0, max_amp=18.0, pitch=25.0, sign=sgn)
    full_path = [s, (s[0], ey), (dx, ey), (dx, ly)] + serp[1:] + [v, t]
    
    for i in range(len(full_path) - 2):
        lines_to_create.append({
            'net': net, 'layer': 16,
            'sx': full_path[i][0], 'sy': full_path[i][1],
            'ex': full_path[i+1][0], 'ey': full_path[i+1][1],
            'w': 7.5
        })
    vias_to_create.append({'net': net, 'x': vx, 'y': vy, 'hole': 12, 'diameter': 24})
    lines_to_create.append({
        'net': net, 'layer': 1,
        'sx': vx, 'sy': vy,
        'ex': t[0], 'ey': t[1],
        'w': 7.5
    })

print(f"Applying {len(lines_to_create)} lines and {len(vias_to_create)} vias to PCB...")

apply_code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

const linesData = {json.dumps(lines_to_create)};
const viasData = {json.dumps(vias_to_create)};

for (const l of linesData) {{
    await eda.pcb_PrimitiveLine.create(l.net, l.layer, l.sx, l.sy, l.ex, l.ey, l.w, false);
}}
for (const v of viasData) {{
    await eda.pcb_PrimitiveVia.create(v.net, v.x, v.y, v.hole, v.diameter, undefined, undefined, undefined, false);
}}

await eda.pcb_Document.save();
return {{ createdLines: linesData.length, createdVias: viasData.length }};
'''
r = execute(apply_code, timeout=60)['result']
print("Applied perfect SPI lines:", r)
