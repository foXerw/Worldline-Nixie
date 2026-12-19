# P2　集成阴极驱动评估

[返回下板](../) · [逐路映射 CSV](pj-map.csv) · [独立限流与单管验证](../study/)

**优先研究三颗 Microchip HV5530，但保留 P0 原板不变。** 它能合并九组锁存功能和 71 个分立阴极开关。八路独立阳极限流、隔离、硬件断能、故障监测及放电仍要保留。标准封装未通过现有间距要求，本稿不能用于采购、制造或上电。

## 先筛输出类型

IN-14 的选中阴极需要吸收电流，未选阴极的电位和漏电必须受控。以下以 P1 的 210 V 假设上界对比，未计过冲。余量仅指推荐范围上限与假设值之差。

| 原厂手册 | 路数与输出 | 比较与取舍 |
|---|---|---|
| [HV5530](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005851A.pdf) | 32 路开漏 | 推荐 HVOUT 上限 300 V，差 90 V。315 V 是绝对最大值。作为功能候选 |
| [HV5522](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005699A.pdf) / [HV5622](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005854A.pdf) | 32 路开漏 | 推荐上限 220 V，仅差 10 V，暂不优先 |
| [HV5122 / HV5222](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005418B.pdf) | 32 路开漏 | 手册首页注明 225 V 采用斜升电源，差 15 V，不据此推断可长期静态工作 |
| [HV507](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005845A.pdf) | 64 路推挽 | 推荐 VPP 上限 300 V。高态主动驱动未选阴极，不能直接替换开漏。需另行验证未选电极电位、反向应力与鬼影 |
| [HV5812](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005629A.pdf) / [HV57708](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/HV57708-64-Channel-32-MHz-Serial-to-Parallel-Converter-withPush-PullOutputs-Data-Sheet-20005861A.pdf) | 20 / 64 路 | 80 V 等级，排除直接驱动 |

## 三组输出如何分配

按管分组，避免同一支管的十个数字跨芯片。保留低压板 D1–D71 编号。以下仅适用于 HV5530PJ-G 的 PLCC 引脚表，PQFP 脚号不同。

| 模拟器件 | 管位 | 逻辑灯号 | 已用 HVOUT | 强制为零 |
|---|---|---|---|---|
| IC1 | V1–V4 | D1–D31 | 1–31 | 32 |
| IC2 | V5、V6 | D32–D51 | 1–20 | 21–32 |
| IC3 | V7、V8 | D52–D71 | 1–20 | 21–32 |

例如 V2 的点对应 D11、IC1 的 HVOUT11、PJ 第 40 脚、上板 J2.2。显示 `1.048596` 时，三组输出序号分别为 `1 11 21 25`、`8 15`、`9 16`。一共八路导通。

[电脑模型](../../../firmware/review/hv5530.hpp)沿用原 72 位逻辑字，先拒绝保留位非零和同管多选，再展开为 96 位。假设数据依次经过 IC1、IC2、IC3，首级对应 HVOUT1，CSV 的 serial_index 从 1 开始。先送最远端最高位，输入时钟下降沿移位。需要在无高压条件下验证真实芯片方向、级联延时和锁存时序。原 595 固件不能直接移用。无效帧返回空结果，不能以保留旧画面代替硬件关断。

## 为什么不能直接换板

**封装间距。** PJ 的脚距为 1.27 mm，KiCad 9 标准 PLCC-44 焊盘宽 0.60 mm，邻脚铜间隙仅 0.67 mm。用三颗独立封装运行 P0 的 1.20 mm 规则，仅统计两个焊盘都已分配阴极的冲突，共 68 处。PG 脚距更小，只有 0.80 mm。PJ 的 32 个输出沿封装连续排列，即使每隔一脚用一个输出，三颗最多分配 48 路，仍不足 71 路。空脚自身也带金属，不能作为绝缘保证。五颗只是隔位分配的数量下界，不能推导出合规方案。

**逻辑电平与失效行为。** 依据 DS20005851A 表 2-2、3-1、3-2，VDD 推荐 10.8–13.2 V，VIH 至少 VDD−2 V。12 V 时至少为 10 V，ESP32 的 3.3 V 不满足。串行回读也属于机内侧，不能直接回接 USB 开发板。LE 为高时锁存器透明。手册的上电顺序为先接参考地、再加 VDD、再确定输入状态，掉电顺序为撤输入、撤 VDD、最后断参考地。该表没有定义整机高压许可或保证复位时全灭。

| BL | POL | 输出状态 |
|---|---|---|
| 低 | 高 | 全部关断 |
| 低 | 低 | **全部导通** |
| 高 | 高 | 正常锁存逻辑 |
| 高 | 低 | 反相逻辑 |

因此 BL 拉低本身不能作为失效保护。即使 25 个空位的软件值全为零，错误极性仍能使输出导通。需要独立于 BL 和 POL 的能源切断，逻辑供电无效、复位、开盖或超时都应撤销许可。软件模型只覆盖稳态真值，不保证任何过渡状态。

**漏电与压降。** 手册第 5 页的 IO(OFF) 最大 10 µA 附有全部输出为高、开关并联的条件。不能当作每路实测值、直接乘以九或平均除以 32。VOL 最大 15 V 对应 100 mA，无法说明 0.3–0.7 mA 点管与 2.5–3.0 mA 数字管的实际压降。手册面向电致发光等负载，首页提及 VPP 回收二极管，但 PJ 表没有独立 VPP 引脚。需由厂商确认静态直流适用性、输出保护路径、混合开关状态及热态漏电。未取得依据前，不替换 P1 表中的实测项。

## 下一步与复核

保留集成方案的位序模型，并行保留分立候选。先评审实际工作电压下封装本体和 PCB 的绝缘要求，取得适用标准与厂家证据，再决定器件或板面调整。不能为了通过 DRC 直接缩小间距。若无法解决封装问题，停止该路线的制板工作。

在仓库根目录执行。第一项需要 C++17，第二项需要 KiCad 9、pcbnew 和标准封装库。第二项是预期发现冲突的反例，临时板自动丢弃。

```sh
python3 tests/check_hv5530.py
/usr/bin/python3 tests/check_pj_clearance.py
```

第一项核对 71 个单选帧、25 个保留输出、全部 2485 个双通道组合、315 个非法组合、四种 BL/POL 状态及示例读数。它不驱动硬件。第二项只筛选相邻输出焊盘，未评估走线、绝缘或热设计。
