import json

pads = json.load(open('tools/sub1_all_pads.json'))
th_pads = [p for p in pads if p['layer'] == 12]
print(f"Total through-hole pads on Sub 1: {len(th_pads)}")
for p in th_pads:
    print(f"  {p['des']}.{p['pin']} at ({p['x']:.2f}, {p['y']:.2f}) - net {p['net']}")
