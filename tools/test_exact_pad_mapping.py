import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const allPads = await eda.pcb_PrimitivePad.getAll();
const padMap = {};
for (const p of allPads) {
    padMap[p.primitiveId] = p;
}

const res = {};
for (const c of comps) {
    const pList = [];
    for (const cp of (c.pads || [])) {
        const fullId = c.primitiveId + cp.primitiveId;
        const pObj = padMap[fullId];
        if (pObj) {
            pList.push({ pad: cp.padNumber, net: pObj.net, x: pObj.x, y: pObj.y });
        }
    }
    res[c.designator] = pList;
}
return res;
'''
comp_pads = execute(code)['result']

# Sub 1 -> Sub 2, 3, 4 component mapping:
comp_map_sub = {
    2: {
        'U3': 'U6', 'U4': 'U5', 'J_SUB1': 'J_SUB2', 'H1': 'H4', 'H2': 'H3',
        'SW1': 'SW6', 'SW2': 'SW5', 'SW3': 'SW8', 'SW4': 'SW7',
        'L5': 'L8', 'L6': 'L7', 'R40': 'R45', 'R41': 'R44', 'R42': 'R47', 'R43': 'R46',
        'C56': 'C65', 'C57': 'C64', 'C58': 'C67', 'C59': 'C66',
        'C60': 'C69', 'C61': 'C68', 'C62': 'C71', 'C63': 'C70'
    },
    3: {
        'U3': 'U7', 'U4': 'U8', 'J_SUB1': 'J_SUB3', 'H1': 'H5', 'H2': 'H6',
        'SW1': 'SW9', 'SW2': 'SW10', 'SW3': 'SW11', 'SW4': 'SW12',
        'L5': 'L9', 'L6': 'L10', 'R40': 'R48', 'R41': 'R49', 'R42': 'R50', 'R43': 'R51',
        'C56': 'C72', 'C57': 'C73', 'C58': 'C74', 'C59': 'C75',
        'C60': 'C76', 'C61': 'C77', 'C62': 'C78', 'C63': 'C79'
    },
    4: {
        'U3': 'U9', 'U4': 'U10', 'J_SUB1': 'J_SUB4', 'H1': 'H7', 'H2': 'H8',
        'SW1': 'SW13', 'SW2': 'SW14', 'SW3': 'SW15', 'SW4': 'SW16',
        'L5': 'L11', 'L6': 'L12', 'R40': 'R52', 'R41': 'R53', 'R42': 'R54', 'R43': 'R55',
        'C56': 'C80', 'C57': 'C81', 'C58': 'C82', 'C59': 'C83',
        'C60': 'C84', 'C61': 'C85', 'C62': 'C86', 'C63': 'C87'
    }
}

for sub_idx in [2, 3, 4]:
    print(f"\n================ SUB {sub_idx} ================")
    mapping = comp_map_sub[sub_idx]
    
    # Try different pairings if needed, but let's test J_SUB and U3/U4 pads first:
    pairs = []
    for c1, c_tgt in mapping.items():
        c1_p_dict = {p['pad']: p for p in comp_pads.get(c1, [])}
        tgt_p_dict = {p['pad']: p for p in comp_pads.get(c_tgt, [])}
        for pad_num, p1 in c1_p_dict.items():
            if pad_num in tgt_p_dict:
                p2 = tgt_p_dict[pad_num]
                pairs.append(((p1['x'], p1['y']), (p2['x'], p2['y']), c1, pad_num))
                
    print(f"Total matching pad pairs: {len(pairs)}")
    if len(pairs) == 0:
        continue
        
    # Test all 4 standard 90-degree rotations:
    found_any = False
    for rot_deg in [0, 90, 180, 270]:
        rad = math.radians(rot_deg)
        cos_a = round(math.cos(rad))
        sin_a = round(math.sin(rad))
        
        for sgn in [1, -1]:
            tx_list = [x2 - (cos_a * x1 - sgn * sin_a * y1) for (x1, y1), (x2, y2), _, _ in pairs]
            ty_list = [y2 - (sgn * sin_a * x1 + cos_a * y1) for (x1, y1), (x2, y2), _, _ in pairs]
            tx = sum(tx_list) / len(tx_list)
            ty = sum(ty_list) / len(ty_list)
            errors = [math.hypot(cos_a * x1 - sgn * sin_a * y1 + tx - x2, sgn * sin_a * x1 + cos_a * y1 + ty - y2) for (x1, y1), (x2, y2), _, _ in pairs]
            max_err = max(errors)
            if max_err < 5.0:
                print(f"  EXACT MATCH! rot={rot_deg} deg, sgn={sgn}, tx={tx:.4f}, ty={ty:.4f}, max_err={max_err:.3f} mil")
                found_any = True
                
    if not found_any:
        # Also check if U3 and U4 were inverted in mapping
        print("  Checking alternate mapping...")
