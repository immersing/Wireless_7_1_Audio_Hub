import json

pads = json.load(open('tools/sub1_all_pads.json'))

print("=== J_SUB1 PADS ===")
jsub_pads = [p for p in pads if p['des'] == 'J_SUB1']
jsub_pads.sort(key=lambda x: int(x['pin']) if x['pin'].isdigit() else 99)
for p in jsub_pads:
    print(f"Pin {p['pin']:2s} | {p['net']:15s} | ({p['x']:7.2f}, {p['y']:7.2f})")

print("\n=== U3 SPI PADS (BT1) ===")
u3_spi = ['30', '37', '31', '29', '33'] # SCK, MOSI, MISO, CS, READY
for p in [p for p in pads if p['des'] == 'U3' and p['pin'] in u3_spi]:
    print(f"Pin {p['pin']:2s} | {p['net']:15s} | ({p['x']:7.2f}, {p['y']:7.2f})")

print("\n=== U4 SPI PADS (BT2) ===")
u4_spi = ['30', '37', '31', '29', '33']
for p in [p for p in pads if p['des'] == 'U4' and p['pin'] in u4_spi]:
    print(f"Pin {p['pin']:2s} | {p['net']:15s} | ({p['x']:7.2f}, {p['y']:7.2f})")
