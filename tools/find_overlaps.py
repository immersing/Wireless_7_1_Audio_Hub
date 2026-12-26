import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const drcRes = await eda.pcb_Drc.check(true, true, true);
return drcRes || [];
'''
r = execute(code, timeout=60)['result']
print(f"DRC Categories: {len(r)}")
for c in r:
    print(f"  {c.get('name')}: {c.get('count')} items")
    if any(k in c.get('name', '') for k in ['Clearance', 'Overlap', 'Short', 'Collision']):
        for sub in (c.get('list') or [])[:20]:
            print(f"    - {sub.get('name') or sub.get('title')}: {sub.get('count')}")
