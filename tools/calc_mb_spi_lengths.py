import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const tracks = await eda.pcb_PrimitiveLine.getAll();
const copperTracks = (tracks || []).filter(l => [1, 2, 15, 16].includes(l.layer));

const netLens = {};
for (const t of copperTracks) {
    if (!t.net) continue;
    const len = Math.hypot(t.endX - t.startX, t.endY - t.startY);
    netLens[t.net] = (netLens[t.net] || 0) + len;
}

const groups = {
    'MB1 (South)': ['BT1_SCK', 'BT1_MOSI', 'BT1_MISO', 'BT1_CS_N', 'BT1_READY', 'BT2_SCK', 'BT2_MOSI', 'BT2_MISO', 'BT2_CS_N', 'BT2_READY'],
    'MB2 (East)':  ['BT3_SCK', 'BT3_MOSI', 'BT3_MISO', 'BT3_CS_N', 'BT3_READY', 'BT4_SCK', 'BT4_MOSI', 'BT4_MISO', 'BT4_CS_N', 'BT4_READY'],
    'MB3 (West)':  ['BT5_SCK', 'BT5_MOSI', 'BT5_MISO', 'BT5_CS_N', 'BT5_READY', 'BT6_SCK', 'BT6_MOSI', 'BT6_MISO', 'BT6_CS_N', 'BT6_READY'],
    'MB4 (North)': ['BT7_SCK', 'BT7_MOSI', 'BT7_MISO', 'BT7_CS_N', 'BT7_READY', 'BT8_SCK', 'BT8_MOSI', 'BT8_MISO', 'BT8_CS_N', 'BT8_READY'],
};

const res = {};
for (const [gname, nlist] of Object.entries(groups)) {
    res[gname] = {};
    for (const n of nlist) {
        res[gname][n] = Math.round(netLens[n] || 0);
    }
}
return res;
'''
r = execute(code)['result']
print("=== MAIN BOARD SPI TRACE LENGTHS (TO 4 HEADERS) ===")
for g, nmap in r.items():
    avg = sum(nmap.values()) / max(1, len(nmap))
    print(f"\n{g} - Avg length = {avg:.1f} mil ({avg*0.0254:.1f} mm):")
    for n, l in nmap.items():
        print(f"  {n:15s}: {l:5d} mil")
