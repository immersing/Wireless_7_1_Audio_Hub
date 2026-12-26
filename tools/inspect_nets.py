import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
const nets = await eda.pcb_Net.getAllNetName();
const groups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
const netClasses = await eda.pcb_Drc.getAllNetClasses ? await eda.pcb_Drc.getAllNetClasses() : [];
return { netCount: nets.length, nets, groups, netClasses };
'''
res = execute(code)
result = res['result']
print(f"PCB4 Total nets: {result['netCount']}")
print("Current Equal Length Groups:", result['groups'])
print("Current Net Classes:", result['netClasses'])
print("\nAll Nets on PCB4:")
for n in sorted(result['nets']):
    print(" ", n)

code_sub = '''
await eda.dmt_EditorControl.openDocument('b7b1a4bb2069f4e7');
const nets = await eda.pcb_Net.getAllNetName();
const groups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
return { netCount: nets.length, nets, groups };
'''
res_sub = execute(code_sub)
result_sub = res_sub['result']
print(f"\nPCB3 (Sub-board) Total nets: {result_sub['netCount']}")
print("Current Equal Length Groups:", result_sub['groups'])
print("\nAll Nets on PCB3:")
for n in sorted(result_sub['nets']):
    print(" ", n)
