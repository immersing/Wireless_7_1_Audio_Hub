import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

lines = []
vias = []

def add_line(net, layer, x1, y1, x2, y2, w=7.5):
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

# 1. Fix +3V3_DIG (6 connections):
# U2.25: (3415.51, -2636.11) -> (3405.51, -2626.11)
add_line('+3V3_DIG', 1, 3415.51, -2636.11, 3405.5089, -2626.1089, 12)

# U2.30: (3415.51, -2734.53) -> (3411.29, -2750.00)
add_line('+3V3_DIG', 1, 3415.51, -2734.53, 3411.2924, -2750.0024, 12)

# U1.39: (3925.20, -4005.12) -> (3872.44, -4005.12)
add_line('+3V3_DIG', 1, 3925.20, -4005.12, 3872.4371, -4005.1219, 15)

# U1.52: (3925.20, -3749.21) -> (3880.95, -3749.21)
add_line('+3V3_DIG', 1, 3925.20, -3749.21, 3880.9538, -3749.209, 15)

# C32.2: (3632.56, -3100.00) -> (3602.56, -3070.00)
add_line('+3V3_DIG', 1, 3632.56, -3100.00, 3602.5597, -3070.0017, 12)

# U1.84: (3627.95, -3274.80) -> C32.2: (3632.56, -3100.00)
add_line('+3V3_DIG', 1, 3627.95, -3274.80, 3627.95, -3104.61, 15)
add_line('+3V3_DIG', 1, 3627.95, -3104.61, 3632.56, -3100.00, 15)

# 2. USB_DP_PHY and USB_DM_PHY (90 ohm differential pair on Layer 16):
# D1.6: (3462.60, -2234.76) <-> U2.7: (3559.22, -2799.49)
# D1.4: (3537.40, -2234.76) <-> U2.8: (3578.90, -2799.49)

# Vias near D1:
add_via('USB_DP_PHY', 3462.60, -2260.00)
add_line('USB_DP_PHY', 1, 3462.60, -2234.76, 3462.60, -2260.00, 7.5)

add_via('USB_DM_PHY', 3537.40, -2260.00)
add_line('USB_DM_PHY', 1, 3537.40, -2234.76, 3537.40, -2260.00, 7.5)

# Vias near U2:
add_via('USB_DP_PHY', 3559.22, -2760.00)
add_line('USB_DP_PHY', 1, 3559.22, -2799.49, 3559.22, -2760.00, 7.5)

add_via('USB_DM_PHY', 3578.90, -2760.00)
add_line('USB_DM_PHY', 1, 3578.90, -2799.49, 3578.90, -2760.00, 7.5)

# L16 routing for USB differential pair (W=7.5, S=7.5 -> center spacing = 15):
add_line('USB_DP_PHY', 16, 3462.60, -2260.00, 3544.22, -2341.62, 7.5)
add_line('USB_DP_PHY', 16, 3544.22, -2341.62, 3544.22, -2745.00, 7.5)
add_line('USB_DP_PHY', 16, 3544.22, -2745.00, 3559.22, -2760.00, 7.5)

add_line('USB_DM_PHY', 16, 3537.40, -2260.00, 3559.22, -2281.82, 7.5)
add_line('USB_DM_PHY', 16, 3559.22, -2281.82, 3559.22, -2740.32, 7.5)
add_line('USB_DM_PHY', 16, 3559.22, -2740.32, 3578.90, -2760.00, 7.5)

# 3. ULPI Lines between U2 and U1:
# U2.12 (DIR): (3604.49, -2714.85) <-> U1.28: (3687.01, -4125.20)
add_via('MCU_ULPI_DIR', 3635.00, -2714.85)
add_line('MCU_ULPI_DIR', 1, 3604.49, -2714.85, 3635.00, -2714.85, 7.5)
add_via('MCU_ULPI_DIR', 3687.01, -4080.00)
add_line('MCU_ULPI_DIR', 1, 3687.01, -4080.00, 3687.01, -4125.20, 7.5)
add_line('MCU_ULPI_DIR', 16, 3635.00, -2714.85, 3655.00, -2734.85, 7.5)
add_line('MCU_ULPI_DIR', 16, 3655.00, -2734.85, 3655.00, -4047.99, 7.5)
add_line('MCU_ULPI_DIR', 16, 3655.00, -4047.99, 3687.01, -4080.00, 7.5)

# U2.13 (STP): (3604.49, -2695.16) <-> U1.26: (3647.64, -4125.20)
add_via('MCU_ULPI_STP', 3635.00, -2695.16)
add_line('MCU_ULPI_STP', 1, 3604.49, -2695.16, 3635.00, -2695.16, 7.5)
add_via('MCU_ULPI_STP', 3647.64, -4080.00)
add_line('MCU_ULPI_STP', 1, 3647.64, -4080.00, 3647.64, -4125.20, 7.5)
add_line('MCU_ULPI_STP', 16, 3635.00, -2695.16, 3640.00, -2700.16, 7.5)
add_line('MCU_ULPI_STP', 16, 3640.00, -2700.16, 3640.00, -4072.36, 7.5)
add_line('MCU_ULPI_STP', 16, 3640.00, -4072.36, 3647.64, -4080.00, 7.5)

# U2.19 (D5): (3539.53, -2610.51) <-> U1.73: (3844.49, -3274.80)
add_via('MCU_ULPI_D5', 3539.53, -2570.00)
add_line('MCU_ULPI_D5', 1, 3539.53, -2610.51, 3539.53, -2570.00, 7.5)
add_via('MCU_ULPI_D5', 3844.49, -3230.00)
add_line('MCU_ULPI_D5', 1, 3844.49, -3230.00, 3844.49, -3274.80, 7.5)
add_line('MCU_ULPI_D5', 16, 3539.53, -2570.00, 3800.00, -2570.00, 7.5)
add_line('MCU_ULPI_D5', 16, 3800.00, -2570.00, 3800.00, -3185.51, 7.5)
add_line('MCU_ULPI_D5', 16, 3800.00, -3185.51, 3844.49, -3230.00, 7.5)

# U2.20 (D4): (3519.85, -2610.51) <-> U1.70: (3925.20, -3394.88)
add_via('MCU_ULPI_D4', 3519.85, -2550.00)
add_line('MCU_ULPI_D4', 1, 3519.85, -2610.51, 3519.85, -2550.00, 7.5)
add_via('MCU_ULPI_D4', 3880.00, -3394.88)
add_line('MCU_ULPI_D4', 1, 3880.00, -3394.88, 3925.20, -3394.88, 7.5)
add_line('MCU_ULPI_D4', 16, 3519.85, -2550.00, 3820.00, -2550.00, 7.5)
add_line('MCU_ULPI_D4', 16, 3820.00, -2550.00, 3820.00, -3334.88, 7.5)
add_line('MCU_ULPI_D4', 16, 3820.00, -3334.88, 3880.00, -3394.88, 7.5)

# U2.21 (D3): (3500.16, -2610.51) <-> U1.69: (3925.20, -3414.57)
add_via('MCU_ULPI_D3', 3500.16, -2530.00)
add_line('MCU_ULPI_D3', 1, 3500.16, -2610.51, 3500.16, -2530.00, 7.5)
add_via('MCU_ULPI_D3', 3860.00, -3414.57)
add_line('MCU_ULPI_D3', 1, 3860.00, -3414.57, 3925.20, -3414.57, 7.5)
add_line('MCU_ULPI_D3', 16, 3500.16, -2530.00, 3840.00, -2530.00, 7.5)
add_line('MCU_ULPI_D3', 16, 3840.00, -2530.00, 3840.00, -3394.57, 7.5)
add_line('MCU_ULPI_D3', 16, 3840.00, -3394.57, 3860.00, -3414.57, 7.5)

# U2.22 (D2): (3480.48, -2610.51) <-> U1.47: (3925.20, -3847.64)
add_via('MCU_ULPI_D2', 3480.48, -2510.00)
add_line('MCU_ULPI_D2', 1, 3480.48, -2610.51, 3480.48, -2510.00, 7.5)
add_via('MCU_ULPI_D2', 3860.00, -3847.64)
add_line('MCU_ULPI_D2', 1, 3860.00, -3847.64, 3925.20, -3847.64, 7.5)
add_line('MCU_ULPI_D2', 16, 3480.48, -2510.00, 3860.00, -2510.00, 7.5)
add_line('MCU_ULPI_D2', 16, 3860.00, -2510.00, 3860.00, -3847.64, 7.5)

print(f"Prepared {len(lines)} lines and {len(vias)} vias for Main Board.")

code = f'''
await eda.dmt_EditorControl.openDocument('b65c4e9b915d354f');

// Create vias first:
const viasData = {json.dumps(vias)};
for (const v of viasData) {{
    await eda.pcb_PrimitiveVia.create(v.net, v.x, v.y, v.hole, v.diameter, undefined, undefined, undefined, false);
}}

// Then create lines:
const linesData = {json.dumps(lines)};
for (const l of linesData) {{
    await eda.pcb_PrimitiveLine.create(l.net, l.layer, l.sx, l.sy, l.ex, l.ey, l.w, false);
}}

await eda.pcb_Document.startCalculatingRatline();
await eda.pcb_Document.save();

return {{ lines: linesData.length, vias: viasData.length }};
'''
r = execute(code, timeout=60)['result']
print("Applied Main Board routes:", r)
