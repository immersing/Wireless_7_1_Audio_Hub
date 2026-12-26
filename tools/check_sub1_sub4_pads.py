import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
return pads.map(p => ({ net: p.net, x: p.x, y: p.y, layer: p.layer }));
'''
pads = execute(code)['result']

sub_pads = {1: {}, 2: {}, 3: {}, 4: {}}
for p in pads:
    if not p['net']: continue
    # only nets strictly belonging to subboards:
    for s in [1, 2, 3, 4]:
        bt_a = 2 * s - 1
        bt_b = 2 * s
        if p['net'].startswith(f'S{s}_') or p['net'].startswith(f'BT{bt_a}_') or p['net'].startswith(f'BT{bt_b}_'):
            # exclude main board nets (BT1_SCK without S1_ prefix is main board!)
            if p['net'] in [f'BT{bt_a}_SCK', f'BT{bt_a}_MOSI', f'BT{bt_a}_MISO', f'BT{bt_a}_CS_N', f'BT{bt_a}_READY',
                           f'BT{bt_b}_SCK', f'BT{bt_b}_MOSI', f'BT{bt_b}_MISO', f'BT{bt_b}_CS_N', f'BT{bt_b}_READY']:
                continue
            sub_pads[s].setdefault(p['net'], []).append((p['x'], p['y'], p['layer']))

print(f"Sub 1 pad count: {sum(len(v) for v in sub_pads[1].values())} across {len(sub_pads[1])} nets")

# Check Sub 4:
# In Sub 4, J_SUB4 is at (2397.16, -1533.97).
# In Sub 1, J_SUB1 is at (4605.28, -5464.72).
# Let's test the delta:
j1 = (4605.28, -5464.72)
j4 = (2397.16, -1533.97)
j2 = (5464.08, -2394.05)
j3 = (1535.53, -4607.40)

print("\n--- Testing Sub 1 -> Sub 4 with direct anchor ---")
# Sub 4: BT1 -> BT7, BT2 -> BT8
for s1_net, plist1 in sub_pads[1].items():
    s4_net = s1_net.replace('S1_BT1_', 'S4_BT7_').replace('S1_BT2_', 'S4_BT8_').replace('BT1_', 'BT7_').replace('BT2_', 'BT8_').replace('S1_', 'S4_')
    plist4 = sub_pads[4].get(s4_net, [])
    # Check if there is a consistent offset or rotation:
    if 'SCK' in s1_net:
        print(f"{s1_net} ({len(plist1)} pads) -> {s4_net} ({len(plist4)} pads)")
        print("  Sub 1 pads:", plist1)
        print("  Sub 4 pads:", plist4)
