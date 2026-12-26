import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pi = await eda.dmt_Project.getCurrentProjectInfo();
return pi;
'''
pi = execute(code)['result']
print('Project name:', pi.get('friendlyName') or pi.get('name'))
data = pi.get('data', [])
for i, d in enumerate(data):
    print(f"Item {i}: {d.get('itemType')}, name={d.get('name')}")
    if 'schematic' in d:
        sch = d['schematic']
        pages = sch.get('pages', [])
        print(f"  Schematic name: {sch.get('name')}, pages count: {len(pages)}")
        for p in pages:
            print(f"    page: {p.get('name')}, uuid: {p.get('uuid')}")
    if 'pcb' in d:
        pcb = d['pcb']
        print(f"  PCB name: {pcb.get('name')}, uuid: {pcb.get('uuid')}")
