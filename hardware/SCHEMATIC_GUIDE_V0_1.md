# Wireless 7.1 Audio Hub V0.1 原理图指南

## 设计边界

本板是验证板：USB UAC2、8声道48kHz/24-bit输入，8路独立Classic Bluetooth A2DP Source输出。8路同时工作的射频稳定性必须用目标音箱验证。

先在STM32CubeMX选择`STM32H743ZITx/LQFP144`，启用USB OTG HS External PHY(ULPI)、一组SPI Master、SWD和HSE。以CubeMX无冲突引脚为准回填AD，禁止凭印象分配U1引脚。

## AD页面

1. `01_POWER`
2. `02_USB_C_ESD`
3. `03_USB3300_ULPI`
4. `04_STM32H743_CORE`
5. `05_CLOCK_FLASH_DEBUG`
6. `06_SPI_FANOUT`
7. `07_BT1_BT2`
8. `08_BT3_BT4`
9. `09_BT5_BT6`
10. `10_BT7_BT8`
11. `11_ESP_UART_DEBUG`

跨页使用完全一致的Port/Net Label。

## 1. 电源

USB-C只传数据，独立5V/5A适配器供电，禁止USB VBUS回灌电脑。

```text
J2.5V -> F1 -> +5V_SYS
+5V_SYS -> TVS -> GND
+5V_SYS -> 470uF || 10uF || 100nF -> GND
+5V_SYS -> U16 TPS62132 -> +3V3_DIG  (STM32/PHY/逻辑)
+5V_SYS -> U17 TPS62132 -> +3V3_BT_A (ESP1~4)
+5V_SYS -> U18 TPS62132 -> +3V3_BT_B (ESP5~8)
```

TPS62132是本系列固定3.3V输出版本；TPS62133是固定5V版本，禁止代用。TPS62132的电感、反馈/采样和电容必须整套复制TI 3.3V/3A参考电路。每两只ESP32放220uF储能电容，每只模块放10uF+1uF+100nF。

## 2. USB-C和ESD

```text
CC1 -> 5.1k -> GND
CC2 -> 5.1k -> GND
D+  -> ESD -> USB_DP_PHY
D-  -> ESD -> USB_DM_PHY
VBUS -> 100k -> USB_VBUS_SENSE -> 100k -> GND
Shield -> 预留 0R / 1nF / 1Mohm 到GND
```

A6/B6短接为D+，A7/B7短接为D-。ESD紧靠接口；D+/D-按90ohm差分布线。VBUS只检测，不接`+5V_SYS`。

## 3. USB3300 ULPI

USB3300的电源、内部稳压去耦、RBIAS和REFCLK straps逐项复制Microchip device-mode参考电路。数字网络：

```text
DP/DM <-> USB_DP_PHY/USB_DM_PHY
D0..D7 <-> MCU_ULPI_D0..D7
CLKOUT -> MCU_ULPI_CLK
DIR -> MCU_ULPI_DIR
NXT -> MCU_ULPI_NXT
STP <- MCU_ULPI_STP
RESET <- MCU_PHY_RESET
REFCLK <- 24MHz oscillator
RBIAS -> 12.0k 1% -> GND
```

ULPI为60MHz总线，PHY紧靠STM32，走线短、同层、有连续地参考，不留长测试支路。STP方向为MCU到PHY；DIR/NXT/CLK为PHY到MCU。

USB3300的RESET为高电平有效，不是RESET_N。`MCU_PHY_RESET`上电初始保持低电平；固件需要复位PHY时输出高脉冲。使用内部1.8V稳压器时，pin 15/26的数字`VDD1.8`相连，但pin 29的`VDDA1.8`必须保持独立，不得将两路1.8V短接。

## 4. STM32H743最小系统

```text
所有VDD -> +3V3_DIG；所有VSS -> GND
VDDA -> 磁珠 -> +3V3_DIG；VDDA旁1uF+100nF
VSSA -> GND
VBAT -> +3V3_DIG并100nF（不用电池）
VCAP1 -> 2.2uF low-ESR -> GND
VCAP2 -> 2.2uF low-ESR -> GND
NRST -> 10k -> 3V3；NRST -> 100nF -> GND；按键拉低
BOOT0 -> 100k -> GND；维修按键拉到3V3
SWDIO/SWCLK/NRST/VTref/GND -> Cortex 10-pin
```

`VCAP1/2`绝不能接3.3V。每个VDD/VSS对旁放100nF，电容必须靠对应引脚。

25MHz晶振接OSC_IN/OSC_OUT，负载电容按晶振CL和板级寄生计算。24.576MHz有源时钟接CubeMX确认可用的定时器/SAI时钟输入，源端串22~33R。

ULPI所有引脚以CubeMX生成表连接，不得交换D0~D7。可选QSPI Flash如果和ULPI冲突，V0.1先DNP。

## 5. 共享SPI扇出

```text
MCU_SPI_SCK -> 74LVC125独立输出x8 -> 各33R -> BT1_SCK...BT8_SCK
MCU_SPI_MOSI -> 74LVC125独立输出x8 -> 各33R -> BT1_MOSI...BT8_MOSI
BT1_MISO...BT8_MISO -> 各33R -> 公共MCU_SPI_MISO
MCU GPIO x8 -> BT1_CS_N...BT8_CS_N；每根CS用10k上拉
BT1_READY...BT8_READY -> MCU GPIO x8
```

74LVC125供电3.3V，每片旁100nF，`/OE`接GND。每个分支必须有独立buffer输出。初次用5MHz，逐步测试10/20MHz。`BT1_CS_N`~`BT4_CS_N`的10k上拉到`+3V3_BT_A`，`BT5_CS_N`~`BT8_CS_N`的10k上拉到`+3V3_BT_B`，不得统一上拉到`+3V3_DIG`。

只有当前CS有效的ESP可以驱动MISO。`BT1_MISO`~`BT8_MISO`到`MCU_SPI_MISO`的33R电阻首版应默认DNP，标注`DNP UNTIL ESP MISO TRI-STATE VERIFIED`；确认ESP固件在未选中时MISO为高阻后再实装。

## 6. 单个ESP32模板

以BT1为例，其余复制并改网络名：

```text
3V3 -> +3V3_BT_A经磁珠；所有GND/EPAD -> GND
EN -> 10k -> 3V3；EN -> 1uF -> GND；Reset按键拉低
GPIO0 -> 10k -> 3V3；Boot按键拉低
GPIO18 <- BT1_SCK
GPIO23 <- BT1_MOSI
GPIO19 -> BT1_MISO
GPIO5 <- BT1_CS_N
GPIO21 -> BT1_READY
U0TXD/U0RXD -> 对应独立1x4 UART调试接口
```

GPIO5属于启动相关引脚，CS必须上拉，STM32复位期间不得拉低。GPIO6~11连接模块内部Flash，不可使用；GPIO34~39仅输入。BT1~4用`+3V3_BT_A`，BT5~8用`+3V3_BT_B`。

## 7. ESP串口调试接口

8个ESP使用独立1x4串口调试接口，不得将多个ESP的TXD或RXD并联。

```text
H1..H8 pin1 -> GND
H1..H8 pin2 -> BTx_U0TXD  (connect to USB-UART RX)
H1..H8 pin3 -> BTx_U0RXD  (connect to USB-UART TX)
H1..H8 pin4 -> BTx_3V3    (VTref only)
```

串口接口上的`BTx_3V3`仅作为USB-UART电平参考，不得由USB-UART适配器反向给ESP32供电。下载时使用对应ESP页面上的BOOT和EN按键进入下载模式。

## 8. PCB和天线

采用四层板：L1器件/信号、L2完整GND、L3电源/慢信号、L4信号/GND。使用ESP32-WROOM-32UE外置天线版本，不再设计RF微带。八根天线分布在机壳四周，远离USB、ULPI、Buck电感和高速时钟。

## 9. AD实际操作顺序

1. 从官方CAD或嘉立创库导入符号/封装，逐个核对pin number。
2. 先画电源、STM32最小系统和SWD并运行ERC。
3. CubeMX锁定ULPI/SPI引脚后再画USB3300。
4. 画一个ESP32模板，ERC通过后复制8份。
5. 加buffer、CS、READY和测试点。
6. 更新PCB前人工核对U1/U2/U3~U10的每一个电源脚。

## 10. 首次上电

1. 只焊电源，确认三组3.3V及纹波。
2. 焊STM32/SWD，完成LED和RAM测试。
3. 焊USB3300，先枚举简单USB device，再做UAC2。
4. 只焊一只ESP32，低速SPI传固定波形并建立A2DP。
5. 依次增加到2、4、8只，记录电流、丢包和断连。

在确认目标音箱型号、SBC Mono兼容性、机壳和天线布局前，这份资料适合验证板，不适合直接量产。
