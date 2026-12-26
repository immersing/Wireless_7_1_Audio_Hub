import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 1. Main Board (PCB4) setup
# We will create:
# - ULPI_BUS (12 nets: CLK, D0-D7, DIR, NXT, STP)
# - USB_HS_PHY (2 nets: USB_DP_PHY, USB_DM_PHY)
# - USB_HS_CONN (2 nets: USB_DP_CONN, USB_DM_CONN)
# - For SPI:
#   Option A: 8 per-channel groups SPI_CH1 .. SPI_CH8 (4 nets each: SCK, MOSI, MISO, CS_N)
#   Option B: 1 unified group SPI_ALL_8CH (32 nets: all 8 channels SCK, MOSI, MISO, CS_N)

code_clear = '''
await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
const groups = await eda.pcb_Drc.getAllEqualLengthNetGroups();
for (const g of groups) {
    await eda.pcb_Drc.deleteEqualLengthNetGroup(g.name);
}
return { cleared: groups.length };
'''
print("Clearing PCB4 old groups:", execute(code_clear))

# Test creating ULPI_BUS
code_ulpi = '''
await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
const ulpiNets = [
    'MCU_ULPI_CLK',
    'MCU_ULPI_D0', 'MCU_ULPI_D1', 'MCU_ULPI_D2', 'MCU_ULPI_D3',
    'MCU_ULPI_D4', 'MCU_ULPI_D5', 'MCU_ULPI_D6', 'MCU_ULPI_D7',
    'MCU_ULPI_DIR', 'MCU_ULPI_NXT', 'MCU_ULPI_STP'
];
const ok = await eda.pcb_Drc.createEqualLengthNetGroup('ULPI_60M_BUS', ulpiNets, { r: 255, g: 0, b: 255, alpha: 1 });
return { ok };
'''
print("Creating ULPI_BUS:", execute(code_ulpi))

# Test creating USB pairs
code_usb = '''
await eda.dmt_EditorControl.openDocument('027b6b7444b161e0');
const ok1 = await eda.pcb_Drc.createEqualLengthNetGroup('USB_PHY_DIFF', ['USB_DP_PHY', 'USB_DM_PHY'], { r: 0, g: 200, b: 255, alpha: 1 });
const ok2 = await eda.pcb_Drc.createEqualLengthNetGroup('USB_CONN_DIFF', ['USB_DP_CONN', 'USB_DM_CONN'], { r: 0, g: 150, b: 255, alpha: 1 });
return { ok1, ok2 };
'''
print("Creating USB diff groups:", execute(code_usb))
