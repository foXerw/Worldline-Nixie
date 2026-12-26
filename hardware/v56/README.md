# WL-056 A · USB-C 低压实体控制器

**首件工程版，未打样。** [下单与装配](order.md) · [固件及烧录](../../firmware/v56/) · [接线原理图](map.svg) · [面板纸样](panel.svg)

![KiCad 顶视图，未加载组件模型](board.png)

上图是底板裸板渲染，主控、插座与线束另装。单独使用底板不会显示数字。先用手机看八管网页，按下金属按钮触发跳跃。无线热点由控制器提供，无需路由器。沿用 V5.5 的 1.68 秒动画。

| 控件 | 动作 | 验收预期 |
|---|---|---|
| SW1 金属瞬时按钮 | 按一下 | 随机跳跃一次，长按不连发。启动响一下，七位依次停稳各响一下 |
| SW2 保持型拨杆 | 闭合到地 | 静音，网页显示静音。拨回恢复。拨杆不切断 USB 电源 |
| ENC1 编码器 | 转动 / 短按 | 每完整周期调整网页模拟亮度 5%，限幅 25–100%，上电 95%。按压回到保存值，默认 1.048596 |
| 手机网页 | 输入、保存、直接切换 | 保存写入主控，普通跳跃不改开机值。直接切换无滚动、无音效 |

## 板卡

[KiCad 9 PCB](WL056.kicad_pcb) · [电气连接图](map.svg) · [生成脚本](layout.py) · [Gerber 与钻孔](WL056-A.zip) · [SMT BOM](BOM.csv) · [坐标](CPL.csv) · [插件及外购件](assembly.csv)

80 × 40 mm 双层无源转接板。八个 1 kΩ 串联电阻，输入使用主控内部上拉。USB-C、稳压和无线均由 [Seeed XIAO ESP32C3](https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/) 模块提供。排母间距依据 [Seeed 官方封装](https://files.seeedstudio.com/wiki/XIAO-KiCad-Library/New_XIAO_Series_Footprints.zip) 的 C3 DIP 孔位。底板不引出供电，主控只从自身 USB-C 取电。无电池、无高压、无外部电源输入端子。

J3 从方焊盘起依次为 D6/GPIO21 TX、GND、D7/GPIO20 RX。两个信号各串 1 kΩ，预留 3.3 V UART，板上未做隔离、电平转换、ESD 专用保护或机芯供电。串联电阻不能做电平转换。J3 不装、不插线，启动期 TX 可能有日志。成品机芯须先确认低压安全边界、电平、接口、启动行为和协议，再设计转接与输出适配，禁止接 5 V 串口、RS-232、裸高压板或直接接管脚。

## 设计检查

KiCad 9.0.2 默认规则 DRC 零违规、零未连接，实际物料和结构尚未验证。电气图为 SVG，PCB 由脚本直接生成，无 KiCad 原理图同步检查。Linux 装好 KiCad 9、标准封装库并初始化库表后，在本目录使用 /usr/bin/python3 layout.py 重新生成 PCB 与 CPL，再执行 bash fab.sh。重新生成会覆盖手工布线，先保存改动。电气图由 diagram.py 单独生成，变更时同步复核。固件编译与测试见固件目录。
