import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

code = '''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const tracks = await eda.pcb_PrimitiveLine.getAll();
const copperTracks = (tracks || []).filter(l => [1, 2, 15, 16].includes(l.layer));

const s1Tracks = {};
for (const t of copperTracks) {
    if (t.net && (t.net.startsWith('S1_') || t.net.startsWith('BT1_') || t.net.startsWith('BT2_'))) {
        s1Tracks[t.net] = (s1Tracks[t.net] || 0) + 1;
    }
}
return s1Tracks;
'''
r = execute(code)['result']
print("Sub 1 track count by net:")
for n, c in sorted(r.items()):
    print(f"  {n:15s}: {c} segments")
