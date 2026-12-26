import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const subComps = {
    'Sub1': ['C56','C57','C58','C59','C60','C61','C62','C63','H1','H2','J_SUB1','L5','L6','R40','R41','R42','R43','SW1','SW2','SW3','SW4','U3','U4'],
    'Sub2': ['C64','C65','C66','C67','C68','C69','C70','C71','H3','H4','J_SUB2','L7','L8','R44','R45','R46','R47','SW5','SW6','SW7','SW8','U5','U6'],
    'Sub3': ['C72','C73','C74','C75','C76','C77','C78','C79','H5','H6','J_SUB3','L9','L10','R48','R49','R50','R51','SW9','SW10','SW11','SW12','U7','U8'],
    'Sub4': ['C80','C81','C82','C83','C84','C85','C86','C87','H7','H8','J_SUB4','L11','L12','R52','R53','R54','R55','SW13','SW14','SW15','SW16','U9','U10']
};

const res = {};
for (const [sname, clist] of Object.entries(subComps)) {
    const sPads = [];
    for (const d of clist) {
        const c = comps.find(x => x.designator === d);
        if (c) {
            const cp = pads.filter(p => p.primitiveId.startsWith(c.primitiveId));
            for (const p of cp) {
                if (p.net) {
                    sPads.push({ des: d, pin: p.padNumber, net: p.net, pid: p.primitiveId });
                }
            }
        }
    }
    const nets = Array.from(new Set(sPads.map(p => p.net)));
    res[sname] = { padCount: sPads.length, uniqueNets: nets };
}
return res;
'''
r = execute(code)['result']
for k, v in r.items():
    print(f"{k}: pads={v['padCount']}, nets={len(v['uniqueNets'])}")
    print("  Nets:", sorted(v['uniqueNets']))
