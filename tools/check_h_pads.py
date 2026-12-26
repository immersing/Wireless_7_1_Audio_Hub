import json
pads = json.load(open('tools/sub1_all_pads.json'))
h_pads = [p for p in pads if p['des'] in ['H1', 'H2']]
for p in h_pads:
    print(f"{p['des']}.{p['pin']} layer {p['layer']} ({p['x']}, {p['y']})")
