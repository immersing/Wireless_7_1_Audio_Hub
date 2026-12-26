import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const pads = await eda.pcb_PrimitivePad.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();

const compMap = {};
for (const c of comps) {
    // we can approximate or find by pad
}

const v3Pads = pads.filter(p => p.net === '+3V3_DIG');
const v3Lines = lines.filter(l => l.net === '+3V3_DIG');
const v3Vias = vias.filter(v => v.net === '+3V3_DIG');

const points = [];
for (const p of v3Pads) points.push({ type: 'pad', id: p.primitiveId, x: p.x, y: p.y, label: p.padNumber });
for (const v of v3Vias) points.push({ type: 'via', id: v.primitiveId, x: v.x, y: v.y });

const edges = [];
for (const l of v3Lines) {
    edges.push({ x1: l.startX, y1: l.startY, x2: l.endX, y2: l.endY });
}

return { points, edges };
'''
data = execute(code)['result']

pts = data['points']
edges = data['edges']

def find_node(x, y, nodes, tol=2.0):
    for i, (nx, ny) in enumerate(nodes):
        if math.hypot(nx - x, ny - y) < tol:
            return i
    nodes.append((x, y))
    return len(nodes) - 1

nodes = []
adj = {}

def add_edge(u, v):
    adj.setdefault(u, set()).add(v)
    adj.setdefault(v, set()).add(u)

for e in edges:
    u = find_node(e['x1'], e['y1'], nodes)
    v = find_node(e['x2'], e['y2'], nodes)
    add_edge(u, v)

pt_nodes = []
for p in pts:
    u = find_node(p['x'], p['y'], nodes)
    pt_nodes.append((p, u))

visited = set()
components = []
for n in range(len(nodes)):
    if n not in visited:
        comp = []
        q = [n]
        visited.add(n)
        while q:
            curr = q.pop()
            comp.append(curr)
            for neighbor in adj.get(curr, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    q.append(neighbor)
        components.append(comp)

print(f"Total connected components: {len(components)}")
for i, comp in enumerate(components):
    c_set = set(comp)
    c_pts = [p for p, u in pt_nodes if u in c_set]
    pad_labels = [f"{p['id']}:{p.get('label')}" for p in c_pts if p['type'] == 'pad']
    if len(pad_labels) > 0:
        print(f"Component {i}: {len(pad_labels)} pads, {len(c_pts) - len(pad_labels)} vias:")
        if len(pad_labels) <= 10:
            for pl in pad_labels:
                print(f"    {pl}")
        else:
            print(f"    (Main cluster with {len(pad_labels)} pads)")
