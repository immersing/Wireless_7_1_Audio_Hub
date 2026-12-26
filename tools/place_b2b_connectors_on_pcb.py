import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# Device UUIDs in system library:
# Female socket: c47b295265334155805c9db7b0921d62
# Male header: 3cf19312295b4020b281d86ba5fefe09

placements = [
    {"des": "J_MB1",  "is_female": True,  "x": 3500, "y": -4950, "rot": 0},
    {"des": "J_SUB1", "is_female": False, "x": 3500, "y": -5420, "rot": 0},
    {"des": "J_MB2",  "is_female": True,  "x": 5020, "y": -2350, "rot": 90},
    {"des": "J_SUB2", "is_female": False, "x": 5425, "y": -2350, "rot": 90},
    {"des": "J_MB3",  "is_female": True,  "x": 1980, "y": -4850, "rot": 90},
    {"des": "J_SUB3", "is_female": False, "x": 1575, "y": -4850, "rot": 90},
    {"des": "J_MB4",  "is_female": True,  "x": 4350, "y": -2050, "rot": 0},
    {"des": "J_SUB4", "is_female": False, "x": 4350, "y": -1575, "rot": 0}
]

# Net maps for each connector:
net_maps = {
    "J_MB1":  {"1":"GND","2":"GND","3":"+3V3_BT_A","4":"+3V3_BT_A","5":"BT1_SCK","6":"BT2_SCK","7":"BT1_MOSI","8":"BT2_MOSI","9":"BT1_MISO","10":"BT2_MISO","11":"BT1_CS_N","12":"BT2_CS_N","13":"BT1_READY","14":"BT2_READY"},
    "J_SUB1": {"1":"GND","2":"GND","3":"+3V3_BT_A","4":"+3V3_BT_A","5":"BT1_SCK","6":"BT2_SCK","7":"BT1_MOSI","8":"BT2_MOSI","9":"BT1_MISO","10":"BT2_MISO","11":"BT1_CS_N","12":"BT2_CS_N","13":"BT1_READY","14":"BT2_READY"},
    "J_MB2":  {"1":"GND","2":"GND","3":"+3V3_BT_A","4":"+3V3_BT_A","5":"BT3_SCK","6":"BT4_SCK","7":"BT3_MOSI","8":"BT4_MOSI","9":"BT3_MISO","10":"BT4_MISO","11":"BT3_CS_N","12":"BT4_CS_N","13":"BT3_READY","14":"BT4_READY"},
    "J_SUB2": {"1":"GND","2":"GND","3":"+3V3_BT_A","4":"+3V3_BT_A","5":"BT3_SCK","6":"BT4_SCK","7":"BT3_MOSI","8":"BT4_MOSI","9":"BT3_MISO","10":"BT4_MISO","11":"BT3_CS_N","12":"BT4_CS_N","13":"BT3_READY","14":"BT4_READY"},
    "J_MB3":  {"1":"GND","2":"GND","3":"+3V3_BT_B","4":"+3V3_BT_B","5":"BT5_SCK","6":"BT6_SCK","7":"BT5_MOSI","8":"BT6_MOSI","9":"BT5_MISO","10":"BT6_MISO","11":"BT5_CS_N","12":"BT6_CS_N","13":"BT5_READY","14":"BT6_READY"},
    "J_SUB3": {"1":"GND","2":"GND","3":"+3V3_BT_B","4":"+3V3_BT_B","5":"BT5_SCK","6":"BT6_SCK","7":"BT5_MOSI","8":"BT6_MOSI","9":"BT5_MISO","10":"BT6_MISO","11":"BT5_CS_N","12":"BT6_CS_N","13":"BT5_READY","14":"BT6_READY"},
    "J_MB4":  {"1":"GND","2":"GND","3":"+3V3_BT_B","4":"+3V3_BT_B","5":"BT7_SCK","6":"BT8_SCK","7":"BT7_MOSI","8":"BT8_MOSI","9":"BT7_MISO","10":"BT8_MISO","11":"BT7_CS_N","12":"BT8_CS_N","13":"BT7_READY","14":"BT8_READY"},
    "J_SUB4": {"1":"GND","2":"GND","3":"+3V3_BT_B","4":"+3V3_BT_B","5":"BT7_SCK","6":"BT8_SCK","7":"BT7_MOSI","8":"BT8_MOSI","9":"BT7_MISO","10":"BT8_MISO","11":"BT7_CS_N","12":"BT8_CS_N","13":"BT7_READY","14":"BT8_READY"}
}

placements_json = json.dumps(placements)
net_maps_json = json.dumps(net_maps)

js_code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const sysLibUuid = await eda.lib_LibrariesList.getSystemLibraryUuid();
const femaleDevUuid = 'c47b295265334155805c9db7b0921d62';
const maleDevUuid = '3cf19312295b4020b281d86ba5fefe09';

// 1. Delete any existing J_MB* or J_SUB* if present
const existingComps = await eda.pcb_PrimitiveComponent.getAll();
const toDelete = (existingComps || []).filter(c => c.designator && (c.designator.startsWith('J_MB') || c.designator.startsWith('J_SUB'))).map(c => c.primitiveId);
if (toDelete.length) {{
    await eda.pcb_PrimitiveComponent.delete(toDelete);
}}

const list = {placements_json};
const netMaps = {net_maps_json};
const created = [];

for (const p of list) {{
    const devUuid = p.is_female ? femaleDevUuid : maleDevUuid;
    const comp = await eda.pcb_PrimitiveComponent.create({{
        libraryUuid: sysLibUuid,
        uuid: devUuid
    }}, 1, p.x, p.y, p.rot, false);

    if (comp) {{
        await eda.pcb_PrimitiveComponent.modify(comp.primitiveId, {{ designator: p.des }});
        // assign pad nets
        const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(comp.primitiveId);
        const nmap = netMaps[p.des] || {{}};
        for (const pad of (pads || [])) {{
            const net = nmap[pad.padNumber];
            if (net) {{
                await eda.pcb_PrimitivePad.modify(pad.primitiveId, {{ net: net }});
            }}
        }}
        created.push({{ des: p.des, id: comp.primitiveId }});
    }}
}}

await eda.pcb_Document.save();
return {{ createdCount: created.length, created }};
'''

res = execute(js_code)
print("PCB Placements result:", res)
