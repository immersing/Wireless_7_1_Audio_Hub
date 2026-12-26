import json

with open('tools/mb_component_details.json') as f:
    details = json.load(f)

with open('tools/mb_component_list.json') as f:
    mb_list = json.load(f)

groups = {
    'MCU': ['U1'],
    'USB_PHY': ['U2'],
    'USB_CONN': ['J1', 'D1', 'RCC1', 'RCC2', 'RSH0', 'RSH1', 'RVBUS1', 'RVBUS2', 'RVBUS3', 'CVBUS1', 'CSH1', 'CHSE1', 'CHSE2', 'F1'],
    'CRYSTAL': ['Y1', 'X2', 'R4', 'R5'],
    'DEBUG_CONTROL': ['J3', 'SW_BOOT', 'SW_NRST', 'R6', 'R7'],
    'CONNECTORS': ['J_MB1', 'J_MB2', 'J_MB3', 'J_MB4'],
    'BUFFERS': ['U11', 'U12', 'U13', 'U14', 'C50', 'C51', 'C52', 'C53'],
    'SECTOR1_RES': ['R8', 'R9', 'R16', 'R17', 'R24', 'R25', 'R32', 'R33'],
    'SECTOR2_RES': ['R10', 'R11', 'R18', 'R19', 'R26', 'R27', 'R34', 'R35'],
    'SECTOR3_RES': ['R12', 'R13', 'R20', 'R21', 'R28', 'R29', 'R36', 'R37'],
    'SECTOR4_RES': ['R14', 'R15', 'R22', 'R23', 'R30', 'R31', 'R38', 'R39'],
    'POWER_IC': ['U16', 'U17', 'U18', 'L1', 'L2', 'L3', 'L4', 'J2', 'D2', 'R1', 'R2', 'R3'],
    'TEST_POINTS': ['TP1', 'TP2', 'TP3', 'TP4', 'TP5']
}

assigned = set()
for g, clist in groups.items():
    assigned.update(clist)

# Unassigned capacitors:
unassigned = [c for c in mb_list if c not in assigned]
print(f"Assigned components: {len(assigned)}")
print(f"Remaining unassigned (mostly decoupling caps): {len(unassigned)}")
print("Unassigned:", sorted(unassigned))

# Classify unassigned caps by their nets:
cap_groups = {'MCU_CAPS': [], 'PHY_CAPS': [], 'PWR_CAPS': [], 'OTHER_CAPS': []}
for c in unassigned:
    nets = set(details[c]['nets'])
    if any('U16' in n or 'U17' in n or 'U18' in n or '+5V' in n or '+3V3_BT' in n for n in nets):
        cap_groups['PWR_CAPS'].append(c)
    elif any('PHY' in n or 'USB' in n or '1.8' in n or '3.3' in n and c in ['C35','C36','C37','C38','C39'] for n in nets):
        cap_groups['PHY_CAPS'].append(c)
    elif any('HSE' in n or 'NRST' in n or 'BOOT' in n for n in nets):
        cap_groups['OTHER_CAPS'].append(c)
    else:
        cap_groups['MCU_CAPS'].append(c)

print("\nCapacitor classification:")
for cg, clist in cap_groups.items():
    print(f"  {cg}: {len(clist)} -> {sorted(clist)}")
