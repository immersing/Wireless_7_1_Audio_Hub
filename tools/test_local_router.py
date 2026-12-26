import sys, os, json, math
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

with open('tools/subboards_pin_dump.json') as f:
    dump = json.load(f)

# Routing function for Sub 4:
# Components on Sub 4:
# J_SUB: J_SUB4
# L_A: L11, L_B: L12
# C_A: C80, C81, C82, C83
# C_B: C84, C85, C86, C87
# R_EN_A: R52, R_BOOT_A: R53
# R_EN_B: R54, R_BOOT_B: R55
# SW_EN_A: SW13, SW_BOOT_A: SW14
# SW_EN_B: SW15, SW_BOOT_B: SW16
# H_A: H7, H_B: H8
# ESP_A: U9, ESP_B: U10

lines = []
vias = []

def add_line(net, layer, x1, y1, x2, y2, w=10):
    lines.append({
        'net': net, 'layer': layer,
        'sx': round(x1, 4), 'sy': round(y1, 4),
        'ex': round(x2, 4), 'ey': round(y2, 4),
        'w': w
    })

def add_via(net, x, y, hole=12, dia=24):
    vias.append({
        'net': net, 'x': round(x, 4), 'y': round(y, 4),
        'hole': hole, 'diameter': dia
    })

def get_p(s, cname, pin):
    return dump[str(s)][cname][str(pin)]

# Sub 4 local nets:
# 1. S4_3V3 (W=20)
# J_SUB4.3 & 4 -> L11.1 & L12.1
j3 = get_p(4, 'J_SUB4', 3)
j4 = get_p(4, 'J_SUB4', 4)
l11_1 = get_p(4, 'L11', 1)
l12_1 = get_p(4, 'L12', 1)

add_line('S4_3V3', 1, j3['x'], j3['y'], j4['x'], j4['y'], 20)
mid_y = (j3['y'] + j4['y']) / 2.0
add_line('S4_3V3', 1, j3['x'], mid_y, l12_1['x'], mid_y, 20)
add_line('S4_3V3', 1, l12_1['x'], mid_y, l12_1['x'], l12_1['y'], 20)
add_line('S4_3V3', 1, l12_1['x'], l11_1['y'] + 30, l11_1['x'], l11_1['y'] + 30, 20)
add_line('S4_3V3', 1, l11_1['x'], l11_1['y'] + 30, l11_1['x'], l11_1['y'], 20)

# 2. BT7_3V3 (W=20)
# L11.2 -> C80.2, C81.2, C82.2, R52.1, R53.2 -> U9.2, H7.4
l11_2 = get_p(4, 'L11', 2)
c80_2 = get_p(4, 'C80', 2)
c81_2 = get_p(4, 'C81', 2)
c82_2 = get_p(4, 'C82', 2)
r52_1 = get_p(4, 'R52', 1)
r53_2 = get_p(4, 'R53', 2)
u9_2 = get_p(4, 'U9', 2)
h7_4 = get_p(4, 'H7', 4)

bus_x = l11_2['x']
add_line('BT7_3V3', 1, l11_2['x'], l11_2['y'], bus_x, c82_2['y'], 20)
add_line('BT7_3V3', 1, bus_x, c80_2['y'], c80_2['x'], c80_2['y'], 12)
add_line('BT7_3V3', 1, bus_x, c81_2['y'], c81_2['x'], c81_2['y'], 12)
add_line('BT7_3V3', 1, bus_x, c82_2['y'], c82_2['x'], c82_2['y'], 12)
add_line('BT7_3V3', 1, bus_x, r52_1['y'], r52_1['x'], r52_1['y'], 10)
add_line('BT7_3V3', 1, bus_x, r53_2['y'], r53_2['x'], r53_2['y'], 10)
add_line('BT7_3V3', 1, l11_2['x'], l11_2['y'], u9_2['x'], l11_2['y'], 20)
add_line('BT7_3V3', 1, u9_2['x'], l11_2['y'], u9_2['x'], u9_2['y'], 20)
add_line('BT7_3V3', 1, bus_x, c82_2['y'], h7_4['x'], c82_2['y'], 15)
add_line('BT7_3V3', 1, h7_4['x'], c82_2['y'], h7_4['x'], h7_4['y'], 15)

# 3. BT8_3V3 (W=20)
l12_2 = get_p(4, 'L12', 2)
c84_2 = get_p(4, 'C84', 2)
c85_2 = get_p(4, 'C85', 2)
c86_2 = get_p(4, 'C86', 2)
r54_1 = get_p(4, 'R54', 1)
r55_2 = get_p(4, 'R55', 2)
u10_2 = get_p(4, 'U10', 2)
h8_4 = get_p(4, 'H8', 4)

bus_x_b = l12_2['x']
add_line('BT8_3V3', 1, l12_2['x'], l12_2['y'], bus_x_b, c86_2['y'], 20)
add_line('BT8_3V3', 1, bus_x_b, c84_2['y'], c84_2['x'], c84_2['y'], 12)
add_line('BT8_3V3', 1, bus_x_b, c85_2['y'], c85_2['x'], c85_2['y'], 12)
add_line('BT8_3V3', 1, bus_x_b, c86_2['y'], c86_2['x'], c86_2['y'], 12)
add_line('BT8_3V3', 1, bus_x_b, r54_1['y'], r54_1['x'], r54_1['y'], 10)
add_line('BT8_3V3', 1, bus_x_b, r55_2['y'], r55_2['x'], r55_2['y'], 10)
add_line('BT8_3V3', 1, l12_2['x'], l12_2['y'], u10_2['x'], l12_2['y'], 20)
add_line('BT8_3V3', 1, u10_2['x'], l12_2['y'], u10_2['x'], u10_2['y'], 20)
add_line('BT8_3V3', 1, bus_x_b, c86_2['y'], h8_4['x'], c86_2['y'], 15)
add_line('BT8_3V3', 1, h8_4['x'], c86_2['y'], h8_4['x'], h8_4['y'], 15)

# 4. BT7_EN: U9.3, R52.2, C83.2, SW13.1
u9_3 = get_p(4, 'U9', 3)
r52_2 = get_p(4, 'R52', 2)
c83_2 = get_p(4, 'C83', 2)
sw13_1 = get_p(4, 'SW13', 1)

add_line('BT7_EN', 1, u9_3['x'], u9_3['y'], 3500.0, u9_3['y'], 10)
add_line('BT7_EN', 1, 3500.0, u9_3['y'], 3500.0, r52_2['y'], 10)
add_line('BT7_EN', 1, 3500.0, r52_2['y'], r52_2['x'], r52_2['y'], 10)
add_line('BT7_EN', 1, 3500.0, r52_2['y'], 3500.0, c83_2['y'], 10)
add_line('BT7_EN', 1, 3500.0, c83_2['y'], c83_2['x'], c83_2['y'], 10)
add_line('BT7_EN', 1, u9_3['x'], u9_3['y'], u9_3['x'], -780.0, 10)
add_line('BT7_EN', 1, u9_3['x'], -780.0, sw13_1['x'], -780.0, 10)
add_line('BT7_EN', 1, sw13_1['x'], -780.0, sw13_1['x'], sw13_1['y'], 10)

# 5. BT7_BOOT: U9.25, R53.1, SW14.1
u9_25 = get_p(4, 'U9', 25)
r53_1 = get_p(4, 'R53', 1)
sw14_1 = get_p(4, 'SW14', 1)

add_line('BT7_BOOT', 1, u9_25['x'], u9_25['y'], sw14_1['x'], u9_25['y'], 10)
add_line('BT7_BOOT', 1, sw14_1['x'], u9_25['y'], sw14_1['x'], sw14_1['y'], 10)
add_line('BT7_BOOT', 1, u9_25['x'], u9_25['y'], u9_25['x'], -1280.0, 10)
add_line('BT7_BOOT', 1, u9_25['x'], -1280.0, r53_1['x'], -1280.0, 10)
add_line('BT7_BOOT', 1, r53_1['x'], -1280.0, r53_1['x'], r53_1['y'], 10)

# 6. BT8_EN: U10.3, R54.2, C87.2, SW15.1
u10_3 = get_p(4, 'U10', 3)
r54_2 = get_p(4, 'R54', 2)
c87_2 = get_p(4, 'C87', 2)
sw15_1 = get_p(4, 'SW15', 1)

add_line('BT8_EN', 1, u10_3['x'], u10_3['y'], sw15_1['x'], u10_3['y'], 10)
add_line('BT8_EN', 1, sw15_1['x'], u10_3['y'], sw15_1['x'], sw15_1['y'], 10)
add_line('BT8_EN', 1, u10_3['x'], u10_3['y'], u10_3['x'], -780.0, 10)
add_line('BT8_EN', 1, u10_3['x'], -780.0, 3560.0, -780.0, 10)
add_line('BT8_EN', 1, 3560.0, -780.0, 3560.0, r54_2['y'], 10)
add_line('BT8_EN', 1, 3560.0, r54_2['y'], r54_2['x'], r54_2['y'], 10)
add_line('BT8_EN', 1, 3560.0, r54_2['y'], 3560.0, c87_2['y'], 10)
add_line('BT8_EN', 1, 3560.0, c87_2['y'], c87_2['x'], c87_2['y'], 10)

# 7. BT8_BOOT: U10.25, R55.1, SW16.1
u10_25 = get_p(4, 'U10', 25)
r55_1 = get_p(4, 'R55', 1)
sw16_1 = get_p(4, 'SW16', 1)

add_line('BT8_BOOT', 1, u10_25['x'], u10_25['y'], r55_1['x'], u10_25['y'], 10)
add_line('BT8_BOOT', 1, r55_1['x'], u10_25['y'], r55_1['x'], r55_1['y'], 10)
add_line('BT8_BOOT', 1, u10_25['x'], u10_25['y'], u10_25['x'], -1280.0, 10)
add_line('BT8_BOOT', 1, u10_25['x'], -1280.0, sw16_1['x'], -1280.0, 10)
add_line('BT8_BOOT', 1, sw16_1['x'], -1280.0, sw16_1['x'], sw16_1['y'], 10)

# 8. UART BT7: U9.34 -> H7.3, U9.35 -> H7.2
u9_34 = get_p(4, 'U9', 34)
u9_35 = get_p(4, 'U9', 35)
h7_3 = get_p(4, 'H7', 3)
h7_2 = get_p(4, 'H7', 2)

add_line('BT7_U0RXD', 1, u9_34['x'], u9_34['y'], h7_3['x'], u9_34['y'], 10)
add_line('BT7_U0RXD', 1, h7_3['x'], u9_34['y'], h7_3['x'], h7_3['y'], 10)
add_line('BT7_U0TXD', 1, u9_35['x'], u9_35['y'], h7_2['x'], u9_35['y'], 10)
add_line('BT7_U0TXD', 1, h7_2['x'], u9_35['y'], h7_2['x'], h7_2['y'], 10)

# 9. UART BT8: U10.34 -> H8.3, U10.35 -> H8.2
u10_34 = get_p(4, 'U10', 34)
u10_35 = get_p(4, 'U10', 35)
h8_3 = get_p(4, 'H8', 3)
h8_2 = get_p(4, 'H8', 2)

add_line('BT8_U0RXD', 1, u10_34['x'], u10_34['y'], h8_3['x'], u10_34['y'], 10)
add_line('BT8_U0RXD', 1, h8_3['x'], u10_34['y'], h8_3['x'], h8_3['y'], 10)
add_line('BT8_U0TXD', 1, u10_35['x'], u10_35['y'], h8_2['x'], u10_35['y'], 10)
add_line('BT8_U0TXD', 1, h8_2['x'], u10_35['y'], h8_2['x'], h8_2['y'], 10)

print(f"Generated {len(lines)} lines for Sub 4 local nets.")

apply_code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');
const linesData = {json.dumps(lines)};
for (const l of linesData) {{
    await eda.pcb_PrimitiveLine.create(l.net, l.layer, l.sx, l.sy, l.ex, l.ey, l.w, false);
}}
await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.save();
return linesData.length;
'''
r = execute(apply_code, timeout=60)['result']
print("Applied lines:", r)
