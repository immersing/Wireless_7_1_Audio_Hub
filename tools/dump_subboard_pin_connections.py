import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const allPads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of allPads) padMap[p.primitiveId] = p;

const subComps = {
    1: ['U3','U4','J_SUB1','H1','H2','SW1','SW2','SW3','SW4','L5','L6','R40','R41','R42','R43','C56','C57','C58','C59','C60','C61','C62','C63'],
    2: ['U5','U6','J_SUB2','H3','H4','SW5','SW6','SW7','SW8','L7','L8','R44','R45','R46','R47','C64','C65','C66','C67','C68','C69','C70','C71'],
    3: ['U7','U8','J_SUB3','H5','H6','SW9','SW10','SW11','SW12','L9','L10','R48','R49','R50','R51','C72','C73','C74','C75','C76','C77','C78','C79'],
    4: ['U9','U10','J_SUB4','H7','H8','SW13','SW14','SW15','SW16','L11','L12','R52','R53','R54','R55','C80','C81','C82','C83','C84','C85','C86','C87']
};

const res = {};
for (const [s, cnames] of Object.entries(subComps)) {
    res[s] = {};
    for (const cname of cnames) {
        const c = comps.find(x => x.designator === cname);
        if (!c) continue;
        res[s][cname] = {};
        for (const cp of (c.pads || [])) {
            const pObj = padMap[c.primitiveId + cp.primitiveId];
            if (pObj) {
                res[s][cname][cp.padNumber] = {
                    net: pObj.net,
                    x: pObj.x,
                    y: pObj.y,
                    layer: pObj.layer
                };
            }
        }
    }
}
return res;
'''
r = execute(code)['result']

with open('tools/subboards_pin_dump.json', 'w') as f:
    json.dump(r, f, indent=2)

print("Dumped pin connections for all 4 sub-boards to tools/subboards_pin_dump.json")
for s in [1, 2, 3, 4]:
    print(f"Sub {s}: {len(r[str(s)])} components dumped.")
