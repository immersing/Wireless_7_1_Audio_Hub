# V0.2 主板与双ESP子板拆分指南

> 2026-09-08变更：本文下方保留的是早期5V子板方案的历史步骤，不再作为当前执行指令。最新依据为`../README.md`中的“V0.2模块化方案”和“当前进度与暂停点”。用户已决定主板直接送3.3V，恢复主板两路蓝牙Buck、删除子板Buck；子板保留BT1/BT2原网络名，不执行ESP_A/B改名。基本拆分及旧供电版ERC已由用户完成，下一次从供电迁移开始。连接器已放置430452000，主板位号为CN1~CN4。新增子板缓冲方案暂停，实际添加状态未确认。旧文档中的“尚未修改”“未选连接器”等仅描述2026-09-07开始拆分前的状态。

日期：2026-09-07。状态：拆分操作依据，尚未修改原生EDA工程或运行新版ERC。

目标：1块主板、4块相同双ESP子板，短卡扣线束传输5V和3.3V逻辑信号；各ESP通过独立同轴线接金属边框天线。射频不经过普通线束。

## 1. 建立两个独立板子

1. 在嘉立创EDA内将旧单板工程导出为完整备份，保留原工程。
2. 在工作副本中建立独立板子`MAINBOARD_V0_2`和`DUAL_ESP_V0_2`，各自拥有原理图和PCB；不要将两者作为同一板子的普通页面后一起转PCB。
3. 先将旧页面复制到目标板，确认器件、封装、网络标签及属性完整，再删除工作副本中的冗余电路。旧备份始终保留。
4. 子板仅绘制A/B两个通道，生产四份同样PCB；不复制成四种不同子板工程。位号可在各自板子内重新编号，本指南旧位号仅用于查找来源。

## 2. 电路归属

| 旧页/器件 | 主板处理 | 子板处理 |
|---|---|---|
| 01_POWER 输入保护、5V总储能 | 保留；增加四路5V接口，复核配电和故障保护 | 接口旁预留本地输入去耦/测试点 |
| U16 数字3.3V Buck | 完整保留 | 不复制 |
| U17/U18 蓝牙Buck | 子板副本确认后移除两组及只属于它们的外围 | 复制其中一组完整TPS62132电路，改为`+5V_MOD`输入、`+3V3_MOD`输出 |
| 四颗220uF蓝牙储能 | 移除 | 每块子板一颗，位于本地3.3V、两只ESP附近 |
| 02_USB_C_ESD | 保留 | 无 |
| 03_USB3300_ULPI | 保留 | 无 |
| 04_STM32H743_CORE | 保留，CubeMX引脚不变 | 无 |
| 05_CLOCK_FLASH_DEBUG | 保留；未分配音频时钟/Flash仍不新增 | 无 |
| 06_SPI_FANOUT 缓冲及SCK/MOSI 33R | 保留，八个分支送四个连接器 | 不重复添加同一源端电阻 |
| 06_SPI_FANOUT CS上拉 | 移除旧八颗 | 每路10k接对应磁珠后本地3.3V |
| 06_SPI_FANOUT MISO 33R | 移除旧八颗，返回线在主板汇合到MCU_SPI_MISO | 每路33R放ESP输出侧，默认DNP |
| 07_BT1_BT2 | 子板复制检查后移除 | 复制完整两路ESP、磁珠、电容、按键等 |
| 08/09/10 其他ESP页 | 子板模板确认后移除 | 不再复制，制造四块同样子板 |
| 11_ESP_UART_DEBUG | 移除 | 复制H1/H2两组，各接A/B本地信号 |

不要只复制Buck芯片：电感、输入/输出电容、使能、软启动、PG上拉、采样及接地连接均要一并检查。整机变为主板1颗加子板4颗Buck，旧BOM数量不再适用。

## 3. 子板网络改名

仅在子板作用域内改名，主板BT编号及CubeMX保持不变。

| 旧名 | 子板名 |
|---|---|
| Buck的+5V_SYS输入 | +5V_MOD |
| +3V3_BT_A（两个ESP磁珠之前） | +3V3_MOD |
| BT1_3V3 / BT2_3V3 | ESP_A_3V3 / ESP_B_3V3 |
| BT1_SCK / BT2_SCK | ESP_A_SCK / ESP_B_SCK |
| BT1_MOSI / BT2_MOSI | ESP_A_MOSI / ESP_B_MOSI |
| BT1_CS_N / BT2_CS_N | ESP_A_CS_N / ESP_B_CS_N |
| BT1_READY / BT2_READY | ESP_A_READY / ESP_B_READY |
| BT1_U0TXD / BT2_U0TXD | ESP_A_U0TXD / ESP_B_U0TXD |
| BT1_U0RXD / BT2_U0RXD | ESP_A_U0RXD / ESP_B_U0RXD |
| ESP IO19侧的BT1_MISO / BT2_MISO | ESP_A_MISO / ESP_B_MISO |

MISO必须保留两个不同网络，不能把电阻两端命成同名：

```text
ESP-A IO19 -> ESP_A_MISO -> 33R (DNP) -> ESP_A_MISO_CONN -> connector
ESP-B IO19 -> ESP_B_MISO -> 33R (DNP) -> ESP_B_MISO_CONN -> connector
```

两颗电阻装配备注：`DNP UNTIL ESP MISO TRI-STATE VERIFIED`。默认不装时没有MISO返回通路，调试固件必须考虑这一状态。33R不能代替总线高阻控制。

## 4. 板间接口逻辑约定

以下是逻辑连接表，不是已经批准的物理针序。连接器型号、触点数量、线规及针序须结合额定电流和信号回流选择后再填入原理图。

| 子板接口逻辑网络 | 方向（相对主板） | J_MOD1 | J_MOD2 | J_MOD3 | J_MOD4 |
|---|---|---|---|---|---|---|
| +5V_MOD | 输出电源 | +5V_SYS配电 | 同左 | 同左 | 同左 |
| GND | 公共参考 | GND | GND | GND | GND |
| ESP_A_SCK | 输出 | BT1_SCK | BT3_SCK | BT5_SCK | BT7_SCK |
| ESP_A_MOSI | 输出 | BT1_MOSI | BT3_MOSI | BT5_MOSI | BT7_MOSI |
| ESP_A_MISO_CONN | 输入 | BT1_MISO | BT3_MISO | BT5_MISO | BT7_MISO |
| ESP_A_CS_N | 输出 | BT1_CS_N | BT3_CS_N | BT5_CS_N | BT7_CS_N |
| ESP_A_READY | 输入 | BT1_READY | BT3_READY | BT5_READY | BT7_READY |
| ESP_B_SCK | 输出 | BT2_SCK | BT4_SCK | BT6_SCK | BT8_SCK |
| ESP_B_MOSI | 输出 | BT2_MOSI | BT4_MOSI | BT6_MOSI | BT8_MOSI |
| ESP_B_MISO_CONN | 输入 | BT2_MISO | BT4_MISO | BT6_MISO | BT8_MISO |
| ESP_B_CS_N | 输出 | BT2_CS_N | BT4_CS_N | BT6_CS_N | BT8_CS_N |
| ESP_B_READY | 输入 | BT2_READY | BT4_READY | BT6_READY | BT8_READY |

- 十根逻辑信号都为3.3V逻辑，不能因为线束送5V就将信号拉到5V。
- 主板四组MISO返回共八路，在主板汇合到`MCU_SPI_MISO`，必须确认未选中ESP为高阻。
- 物理接口需要多个地触点，并按电流配置电源触点；不能将上表十二行直接当作十二针接口。
- 明确两端插座观察方向、pin 1、线束导通表和防反插结构，不能仅凭线色或“直通线”名称判断。
- EN/BOOT和UART留在子板，UART的3.3V仅作VTref，不允许适配器反向供电。

## 5. 新版页面建议

主板：保留01至06页的相应电路，新增`07_MODULE_CONNECTORS`。

子板：`01_MODULE_POWER`、`02_ESP_A_B`、`03_MODULE_INTERFACE_DEBUG`。

先完成子板电源和双ESP模板，再接接口，最后清理主板。接口型号尚未确定时可先保留清楚标注的逻辑端口，不转PCB、不把临时符号视为最终连接器。

## 6. 检查与停止条件

- 子板仅有两只ESP、一路Buck、两组串口、两颗CS上拉和两颗MISO DNP电阻；检查所有电源、GND/EPAD、EN、BOOT和Flash相关NC。
- 主板不再带ESP及两路旧蓝牙Buck，保留四片缓冲器、十六颗SCK/MOSI源端33R，检查四个接口与BT1~BT8一一对应。
- 两块板分别跑ERC。再人工核对线束端到端连接；单板ERC不能证明线束正确。
- 检查子板未插入、3.3V未启动及掉电时的主板输入状态和反向供电路径。现有常使能74LVC125方案不能因“断电插拔”而直接视为已解决，需在接口冻结前决定输出隔离/使能及必要的电路调整。
- 复核四路输入电容同时充电的浪涌、5V压降、Buck/磁珠电流、接口和线束温升；5V/5A不是已经实测足够的结论。
- 将DNP及每板数量分别导出到新版BOM，再汇总主板x1和子板x4；不要用旧BOM下单。
- 完成上述检查后再转PCB；天线区域、金属盖板、螺丝及射频馈电结构仍需与机械设计协调，不能把对称边框八等分当作已验证的天线。
