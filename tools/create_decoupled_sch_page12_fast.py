import sys, os, json, time
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

page_uuid = '0c6c66f105358d56'
LIB_UUID = '0819f05c4eef4c71ace90d822a990e87'
FEMALE_DEV_UUID = 'c47b295265334155805c9db7b0921d62'
MALE_DEV_UUID = '3cf19312295b4020b281d86ba5fefe09'

# 1. Clear sheet 12
clear_code = f'''
await eda.dmt_EditorControl.openDocument('{page_uuid}');
const comps = await eda.sch_PrimitiveComponent.getAll();
if (comps && comps.length) {{
    const ids = comps.map(c => c.primitiveId).filter(id => id);
    if (ids.length) await eda.sch_PrimitiveComponent.delete(ids);
}}
return {{ cleared: true }};
'''
print("Clearing sheet 12...", execute(clear_code)['result'])

connectors = [
    # MB Connectors (X=600)
    {
        "des": "J_MB1",
        "dev": FEMALE_DEV_UUID,
        "x": 600, "y": 500,
        "nets": {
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
        "des": "J_MB2",
        "dev": FEMALE_DEV_UUID,
        "x": 600, "y": 750,
        "nets": {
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
        "des": "J_MB3",
        "dev": FEMALE_DEV_UUID,
        "x": 600, "y": 1000,
        "nets": {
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
        "des": "J_MB4",
        "dev": FEMALE_DEV_UUID,
        "x": 600, "y": 1250,
        "nets": {
            "1": "GND", "2": "GND",
            "3": "+3V3_BT_B", "4": "+3V3_BT_B",
            "5": "BT7_SCK", "6": "BT8_SCK",
            "7": "BT7_MOSI", "8": "BT8_MOSI",
            "9": "BT7_MISO", "10": "BT8_MISO",
            "11": "BT7_CS_N", "12": "BT8_CS_N",
            "13": "BT7_READY", "14": "BT8_READY"
        }
    },

    # SUB Connectors (X=1400, decoupled with S1_..S4_ prefixes!)
    {
        "des": "J_SUB1",
        "dev": MALE_DEV_UUID,
        "x": 1400, "y": 500,
        "nets": {
            "1": "S1_GND", "2": "S1_GND",
            "3": "S1_3V3", "4": "S1_3V3",
            "5": "S1_BT1_SCK", "6": "S1_BT2_SCK",
            "7": "S1_BT1_MOSI", "8": "S1_BT2_MOSI",
            "9": "S1_BT1_MISO", "10": "S1_BT2_MISO",
            "11": "S1_BT1_CS_N", "12": "S1_BT2_CS_N",
            "13": "S1_BT1_READY", "14": "S1_BT2_READY"
        }
    },
    {
        "des": "J_SUB2",
        "dev": MALE_DEV_UUID,
        "x": 1400, "y": 750,
        "nets": {
            "1": "S2_GND", "2": "S2_GND",
            "3": "S2_3V3", "4": "S2_3V3",
            "5": "S2_BT3_SCK", "6": "S2_BT4_SCK",
            "7": "S2_BT3_MOSI", "8": "S2_BT4_MOSI",
            "9": "S2_BT3_MISO", "10": "S2_BT4_MISO",
            "11": "S2_BT3_CS_N", "12": "S2_BT4_CS_N",
            "13": "S2_BT3_READY", "14": "S2_BT4_READY"
        }
    },
    {
        "des": "J_SUB3",
        "dev": MALE_DEV_UUID,
        "x": 1400, "y": 1000,
        "nets": {
            "1": "S3_GND", "2": "S3_GND",
            "3": "S3_3V3", "4": "S3_3V3",
            "5": "S3_BT5_SCK", "6": "S3_BT6_SCK",
            "7": "S3_BT5_MOSI", "8": "S3_BT6_MOSI",
            "9": "S3_BT5_MISO", "10": "S3_BT6_MISO",
            "11": "S3_BT5_CS_N", "12": "S3_BT6_CS_N",
            "13": "S3_BT5_READY", "14": "S3_BT6_READY"
        }
    },
    {
        "des": "J_SUB4",
        "dev": MALE_DEV_UUID,
        "x": 1400, "y": 1250,
        "nets": {
            "1": "S4_GND", "2": "S4_GND",
            "3": "S4_3V3", "4": "S4_3V3",
            "5": "S4_BT7_SCK", "6": "S4_BT8_SCK",
            "7": "S4_BT7_MOSI", "8": "S4_BT8_MOSI",
            "9": "S4_BT7_MISO", "10": "S4_BT8_MISO",
            "11": "S4_BT7_CS_N", "12": "S4_BT8_CS_N",
            "13": "S4_BT7_READY", "14": "S4_BT8_READY"
        }
    }
]

for c in connectors:
    c_json = json.dumps(c)
    create_single_code = f'''
    await eda.dmt_EditorControl.openDocument('{page_uuid}');
    const c = {c_json};

    const comp = await eda.sch_PrimitiveComponent.create({{
        libraryType: 3,
        libraryUuid: '{LIB_UUID}',
        uuid: c.dev
    }}, c.x, c.y, undefined, 0, false, true, true);

    if (comp) {{
        await eda.sch_PrimitiveComponent.modify(comp.primitiveId, {{ designator: c.des }});
        const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(comp.primitiveId);
        for (const p of (pins || [])) {{
            const netName = c.nets[p.pinNumber];
            if (netName) {{
                await eda.sch_PrimitiveComponent.createNetPort('BI', netName, p.x, p.y, 0, false);
            }}
        }}
    }}
    return {{ created: c.des }};
    '''
    res = execute(create_single_code)
    print(f"Created {c['des']}:", res['result'])
    time.sleep(0.5)

# Save sheet 12
save_code = f'''
await eda.dmt_EditorControl.openDocument('{page_uuid}');
await eda.sch_Document.save();
return {{ saved: true }};
'''
print("Saved sheet 12:", execute(save_code)['result'])
