import json

backup = json.load(open('tools/pcb_routes_backup_before_step1.json'))
tracks = backup.get('tracks', [])
vias = backup.get('vias', [])

sub1_spi = ['S1_BT1_SCK','S1_BT1_MOSI','S1_BT1_MISO','S1_BT1_CS_N','S1_BT1_READY',
            'S1_BT2_SCK','S1_BT2_MOSI','S1_BT2_MISO','S1_BT2_CS_N','S1_BT2_READY']

sub1_local_nets = ['S1_3V3', 'BT1_3V3', 'BT2_3V3', 'BT1_EN', 'BT1_BOOT', 'BT2_EN', 'BT2_BOOT',
                   'BT1_U0RXD', 'BT1_U0TXD', 'BT2_U0RXD', 'BT2_U0TXD']

sub1_local_tracks = [t for t in tracks if t['net'] in sub1_local_nets]
sub1_local_vias = [v for v in vias if v['net'] in sub1_local_nets]

print(f"Backup had {len(sub1_local_tracks)} tracks and {len(sub1_local_vias)} vias for Sub 1 local nets.")
by_net = {}
for t in sub1_local_tracks:
    by_net.setdefault(t['net'], []).append(t)

for net, tlist in sorted(by_net.items()):
    print(f"  {net:12s}: {len(tlist)} segments")
