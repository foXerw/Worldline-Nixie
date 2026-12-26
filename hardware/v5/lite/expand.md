# V5.0 Lite · 一支 IN-14 如何扩到八支

**采购结论**　目前核对的产品中，没有一款能凭公开资料同时确认低压输入、独立控制、完整封装和八位扩展。预算先留给一台可复用的工程样机。若厂家只支持预设 1，归入[单管体验版](README.md)，不采购八台。

## 哪项条件卡住了选型

| 候选与一手依据 | 已有能力 | 采购缺口 |
|---|---|---|
| [TRCorp IN-14](https://www.tindie.com/products/trcorp/in-14-single-digit-nixie-clock/) | 12 V、单管、有组装选项 | [照片](https://img.tindie.com/images/resize/eqId6jWBUdQDpR8MF-r3pp5-Ln4=/p/1200x1200/smart/i/872231/products/2023-03-26T07:09:30.466Z-s-l1600.jpg)可见敞开侧面。未见逐位命令、点独亮、同步接口说明。可问原厂能否定制 |
| [exixe-14 协议和供电](https://github.com/dekuNukem/exixe/blob/master/technical_details.md) | IN-14、SPI、亮度可归零、左右点可控 | 另需约 180 V，不能直接作为用户接插的单元。协议中 EN=0 表示保持原值，清除旧数字必须显式更新。点独亮仍需实测 |
| [EasyNixie 商品](https://www.tindie.com/products/allexok/easynixie/)及[作者说明](https://hackaday.io/project/192446-easynixie) | 3.3/5 V、板载升压、级联 | 支持清单未列 IN-14。[库中 comma 参数](https://github.com/allexoK/EasyNixie/blob/b2d6295237e6445d184c89ebaf9476cf8714f865/EasyNixie.h#L47-L56)指 IN-12B，不能推定适配 IN-14。裸板无完整防护 |
| [minori24 模块底板](https://github.com/minori24/Nixie_Module_BaseBoard/tree/14a533f60e84ac034706a5faa09cccd7bc9b8bcc) | 有 IN-14 模块组合参考 | PowerSupply.sch 及主图存在 +HV 分配，不能当作低压独立封装成品 |
| [Omnixie 管组件](https://omnixie.com/products/nixie-tube-module-for-omnixie-clocks) | 已装管的配套件 | 未见独立低压供电和通用寻址协议证明 |

## 给原厂的样机要求

优先询价一套预设好的低压主控和一支封闭模块，未来同一主控最多接八支。主控开机自动播放，日常只接一个配套隔离适配器。厂家负责内部升压及防护，模块间只允许经过安全验证的低压电源与数据连接。若只能交付整体封闭八管机，单列报价并注明单管样机不能复用。

- 请提供型号、硬件和固件版本、六面与接口照片、外形尺寸、最小并排中心距、散热间隙及固定方式。交付装管成品，管脚、底部和端口不可触及危险电压，提供防碰、绝缘、异常温升、过流及断电残压处理依据。
- 请给出低压接口规格、信号电平、地址或链序、最大节点数、命令样例、上电默认值及通信中断行为。要求独立显示 0–9、全灭、仅点。说明点在正面哪侧，提供近照。禁止用 RGB 或另加 LED 代替管内点。
- 八位应能预装一帧再统一生效，或演示等效同步效果。请给出完整帧刷新率及首末位更新时间差。出厂预配地址，断电后保持，不要求用户开盖拨码。
- 分别给出单管及八管同时冷启动的峰值电流与持续时间、连续最大输入电流、主控功耗、末端最低电压、并排温升及适配器选型依据。由整机方验证线束和分支保护，不按单管平均电流直接乘八选电源。

### 可附在[原厂询价单](factory.md)后的英文补充，替代原 B 段

> Can you supply a fully enclosed, prewired IN-14 node with a preset controller, expandable from one to eight nodes using only touch-safe low-voltage connections? Please quote one sample, a two-node trial and an eight-node complete unit separately. The first node should be reusable. Please provide the command reference, address retention, power and thermal limits, enclosure safety evidence and a continuous video running the attached CSV. Each position must support digits 0–9, blank and a real tube decimal point alone with all numeral cathodes off. Please show the dot side from the front and demonstrate synchronized updates. The finished unit must run offline from one supplied adapter without user programming.
>
> CSV columns P1–P8 run left to right. OFF means blank, DOT means decimal only, NA means absent. Each row is a complete target frame. Hold it for the stated seconds. These are visual test cases, not electrical commands.

## 让厂家演示后再扩容

下载 [逐帧验收表](frames.csv)。这是视觉验收用例，不能直接刷进控制器。以下测试由厂家在封闭整机上执行并录制，用户按[收货检查](factory.md)复核。

1. 单管按表走完全部数字，特别看 9 → 点 → 全灭 → 1。暗处确认无数字残影。断电重启后无须联网即显示 1。
2. 两管用同一主控，让第二管保持点，第一管变数字，再交换职责。确认旧状态清除、左右顺序正确。断电重启复核地址。请厂家另演示失联后行为与文档一致。
3. 八管从正面拍摄，先逐位单亮核对顺序，再循环切换最后两帧。第二支玻璃管只亮管内点，第三支的 0 必须保留。用慢动作视频检查串位，另请厂家提供同步时差测量。维护轮显须能回到原帧。

## 嘉立创整机组装询价补充

[国内官网](https://www.jlc.com/)列有 OEM、元件代采、SMT 组装和包装。[国际站](https://jlcpcb.com/pcb-assembly)列有客供元件，[能力页](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)确认插件与混装。国内 SMT 子站此次访问超时，未核实国内单台整机来料条款。客供元件服务不能证明接受含玻璃管和内部高压的整机。

> 请分别评估一台单管样机、一台双管样机、一台八管整机。客供已封装且有安全验证资料的 IN-14 模块及低压主控，内部有高压，外部仅低压。能否接收易碎客料并完成来料检查、独立底座固定、低压线束、地址配置、逐帧录像、整机温升复核及防震包装？请逐项注明自营、外协或不接，列明单台起订条件、工装费、损坏赔偿、返修责任和最终安全验证责任方。禁止拆开模块。请分开报价低压控制板 PCBA 和整机服务。

如果嘉立创仅接 PCBA，优先让模块原厂完成整机并承担最终验证。已有配套主控时省去 PCBA 订单。没有承担整机验证的供应方就暂缓采购。
