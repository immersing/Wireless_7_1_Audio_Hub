import json, math
from verify_clean_spi import all_paths, dist_seg_seg

backup = json.load(open('tools/pcb_routes_backup_before_step1.json'))
sub1_local_nets = ['S1_3V3', 'BT1_3V3', 'BT2_3V3', 'BT1_EN', 'BT1_BOOT', 'BT2_EN', 'BT2_BOOT',
                   'BT1_U0RXD', 'BT1_U0TXD', 'BT2_U0RXD', 'BT2_U0TXD']
local_lines = [l for l in backup['lines'] if l.get('net') in sub1_local_nets]
# Only lines on Layer 16 can collide with our SPI lines (since SPI lines are on Layer 16):
local_l16 = [l for l in local_lines if l['layer'] == 16]
print(f"Local lines on Layer 16: {len(local_l16)} out of {len(local_lines)}")

min_clr = 999.0
colliding = []
for spi_net, spi_pts in all_paths.items():
    spi_segs = [(spi_pts[k], spi_pts[k+1]) for k in range(len(spi_pts)-1)]
    for l in local_l16:
        s2 = ((l['sx'], l['sy']), (l['ex'], l['ey']))
        for s1 in spi_segs:
            d = dist_seg_seg(s1, s2)
            clr = d - 7.5/2 - l['w']/2
            if clr < 6.0:
                colliding.append((spi_net, l['net'], clr, s1, s2))

print(f"Collisions between new SPI lines (L16) and backup local L16 lines: {len(colliding)}")
if colliding:
    for c in colliding[:5]:
        print("  ", c[0], c[1], f"clr={c[2]:.2f}")
