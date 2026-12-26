# WL-05 · 后舱与联锁评审版

[新版执行与双锁评审](../guard/) 改为外接 24 V，原板仍需内部 12 V。本目录的机箱与外接电源不适用于新版。

**当前只做设计审查、纸样核对和分项询价。没有达到接电、下单或交付条件。** R 是电源托板，S 是检测板，配新版 M2 与原 T。还需要具备高压装配及测试能力的集成方实现独立执行和监控单元。四张 PCB 单独拼起来不会安全工作。用户不需要焊接高压器件。

[下单与装配手册](order.md) · [切断设计与接口](protection.md) · [验收表](acceptance.csv) · [三维装配](WL-05-R.step) · [后舱桥架](bridge.step) · [底座](base.step) · [罩](guard.step)

|配置，每台各 1 块|实尺寸图|KiCad|评审层|顶面贴片|
|---|---|---|---|---|
|M2 主板 164 × 100|[PDF](WL-05-M2.pdf)|[PCB](WL-05-M2.kicad_pcb)|[ZIP](WL-05-M2-review.zip)|[BOM](WL-05-M2-BOM.csv) / [CPL](WL-05-M2-CPL.csv) · 14|
|R 后舱 162 × 48|[PDF](WL-05-R.pdf)|[PCB](WL-05-R.kicad_pcb)|[ZIP](WL-05-R-review.zip)|[BOM](WL-05-R-BOM.csv) / [CPL](WL-05-R-CPL.csv) · 5|
|S 模拟检测 64 × 40|[PDF](WL-05-S.pdf)|[PCB](WL-05-S.kicad_pcb)|[ZIP](WL-05-S-review.zip)|[BOM](WL-05-S-BOM.csv) / [CPL](WL-05-S-CPL.csv) · 4|
|T 单管 60 × 50|[PDF](../mono/WL-05-T.pdf)|[PCB](../mono/WL-05-T.kicad_pcb)|[ZIP](../mono/WL-05-T-review.zip)|[BOM](../mono/WL-05-T-BOM.csv) / [CPL](../mono/WL-05-T-CPL.csv) · 2|

M2 增加 R10、J11、J12，单独检测灯管电流。禁止替换成旧 M，禁止混入旧 A、P、B。R 和 S 未做电气隔离，全部视为高压内舱。透明罩是外观和尺寸模型，不是已验证的安全屏障。

## 工程状态

- 已有三块新板的布线、顶面贴片资料、R 的[两个自绘电源封装](Review.pretty/)、结构定位及检测阈值计算。S 只输出许可状态，不能自行断开能量。无独立 KiCad 原理图或 ERC。
- 机盖两个橙色开关位置和长条执行件是预留空间。实际锁、强制断开触点、继电器、保护控制单元、独立残压监视、进线、护线套、隔板和完整线束未定版。后舱 R 板的电源输入输出有意分段，不能用跳线补齐。机箱尺寸可能需随锁和控制器加大。
- 完成默认 DRC 不代表绝缘合格。隔离模块的持续工作电压、轻载稳压、实际 C03 输出电容与受控关断、管脚样品、分压器耐压、热与公差均待确认。未测试实物，未询得任何工厂承诺。

## 复核

本目录使用 KiCad 9。以 /usr/bin/python3 分别运行 main.py、rear.py、sense.py 会重建并覆盖 PCB。执行 bash export.sh 重新导出，再运行 /usr/bin/python3 check.py 与 python3 interlock.py。后者只验证逻辑模型的 49,152 个输入与状态组合及复位序列，不模拟器件失效、导线断开后的真实电平或继电器时序。使用 CadQuery 2.x 运行 case.py 更新 STEP，检查选定外形的相交情况。电源引脚、线束与紧固件未完整建模。
