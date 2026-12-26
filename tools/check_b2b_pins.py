import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();
const targets = ['J_MB1', 'J_SUB1', 'J_MB2', 'J_SUB2', 'J_MB3', 'J_SUB3', 'J_MB4', 'J_SUB4'];
const res = {};
for (const name of targets) {
    const c = comps.find(x => x.designator === name);
    if (c) {
        const cPads = pads.filter(p => p.primitiveId.startsWith(c.primitiveId));
        res[name] = {
            pos: [c.x, c.y, c.rotation],
            pads: cPads.map(p => ({ padNum: p.padNumber, net: p.net, x: p.x, y: p.y }))
        };
    }
}
return res;
'''
r = execute(code)['result']

for pair in [('J_MB1', 'J_SUB1'), ('J_MB2', 'J_SUB2'), ('J_MB3', 'J_SUB3'), ('J_MB4', 'J_SUB4')]:
    mb, sub = pair
    p_mb = sorted(r[mb]['pads'], key=lambda x: int(x['padNum']))
    p_sub = sorted(r[sub]['pads'], key=lambda x: int(x['padNum']))
    print(f"=== {mb} vs {sub} ===")
    print(f"  {mb} pos: {r[mb]['pos']}, {sub} pos: {r[sub]['pos']}")
    for i in [0, 1, 6, 12, 13]: # sample pin 1, 2, 7, 13, 14
        m_p = p_mb[i]
        s_p = p_sub[i]
        print(f"  Pin {m_p['padNum']:2s}: {mb} net={m_p['net']:11s} at ({m_p['x']:7.1f}, {m_p['y']:7.1f}) | {sub} net={s_p['net']:11s} at ({s_p['x']:7.1f}, {s_p['y']:7.1f})")
    print()
