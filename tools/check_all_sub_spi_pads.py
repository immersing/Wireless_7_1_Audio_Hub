import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
return pads.map(p => ({ net: p.net, x: p.x, y: p.y, layer: p.layer, id: p.primitiveId }));
'''
pads = execute(code)['result']
print(f"Loaded {len(pads)} pads.")

# Check for each sub-board:
# What are the coordinates of J_SUB pads?
for s in [1, 2, 3, 4]:
    s_pads = [p for p in pads if p['net'] and p['net'].startswith(f'S{s}_BT')]
    print(f"Sub {s} has {len(s_pads)} SPI pads.")
    for p in s_pads:
        if 'SCK' in p['net']:
            print(f"  {p['net']:15s} (layer {p['layer']:2d}): ({p['x']:.2f}, {p['y']:.2f})")
