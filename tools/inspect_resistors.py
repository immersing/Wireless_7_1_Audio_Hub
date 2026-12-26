import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const resistors = comps.filter(c => {{
    const des = c.getState_Designator();
    return des.startsWith('R') && parseInt(des.slice(1)) >= 8 && parseInt(des.slice(1)) <= 39;
}}).map(c => ({{
    des: c.getState_Designator(),
    x: c.getState_X(),
    y: c.getState_Y(),
    rot: c.getState_Rotation()
}}));
return resistors;
'''
res = execute(code)
for r in sorted(res['result'], key=lambda x: int(x['des'][1:])):
    print(f"{r['des']:4s}: ({r['x']:7.1f}, {r['y']:7.1f}) rot={r['rot']:5.1f}")
