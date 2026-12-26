import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

const props = {
    RoutingNets: ['USB_DP_PHY', 'USB_DM_PHY', 'MCU_ULPI_DIR', 'MCU_ULPI_STP', 'MCU_ULPI_D2', 'MCU_ULPI_D3', 'MCU_ULPI_D4', 'MCU_ULPI_D5', '+3V3_DIG'],
    existingPrimitiveMode: 'keep',
    cornerStyle: 0,
    optimization: 1,
    layers: [1, 16] // Top and Bottom
};

const res = await eda.pcb_Document.autoRouting(props);
return res;
'''
try:
    res = execute(code, timeout=60)['result']
    print("Auto-routing result:", res)
except Exception as e:
    print("Auto-routing error:", e)
