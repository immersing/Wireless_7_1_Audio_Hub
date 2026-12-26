import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const s1Des = ['C56','C57','C58','C59','C60','C61','C62','C63','H1','H2','J_SUB1','L5','L6','R40','R41','R42','R43','SW1','SW2','SW3','SW4','U3','U4'];
return (comps||[]).filter(c => s1Des.includes(c.designator)).map(c => ({
    des: c.designator,
    x: c.x,
    y: c.y,
    rot: c.rotation
}));
'''
res = execute(code)['result']
for c in sorted(res, key=lambda x: x['des']):
    print(f"{c['des']:8s}: x={c['x']:8.2f}, y={c['y']:8.2f}, rot={c['rot']:6.1f}")
