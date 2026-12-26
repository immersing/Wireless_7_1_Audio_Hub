import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pi = await eda.dmt_Project.getCurrentProjectInfo();
return (pi.data[0].schematic.page || []).map(p => ({
    name: p.name,
    uuid: p.uuid,
    no: p.titleBlockData && p.titleBlockData['@Page No'] ? p.titleBlockData['@Page No'].value : null
}));
'''
pages = execute(code)['result']
print(f"Total schematic pages: {len(pages)}")
for p in sorted(pages, key=lambda x: int(x['no']) if x['no'] else 99):
    print(f"  Page {p['no']}: {p['name']} ({p['uuid']})")

