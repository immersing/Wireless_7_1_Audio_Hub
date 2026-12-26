import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();

// Subboard component designators:
const subComps = new Set([
    'U3','U4','J_SUB1','H1','H2','SW1','SW2','SW3','SW4','L5','L6','R40','R41','R42','R43','C56','C57','C58','C59','C60','C61','C62','C63',
    'U5','U6','J_SUB2','H3','H4','SW5','SW6','SW7','SW8','L7','L8','R44','R45','R46','R47','C64','C65','C66','C67','C68','C69','C70','C71',
    'U7','U8','J_SUB3','H5','H6','SW9','SW10','SW11','SW12','L9','L10','R48','R49','R50','R51','C72','C73','C74','C75','C76','C77','C78','C79',
    'U9','U10','J_SUB4','H7','H8','SW13','SW14','SW15','SW16','L11','L12','R52','R53','R54','R55','C80','C81','C82','C83','C84','C85','C86','C87'
]);

const mbComps = [];
for (const c of comps) {
    if (!subComps.has(c.designator)) {
        mbComps.push({
            des: c.designator,
            footprint: c.footprint,
            name: c.name,
            x: c.x,
            y: c.y,
            rot: c.rotation,
            layer: c.layer
        });
    }
}
return mbComps;
'''
mb_comps = execute(code)['result']
print(f"Total Main Board components: {len(mb_comps)}")

# Group by prefix:
from collections import defaultdict
by_prefix = defaultdict(list)
for c in mb_comps:
    # prefix like U, C, R, J, L, D, Y, SW
    prefix = ''.join([ch for ch in c['des'] if ch.isalpha()])
    by_prefix[prefix].append(c)

print("\nBreakdown by type:")
for p, clist in sorted(by_prefix.items()):
    print(f"  {p:4s}: {len(clist)} components -> {[c['des'] for c in clist[:10]]}{'...' if len(clist)>10 else ''}")

# Print key ICs and Connectors:
print("\nKey ICs and Connectors on Main Board:")
for c in mb_comps:
    if c['des'].startswith(('U', 'J', 'Y', 'D', 'SW')):
        print(f"  {c['des']:8s}: name={c['name']} footprint={c['footprint']} at ({c['x']:.1f}, {c['y']:.1f}) rot={c['rot']}")
