import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
const pads = await eda.pcb_PrimitivePad.getAll();
const tracks = await eda.pcb_PrimitiveLine.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();

const ulpiNets = [
    'MCU_ULPI_DIR', 'MCU_ULPI_STP', 'MCU_ULPI_D2', 'MCU_ULPI_D3', 'MCU_ULPI_D4', 'MCU_ULPI_D5'
];

// Check if any existing tracks have these nets:
const existingUlpiTracks = (tracks || []).filter(t => ulpiNets.includes(t.net));
const existingUlpiVias = (vias || []).filter(v => ulpiNets.includes(v.net));

return {
    tracks: existingUlpiTracks.map(t => ({ net: t.net, layer: t.layer, sx: t.startX, sy: t.startY, ex: t.endX, ey: t.endY })),
    vias: existingUlpiVias.map(v => ({ net: v.net, x: v.x, y: v.y }))
};
'''
res = execute(code)['result']
print(f"Existing ULPI tracks: {len(res['tracks'])}, vias: {len(res['vias'])}")
for t in res['tracks']:
    print(f"  {t['net']}: L{t['layer']} ({t['sx']:.1f}, {t['sy']:.1f}) -> ({t['ex']:.1f}, {t['ey']:.1f})")
