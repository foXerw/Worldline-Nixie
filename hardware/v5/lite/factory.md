# V5.0 Lite · 原厂交付与嘉立创询价单

[先选 A 或 B](README.md)。先问原厂，再决定是否需要第二家组装厂。所有条目均待供应商确认，未下单。

## 1　发给单管钟原厂

复制公共段和对应的一段。请对方按一台样机报价，附适配器、运费、交期和售后条件。

> Please quote one fully assembled, tested, enclosed single-tube unit for delivery to mainland China, including a matching isolated regulated power adapter suitable for local mains and the cable. The owner should only connect low-voltage power. No soldering, opening, battery installation, programming or Wi-Fi setup should be needed to see the tube light.
>
> Please send photos of the actual revision from all sides, including the underside, tube base and ports, plus its input label, dimensions and a continuous cold-start video without Wi-Fi. Please document protection against contact with live parts, glass impact, excessive current, overheating and stored high voltage after unplugging. Include applicable safety test evidence for the finished enclosure, operating limits and service instructions. Please quote shipping, lead time and warranty separately.

**A · TeHyBug**

> Please confirm the IN-12B is installed, specify the required 5 V Micro USB supply current, and identify the shipped firmware. Does the digit sweep occur on every cold boot or only before provisioning? Please show two power cycles and at least five minutes offline, including any setup hotspot, buzzer or reboot. Can you preset standalone operation and fit the RTC battery before shipment if required?

**B · TRCorp**

> Please quote the fully assembled IN-14 with a protective enclosure covering the open sides and bottom, including a guarded tube base and glass protection. Can you preset digit 1 with RGB off after every power cycle, without a host? Brief cathode maintenance cycles are welcome if it returns to 1 automatically. Please specify their timing and confirm the final DC input rating, plug dimensions and polarity. Please test the complete enclosed unit after customization.

## 2　嘉立创分工

[嘉立创国内站](https://www.jlc.com/)列有 PCB、SMT 和 OEM 业务。[国际站 PCBA 能力](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)涉及插件及混装。能焊插件不能据此推定国内订单接收第三方含高压玻璃管整机。先走 OEM 询价，暂不上传旧版 Gerber、BOM 或坐标文件。

原厂能交付完整成品时即可结束采购。若需要独立展示底座或批量包装，可复制下段询价。未取得整机尺寸和散热要求前不加工底座。

> 询价 Worldline-Nixie V5.0 Lite，样机 1 台。客供原厂已装管、封闭并通过出厂测试的低压输入辉光管整机，内部含高压和易碎玻璃。请确认能否接收此类来料，提供外部独立底座制作、无损固定、低压插线、按原厂规范通电观察、拍摄冷启动视频和防震包装。不得开壳、钻孔、遮挡散热孔、夹持玻璃或更换电源规格。请分别报最低起订量、工程费、组装费、测试费、运输破损责任和所需资料。若只能加工结构件，请单独报价。

若原厂只能提供开放式板卡，暂停这条采购路线。额外罩壳会影响温升、间隙和维护方式，须由承担整机安全验证的厂商交付合格样机，不能靠普通贴片订单补足。

## 3　收货后只做外观和低压功能检查

- [ ] 拍下型号、序列号、固件版本和适配器铭牌。对照书面确认单核对电压、接口、极性和供电能力。A 与 B 的电源严禁混用。
- [ ] 未通电时检查玻璃、底盖、管座、线缆和外壳。发现破裂、松动、裸露焊点或异物声，保持断电并申请售后。不要用工具探入缝隙。
- [ ] 放在干燥、平稳、通风、远离儿童和宠物的桌面。按原厂说明接入配套低压线和适配器，全程有人看管。出现异味、异常响声、冒烟或异常发热，安全切断上游供电，停止使用并联系厂家。
- [ ] A 首次未配网观察数字轮显，记录是否短鸣。若订购离线模式，持续观察至少五分钟并对照厂家视频核实无反复重启。B 核实显示 1、背光关闭。
- [ ] 按厂家规定间隔断电再启动，记录第二次行为。B 核实仍回到 1。保存视频，功能不符退回厂家处理。

功能观察无法验证绝缘、残压或故障保护。没有厂家验证资料时，不能凭点亮视频判定整机安全。
