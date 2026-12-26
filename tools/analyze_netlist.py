import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const netlistStr = await eda.pcb_Net.getNetlist();
return netlistStr;
'''
res = execute(code)['result']
nl = json.loads(res) if isinstance(res, str) else res

with open('tools/netlist_dump.json', 'w', encoding='utf-8') as f:
    json.dump(nl, f, indent=2, ensure_ascii=False)

print("Netlist keys:", list(nl.keys()))
if 'components' in nl:
    print(f"Total components in netlist: {len(nl['components'])}")
    sample_key = list(nl['components'].keys())[0]
    print(f"Sample component ({sample_key}):", nl['components'][sample_key])
