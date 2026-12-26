import json

with open('tools/netlist_dump.json', 'r', encoding='utf-8') as f:
    nl = json.load(f)

for u_des in ['U3', 'U4']:
    for uid, cdata in nl['components'].items():
        if cdata['props']['Designator'] == u_des:
            pim = cdata.get('pinInfoMap', {})
            print(f"=== {u_des} Pins ===")
            for p, pdata in sorted(pim.items(), key=lambda x: int(x[0])):
                net = pdata.get('net')
                if net:
                    print(f"  pin {p}: {net}")
