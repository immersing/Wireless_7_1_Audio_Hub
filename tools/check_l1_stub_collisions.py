import json, math
from verify_clean_spi import all_paths, dist_seg_seg

backup = json.load(open('tools/pcb_routes_backup_before_step1.json'))
sub1_local_nets = ['S1_3V3', 'BT1_3V3', 'BT2_3V3', 'BT1_EN', 'BT1_BOOT', 'BT2_EN', 'BT2_BOOT',
                   'BT1_U0RXD', 'BT1_U0TXD', 'BT2_U0RXD', 'BT2_U0TXD', 'S1_GND']
local_l1 = [l for l in backup['lines'] if l.get('net') in sub1_local_nets and l['layer'] == 1]

# Stubs on Layer 1 are the LAST segment of each path (from via to target pad):
l1_stubs = {net: (pts[-2], pts[-1]) for net, pts in all_paths.items()}

colliding = []
for spi_net, s1 in l1_stubs.items():
    for l in local_l1:
        s2 = ((l['sx'], l['sy']), (l['ex'], l['ey']))
        d = dist_seg_seg(s1, s2)
        clr = d - 7.5/2 - l['w']/2
        if clr < 6.0:
            colliding.append((spi_net, l['net'], clr, s1, s2))

print(f"Layer 1 stub collisions: {len(colliding)}")
if colliding:
    for c in colliding[:5]:
        print("  ", c[0], c[1], f"clr={c[2]:.2f}")
