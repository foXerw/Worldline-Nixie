# Worldline Nixie　世界线辉光仪

**WL-001　/　No. 000001**　·　八支真正的辉光管，读作 `1.048596`。

![WL-001 八支 IN-14 的概念渲染，左起第二管只亮小数点](docs/assets/worldline.png)

*点亮效果为三维渲染。底座仅示意外观，图中省略了防触罩。实物的点位、字形和亮度待样管验证。*

这个项目的灵感来自《命运石之门》。按下按键，七个数字先滚动，再从左向右逐个停稳。第二支玻璃管里始终只亮一个小数点。显示板正面的丝印留着首台设备的编号。

> [!WARNING]
> **EVT-A 供审图和尺寸比对，尚未打样。请勿据此采购、投板或通电。** 现有无源显示上板和驱动下板功能草图，电源及防护还在设计中。未来机内有约 200 V 量级的危险直流高压，断电后仍可能储能。

## 新手从这里开始

**V6.0 八管总成评审**　[概念图与机械接口](hardware/v6/) · [原厂询价和验收](hardware/v6/factory.md) · [V5.6 接收端](firmware/v6/)。机芯待原厂定制，尚未点亮真管。

**V5.6 低压首件 C 版**　[合并生产包](hardware/v56/first/) · [采购及开孔](hardware/v56/first/review.md) · [下单教程](hardware/v56/first/order.md)。先试片，后加工正式面板。

**V5.6 USB-C 实体控制器**　[底板和接线](hardware/v56/) · [下单与装配](hardware/v56/order.md) · [XIAO ESP32C3 固件](firmware/v56/)。首件待验证，先用网页模拟八管。

**V5.5 世界线控制台**　[模拟器和 ESP32 使用教程](firmware/v55/) · [打开网页源码并下载](firmware/v55/index.html)。解压后双击 HTML 体验八管跳跃，无需接线。

**手上还没有零件？** [下载项目 ZIP](https://github.com/foXerw/Worldline-Nixie/archive/refs/heads/main.zip)，解压后用浏览器打开 `docs/practice/lab.html`。点击「世界线跳跃」，试一次自定义读数，再去练四线接法。练习页完全离线，不连接真实设备。

[![离线练习台，左边跳跃和自检，右边模拟接线](docs/practice/lab-preview.png)](docs/practice/start.md#lab)

**[低压练习路线](docs/practice/)**　用同一块 ESP32 先做四个能按键跳跃的版本。下面的练习独立于上面的辉光管电路。第一晚只需开发板、数据线、预焊小屏和四根线。

| 版本 | 动手内容 | 看这里 |
|---|---|---|
| 00 | 只接 USB，上传程序，按一次 BOOT | [开发板与串口](docs/practice/start.md#usb) |
| 01 | 接四根线，让 OLED 显示 1.048596 | [第一单和接线图](docs/practice/start.md) |
| 02 | 用一位红色数码管显示末位，先插后焊 | [引脚表和自检](docs/practice/digit.md#one) |
| 03 | 从右向左扩到八位，给第二位单独留点 | [接线](docs/practice/digit.md#eight) · [桌面版 PCB 和外壳](hardware/v3/) |

[同一份 Arduino 练习程序](firmware/WorldlineTrainer/)支持这四版。已通过经典 ESP32 目标编译，以及无屏串口版的 QEMU 启动和交互测试。开发板按键、实物小屏和数码管仍待台架验证。[查看验证条件](firmware/README.md#esp32)。练习版不接高压部件。

**第一次打板**　[02 单位数码管练习板 · 打板文件、采购清单和焊接手册](hardware/v2/)。仅限 3.3 V，首版尚未实测。建议先通过面包板自检。

**八位桌面版**　[WL-03 制作手册](hardware/v3/)　·　[材料清单](hardware/v3/BOM.csv)　·　[原尺寸纸样](hardware/v3/fit.pdf)。3.3 V 样板，尚未实测。

[![WL-03 桌面版装配示意，透明上盖与跳跃键，省略外置主控和导线](hardware/v3/desktop.png)](hardware/v3/)

**V3.5 嘉立创半成品版**　[独立工程与文件下载](hardware/v3.5/)　·　[下单图解](hardware/v3.5/order.md)　·　[焊接和分步验收](hardware/v3.5/assembly.md)。工厂贴 62 件，自己焊 219 点。保留原 V3 全手焊版，两个版本任选一个。
**V5.0 Lite 单管成品路线**　[低压点亮选型](hardware/v5/lite/) · [原厂与嘉立创询价、验收](hardware/v5/lite/factory.md)。无需自制高压板，整机封闭性待确认。

**V5.0 单管辉光评审版**　[J 版主动断线检查](hardware/v5/j/) · [欧姆龙交接](hardware/v5/j/omron.md) · [后舱](hardware/v5/rear/) · [代工询价和装配](hardware/v5/j/factory.md) · [早期单管板](hardware/v5/)。高压测试需专业防护，暂缓投板。

## WL-001 辉光管版资料

**不用接电也能练**　[单管实验台与开关选型研究](hardware/driver/study/)。下载离线页面，比较数字管和小数点的电流余量。

**V4 工程验证**　[真管驱动、隔离和保护评审稿](hardware/v4/architecture.md)　·　[71 路低压测试板和焊接手册](hardware/v4/)　·　[阴极编号表](hardware/v4/channels.csv)。测试板独立使用，严禁接入真管上板。

| 想看什么 | 对应资料 |
|---|---|
| 把八支管子摆到桌上有多大 | [A4 原尺寸纸样](docs/fit-check.pdf)　横向 100% 打印，先量底部 100 mm 标尺 |
| 为什么选 IN-14，八支要多少钱 | [管型、原厂手册与材料预算](docs/selection.md) |
| 每只管子怎样接线 | [单页原理图 PDF](docs/WL-001-D.pdf)　·　[整机分工与验证次序](docs/design.md) |
| 真管下板和整机如何对接 | [驱动下板 P0、限流评估与装配分层图](hardware/driver/)　·　[整机空间模型 STEP](hardware/driver/stack.step) |
| 集成驱动能否减少焊接 | [HV5530 等器件比较、封装冲突与 96 位模拟](hardware/driver/integrated/) |
| 专用驱动与嘉立创代贴 | [P3 传统译码、单管模块与 V3 部分代贴评估](hardware/driver/modules/) · [询单草稿](hardware/driver/modules/inquiry.md) |
| 近看 PCB 和玻璃外形 | [正反面图解与 KiCad 9 工程](hardware/display/)　·　[装配模型 STEP](docs/WL-001-D.step) |
| 没有实物，想先看数字跳动 | [电脑终端演示和显示逻辑](firmware/) |
| 第一次动手焊接 | [手册草案 01 · 方向、纸样与断电检查](docs/assembly.md) |

## 辉光管显示上板

![显示上板元件面，方焊盘为各组阳极接口](docs/assets/carrier.png)

上板宽 236 mm、深 52 mm，八管中心距 28 mm。V1 显示整数，V2 只引出阳极和一枚小数点阴极，V3 至 V8 显示六位小数。这样在软件写错时，第二管也没有点亮数字的电路通路。

| 验证项目 | 当前结果 |
|---|---|
| 上板原理图和布线 | KiCad 9.0.2 的 ERC、DRC、未连线与原理图一致性检查均为零项问题 |
| 电极对应关系 | [网表与几何测试](tests/check_display.py)核对 79 条连接、25 个空脚和 104 个管脚孔 |
| 桌面显示逻辑 | [C++ 测试](tests/display.cpp)覆盖数字映射、点位、时钟、跳跃和无效输入 |
| 实物装配与电气安全 | 尚未验证。两份资料的引脚圆差 0.5 mm，须用样管确认 |

接下来先确认管脚、点位和板间连接，再用低压假负载验证驱动逻辑。单管电气验证、保护与绝缘审查、八管整机实测通过后，才会发布下单文件与完整焊接手册。

*El Psy Kongroo.*
