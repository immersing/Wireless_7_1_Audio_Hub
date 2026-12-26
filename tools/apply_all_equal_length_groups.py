import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'
PCB3_TAB = 'b7b1a4bb2069f4e7@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

# ==============================================================================
# 1. Configure Main Board (PCB4)
# ==============================================================================
code_mb = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');

// Clear existing groups first
const oldGroups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
for (const g of (oldGroups || [])) {{
    await eda.pcb_Drc.deleteEqualLengthNetGroup(g.name);
}}

// 1. ULPI 60MHz Parallel Bus (12 nets)
const ulpiNets = [
    'MCU_ULPI_CLK',
    'MCU_ULPI_D0', 'MCU_ULPI_D1', 'MCU_ULPI_D2', 'MCU_ULPI_D3',
    'MCU_ULPI_D4', 'MCU_ULPI_D5', 'MCU_ULPI_D6', 'MCU_ULPI_D7',
    'MCU_ULPI_DIR', 'MCU_ULPI_NXT', 'MCU_ULPI_STP'
];
await eda.pcb_Drc.createEqualLengthNetGroup('ULPI_60M_BUS', ulpiNets, {{ r: 218, g: 112, b: 214, alpha: 1 }});

// 2. USB High-Speed Differential Pairs
await eda.pcb_Drc.createEqualLengthNetGroup('USB_PHY_DIFF', ['USB_DP_PHY', 'USB_DM_PHY'], {{ r: 0, g: 191, b: 255, alpha: 1 }});
await eda.pcb_Drc.createEqualLengthNetGroup('USB_CONN_DIFF', ['USB_DP_CONN', 'USB_DM_CONN'], {{ r: 30, g: 144, b: 255, alpha: 1 }});

// 3. 8-Channel SPI Bus (32 synchronous high-speed nets)
const spiNets = [];
for (let i = 1; i <= 8; i++) {{
    spiNets.push('BT' + i + '_SCK');
    spiNets.push('BT' + i + '_MOSI');
    spiNets.push('BT' + i + '_MISO');
    spiNets.push('BT' + i + '_CS_N');
}}
await eda.pcb_Drc.createEqualLengthNetGroup('SPI_8CH_ALL', spiNets, {{ r: 50, g: 205, b: 50, alpha: 1 }});

// 4. 8-Channel READY Handshake/Interrupt Lines (8 nets)
const readyNets = [];
for (let i = 1; i <= 8; i++) {{
    readyNets.push('BT' + i + '_READY');
}}
await eda.pcb_Drc.createEqualLengthNetGroup('BT_READY_8CH', readyNets, {{ r: 255, g: 165, b: 0, alpha: 1 }});

const mbGroups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
return {{ mbGroups }};
'''

res_mb = execute(code_mb)
print("=== Main Board (PCB4) Groups ===")
for g in res_mb['result']['mbGroups']:
    print(f"Group: {g['name']:15s} | Count: {len(g['nets']):2d} | Nets: {g['nets']}")

# ==============================================================================
# 2. Configure Sub-Board (PCB3)
# ==============================================================================
code_sub = f'''
await eda.dmt_EditorControl.activateDocument('{PCB3_TAB}');

// Clear existing groups first
const oldGroups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
for (const g of (oldGroups || [])) {{
    await eda.pcb_Drc.deleteEqualLengthNetGroup(g.name);
}}

// 1. Dual ESP32 SPI Bus (8 nets)
const subSpiNets = [
    'BT1_SCK', 'BT1_MOSI', 'BT1_MISO', 'BT1_CS_N',
    'BT2_SCK', 'BT2_MOSI', 'BT2_MISO', 'BT2_CS_N'
];
await eda.pcb_Drc.createEqualLengthNetGroup('SUB_SPI_ALL', subSpiNets, {{ r: 50, g: 205, b: 50, alpha: 1 }});

// 2. Dual READY Lines (2 nets)
await eda.pcb_Drc.createEqualLengthNetGroup('SUB_READY_PAIR', ['BT1_READY', 'BT2_READY'], {{ r: 255, g: 165, b: 0, alpha: 1 }});

const subGroups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
return {{ subGroups }};
'''

res_sub = execute(code_sub)
print("\n=== Sub-Board (PCB3) Groups ===")
for g in res_sub['result']['subGroups']:
    print(f"Group: {g['name']:15s} | Count: {len(g['nets']):2d} | Nets: {g['nets']}")
