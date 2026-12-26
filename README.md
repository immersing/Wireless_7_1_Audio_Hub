# Wireless 7.1 Audio Hub

## 给下次接手这个工程的 Codex（2026-10-14 最新更新）

请先完整阅读本文件，然后阅读：

1. `hardware/SCHEMATIC_GUIDE_V0_1.md`
2. `hardware/BOM_V0_1.csv`
3. `hardware/SCHEMATIC_SPLIT_V0_2.md`

### 当前最新工程架构与实施基线（2026-10-14）
1. **独立双板工程完成**：系统已正式划分为 **主板 (`MAIN_BOARD` / `PCB4`)** 与 **子板 (`SUB_BOARD` / `PCB3`)** 两块独立 PCB，均为 4 层板叠层。
2. **连接器定型为 7-Pin 双插排**：原 20-Pin / 14-Pin 连接座已升级为通用 **2.54mm 单排 7-Pin 双插排（每子板 2 组，共 14-Pin）**：
   - 子板插头：`U1` (BT1) 与 `U2` (BT2)，间距 $225.0\text{ mil}$ ($5.715\text{ mm}$)，中心对称。
   - 主板插座：正南 (`Uo1, Uo2`)、正东 (`Uo3, Uo4`)、正西 (`Uo5, Uo6`)、正北 (`Uo7, Uo8`)，中心距 MCU 严格为 $R = 1500.0\text{ mil}$ ($38.1\text{ mm}$)，四向 4-Fold 完全旋转对称。
3. **零干涉与严格中心对称布局**：
   - 主板 100mm × 100mm，120 个元器件、576 个焊盘全部通过 DRC 校验，**0 冲突 / 0 干涉**。
   - 子板 85mm × 40mm，24 个元器件，两路 ESP32 及其外围阻容以 $(3447.5, -3375.0)$ 为中心严格 $180^\circ$ 点对称。
4. **配额超限已优化解决**：
   - 精简了 74LVC125 缓冲芯片至插排之间的 16 颗短距离（16.5mm）串联电阻，由缓冲器直驱外圈插排；
   - 网络数降至 **95 / 100**（符合免费额度）；
   - 引脚数降至 **576 / 600**（符合免费额度）；
   - 云端自动布线限制已解除，并已导出 `PCB4_MainBoard.dsn` 备用 FreeRouting 离线布线。

## 项目目标

设计一台通过USB连接电脑的7.1无线声卡。电脑将它识别为标准USB多声道声卡并输出8声道PCM；设备把8个声道分别发送给8只同品牌、独立的单声道Bluetooth Classic音箱，从而构成室内7.1环绕声系统。

```text
PC / USB 7.1 PCM
        |
STM32H743 + USB3300
        |
8-channel split / buffer / delay correction
        |
shared SPI with independent CS/READY
        |
4 identical dual-ESP32 boards via short locking cable assemblies
        |
ESP32 x8, each running one A2DP Source
        |
8 mono Bluetooth speakers
```

## 已经确定的产品定义

- 输入接口：USB-C，USB Audio Class 2.0。
- USB音频格式：8声道、48kHz、24-bit PCM；后续可增加16-bit兼容模式。
- USB必须使用High-Speed，不能只用Full-Speed承载8声道24-bit音频。
- USB音频主控：`STM32H743ZIT6`。
- USB High-Speed PHY：`USB3300-EZK`，ULPI接口。
- 蓝牙发射端：8个`ESP32-WROOM-32UE`，每个只连接一只音箱。
- 蓝牙协议：Bluetooth Classic A2DP Source，第一版优先使用SBC。
- 天线：8个ESP各自通过同轴馈线连接金属边框天线，机壳周边每边两个对称天线区域；不做天线合路或RF开关复用。边框射频结构尚未设计验证。
- 音箱：同品牌的独立单声道蓝牙音箱。
- 供电：USB-C只传数据；整机使用独立5V/5A电源。
- 板间供电：主板产生蓝牙3.3V，通过短线束给子板供电；不再向子板送5V，不保留子板Buck。
- PCB：至少四层板。
- 结构：1块主板加4块相同的双ESP子板，通过带卡扣的短线束连接，按断电插拔设计。
- 机壳：参考M2 Mac mini体量，外形暂按约197 x 197 x 36mm规划；壁厚、圆角、孔位和最终尺寸未冻结。
- 第一版采用共享SPI总线，8个独立CS和READY信号。
- SPI的CLK/MOSI使用74LVC125做独立分支缓冲，初始调试频率5MHz，再逐步提高至10/20MHz。

## 7.1声道分配

| ESP32 | 声道 | 位置 |
|---|---|---|
| ESP1 | FL | 前左 |
| ESP2 | FR | 前右 |
| ESP3 | FC | 中置 |
| ESP4 | LFE | 低音 |
| ESP5 | BL | 后左 |
| ESP6 | BR | 后右 |
| ESP7 | SL | 侧左 |
| ESP8 | SR | 侧右 |

每个ESP从STM32接收一路单声道PCM。如果目标音箱不接受SBC Mono，ESP将该单声道复制成相同的L/R双声道，再进行SBC编码和A2DP发送。

## V0.2模块化方案（2026-09-08更新）

用户已确认双ESP子板、四块相同模块、卡扣式短线束以及整机金属边框八个对称天线区域，并最终选择主板直接送3.3V。以下为目标设计，供电部分尚待修改并验证：

- 主板保留USB-C/ESD、USB3300、STM32最小系统、时钟/SWD、SPI缓冲、5V输入保护和数字3.3V Buck。
- 每块子板放置两个ESP、两路磁珠/去耦、每两只ESP一颗220uF储能电容、EN/BOOT按键及两组串口接口；不再放Buck。
- 主板恢复两路TPS62132蓝牙Buck：`+3V3_BT_A`供CN1/CN2，`+3V3_BT_B`供CN3/CN4，每路带四只ESP；U16数字3.3V保持独立。整机目标为三颗Buck，输出不得并联，电流能力、线束压降、浪涌和5V/5A总电源能力仍需核算实测。
- 主板保留8路独立SCK/MOSI缓冲及其源端33R。每个子板接口承载两组SCK/MOSI/MISO/CS/READY，加3.3V和GND触点。
- 每路CS的10k上拉移到子板，接对应ESP磁珠后的本地3.3V。每路MISO的33R移到对应ESP输出侧，保留默认DNP及高阻验证要求。
- 用户要求子板保留`BT1_*`、`BT2_*`及`+3V3_BT_A`等原网络名，不改为`ESP_A/B_*`或`+3V3_MOD`。主板保留`BT1_*`至`BT8_*`；独立板子可用不同网络名，通过线束针脚连接，声道由插座及固件决定。
- 线束长度暂按约5~10cm估算，仅为布局假设。已在原理图放置20针Molex `430452000`，配套胶壳候选为`430252000`；封装编号方向、端子、线规、实际导通表和电流能力仍待核对。射频不经过此线束。
- 断电插拔不消除上电时序问题：子板3.3V未建立时，主板信号可能反向供电；必须复核缓冲/OE、CS和READY/MISO状态，未解决前不冻结接口。

| 主板方位 / 接口位号 | 子板BT1对应 | 子板BT2对应 | 物理坐标与旋转 |
|---|---|---|---|
| 正南向：`Uo1` (BT1) / `Uo2` (BT2) | BT1 / FL | BT2 / FR | 中心 $(3500.0, -5000.0)$，间距 225 mil |
| 正东向：`Uo3` (BT3) / `Uo4` (BT4) | BT3 / FC | BT4 / LFE | 中心 $(5000.0, -3500.0)$，间距 225 mil |
| 正西向：`Uo5` (BT5) / `Uo6` (BT6) | BT5 / BL | BT6 / BR | 中心 $(2000.0, -3500.0)$，间距 225 mil |
| 正北向：`Uo7` (BT7) / `Uo8` (BT8) | BT7 / SL | BT8 / SR | 中心 $(3500.0, -2000.0)$，间距 225 mil |

### 最新定型 7-Pin 双插排针序（双排 2.54mm 对称直插）

子板使用两组 7-Pin 插排（`U1` 与 `U2`），主板对应 4 组双 7-Pin 插座（`Uo1~Uo8`）。线序实现完全几何点对称与单通道零交叉：

| 引脚号 | 奇数插排（如 U1 / Uo1） | 偶数插排（如 U2 / Uo2） | 电气说明 |
|:---:|:---|:---|:---|
| **Pin 1** | `GND` | `GND` | 接地屏蔽 |
| **Pin 2** | `+3V3` (`+3V3_BT_A/B`) | `+3V3` (`+3V3_BT_A/B`) | 蓝牙 3.3V 独立供电轨 |
| **Pin 3** | `BT(2k-1)_SCK` | `BT(2k)_SCK` | SPI 时钟（主板 74LVC125 缓冲直驱） |
| **Pin 4** | `BT(2k-1)_MOSI` | `BT(2k)_MOSI` | SPI 主出从入（主板 74LVC125 缓冲直驱） |
| **Pin 5** | `BT(2k-1)_MISO` | `BT(2k)_MISO` | SPI 主入从出（主板经独立电阻汇总） |
| **Pin 6** | `BT(2k-1)_CS_N` | `BT(2k)_CS_N` | SPI 片选（带 10k 独立上拉） |
| **Pin 7** | `BT(2k-1)_READY` | `BT(2k)_READY` | ESP32 状态握手 / 缓冲中断反馈 |

子板两组插排朝向相反（$180^\circ$ 对转），所有 BT1 信号向西直出、所有 BT2 信号向东直出，中央零飞线交叉。

机械布局方向为中央主板、四边各一块双ESP子板。USB及电源接口需预留通向后侧的空间，必要时调整主板轮廓或子板位置。八个边框区域的对称外形不代表天线电气性能相同；区域长度也不是天线有效长度。顶底盖、螺丝不能意外桥接绝缘断缝，馈电/接地点、匹配、净空、耦合和实际辐射性能须结合整机设计验证。

尺寸参考：[Apple Mac mini (2023)规格](https://support.apple.com/en-au/111837)，197 x 197 x 35.8mm；本项目取近似值，不代表复用Apple的天线结构。

## 硬件分工

### STM32H743

- 枚举USB UAC2声卡。
- 接收8声道PCM。
- 维护公共音频采样时间轴。
- 拆分8个声道。
- 执行增益、EQ、LFE分频和每声道延迟补偿。
- 维护主环形缓冲和8路发送缓冲。
- 通过共享SPI向8个ESP发送带序号和采样位置的音频块。
- 读取每个ESP的READY/缓冲状态。

### USB3300

- 提供USB 2.0 High-Speed ULPI PHY。
- 必须按照Microchip官方device-mode典型电路连接电源、去耦、RBIAS和REFCLK straps。

### 每个ESP32

- 搜索、配对并保存一只指定音箱。
- 作为单连接A2DP Source。
- 接收一路单声道PCM并放入本地环形缓冲。
- 必要时将Mono复制为Stereo。
- SBC编码并发送。
- 向STM32报告连接状态和缓冲水位。

## 关键电气约束

- STM32的`VCAP1/VCAP2`各自只接2.2uF低ESR电容到GND，绝不能接3.3V。
- USB VBUS只用于检测，不能连接整机`+5V_SYS`，防止回灌电脑。
- STM32的ULPI引脚必须先在CubeMX中完成无冲突分配，再回填AD。
- USB3300的D0~D7不可交换；STP为MCU到PHY，DIR/NXT/CLK为PHY到MCU。
- ESP32的GPIO5作为SPI CS时必须有10k上拉，STM32复位期间不得将其拉低。
- ESP32 GPIO6~11连接模组内部Flash，不能使用。
- 8个蓝牙发射器共享2.4GHz频段；8根天线必须尽量分散并远离USB、ULPI和Buck电感。
- 8路A2DP同时稳定运行尚未验证，是本项目最大的系统风险。

## 当前工程文件

```text
Wireless_7_1_Audio_Hub/
├── README.md
├── hardware/
│   ├── BOM_V0_1.csv
│   ├── SCHEMATIC_GUIDE_V0_1.md
│   ├── SCHEMATIC_SPLIT_V0_2.md
│   └── CUBEMX/
│       └── CUBEMX.ioc
└── usb audio driver/
    └── 20260826.txt
```

- `BOM_V0_1.csv`：工程级初版BOM，主器件和外围类别已列出；不是可直接下单的最终嘉立创采购BOM。
- `SCHEMATIC_GUIDE_V0_1.md`：旧单板版分页面、主要网络连接、PCB和上电顺序。
- `SCHEMATIC_SPLIT_V0_2.md`：早期5V子板拆分历史；供电和改名指令已被本README覆盖，不能继续照旧执行。
- `CUBEMX/CUBEMX.ioc`：STM32H743ZIT6的V0.1引脚规划，已完成ULPI、SPI4、SWD、HSE、8路CS、8路READY和USB3300复位脚的无冲突分配。

> 电源器件修正：U16~U18应使用固定3.3V输出的`TPS62132RGTR`。`TPS62133`是固定5V输出版本，不得用于本板三路3.3V电源。

## CubeMX V0.1引脚分配（已确认）

CubeMX器件为`STM32H743ZITx`、`LQFP144`，HSE为25MHz。当前`.ioc`使用CubeMX 6.1.1和STM32Cube FW_H7 V1.8.0创建；后续如用新版CubeMX迁移，必须重新检查引脚和时钟配置。

| 功能 | STM32引脚 | AD网络名/用途 |
|---|---|---|
| ULPI D0~D2 | PA3, PB0, PB1 | `MCU_ULPI_D0`~`MCU_ULPI_D2` |
| ULPI D3~D7 | PB10, PB11, PB12, PB13, PB5 | `MCU_ULPI_D3`~`MCU_ULPI_D7` |
| ULPI CLK/STP/DIR/NXT | PA5, PC0, PC2, PC3 | `MCU_ULPI_CLK/STP/DIR/NXT` |
| SPI4 SCK/MISO/MOSI | PE2, PE5, PE6 | `MCU_SPI_SCK/MISO/MOSI` |
| BT1~BT8 CS | PD0~PD7 | `BT1_CS_N`~`BT8_CS_N` |
| BT1~BT8 READY | PD8~PD15 | `BT1_READY`~`BT8_READY` |
| USB3300 RESET（高有效） | PC13 | `MCU_PHY_RESET` |
| SWDIO/SWCLK | PA13, PA14 | SWD调试 |
| HSE OSC_IN/OUT | PH0, PH1 | 25MHz晶振 |

- SPI4当前为Master、2-line、8-bit，分频`/16`；按当前64MHz SPI4内核时钟计算为4.0Mbit/s，用于首版低速调试。
- `BT1_CS_N`~`BT8_CS_N`全部设为上电初始高电平；AD中仍必须为每路CS放置10k外部上拉。
- `BT1_READY`~`BT8_READY`当前为无上下拉的普通GPIO输入。
- `MCU_PHY_RESET`当前为初始低电平的GPIO输出，使USB3300在MCU启动期间不复位；USB3300的RESET为高电平有效，固件需要复位PHY时应输出高脉冲。旧名`MCU_PHY_RESET_N`极性标注错误，禁止继续使用。
- USB OTG HS已选择External PHY Device HS，ULPI DMA暂时关闭。
- 24.576MHz音频时钟的STM32输入脚仍未确定，不得在AD中随意连接。

## V0.1原理图页面（拆分来源）

原理图已改用嘉立创EDA绘制，计划分为以下页面：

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

## V0.1原理图历史进度（2026-08-31）

- 【已完成绘制/待ERC】`01_POWER`。
- 输入为独立5V/5A电源：`J2 -> F1 -> +5V_SYS`，已放置SMBJ5.0A TVS、输入去耦和保险丝前后测试点。
- U16~U18均使用`TPS62132RGTR`，分别产生`+3V3_DIG`、`+3V3_BT_A`和`+3V3_BT_B`。
- 三路Buck均使用2.2uH屏蔽电感、10uF+100nF输入去耦、3.3nF软启动、22uF输出电容和100k PG上拉。
- 已放置第二颗470uF的5V储能电容，以及四颗220uF蓝牙电源储能电容；PCB时必须按备注靠近对应ESP32组放置。
- `01_POWER`已通过人工网络检查；仍需单独确认该页ERC结果。
- 【已完成绘制/ERC无电气错误】`02_USB_C_ESD`。
- J1已选用并核对`TYPE-C-31-M-12`（嘉立创/LCSC编号`C165948`）；A6/B6合并为D+，A7/B7合并为D-，CC1/CC2各使用独立5.1k 1%下拉。
- D1使用`USBLC6-2SC6`：接口侧网络为`USB_DP_CONN/USB_DM_CONN`，PHY侧跨页网络为`USB_DP_PHY/USB_DM_PHY`，VBUS钳位参考接`USB_VBUS`。
- `USB_VBUS`仅用于检测，未连接`+5V_SYS`；已使用100k/100k分压产生`USB_VBUS_SENSE`。
- J1外壳连接到`USB_SHIELD`；到GND预留三条并联支路：0R（默认DNP）、1nF和1M。
- J1的A8/SBU1和B8/SBU2已设置非连接标志；`USB_DP_PHY`和`USB_DM_PHY`已连接到U2，原有三条警告均已消除。
- 【已完成绘制/ERC无电气错误】`03_USB3300_ULPI`。U2使用`USB3300-EZK`；四个3.3V脚分别去耦，内部数字1.8V与模拟1.8V按数据手册保持分离；RBIAS为12.0k 1%；Device模式下CPEN、ID、EXTVBUS为NC。
- USB3300参考时钟X2改用扬兴`OT2EL4C4JI-111OLP-24M`（LCSC `C5203548`），24MHz、3.3V CMOS、SMD3225-4P；输出经33R源端串联后送XI，XO为NC。
- USB3300 pin 9为高有效`RESET`，网络已命名为`MCU_PHY_RESET`；CubeMX中PC13标签同步修正，上电初始低电平。
- `03_USB3300_ULPI`原有的13条ULPI/RESET单脚网络警告已在STM32页面完成连接后消除。
- 【主体绘制完成/待最终复跑ERC】`04_STM32H743_CORE`。U1为`STM32H743ZIT6/LQFP144`；11个VDD分别使用100nF去耦并增加4.7uF本地总旁路，全部VSS接地，PDR_ON接3.3V。
- U1的pin 71/106两个VCAP各自仅接独立2.2uF低ESR电容到GND，互不相连且不接3.3V；VDDA/VREF+由`+3V3_DIG`经L4磁珠产生的`+3V3_ANA`供电并分别配置100nF+1uF，VSSA接地。
- VBAT接`+3V3_DIG`并使用100nF去耦；VDDUSB接`+3V3_DIG`并使用100nF+1uF去耦，不接USB VBUS。
- NRST使用10k上拉、100nF到GND和常开复位按键；BOOT0使用100k下拉和常开按键上拉到3.3V。
- J3使用`FTSH-105-01-L-DV-K`的标准Cortex 2x5 1.27mm SWD接口：VTref、SWDIO、SWCLK、NRST及三根GND已连接，pin 6/7/8为NC。
- U1侧已连接全部ULPI、`MCU_PHY_RESET`、SPI4、8路CS和8路READY跨页网络；HSE使用`MCU_HSE_IN/MCU_HSE_OUT`跨页网络。24.576MHz音频时钟输入脚仍未确定。
- 最近一次全工程ERC（在补齐SPI/CS/READY/HSE标签前）为致命错误0、错误0、警告5、信息2；警告主要为尚未连接的U1功能引脚和器件供应商编号标准化提示。补齐网络后的最终ERC尚需复跑，不得将后续会使用的U1引脚批量标为NC。
- 【HSE主体绘制完成/待最终复跑ERC】`05_CLOCK_FLASH_DEBUG`。Y1为25MHz、CL=8pF、SMD3225-4P无源晶体，推荐具体料号`NX3225GA-25MHZ-STD-CRG-2`（LCSC `C438901`）；两侧各使用12pF C0G/NP0负载电容，晶体另外两个外壳焊盘接GND。
- `05_CLOCK_FLASH_DEBUG`暂不放置24.576MHz音频时钟（MCU输入脚未确定）和W25Q64 QSPI Flash（CubeMX V0.1未分配，保持DNP）；SWD电路已在`04_STM32H743_CORE`完成。
- 【主体绘制完成/ERC无电气错误】`06_SPI_FANOUT`。U11~U14使用4片`74LVC125APW,118`（LCSC `C6059`），VCC接`+3V3_DIG`并各自100nF去耦，所有`/OE`接GND常使能。
- U11/U12分别把`MCU_SPI_SCK`缓冲到`BT1_SCK`~`BT8_SCK`；U13/U14分别把`MCU_SPI_MOSI`缓冲到`BT1_MOSI`~`BT8_MOSI`。每个输出分支均串33R，U13/U14早期误接成SCK的输入已修正为`MCU_SPI_MOSI`。
- `BT1_MISO`~`BT8_MISO`各自通过独立33R汇合到`MCU_SPI_MISO`。这些电阻应标注为`DNP UNTIL ESP MISO TRI-STATE VERIFIED`，必须等ESP固件确认未选中时MISO为高阻后再实装；否则MISO总线可能互相打架。
- `BT1_CS_N`~`BT8_CS_N`均使用10k上拉，供电域已复核：`BT1`~`BT4`上拉到`+3V3_BT_A`，`BT5`~`BT8`上拉到`+3V3_BT_B`，未统一上拉到`+3V3_DIG`。
- 【已完成绘制/ERC无电气错误】`07_BT1_BT2`、`08_BT3_BT4`、`09_BT5_BT6`、`10_BT7_BT8`。8个蓝牙模块均使用`ESP32-WROOM-32UE-N16`（LCSC `C701346`）；pin 17~22为模组内部Flash相关NC，GPIO6~11未引出且不得使用。
- BT1~BT4使用`+3V3_BT_A`，BT5~BT8使用`+3V3_BT_B`。每个ESP均使用独立磁珠生成本地`BTx_3V3`，并在磁珠后配置10uF+1uF+100nF本地去耦；各模块pin 1/15/38/39接GND。
- 每个ESP的EN pin 3使用10k上拉到本地`BTx_3V3`、1uF到GND、常开按键拉到GND；GPIO0 pin 25使用10k上拉到本地`BTx_3V3`、常开BOOT按键拉到GND。ESP EN不接MCU NRST。
- 每个ESP的信号连接规则一致：IO18 pin 30接`BTx_SCK`，IO23 pin 37接`BTx_MOSI`，IO19 pin 31接`BTx_MISO`，IO5 pin 29接`BTx_CS_N`，IO21 pin 33接`BTx_READY`。这些页面不重复放33R或CS上拉，相关器件属于`06_SPI_FANOUT`。
- 每个ESP的RXD0 pin 34和TXD0 pin 35已标为`BTx_U0RXD/BTx_U0TXD`，并已在`11_ESP_UART_DEBUG`中接到各自独立的串口调试接口。
- 【已完成绘制/ERC无电气错误】`11_ESP_UART_DEBUG`。H1~H8为8组独立1x4 ESP串口调试接口，pin 1为GND，pin 2为对应ESP的`BTx_U0TXD`，pin 3为`BTx_U0RXD`，pin 4为对应本地`BTx_3V3`参考电压；各路串口互不并联，调试时只连接当前目标ESP。
- `BTx_3V3`在串口接口上仅作为VTref/电平参考，不得由USB-UART适配器反向给ESP供电。ESP下载流程使用各ESP页面已经放置的EN和BOOT按键完成。
- 最近一次全工程ERC为致命错误0、错误0、警告6、信息2。剩余警告主要为U1/ESP未用脚空置、器件供应商编号标准化提示；当前不作为电气错误处理。
- 可编辑工程位于`hardware/Wireless_7_1_Audio_Hub/Wireless_7_1_Audio_Hub.eprj2`；继续重大修改前后均应另存工程压缩包备份。
- 下一步：进入原理图收尾检查，重点确认MISO 33R的DNP备注进入BOM/装配说明、未用脚NC标记是否只加在明确不用的引脚上，然后准备PCB前的网络冻结。

## 当前进度与最新里程碑（2026-10-14）

当前工程在嘉立创EDA专业版客户端中处于已就绪、可布线状态：

- **主板 (`MAIN_BOARD` / `PCB4`)**：
  - 尺寸：100mm × 100mm（4 层板，内层为 GND 与电源层）。
  - 中心对齐：主控 STM32H743VIT6 居中 $(3500.0, -3500.0)$。
  - 四向中心对称：8 个 7-Pin 插排（`Uo1~Uo8`）分列南、东、西、北，插座中心到 MCU 半径 $R = 1500.0\text{ mil}$。
  - 元件与焊盘检测：120 个器件、576 个焊盘全部通过 DRC 间距检测，**0 冲突 / 0 干涉**。
  - 免费额度超限解决：精简移除了 16 颗缓冲直驱电阻，网络数降至 **95 / 100**，引脚数降至 **576 / 600**，完全进入云端自动布线配额！
  - 等长网络组已配置：包含 `SPI_8CH_ALL` (32)、`ULPI_60M_BUS` (12)、`BT_READY_8CH` (8)、`USB_PHY_DIFF` (2)、`USB_CONN_DIFF` (2)。
  - 离线布线支持：已导出 `PCB4_MainBoard.dsn`，随时可使用 FreeRouting 进行免限制离线自动布线并导入 `.ses`。
- **子板 (`SUB_BOARD` / `PCB3`)**：
  - 尺寸：85mm × 40mm（4 层板）。
  - 中心对齐与点对称：插排 `U1` 与 `U2` 居中且间距 225 mil，双路 ESP32（`U3` / `U4`）及阻容以 $(3447.5, -3375.0)$ 为中心严格 $180^\circ$ 点对称，全板 24 个器件 0 冲突。
  - 等长网络组已配置：`SUB_SPI_ALL` (8 根 SPI 线)、`SUB_READY_PAIR` (2 根握手线)。

### 下一步推荐动作

1. **自动布线**：直接在 EasyEDA Pro 客户端点击 **「布线」 $\rightarrow$ 「自动布线」**，建议在布线设置中**取消勾选 GND 与电源网络**，仅布信号线（内层大面积铺铜）。
2. **离线布线备选**：若需使用更强大的离线布线器，可运行 FreeRouting 打开 `PCB4_MainBoard.dsn`，计算完成后导出 `.ses` 并在 EasyEDA 中导入。
3. **布线后检查**：重点核对 8 路 SPI 走线等长指标、ULPI 60MHz 等长指标与 USB 90Ω 差分对等长指标。

## V0.1开发顺序（历史参考）

1. 【已完成】在STM32CubeMX完成LQFP144的ULPI、SPI4、SWD、HSE、8路CS、8路READY和USB3300复位引脚分配；可选QSPI在V0.1中暂不分配。
2. 【主体完成/待最终ERC】电源树、STM32最小系统和SWD均已绘制；`01_POWER`仍待确认单页ERC，`04_STM32H743_CORE`仍有未用脚空置警告，不能为清警告批量标NC。
3. 【已完成】USB-C、ESD和USB3300 ULPI部分已完成绘制，PHY与STM32之间的跨页网络已全部连接。
4. 【已完成】25MHz HSE、共享SPI缓冲、8个ESP32通道页面和8路ESP串口调试接口均已绘制；全工程ERC为0致命错误、0错误。
5. 【下一步】确认MISO 33R的DNP备注进入BOM/装配说明，复核所有电源域和跨页网络名。
6. 进入PCB前冻结原理图网络名，并导出/备份工程。
7. PCB按四层板设计；优先放置USB-C/ESD/PHY/STM32，再放电源和蓝牙模块。
8. 首板先只焊电源，随后焊STM32和USB3300。
9. 只焊一个ESP32验证USB音频到单路A2DP链路。
10. 依次扩展为2、4、8路，记录电流、丢包、重连延迟和长期漂移。

## 尚未验证/待决定

- 目标音箱的具体品牌和型号。
- 音箱是否接受SBC Mono，还是必须发送Stereo/Joint Stereo。
- 8路A2DP并发在目标房间中的稳定性。
- 音箱每次重新连接后的固定延迟是否一致。
- 播放30分钟、1小时后的声道漂移量。
- 自动延迟校准使用的麦克风型号和算法。
- 约197 x 197 x 36mm机壳的最终机械尺寸、壁厚、固定方式、接口开孔和八个边框天线的实际结构。
- 板间连接器型号/针序/线规、电流能力、线束长度、上电时序及未供电子板的反向供电防护。
- 八路边框天线的匹配、效率、相互耦合及整机并发效果。
- 嘉立创实时库存、C料号和基础库/扩展库选择。
- USB UAC2固件实现和Windows 7.1声道描述符。

## 验证指标

- Windows能够识别为7.1扬声器设备。
- 连续接收8声道48kHz/24-bit PCM，无USB underrun/overrun。
- 单路、2路、4路、8路A2DP逐级稳定工作。
- 重新连接后声道映射不改变。
- 各音箱可独立设置增益和0~500ms延迟。
- 连续播放至少2小时并记录各路缓冲变化和同步漂移。

## 继续协作时的推荐提示词

下次可以直接说：

> 请先阅读`C:\Users\19835\Desktop\Wireless_7_1_Audio_Hub\README.md`以及其中列出的工程文件，然后从当前进度继续。今天要完成……
