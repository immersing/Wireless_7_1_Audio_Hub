import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const compMap = {};
for (const c of (comps || [])) {
    compMap[c.primitiveId] = c.designator;
}

const p3v3Pads = (pads || []).filter(p => p.net === '+3V3_DIG').map(p => {
    let des = '?';
    for (const [cid, cdes] of Object.entries(compMap)) {
        if (p.primitiveId.startsWith(cid)) { des = cdes; break; }
    }
    return { id: p.primitiveId, des: des, pin: p.padNumber, x: p.x, y: p.y, layer: p.layer };
});

const p3v3Tracks = (tracks || []).filter(t => t.net === '+3V3_DIG').map(t => ({
    sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY, layer: t.layer
}));

const p3v3Vias = (vias || []).filter(v => v.net === '+3V3_DIG').map(v => ({
    x: v.x, y: v.y
}));

return { pads: p3v3Pads, tracks: p3v3Tracks, vias: p3v3Vias };
'''
data = execute(code)['result']
pads = data['pads']
tracks = data['tracks']
vias = data['vias']

# Build connectivity graph:
# A node can be a pad, track endpoint, or via.
# If distance < 5 mil, connect them.
nodes = []
for p in pads:
    nodes.append(('pad', p['des'] + '.' + p['pin'], p['x'], p['y'], p['layer']))
for i, v in enumerate(vias):
    nodes.append(('via', f'via_{i}', v['x'], v['y'], None))

# Track endpoints
for i, t in enumerate(tracks):
    nodes.append(('t_start', f't_{i}_s', t['sx'], t['sy'], t['layer']))
    nodes.append(('t_end', f't_{i}_e', t['ex'], t['ey'], t['layer']))

# Disjoint set / union-find
parent = list(range(len(nodes)))
def find(i):
    if parent[i] == i: return i
    parent[i] = find(parent[i])
    return parent[i]

def union(i, j):
    pi, pj = find(i), find(j)
    if pi != pj: parent[pi] = pj

# 1. Connect track start to track end:
for i in range(len(tracks)):
    s_idx = len(pads) + len(vias) + 2 * i
    e_idx = s_idx + 1
    union(s_idx, e_idx)

# 2. Connect any two nodes within tolerance (5 mil) if compatible layers
for i in range(len(nodes)):
    ni = nodes[i]
    for j in range(i + 1, len(nodes)):
        nj = nodes[j]
        # Layer match: if one is via, matches any layer. Or if layers are same, or pad multilayer
        layer_compat = (ni[4] is None or nj[4] is None or ni[4] == nj[4] or ni[4] == 12 or nj[4] == 12)
        if layer_compat:
            dist = math.hypot(ni[2] - nj[2], ni[3] - nj[3])
            if dist < 10.0: # within 10 mil
                union(i, j)

# Group pads by root
clusters = {}
for i, p in enumerate(pads):
    root = find(i)
    clusters.setdefault(root, []).append(p)

print(f"Total +3V3_DIG clusters: {len(clusters)}")
for root, plist in sorted(clusters.items(), key=lambda x: -len(x[1])):
    print(f"\nCluster (root {root}, {len(plist)} pads):")
    des_pins = [f"{p['des']}.{p['pin']} ({p['x']:.0f},{p['y']:.0f})" for p in plist]
    print("  " + ", ".join(des_pins[:10]))
    if len(des_pins) > 10:
        print(f"  ... and {len(des_pins)-10} more")
