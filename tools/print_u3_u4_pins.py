import json

pads = json.load(open('tools/sub1_all_pads.json'))

for des in ['U3', 'U4']:
    print(f"=== {des} PADS ===")
    cp = [p for p in pads if p['des'] == des]
    cp.sort(key=lambda x: int(x['pin']) if x['pin'].isdigit() else 99)
    for p in cp:
        print(f"Pin {p['pin']:3s} | {p['net']:15s} | ({p['x']:7.2f}, {p['y']:7.2f})")
