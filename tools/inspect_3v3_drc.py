import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const drcRes = await eda.pcb_Drc.check(true, false, true);
const connErr = (drcRes || []).find(r => r.name === 'Connection Error');
const list = connErr ? connErr.list : [];
const p3 = list.find(x => x.name === '+3V3_DIG');
return p3;
'''
r = execute(code)['result']
print("DRC +3V3_DIG error details:", json.dumps(r, indent=2))
