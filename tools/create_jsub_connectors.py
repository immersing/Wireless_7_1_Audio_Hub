import sys, os, json, time
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

page_uuid = '0c6c66f105358d56'
LIB_UUID = '0819f05c4eef4c71ace90d822a990e87'
MALE_DEV_UUID = '3cf19312295b4020b281d86ba5fefe09'

sub_connectors = [
    {
        "des": "J_SUB1",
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

for c in sub_connectors:
    c_json = json.dumps(c)
    create_code = f'''
    await eda.dmt_EditorControl.openDocument('{page_uuid}');
    const c = {c_json};

    // Check if already created
    const existing = await eda.sch_PrimitiveComponent.getAll();
    if ((existing || []).some(x => x.designator === c.des)) {{
        return {{ alreadyExists: c.des }};
    }}

    const comp = await eda.sch_PrimitiveComponent.create({{
        libraryType: 3,
        libraryUuid: '{LIB_UUID}',
        uuid: '{MALE_DEV_UUID}'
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
    res = execute(create_code)
    print(f"Result for {c['des']}:", res['result'])
    time.sleep(1)

# Save sheet 12
save_code = f'''
await eda.dmt_EditorControl.openDocument('{page_uuid}');
await eda.sch_Document.save();
return {{ saved: true }};
'''
print("Saved sheet 12:", execute(save_code)['result'])

# Return to PCB document
pcb_code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
return {{ backToPcb: true }};
'''
print("Switched back to PCB:", execute(pcb_code)['result'])
