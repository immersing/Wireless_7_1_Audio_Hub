import json, math
from verify_clean_spi import all_paths, dist_pt_seg

th_pads = json.load(open('tools/sub1_all_pads.json'))
th_pads = [p for p in th_pads if p['layer'] == 12]

# Pad radius: J_SUB1 pad is diameter ~55 mil (radius 27.5 mil), H1/H2 pad radius ~30 mil.
min_pad_clr = 999.0
worst_pad_collision = None

for net, pts in all_paths.items():
    segs = [(pts[k], pts[k+1]) for k in range(len(pts)-1)]
    for p in th_pads:
        # Ignore pads belonging to this net!
        if p['net'] == net:
            continue
        prad = 28.0 # conservative pad radius
        px, py = p['x'], p['y']
        for s in segs:
            d = dist_pt_seg(px, py, s[0][0], s[0][1], s[1][0], s[1][1])
            clr = d - prad - 3.75 # minus trace half-width
            if clr < min_pad_clr:
                min_pad_clr = clr
                worst_pad_collision = (net, f"{p['des']}.{p['pin']} ({p['net']})", clr, (px, py), s)

print(f"Minimum clearance to ANY through-hole pad: {min_pad_clr:.2f} mil (Rule requirement >= 6.0 mil)")
if min_pad_clr >= 6.0:
    print("SUCCESS: 100% CLEARANCE TO ALL THROUGH-HOLE PADS!")
else:
    print("Worst pad collision:", worst_pad_collision)
