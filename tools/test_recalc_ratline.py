import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// Recalculate ratlines / connections:
await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.save();

const drcRes = await eda.pcb_Drc.check(true, false, true);
const connErr = (drcRes || []).find(r => r.name === 'Connection Error');
const list = connErr ? connErr.list : [];
const sck = list.find(x => x.name === 'S1_BT1_SCK');
return { sckErr: sck ? sck.count : 0 };
'''
r = execute(code)['result']
print("DRC SCK error after ratline recalculation:", r)
