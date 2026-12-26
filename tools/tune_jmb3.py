import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

for px, py in [(2010, -4715), (2020, -4715), (2030, -4715), (2040, -4715), (2000, -4715), (2020, -4710), (2030, -4710), (2040, -4720)]:
    code = f'''
    await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
    const comps = await eda.pcb_PrimitiveComponent.getAll();
    const jmb3 = (comps || []).find(c => c.designator === 'J_MB3');
    if (jmb3) await eda.pcb_PrimitiveComponent.modify(jmb3.primitiveId, {{ x: {px}, y: {py} }});

    const drcRes = await eda.pcb_Drc.check(true, false, true);
    const clr = (drcRes || []).find(c => c.name === 'Clearance Error');
    return {{ clrCount: clr ? clr.count : 0 }};
    '''
    res = execute(code)
    cnt = res['result']['clrCount']
    print(f"({px}, {py}) -> clrCount = {cnt}")
    if cnt == 0:
        print("PERFECT ZERO CLEARANCE ACHIEVED!")
        break
