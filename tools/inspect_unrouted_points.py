import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const drcRes = await eda.pcb_Drc.check(true, false, true);
const connErr = (drcRes || []).find(r => r.name === 'Connection Error');
if (!connErr) return [];
const items = [];
for (const sub of (connErr.list || [])) {
    for (const it of (sub.list || [])) {
        items.push({
            net: sub.name,
            desc: it.desc || it.name,
            x: it.x,
            y: it.y
        });
    }
}
return items;
'''
r = execute(code)['result']
print(f"Total unrouted items: {len(r)}")
for it in r:
    print(f"Net: {it['net']:15s} | ({it.get('x')}, {it.get('y')}) | {it.get('desc')}")
