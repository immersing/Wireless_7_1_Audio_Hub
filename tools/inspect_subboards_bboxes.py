import json

with open('tools/subboards_pin_dump.json') as f:
    dump = json.load(f)

for s in [1, 2, 3, 4]:
    all_x = []
    all_y = []
    for cname, pdict in dump[str(s)].items():
        for p in pdict.values():
            all_x.append(p['x'])
            all_y.append(p['y'])
    print(f"Sub {s}: X in [{min(all_x):.1f}, {max(all_x):.1f}] (span={max(all_x)-min(all_x):.1f}), Y in [{min(all_y):.1f}, {max(all_y):.1f}] (span={max(all_y)-min(all_y):.1f})")
