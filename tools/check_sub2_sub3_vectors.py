import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.check_sub1_sub4_pads import sub_pads

print("--- Inspecting Sub 2 ---")
# Sub 2: BT3 (U5), BT4 (U6)
for net, plist in sorted(sub_pads[2].items()):
    if 'SCK' in net:
        print(f"  {net:15s}: {plist}")

# J_SUB2: Pin 5 (S2_BT3_SCK) at (5503.45, -2472.79)
# J_SUB2: Pin 6 (S2_BT4_SCK) at (5424.71, -2472.79)
# U5: (5948.69, -3198.54)
# U6: (5948.69, -4498.54)
# Vector J2.5 -> U5:
dx_u5 = 5948.69 - 5503.45
dy_u5 = -3198.54 - (-2472.79)
print(f"J2.5 -> U5 (BT3): dx={dx_u5:.2f}, dy={dy_u5:.2f}")

dx_u6 = 5948.69 - 5424.71
dy_u6 = -4498.54 - (-2472.79)
print(f"J2.6 -> U6 (BT4): dx={dx_u6:.2f}, dy={dy_u6:.2f}")

print("\n--- Inspecting Sub 3 ---")
# Sub 3: BT5 (U7), BT6 (U8)
for net, plist in sorted(sub_pads[3].items()):
    if 'SCK' in net:
        print(f"  {net:15s}: {plist}")

# J_SUB3: Pin 5 (S3_BT5_SCK) at (1574.90, -4686.14)
# J_SUB3: Pin 6 (S3_BT6_SCK) at (1496.16, -4686.14)
# U7: (1045.91, -2507.91)
# U8: (1045.91, -3807.91)
dx_u7 = 1045.91 - 1574.90
dy_u7 = -2507.91 - (-4686.14)
print(f"J3.5 -> U7 (BT5): dx={dx_u7:.2f}, dy={dy_u7:.2f}")

dx_u8 = 1045.91 - 1496.16
dy_u8 = -3807.91 - (-4686.14)
print(f"J3.6 -> U8 (BT6): dx={dx_u8:.2f}, dy={dy_u8:.2f}")
