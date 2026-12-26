import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const nets = await eda.pcb_Net.getAllNetName();
const pads = await eda.pcb_PrimitivePad.getAll();

const netCounts = {{}};
for (const n of nets) {{
    netCounts[n] = 0;
}}
for (const p of pads) {{
    const n = p.getState_Net();
    if (n && netCounts[n] !== undefined) {{
        netCounts[n]++;
    }}
}}

const res = Object.entries(netCounts).map(([k, v]) => ({{ net: k, padCount: v }}));
return res;
'''

res = execute(code, timeout=60)
data = sorted(res['result'], key=lambda x: x['padCount'])
print(f"Total nets: {len(data)}")
print("\nNets sorted by pad count (fewest first):")
for item in data:
    print(f"  {item['net']:25s}: {item['padCount']} pads")
