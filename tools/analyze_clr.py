import json

with open('tools/clr_dump.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

for sub in d.get('list', []):
    name = sub.get('name')
    count = sub.get('count')
    print(f"\nSubcategory: {name} ({count})")
    for item in sub.get('list', []):
        ed = item.get('explanation', {}).get('errData', {})
        print(f"  {ed.get('obj1Suffix')} vs {ed.get('obj2Suffix')}, minDistance={ed.get('minDistance')}, pos={ed.get('position')}")
