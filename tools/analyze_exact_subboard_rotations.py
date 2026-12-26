import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const comps = await eda.pcb_PrimitiveComponent.getAll();
const res = {};
for (const s of [1, 2, 3, 4]) {
    res[s] = [];
}
for (const c of (comps || [])) {
    if (['U3','U4','J_SUB1','H1','H2','SW1','SW2','SW3','SW4','L5','L6','R40','R41','R42','R43','C56','C57','C58','C59','C60','C61','C62','C63'].includes(c.designator)) {
        res[1].push({ des: c.designator, x: c.x, y: c.y, rot: c.rotation });
    }
    if (['U5','U6','J_SUB2','H3','H4','SW5','SW6','SW7','SW8','L7','L8','R44','R45','R46','R47','C64','C65','C66','C67','C68','C69','C70','C71'].includes(c.designator)) {
        res[2].push({ des: c.designator, x: c.x, y: c.y, rot: c.rotation });
    }
    if (['U7','U8','J_SUB3','H5','H6','SW9','SW10','SW11','SW12','L9','L10','R48','R49','R50','R51','C72','C73','C74','C75','C76','C77','C78','C79'].includes(c.designator)) {
        res[3].push({ des: c.designator, x: c.x, y: c.y, rot: c.rotation });
    }
    if (['U9','U10','J_SUB4','H7','H8','SW13','SW14','SW15','SW16','L11','L12','R52','R53','R54','R55','C80','C81','C82','C83','C84','C85','C86','C87'].includes(c.designator)) {
        res[4].push({ des: c.designator, x: c.x, y: c.y, rot: c.rotation });
    }
}
return res;
'''
r = execute(code)['result']
for s in [1, 2, 3, 4]:
    print(f"\n=== SUB {s} COMPONENTS ({len(r[str(s)])}) ===")
    r[str(s)].sort(key=lambda x: x['des'])
    for c in r[str(s)][:8]:
        print(f"  {c['des']:8s}: ({c['x']:7.2f}, {c['y']:7.2f}) rot={c['rot']}")
