import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# Full layout definition:
placements = [
    # Sub 1 (Bottom):
    {"des": "J_MB1",  "is_female": True,  "x": 3500, "y": -4950, "rot": 0},
    {"des": "J_SUB1", "is_female": False, "x": 3500, "y": -5420, "rot": 0},

    # Sub 2 (Right):
    {"des": "J_MB2",  "is_female": True,  "x": 5020, "y": -2350, "rot": 90},
    {"des": "J_SUB2", "is_female": False, "x": 5425, "y": -2350, "rot": 90},

    # Sub 3 (Left):
    {"des": "J_MB3",  "is_female": True,  "x": 1980, "y": -4700, "rot": 90},
    {"des": "J_SUB3", "is_female": False, "x": 1575, "y": -4700, "rot": 90},

    # Sub 4 (Top):
    {"des": "J_MB4",  "is_female": True,  "x": 2850, "y": -2050, "rot": 0},
    {"des": "J_SUB4", "is_female": False, "x": 2850, "y": -1575, "rot": 0}
]

# Adjustments to existing components:
# 1. TP5 moves to (2250, -4550) to clear space for J_MB3
# 2. H7 moves to (2850, -750), H8 moves to (4150, -750) to clear space for J_SUB4
comp_adjustments = {
    "TP5": {"x": 2250, "y": -4550, "rot": 0},
    "H7":  {"x": 2850, "y": -750,  "rot": 0},
    "H8":  {"x": 4150, "y": -750,  "rot": 0}
}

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

js_code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const sysLibUuid = await eda.lib_LibrariesList.getSystemLibraryUuid();
const femaleDevUuid = 'c47b295265334155805c9db7b0921d62';
const maleDevUuid = '3cf19312295b4020b281d86ba5fefe09';

// 1. Move adjustments (TP5, H7, H8)
const allComps = await eda.pcb_PrimitiveComponent.getAll();
const compMap = {{}};
for (const c of (allComps || [])) compMap[c.designator] = c;

const adj = {json.dumps(comp_adjustments)};
for (const [des, target] of Object.entries(adj)) {{
    if (compMap[des]) {{
        await eda.pcb_PrimitiveComponent.modify(compMap[des].primitiveId, {{
            x: target.x,
            y: target.y,
            rotation: target.rot
        }});
    }}
}}

// 2. Delete existing J_MB* and J_SUB*
const toDel = (allComps || []).filter(c => c.designator && (c.designator.startsWith('J_MB') || c.designator.startsWith('J_SUB'))).map(c => c.primitiveId);
if (toDel.length) await eda.pcb_PrimitiveComponent.delete(toDel);

// 3. Create 8 connectors
const list = {json.dumps(placements)};
const netMaps = {json.dumps(net_maps)};
const created = [];

for (const p of list) {{
    const devUuid = p.is_female ? femaleDevUuid : maleDevUuid;
    const comp = await eda.pcb_PrimitiveComponent.create({{
        libraryUuid: sysLibUuid,
        uuid: devUuid
    }}, 1, p.x, p.y, p.rot, false);

    if (comp) {{
        await eda.pcb_PrimitiveComponent.modify(comp.primitiveId, {{ designator: p.des }});
        const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(comp.primitiveId);
        const nmap = netMaps[p.des] || {{}};
        for (const pad of (pads || [])) {{
            const net = nmap[pad.padNumber];
            if (net) {{
                await eda.pcb_PrimitivePad.modify(pad.primitiveId, {{ net: net }});
            }}
        }}
        created.push(p.des);
    }}
}}

await eda.pcb_Document.save();
return {{ createdCount: created.length, created }};
'''

res = execute(js_code)
print("Updated PCB components:", res)
