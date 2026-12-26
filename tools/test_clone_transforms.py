import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
return pads.map(p => ({ net: p.net, x: p.x, y: p.y, layer: p.layer, id: p.primitiveId }));
'''
pads = execute(code)['result']

sub_pads = {1: {}, 2: {}, 3: {}, 4: {}}
for p in pads:
    if not p['net']: continue
    for s in [1, 2, 3, 4]:
        if p['net'].startswith(f'S{s}_') or p['net'].startswith(f'BT{2*s-1}_') or p['net'].startswith(f'BT{2*s}_'):
            sub_pads[s].setdefault(p['net'], []).append((p['x'], p['y'], p['layer']))

# Transforms:
def t2(x, y): return -y, x - 7000.0
def t4(x, y): return 7000.0 - x, -7000.0 - y
def t3(x, y): return y + 7000.0, -x

# Net mapping from Sub 1:
def map_net_2(n):
    return n.replace('S1_BT1_', 'S2_BT4_').replace('S1_BT2_', 'S2_BT3_').replace('BT1_', 'BT4_').replace('BT2_', 'BT3_').replace('S1_', 'S2_')

def map_net_4(n):
    return n.replace('S1_BT1_', 'S4_BT8_').replace('S1_BT2_', 'S4_BT7_').replace('BT1_', 'BT8_').replace('BT2_', 'BT7_').replace('S1_', 'S4_')

def map_net_3(n):
    return n.replace('S1_BT1_', 'S3_BT5_').replace('S1_BT2_', 'S3_BT6_').replace('BT1_', 'BT5_').replace('BT2_', 'BT6_').replace('S1_', 'S3_')

for target_s, tf, map_fn in [(2, t2, map_net_2), (4, t4, map_net_4), (3, t3, map_net_3)]:
    print(f"\n=== TESTING SUB 1 -> SUB {target_s} PAD SNAPPING ===")
    max_err = 0.0
    matched_count = 0
    total_count = 0
    
    for s1_net, plist1 in sub_pads[1].items():
        mapped_net = map_fn(s1_net)
        plist_target = sub_pads[target_s].get(mapped_net, [])
        for pt1 in plist1:
            total_count += 1
            pred_x, pred_y = tf(pt1[0], pt1[1])
            # find closest in plist_target with same layer
            best_d = 999.0
            for pt2 in plist_target:
                if pt2[2] == pt1[2]: # same layer
                    d = math.hypot(pt2[0] - pred_x, pt2[1] - pred_y)
                    if d < best_d:
                        best_d = d
            if best_d < 15.0:
                matched_count += 1
                if best_d > max_err: max_err = best_d
            else:
                pass
                # print(f"  Mismatch for {s1_net} -> {mapped_net}: pred=({pred_x:.1f}, {pred_y:.1f}) min_d={best_d:.1f}")

    print(f"Matched {matched_count}/{total_count} pads! Max snap error = {max_err:.2f} mil")
