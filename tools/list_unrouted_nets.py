import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const drcRes = await eda.pcb_Drc.check(true, false, true);
const connErr = (drcRes || []).find(r => r.name === 'Connection Error');
if (!connErr) return [];
const res = [];
for (const sub of (connErr.list || [])) {
    res.push({ net: sub.name, count: sub.count });
}
return res;
'''
r = execute(code)['result']
print(f"Total unrouted nets: {len(r)}")
for item in r:
    print(f"  Net {item['net']:20s}: {item['count']} unrouted items")
