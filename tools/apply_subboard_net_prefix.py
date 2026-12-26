import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# Replacement dictionary for each sub-board:
renames = {
    "Sub1": {
        "prefix": "S1_",
        "comps": ['C56','C57','C58','C59','C60','C61','C62','C63','H1','H2','J_SUB1','L5','L6','R40','R41','R42','R43','SW1','SW2','SW3','SW4','U3','U4'],
        "net_map": {
            "GND": "S1_GND",
            "+3V3_BT_A": "S1_3V3",
            "BT1_SCK": "S1_BT1_SCK",
            "BT1_MOSI": "S1_BT1_MOSI",
            "BT1_MISO": "S1_BT1_MISO",
            "BT1_CS_N": "S1_BT1_CS_N",
            "BT1_READY": "S1_BT1_READY",
            "BT2_SCK": "S1_BT2_SCK",
            "BT2_MOSI": "S1_BT2_MOSI",
            "BT2_MISO": "S1_BT2_MISO",
            "BT2_CS_N": "S1_BT2_CS_N",
            "BT2_READY": "S1_BT2_READY",
        }
    },
    "Sub2": {
        "prefix": "S2_",
        "comps": ['C64','C65','C66','C67','C68','C69','C70','C71','H3','H4','J_SUB2','L7','L8','R44','R45','R46','R47','SW5','SW6','SW7','SW8','U5','U6'],
        "net_map": {
            "GND": "S2_GND",
            "+3V3_BT_A": "S2_3V3",
            "BT3_SCK": "S2_BT3_SCK",
            "BT3_MOSI": "S2_BT3_MOSI",
            "BT3_MISO": "S2_BT3_MISO",
            "BT3_CS_N": "S2_BT3_CS_N",
            "BT3_READY": "S2_BT3_READY",
            "BT4_SCK": "S2_BT4_SCK",
            "BT4_MOSI": "S2_BT4_MOSI",
            "BT4_MISO": "S2_BT4_MISO",
            "BT4_CS_N": "S2_BT4_CS_N",
            "BT4_READY": "S2_BT4_READY",
        }
    },
    "Sub3": {
        "prefix": "S3_",
        "comps": ['C72','C73','C74','C75','C76','C77','C78','C79','H5','H6','J_SUB3','L9','L10','R48','R49','R50','R51','SW9','SW10','SW11','SW12','U7','U8'],
        "net_map": {
            "GND": "S3_GND",
            "+3V3_BT_B": "S3_3V3",
            "BT5_SCK": "S3_BT5_SCK",
            "BT5_MOSI": "S3_BT5_MOSI",
            "BT5_MISO": "S3_BT5_MISO",
            "BT5_CS_N": "S3_BT5_CS_N",
            "BT5_READY": "S3_BT5_READY",
            "BT6_SCK": "S3_BT6_SCK",
            "BT6_MOSI": "S3_BT6_MOSI",
            "BT6_MISO": "S3_BT6_MISO",
            "BT6_CS_N": "S3_BT6_CS_N",
            "BT6_READY": "S3_BT6_READY",
        }
    },
    "Sub4": {
        "prefix": "S4_",
        "comps": ['C80','C81','C82','C83','C84','C85','C86','C87','H7','H8','J_SUB4','L11','L12','R52','R53','R54','R55','SW13','SW14','SW15','SW16','U9','U10'],
        "net_map": {
            "GND": "S4_GND",
            "+3V3_BT_B": "S4_3V3",
            "BT7_SCK": "S4_BT7_SCK",
            "BT7_MOSI": "S4_BT7_MOSI",
            "BT7_MISO": "S4_BT7_MISO",
            "BT7_CS_N": "S4_BT7_CS_N",
            "BT7_READY": "S4_BT7_READY",
            "BT8_SCK": "S4_BT8_SCK",
            "BT8_MOSI": "S4_BT8_MOSI",
            "BT8_MISO": "S4_BT8_MISO",
            "BT8_CS_N": "S4_BT8_CS_N",
            "BT8_READY": "S4_BT8_READY",
        }
    }
}

renames_json = json.dumps(renames)

# Step 1: Update PCB Pads
pcb_code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();
const renames = {renames_json};

let updatedCount = 0;
for (const [sname, sinfo] of Object.entries(renames)) {{
    for (const des of sinfo.comps) {{
        const c = comps.find(x => x.designator === des);
        if (!c) continue;
        const cPads = pads.filter(p => p.primitiveId.startsWith(c.primitiveId));
        for (const p of cPads) {{
            if (p.net && sinfo.net_map[p.net]) {{
                const newNet = sinfo.net_map[p.net];
                await eda.pcb_PrimitivePad.modify(p.primitiveId, {{ net: newNet }});
                updatedCount++;
            }}
        }}
    }}
}}

await eda.pcb_Document.save();
return {{ success: true, updatedPads: updatedCount }};
'''

print("Updating PCB pads with independent subboard prefixes...")
pcb_res = execute(pcb_code)
print("PCB pads update result:", pcb_res['result'])
