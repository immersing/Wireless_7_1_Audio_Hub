import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const compList = [];
for (const c of (comps || [])) {{
    const des = c.getState_Designator();
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
    const ncPins = pins.filter(p => !p.getState_Net());
    compList.push({{
        des,
        totalPins: pins.length,
        ncPins: ncPins.length,
        usedPins: pins.length - ncPins.length
    }});
}}

const nets = await eda.pcb_Net.getAllNetName();
const netStats = [];
for (const n of nets) {{
    const prims = await eda.pcb_Net.getAllPrimitivesByNet(n);
    netStats.push({{ net: n, primCount: (prims || []).length }});
}}

return {{ compCount: compList.length, compList, netCount: nets.length, netStats }};
'''

res = execute(code, timeout=60)
data = res['result']
print(f"Total components on PCB4: {data['compCount']}")
print(f"Total nets on PCB4: {data['netCount']}")

total_pins = sum(c['totalPins'] for c in data['compList'])
total_nc = sum(c['ncPins'] for c in data['compList'])
total_used = sum(c['usedPins'] for c in data['compList'])
print(f"Total pins: {total_pins}, NC pins: {total_nc}, Used pins: {total_used}")

print("\nComponents with most NC pins:")
for c in sorted(data['compList'], key=lambda x: x['ncPins'], reverse=True)[:15]:
    if c['ncPins'] > 0:
        print(f"  {c['des']:8s}: total={c['totalPins']:3d}, nc={c['ncPins']:3d}, used={c['usedPins']:3d}")

print("\nNets with fewest pins (sorted by primitive count):")
for n in sorted(data['netStats'], key=lambda x: x['primCount'])[:25]:
    print(f"  {n['net']:20s}: primCount={n['primCount']}")
