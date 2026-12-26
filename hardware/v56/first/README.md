# V5.6 · WL-056 C 低压首件包

[下载整包](WL056-C-FAI.zip) · [型号证据及尺寸复核](review.md) · [下单教程与询价文字](order.md) · [装配烧录](build.md) · [首检记录](FAI.csv)

**当前可询价、买样和试配。正式面板待同厚试片通过，整机未实测。** 板卡和固件仍为 A 版。C 版机械增加标准防转环孔，调整按钮和拨杆开孔，锁定 24 定位编码器与侧锁旋钮。银色按钮仅接开关，灯不接电。不要混用旧图。嘉立创整机承接范围以书面报价为准。

![低压版装配示意，未画软线和部分紧固件](exploded.png)

- [电气及面板件采购表](buy.csv) · [结构五金表](hardware.csv) · [线束表](wire.csv)
- [03C 原尺寸图](drawings/03C_controls.svg) · [面板 STEP](parts/03C_controls.step) · [可选试片](reference/coupon.step) · [总装参考](reference/assembly.step)
- 打包命令为本目录执行 python pack.py。用 CadQuery 2.7 运行 MESH=/tmp/56c.json python make.py 和 python sheets.py 可重建，Blender 4.3 后台运行 render.py 可重画爆炸图。脚本还会生成继承的八管占位模型，仅用于后续无电研究，生产包白名单排除这些文件。
