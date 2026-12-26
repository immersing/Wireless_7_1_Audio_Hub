import json
data = json.load(open('tools/pcb_routes_backup_before_step1.json'))
sub1_local_nets = ['S1_3V3', 'BT1_3V3', 'BT2_3V3', 'BT1_EN', 'BT1_BOOT', 'BT2_EN', 'BT2_BOOT',
                   'BT1_U0RXD', 'BT1_U0TXD', 'BT2_U0RXD', 'BT2_U0TXD']
for l in data['lines']:
    if l.get('net') in sub1_local_nets and l['layer'] in [2, 15]:
        print(f"{l['net']}: L{l['layer']} ({l['sx']:.1f}, {l['sy']:.1f}) -> ({l['ex']:.1f}, {l['ey']:.1f})")

