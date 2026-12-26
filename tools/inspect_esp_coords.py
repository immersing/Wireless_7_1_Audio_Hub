import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.verify_sub_comp_rot import comp_map

for u in ['U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'U9', 'U10']:
    c = comp_map[u]
    print(f"{u:4s}: ({c['x']:7.2f}, {c['y']:7.2f}) rot={c['rot']:5.1f}")
