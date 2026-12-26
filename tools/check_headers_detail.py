import json

with open('tools/netlist_dump.json', 'r', encoding='utf-8') as f:
    nl = json.load(f)

for h_des in [f"H{i}" for i in range(1, 9)]:
    for uid, cdata in nl['components'].items():
        if cdata['props']['Designator'] == h_des:
            pim = cdata.get('pinInfoMap', {})
            dname = cdata['props'].get('DeviceName')
            fname = cdata['props'].get('FootprintName')
            print(f"{h_des} (Device: {dname}, Footprint: {fname}):")
            for p_num, pdata in sorted(pim.items(), key=lambda x: int(x[0])):
                print(f"  pin {p_num}: net={pdata.get('net')}")
