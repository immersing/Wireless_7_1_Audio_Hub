import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute

# 23 Symmetrical components for the Sub Board
sub_layout = {
    # 14-pin mating connector (center bottom)
    "J_SUB1": {"x": 3500.0, "y": -3820.0, "rot": 0, "layer": 1},
    
    # Dual ESP32 modules (Antennas facing outward)
    "U3": {"x": 2860.0, "y": -3420.0, "rot": 270, "layer": 1},
    "U4": {"x": 4140.0, "y": -3420.0, "rot": 90, "layer": 1},
    
    # Power inductors
    "L5": {"x": 3280.0, "y": -3700.0, "rot": 0, "layer": 1},
    "L6": {"x": 3720.0, "y": -3700.0, "rot": 0, "layer": 1},
    
    # Power decoupling capacitors
    "C56": {"x": 3350.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C60": {"x": 3650.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C57": {"x": 3270.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C61": {"x": 3730.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C58": {"x": 3190.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C62": {"x": 3810.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C59": {"x": 3110.0, "y": -3620.0, "rot": 90, "layer": 1},
    "C63": {"x": 3890.0, "y": -3620.0, "rot": 90, "layer": 1},
    
    # Pull-up resistors
    "R40": {"x": 3050.0, "y": -3720.0, "rot": 0, "layer": 1},
    "R42": {"x": 3950.0, "y": -3720.0, "rot": 0, "layer": 1},
    "R41": {"x": 2980.0, "y": -3720.0, "rot": 0, "layer": 1},
    "R43": {"x": 4020.0, "y": -3720.0, "rot": 0, "layer": 1},
    
    # Reset & Boot buttons
    "SW1": {"x": 2800.0, "y": -3120.0, "rot": 0, "layer": 1},
    "SW3": {"x": 4200.0, "y": -3120.0, "rot": 0, "layer": 1},
    "SW2": {"x": 2550.0, "y": -3120.0, "rot": 0, "layer": 1},
    "SW4": {"x": 4450.0, "y": -3120.0, "rot": 0, "layer": 1},
    
    # UART Headers
    "H1": {"x": 2350.0, "y": -3500.0, "rot": 90, "layer": 1},
    "H2": {"x": 4650.0, "y": -3500.0, "rot": 90, "layer": 1}
}

with open('tools/sub_symmetric_layout.json', 'w') as f:
    json.dump(sub_layout, f, indent=2)
print("Saved 23-component sub-board layout to tools/sub_symmetric_layout.json")

def draw_sub_board_outline_and_place():
    # 65mm x 25mm outline centered at (3500, -3500)
    # X: [2220, 4780], Y: [-3992, -3008]
    draw_code = '''
    const x1 = 2220, x2 = 4780;
    const y1 = -3008, y2 = -3992;
    const poly = eda.pcb_MathPolygon.createPolygon([
        x1, y1,
        'L', x2, y1,
        'L', x2, y2,
        'L', x1, y2,
        'L', x1, y1
    ]);
    const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 10, true);
    await eda.pcb_Document.zoomToBoardOutline();
    return pl ? pl.getState_PrimitiveId() : null;
    '''
    return execute(draw_code)

if __name__ == "__main__":
    print("Sub-board symmetric layout ready!")
