import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
from collections import defaultdict

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();

const compBoard = {};
for (const c of comps) {
    const x = c.x, y = c.y;
    let b = 'Main';
    if (y > -1827) b = 'Sub4';
    else if (y < -5173) b = 'Sub1';
    else if (x < 1827) b = 'Sub3';
    else if (x > 5173) b = 'Sub2';
    compBoard[c.designator] = b;
}

const padList = [];
for (const p of pads) {
    if (!p.net) continue;
    let des = null;
    for (const c of comps) {
        if (p.primitiveId.startsWith(c.primitiveId)) {
            des = c.designator;
            break;
        }
    }
    if (des) {
        padList.push({ des, pin: p.padNumber, net: p.net, board: compBoard[des] });
    }
}
return padList;
'''
pads = execute(code)['result']

net_pads = defaultdict(list)
for p in pads:
    net_pads[p['net']].append(p)

sub_boards = ['Sub1', 'Sub2', 'Sub3', 'Sub4']
problem_nets = []
connected_cross_nets = []

for net, plist in net_pads.items():
    boards = set(p['board'] for p in plist)
    sub_in_net = [b for b in boards if b in sub_boards]
    if sub_in_net and 'Main' in boards:
        connected_cross_nets.append(net)
        for sb in sub_in_net:
            has_j = any(p['des'].startswith('J_SUB') and p['board'] == sb for p in plist)
            if not has_j:
                problem_nets.append({
                    'net': net,
                    'missing_sub': sb,
                    'all_boards': list(boards),
                    'comps': list(set(p['des'] for p in plist))
                })

print(f"Total cross-board nets: {len(connected_cross_nets)}")
print(f"Nets missing J_SUB: {len(problem_nets)}")
for pn in problem_nets:
    print(f"  NET WITHOUT J_SUB: {pn['net']}, missing in {pn['missing_sub']}, comps: {pn['comps']}")

# Also let's check nets on each Sub-board:
# What nets exist on Sub 1, 2, 3, 4 that connect to Main?
print("\n=== SUMMARY OF ALL NETS ON SUB-BOARDS ===")
for sb in sub_boards:
    sb_nets = set(p['net'] for p in pads if p['board'] == sb)
    sb_only = set(n for n in sb_nets if not any(p['board'] != sb for p in net_pads[n]))
    sb_to_main = set(n for n in sb_nets if any(p['board'] == 'Main' for p in net_pads[n]))
    print(f"\n{sb}: Total nets = {len(sb_nets)}")
    print(f"  Internal nets (only on {sb}): {len(sb_only)}")
    print(f"  Nets connecting to Main: {len(sb_to_main)}")
    print(f"  Nets list to Main: {sorted(list(sb_to_main))}")
