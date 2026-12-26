import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const s1Lines = lines.filter(l => (l.startY < -5200 || l.endY < -5200) && ((l.net || '').startsWith('S1_') || (l.net || '').startsWith('BT1_') || (l.net || '').startsWith('BT2_')));
const s1Vias = vias.filter(v => v.y < -5200 && ((v.net || '').startsWith('S1_') || (v.net || '').startsWith('BT1_') || (v.net || '').startsWith('BT2_')));
const s4Pads = pads.filter(p => (p.net || '').startsWith('S4_') || (p.net || '').startsWith('BT7_') || (p.net || '').startsWith('BT8_'));

return {
    s1Lines: s1Lines.map(l => ({ net: l.net, layer: l.layer, sx: l.startX, sy: l.startY, ex: l.endX, ey: l.endY, w: l.lineWidth })),
    s1Vias: s1Vias.map(v => ({ net: v.net, x: v.x, y: v.y, hole: v.holeDiameter, dia: v.diameter })),
    s4Pads: s4Pads.map(p => ({ net: p.net, x: p.x, y: p.y, pad: p.padNumber, layer: p.layer }))
};
'''
data = execute(code)['result']

s1_lines = data['s1Lines']
s1_vias = data['s1Vias']
s4_pads = data['s4Pads']

def map_net_s4(net):
    if not net: return ''
    r = net
    r = r.replace('S1_BT1_', 'S4_BT8_TEMP').replace('S1_BT2_', 'S4_BT7_')
    r = r.replace('S4_BT8_TEMP', 'S4_BT8_')
    r = r.replace('BT1_', 'BT8_TEMP').replace('BT2_', 'BT7_')
    r = r.replace('BT8_TEMP', 'BT8_')
    r = r.replace('S1_', 'S4_')
    return r

# Transform lines:
s4_lines = []
for l in s1_lines:
    s4_lines.append({
        'net': map_net_s4(l['net']),
        'layer': l['layer'],
        'sx': round(7002.4450 - l['sx'], 4),
        'sy': round(-6998.6951 - l['sy'], 4),
        'ex': round(7002.4450 - l['ex'], 4),
        'ey': round(-6998.6951 - l['ey'], 4),
        'w': l['w']
    })

# Check if line endpoints that touch Sub 1 pads touch Sub 4 pads:
print(f"Generated {len(s4_lines)} lines for Sub 4.")

# Let's check pad coverage for Sub 4:
s4_pad_coords = {(round(p['x'], 1), round(p['y'], 1), p['net']) for p in s4_pads}
covered = 0
for p in s4_pads:
    px, py, pnet = p['x'], p['y'], p['net']
    found = False
    for l in s4_lines:
        if l['net'] == pnet:
            if math.hypot(l['sx'] - px, l['sy'] - py) < 0.1 or math.hypot(l['ex'] - px, l['ey'] - py) < 0.1:
                found = True
                break
    if found:
        covered += 1
    else:
        # GND pads are connected by copper pour, check if signal pad
        if 'GND' not in pnet:
            print(f"  Signal pad not touched: {pnet} pad {p['pad']} at ({px:.2f}, {py:.2f})")

print(f"Sub 4 pad coverage: {covered}/{len(s4_pads)} pads touched by cloned lines!")
