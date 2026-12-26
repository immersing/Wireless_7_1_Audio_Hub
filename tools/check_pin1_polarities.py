import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of (pads || [])) {
    padMap[p.primitiveId] = { x: p.x, y: p.y, padNumber: p.padNumber, net: p.net };
}

const comps = await eda.pcb_PrimitiveComponent.getAll();
const res = {};
const targets = [
    'J_MB1', 'J_SUB1', 'J_MB2', 'J_SUB2', 'J_MB3', 'J_SUB3', 'J_MB4', 'J_SUB4',
    'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8'
];

for (const c of (comps || [])) {
    if (targets.includes(c.designator)) {
        const p1 = (c.pads || []).find(p => p.padNumber === '1');
        const p1Coord = p1 && padMap[p1.primitiveId] ? padMap[p1.primitiveId] : null;
        const pLast = (c.pads || []).find(p => p.padNumber === String(c.pads.length));
        const pLastCoord = pLast && padMap[pLast.primitiveId] ? padMap[pLast.primitiveId] : null;
        res[c.designator] = {
            pos: [c.x, c.y],
            rot: c.rotation,
            pin1: p1Coord,
            pinLast: pLastCoord
        };
    }
}
return res;
'''
r = execute(code)
data = r.get('result', {})

print("=== B2B CONNECTORS PIN 1 & POLARITY ===")
for pair in [('J_MB1', 'J_SUB1'), ('J_MB2', 'J_SUB2'), ('J_MB3', 'J_SUB3'), ('J_MB4', 'J_SUB4')]:
    mb, sub = pair
    d_mb = data.get(mb, {})
    d_sub = data.get(sub, {})
    print(f"\nPair {mb} <-> {sub}:")
    print(f"  {mb}: pos={d_mb.get('pos')}, rot={d_mb.get('rot')}, Pin1={d_mb.get('pin1')}, Pin14={d_mb.get('pinLast')}")
    print(f"  {sub}: pos={d_sub.get('pos')}, rot={d_sub.get('rot')}, Pin1={d_sub.get('pin1')}, Pin14={d_sub.get('pinLast')}")

print("\n=== UART HEADERS PIN 1 (GND) ===")
for h in ['H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8']:
    d = data.get(h, {})
    print(f"  {h}: pos={d.get('pos')}, rot={d.get('rot')}, Pin1={d.get('pin1')}")
