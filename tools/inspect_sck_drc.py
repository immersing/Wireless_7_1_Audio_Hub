import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const drcRes = await eda.pcb_Drc.check(true, false, true);
const connErr = (drcRes || []).find(r => r.name === 'Connection Error');
const list = connErr ? connErr.list : [];
const sck = list.find(x => x.name === 'S1_BT1_SCK');
return sck;
'''
r = execute(code)['result']
print("DRC SCK error details:", json.dumps(r, indent=2))
