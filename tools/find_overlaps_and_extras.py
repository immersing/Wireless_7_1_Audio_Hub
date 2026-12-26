import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

res = execute('''
const comps = await eda.pcb_PrimitiveComponent.getAll();
return comps.map(c => ({
    des: c.designator,
    id: c.primitiveId,
    x: c.x,
    y: c.y,
    footprint: c.footprint ? c.footprint.name : ''
}));
''')

main_des = set()
for i in range(1, 21): main_des.add(f'C{i}')
for i in range(1, 4): main_des.add(f'R{i}')
for i in range(1, 4): main_des.add(f'L{i}')
for i in range(1, 6): main_des.add(f'TP{i}')
main_des.update(['J2', 'F1', 'D2', 'U16', 'U17', 'U18'])
main_des.update(['J1', 'D1', 'RCC1', 'RCC2', 'RVBUS1', 'RVBUS2', 'RSH0', 'RSH1', 'CSH1'])
main_des.update(['U2', 'X2', 'CVBUS1', 'RVBUS3', 'R4', 'R5'])
for i in range(21, 30): main_des.add(f'C{i}')
main_des.update(['U1', 'J3', 'L4', 'R6', 'R7', 'SW_NRST', 'SW_BOOT'])
for i in range(30, 52): main_des.add(f'C{i}')
main_des.update(['Y1', 'CHSE1', 'CHSE2'])
main_des.update(['U11', 'U12', 'U13', 'U14', 'C52', 'C53', 'C54', 'C55'])
for i in range(8, 40): main_des.add(f'R{i}')
main_des.update(['CN1', 'CN2', 'CN3', 'CN4', 'MH1', 'MH2', 'MH3', 'MH4'])

extra = []
on_board = []
for c in res['result']:
    if c['des'] not in main_des:
        extra.append(c)
    else:
        on_board.append(c)

print(f"Total components on PCB: {len(res['result'])}")
print(f"Extra components: {len(extra)}")
for e in extra:
    print(f"  {e['des']}: ({e['x']:.1f}, {e['y']:.1f}) id={e['id']}")

# Check overlaps among on_board components (distance < 50 mil between centers)
print("\nChecking close/overlapping components (distance < 80 mil):")
close_pairs = []
for i in range(len(on_board)):
    for j in range(i + 1, len(on_board)):
        c1 = on_board[i]
        c2 = on_board[j]
        dx = c1['x'] - c2['x']
        dy = c1['y'] - c2['y']
        dist = (dx**2 + dy**2)**0.5
        if dist < 80:
            close_pairs.append((c1['des'], c2['des'], dist, c1['x'], c1['y']))

print(f"Close/overlapping pairs count: {len(close_pairs)}")
for des1, des2, dist, x, y in close_pairs[:30]:
    print(f"  {des1} and {des2}: dist={dist:.1f} mil at ({x:.1f}, {y:.1f})")
