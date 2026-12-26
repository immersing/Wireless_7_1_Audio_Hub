import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const groups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
return {{ groups }};
'''
res = execute(code)
for g in res['result']['groups']:
    print(f"{g['name']:15s}: {len(g['nets'])} nets")
