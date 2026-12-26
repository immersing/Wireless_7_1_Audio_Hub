import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();

const subInfo = {};
for (const s of [1, 2, 3, 4]) {
    subInfo[s] = {};
    const jsub = (pads || []).filter(p => p.net && p.net.startsWith(`S${s}_`));
    subInfo[s].nets = [...new Set(jsub.map(p => p.net))];
}
return subInfo;
'''
r = execute(code)['result']
for s, d in r.items():
    print(f"Sub {s} nets ({len(d['nets'])}):")
    print("  " + ", ".join(sorted(d['nets'])))
