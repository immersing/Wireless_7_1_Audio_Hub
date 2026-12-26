import json

with open('tools/netlist_dump.json', encoding='utf-8') as f:
    d = json.load(f)

des_map = {}
for uid, info in d['components'].items():
    des = info['props'].get('Designator')
    if des:
        des_map[des] = {
            'value': info['props'].get('Value', ''),
            'name': info['props'].get('Name', ''),
            'fp': info['props'].get('FootprintName', ''),
            'desc': info['props'].get('Description', ''),
            'pins': {p: pinfo.get('net') for p, pinfo in info.get('pinInfoMap', {}).items()}
        }

print(f"Total mapped components: {len(des_map)}")

# Categorize into functional blocks:
blocks = {
    'MCU & Direct Passives': [],
    'Audio/SPI Buffer ICs & Damping Resistors': [],
    'B2B Headers': [],
    'Subboards (ESP32 & Subboard passives)': [],
    'USB High Speed Subsystem': [],
    'Power Supply (5V & Buck Regulators)': [],
    'Debug, Reset & Test Points': []
}

for des, info in sorted(des_map.items()):
    nets = list(set(info['pins'].values()))
    
    # Sub-boards
    if des in ['U3','U4','U5','U6','U7','U8','U9','U10'] or \
       des in ['SW1','SW2','SW3','SW4','SW5','SW6','SW7','SW8','SW9','SW10','SW11','SW12','SW13','SW14','SW15','SW16'] or \
       des in ['H1','H2','H3','H4','H5','H6','H7','H8'] or \
       des.startswith('J_SUB') or \
       (des.startswith(('C', 'R', 'L')) and int(''.join(filter(str.isdigit, des)) or 0) >= 40 and des not in ['C41','C42','C43','C44','C45','C46','C47','C48','C49','C50','C51','C52','C53','C54','C55']):
        blocks['Subboards (ESP32 & Subboard passives)'].append((des, info))
    
    # Power Supply
    elif des in ['J2', 'D2', 'U16', 'U17', 'U18', 'L1', 'L2', 'L3', 'L4', 'C1', 'C8', 'C15', 'R1', 'R2', 'R3'] or \
         (des in ['C2','C3','C4','C5','C9','C11','C12','C13','C16','C17','C18','C19','C20']):
        blocks['Power Supply (5V & Buck Regulators)'].append((des, info))
        
    # Debug / Buttons / TPs
    elif des in ['J3', 'SW_BOOT', 'SW_NRST', 'R6', 'R7', 'C44', 'C45', 'C46'] or des.startswith('TP'):
        blocks['Debug, Reset & Test Points'].append((des, info))
        
    # USB
    elif des in ['J1', 'D1', 'U2', 'X2', 'F1', 'RCC1', 'RCC2', 'RVBUS1', 'RVBUS2', 'RVBUS3', 'CVBUS1', 'RSH0', 'RSH1', 'CSH1', 'CHSE1', 'CHSE2', 'R4', 'R5', 'C43', 'C25', 'C26', 'C27', 'C28']:
        blocks['USB High Speed Subsystem'].append((des, info))
        
    # Buffer ICs and damping resistors
    elif des in ['U11', 'U12', 'U13', 'U14', 'C50', 'C51', 'C52', 'C53'] or (des.startswith('R') and 8 <= int(''.join(filter(str.isdigit, des)) or 0) <= 39):
        blocks['Audio/SPI Buffer ICs & Damping Resistors'].append((des, info))
        
    # B2B Headers
    elif des.startswith('J_MB'):
        blocks['B2B Headers'].append((des, info))
        
    # MCU
    else:
        blocks['MCU & Direct Passives'].append((des, info))

for bname, items in blocks.items():
    print(f"\n=== {bname} ({len(items)} items) ===")
    dess = [x[0] for x in items]
    print(", ".join(dess))
