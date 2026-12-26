import math

# Pin locations from dump_sub1_pads.py / analyze_sub1_pins.py
# J_SUB1 Odd pins (BT1 -> U3):
# Pin 5 (SCK): (4526.54, -5504.09)
# Pin 7 (MOSI): (4605.28, -5504.09)
# Pin 9 (MISO): (4684.02, -5504.09)
# Pin 11 (CS_N): (4762.76, -5504.09)
# Pin 13 (READY): (4841.50, -5504.09)

# J_SUB1 Even pins (BT2 -> U4):
# Pin 6 (SCK): (4526.54, -5425.35)
# Pin 8 (MOSI): (4605.28, -5425.35)
# Pin 10 (MISO): (4684.02, -5425.35)
# Pin 12 (CS_N): (4762.76, -5425.35)
# Pin 14 (READY): (4841.50, -5425.35)

# Target pins on U3:
# Pin 29 (CS_N):  (2505.79, -5899.34)
# Pin 30 (SCK):   (2505.79, -5949.34)
# Pin 31 (MISO):  (2505.79, -5999.34)
# Pin 33 (READY): (2505.79, -6099.34)
# Pin 37 (MOSI):  (2505.79, -6299.34)

# Target pins on U4:
# Pin 29 (CS_N):  (3805.79, -5899.34)
# Pin 30 (SCK):   (3805.79, -5949.34)
# Pin 31 (MISO):  (3805.79, -5999.34)
# Pin 33 (READY): (3805.79, -6099.34)
# Pin 37 (MOSI):  (3805.79, -6299.34)

def seg_len(pts):
    total = 0.0
    for i in range(len(pts) - 1):
        total += math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1])
    return total

print("Geometry check ready.")
