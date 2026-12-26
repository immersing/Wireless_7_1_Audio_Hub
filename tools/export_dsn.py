import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

PCB4_TAB = '027b6b7444b161e0@316766c5e24233bc212b65d9f65658ce3f01617b8959f6ff0e224444fb41c43c'

code = f'''
await eda.dmt_EditorControl.activateDocument('{PCB4_TAB}');
const dsn = await eda.pcb_ManufactureData.getDsnFile('PCB4_MainBoard.dsn');
if (dsn) {{
    const text = await dsn.text();
    return {{ success: true, text }};
}}
return {{ success: false }};
'''

res = execute(code, timeout=60)
if res.get('result', {}).get('success'):
    content = res['result']['text']
    out_path = os.path.join(os.getcwd(), 'PCB4_MainBoard.dsn')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Successfully exported DSN to: {out_path} ({len(content)} bytes)")
else:
    print("Failed to export DSN")
