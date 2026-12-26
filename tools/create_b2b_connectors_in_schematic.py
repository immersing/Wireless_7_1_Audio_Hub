import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

page_uuid = '0c6c66f105358d56'

# Device definitions:
# Female socket (Main Board):
# Device UUID: c47b295265334155805c9db7b0921d62 (PM2.0-2x7PZZ-H4.6)
# Male header (Sub-boards):
# Device UUID: 3cf19312295b4020b281d86ba5fefe09 (MTMM-107-06-S-D-240)
LIB_UUID = '0819f05c4eef4c71ace90d822a990e87'
FEMALE_DEV_UUID = 'c47b295265334155805c9db7b0921d62'
MALE_DEV_UUID = '3cf19312295b4020b281d86ba5fefe09'

# Net definitions for the 4 pairs
pairs_info = [
    {
        "pair_id": 1,
        "name_mb": "J_MB1",
        "name_sub": "J_SUB1",
        "desc": "Sub 1 (Bottom: BT1 & BT2)",
        "pwr_net": "+3V3_BT_A",
        "pin_nets": {
            "1": "GND", "2": "GND",
            "3": "+3V3_BT_A", "4": "+3V3_BT_A",
            "5": "BT1_SCK", "6": "BT2_SCK",
            "7": "BT1_MOSI", "8": "BT2_MOSI",
            "9": "BT1_MISO", "10": "BT2_MISO",
            "11": "BT1_CS_N", "12": "BT2_CS_N",
            "13": "BT1_READY", "14": "BT2_READY"
        }
    },
    {
        "pair_id": 2,
        "name_mb": "J_MB2",
        "name_sub": "J_SUB2",
        "desc": "Sub 2 (Right: BT3 & BT4)",
        "pwr_net": "+3V3_BT_A",
        "pin_nets": {
            "1": "GND", "2": "GND",
            "3": "+3V3_BT_A", "4": "+3V3_BT_A",
            "5": "BT3_SCK", "6": "BT4_SCK",
            "7": "BT3_MOSI", "8": "BT4_MOSI",
            "9": "BT3_MISO", "10": "BT4_MISO",
            "11": "BT3_CS_N", "12": "BT4_CS_N",
            "13": "BT3_READY", "14": "BT4_READY"
        }
    },
    {
        "pair_id": 3,
        "name_mb": "J_MB3",
        "name_sub": "J_SUB3",
        "desc": "Sub 3 (Left: BT5 & BT6)",
        "pwr_net": "+3V3_BT_B",
        "pin_nets": {
            "1": "GND", "2": "GND",
            "3": "+3V3_BT_B", "4": "+3V3_BT_B",
            "5": "BT5_SCK", "6": "BT6_SCK",
            "7": "BT5_MOSI", "8": "BT6_MOSI",
            "9": "BT5_MISO", "10": "BT6_MISO",
            "11": "BT5_CS_N", "12": "BT6_CS_N",
            "13": "BT5_READY", "14": "BT6_READY"
        }
    },
    {
        "pair_id": 4,
        "name_mb": "J_MB4",
        "name_sub": "J_SUB4",
        "desc": "Sub 4 (Top: BT7 & BT8)",
        "pwr_net": "+3V3_BT_B",
        "pin_nets": {
            "1": "GND", "2": "GND",
            "3": "+3V3_BT_B", "4": "+3V3_BT_B",
            "5": "BT7_SCK", "6": "BT8_SCK",
            "7": "BT7_MOSI", "8": "BT8_MOSI",
            "9": "BT7_MISO", "10": "BT8_MISO",
            "11": "BT7_CS_N", "12": "BT8_CS_N",
            "13": "BT7_READY", "14": "BT8_READY"
        }
    }
]

js_code = f'''
await eda.dmt_EditorControl.openDocument('{page_uuid}');

// 1. Clear sheet
const comps = await eda.sch_PrimitiveComponent.getAll();
if (comps && comps.length) {{
    const ids = comps.map(c => c.primitiveId).filter(id => id);
    if (ids.length) await eda.sch_PrimitiveComponent.delete(ids);
}}

const pairs = {json.dumps(pairs_info)};
const results = [];

// Y spacing per pair: 250 units
// Layout: Left column is Main Board socket (X=600), Right column is Sub-board header (X=1400)
for (let i = 0; i < pairs.length; i++) {{
    const pair = pairs[i];
    const baseY = 500 + i * 250;

    // A. Create Female Socket (Main Board) at (600, baseY)
    const mbComp = await eda.sch_PrimitiveComponent.create({{
        libraryType: 3,
        libraryUuid: '{LIB_UUID}',
        uuid: '{FEMALE_DEV_UUID}'
    }}, 600, baseY, undefined, 0, false, true, true);

    if (mbComp) {{
        await eda.sch_PrimitiveComponent.modify(mbComp.primitiveId, {{ designator: pair.name_mb }});
        // Connect pins
        const mbPins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(mbComp.primitiveId);
        for (const p of (mbPins || [])) {{
            const netName = pair.pin_nets[p.pinNumber];
            if (netName) {{
                // Create NetPort attached to pin tip
                // If pin is on left (rotation 180), attach at p.x, p.y with direction BI
                await eda.sch_PrimitiveComponent.createNetPort('BI', netName, p.x, p.y, 0, false);
            }}
        }}
    }}

    // B. Create Male Header (Sub-board) at (1400, baseY)
    const subComp = await eda.sch_PrimitiveComponent.create({{
        libraryType: 3,
        libraryUuid: '{LIB_UUID}',
        uuid: '{MALE_DEV_UUID}'
    }}, 1400, baseY, undefined, 0, false, true, true);

    if (subComp) {{
        await eda.sch_PrimitiveComponent.modify(subComp.primitiveId, {{ designator: pair.name_sub }});
        // Connect pins
        const subPins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(subComp.primitiveId);
        for (const p of (subPins || [])) {{
            const netName = pair.pin_nets[p.pinNumber];
            if (netName) {{
                await eda.sch_PrimitiveComponent.createNetPort('BI', netName, p.x, p.y, 0, false);
            }}
        }}
    }}

    results.push({{ mb: pair.name_mb, sub: pair.name_sub }});
}}

await eda.sch_Document.save();
return {{ success: true, count: results.length, pairs: results }};
'''

res = execute(js_code)
print("Result of creating B2B connectors in schematic:", res)
