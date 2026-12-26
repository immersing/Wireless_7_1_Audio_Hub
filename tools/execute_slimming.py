import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const comps = await eda.pcb_PrimitiveComponent.getAll();

// 1. Map buffer output pins to target net names
const bufferPinNetMap = {{
    'U11': {{
        '3': 'BT1_SCK',
        '6': 'BT2_SCK',
        '8': 'BT3_SCK',
        '11': 'BT4_SCK'
    }},
    'U12': {{
        '3': 'BT5_SCK',
        '6': 'BT6_SCK',
        '8': 'BT7_SCK',
        '11': 'BT8_SCK'
    }},
    'U13': {{
        '3': 'BT1_MOSI',
        '6': 'BT2_MOSI',
        '8': 'BT3_MOSI',
        '11': 'BT4_MOSI'
    }},
    'U14': {{
        '3': 'BT5_MOSI',
        '6': 'BT6_MOSI',
        '8': 'BT7_MOSI',
        '11': 'BT8_MOSI'
    }}
}};

const remappedPads = [];
for (const [bufDes, pinMap] of Object.entries(bufferPinNetMap)) {{
    const bufComp = comps.find(c => c.getState_Designator() === bufDes);
    if (!bufComp) continue;
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(bufComp.getState_PrimitiveId());
    for (const p of pins) {{
        const pinNum = p.getState_PadNumber();
        if (pinMap[pinNum]) {{
            const targetNet = pinMap[pinNum];
            await eda.pcb_PrimitivePad.modify(p.getState_PrimitiveId(), {{ net: targetNet }});
            remappedPads.push({{ bufDes, pinNum, oldNet: p.getState_Net(), newNet: targetNet }});
        }}
    }}
}}

// 2. Identify resistors R8 ~ R23 to delete
const deleteDesList = [];
for (let i = 8; i <= 23; i++) {{
    deleteDesList.push('R' + i);
}}

const toDeleteComps = comps.filter(c => deleteDesList.includes(c.getState_Designator()));
const toDeleteIds = toDeleteComps.map(c => c.getState_PrimitiveId());

let deletedOk = false;
if (toDeleteIds.length > 0) {{
    deletedOk = await eda.pcb_PrimitiveComponent.delete(toDeleteIds);
}}

// Save PCB4
if (eda.pcb_Document && eda.pcb_Document.save) {{
    await eda.pcb_Document.save();
}}

// 3. Count remaining nets and pins
const remainingNets = await eda.pcb_Net.getAllNetName();
const remainingPads = await eda.pcb_PrimitivePad.getAll();
const remainingComps = await eda.pcb_PrimitiveComponent.getAll();

return {{
    remappedCount: remappedPads.length,
    deletedCount: toDeleteIds.length,
    deletedOk,
    remainingNetsCount: remainingNets.length,
    remainingPadsCount: remainingPads.length,
    remainingCompsCount: remainingComps.length,
    netsList: remainingNets
}};
'''

res = execute(code, timeout=60)
data = res['result']
print(f"Remapped pads on buffers: {data['remappedCount']}")
print(f"Deleted resistors (R8~R23): {data['deletedCount']} (success: {data['deletedOk']})")
print(f"Remaining components: {data['remainingCompsCount']}")
print(f"Remaining pins (pads): {data['remainingPadsCount']} / 600 max (Limit: 600)")
print(f"Remaining nets: {data['remainingNetsCount']} / 100 max (Limit: 100)")
