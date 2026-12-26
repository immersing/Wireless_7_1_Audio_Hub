import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const holes = await eda.pcb_PrimitiveHole ? await eda.pcb_PrimitiveHole.getAll() : [];
const pads = await eda.pcb_PrimitivePad.getAll();
const multiPads = (pads || []).filter(p => p.layer === 12 && (!p.net || p.net === '') && p.padType === 1);
const vias = (await eda.pcb_PrimitiveVia.getAll() || []).filter(v => (!v.net || v.net === ''));
return {
    holes: (holes || []).map(h => ({ x: h.x, y: h.y, dia: h.diameter })),
    stampPads: multiPads.map(p => ({ x: p.x, y: p.y, hole: p.hole })),
    vias: vias.map(v => ({ x: v.x, y: v.y }))
};
'''
r = execute(code)['result']
print(f"Holes: {len(r['holes'])}, Stamp pads: {len(r['stampPads'])}, Vias without net: {len(r['vias'])}")
for p in r['stampPads'][:10]:
    print('  Stamp pad:', p)
