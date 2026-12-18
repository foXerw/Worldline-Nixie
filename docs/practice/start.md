# 00 和 01　第一晚就能看到世界线

[所有版本](README.md)　/　[程序目录](../../firmware/WorldlineTrainer/)　/　[下一版](digit.md)

## 第一单只买这些

| 数量 | 搜索关键词 | 购买时看什么 |
|---:|---|---|
| 1 | ESP32-DevKitC V4 ESP32-WROOM-32E 38 针 | 选已焊双排排针、有 BOOT 与 EN 按键的经典 ESP32。C3、S3 和 30 针板的图不同 |
| 1 | Micro USB 数据线 | 对应乐鑫原版板。其他接口要按实物配，确认能传数据 |
| 1 | 0.96 寸 OLED 128×64 SSD1306 I2C 4 针 | 模块明确支持 3.3 V，带板载 I²C 上拉、已焊公针。单色黄或白都可以。排除 SH1106、128×32、SPI |
| 4 | 杜邦线 母对母 10 cm | 两头都是插孔。建议红、黑、蓝、绿各一，按丝印确认连接 |

这些足够完成前两关。焊接工具、面包板、独立按键、其他显示板都可以先不买。

<a id="usb"></a>

## 00　只插 USB

1. 下载[仓库 ZIP](https://github.com/foXerw/Worldline-Nixie/archive/refs/heads/main.zip)并解压。安装 [Arduino IDE 2](https://www.arduino.cc/en/software/)。保留整个 `firmware/WorldlineTrainer` 文件夹，双击里面的 `WorldlineTrainer.ino`。其余三个头文件和它在同一目录。
2. 在 Arduino IDE 的「首选项 → 其他开发板管理器网址」添加下方地址。已有地址就另起一行。

   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```

3. 左侧开发板管理器搜索 `esp32`，安装 **esp32 by Espressif Systems** 的 3.x 版本。练习代码使用 C++17 和内置 Wire 库，无需手动安装 OLED 库。安装步骤也见[乐鑫说明](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)。
4. 这时开发板上不要接任何外设。插 USB，选择「工具 → 开发板 → ESP32 Dev Module」，再选插入后新增的串口。先点 ✓ 验证，再点 → 上传。若上传后窗口只显示最后一行，在空闲时发送小写 j 就能再次查看读数。
5. 打开右上角串口监视器，选择 **115200** 波特率。轻按一下 EN 重新启动。看到 `No OLED. Serial and LED mode.` 在这一步属于正常现象。
6. 等串口出现 `1.048596` 和 `READY`。短按一次 BOOT，等数字停稳。也可以在串口输入小写 `j` 发送。不要在插 USB 或按 EN 时一直按住 BOOT，那会进入下载模式。

| 操作 | 预期结果 |
|---|---|
| 断电重插或轻按 EN | 回到 1.048596 |
| 停稳后短按一次 BOOT | 到 0.571024 |
| 再按两次，期间等待 READY | 先到 0.337187，再回 1.048596 |
| 停稳后发送小写 t | 各数字位同步显示 0–9，保留小数点，然后显示 1.234567，约 10.4 秒后回到原值 |

跳跃和自检期间程序忽略新命令。按键防抖约 35 ms，长按不连发。串口会逐行显示读数。想看上电过程时先开监视器再轻按 EN。

<a id="oled"></a>

## 01　拔掉 USB，接四根线

![ESP32 与 OLED 的四线连接示意](oled.svg)

面向开发板元件，USB 朝下。图对应[乐鑫 DevKitC V4 的引脚表](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html)。**优先读两块板的丝印。** OLED 板上 GND 和 VCC 的顺序经常相反。

| 开发板 | OLED | 用途 |
|---|---|---|
| 3V3 | VCC 或 VDD | 3.3 V 供电 |
| GND | GND | 公共参考地 |
| IO22 | SCL，有些板写 SCK | 时钟 |
| IO21 | SDA | 数据 |

逐线核对，再插 USB。无需换程序。串口会打印 `OLED found`，屏幕与串口同步。程序依次探测七位地址 0x3C 和 0x3D。按 00 的表重复一次，确认第二格只显示点。练习结束后拔掉 USB，避免长时间固定显示。

## 出错时先找最小故障范围

| 现象 | 从这里查起 |
|---|---|
| Arduino IDE 没有新增端口 | 换一根确认可传数据的线和 USB 口。确认板上 USB 转串口芯片，原版常用 CP210x，按厂家说明安装驱动 |
| 找不到 display.hpp 或 trainer.hpp | 解压整个仓库再开草图，确认同目录下有四个源文件。不要只复制 .ino |
| 编译提示 string_view 不存在 | 核对所选开发板和 Espressif 3.x 开发包。程序还没在目标工具链实编，保留第一条报错 |
| 上传卡在 Connecting | 关占用端口的其他软件，按住 BOOT 再上传，看到写入百分比后松开，完成后按 EN |
| 串口读数正确，打印 No OLED 或 I2C error | 拔掉 USB，核对 3V3、地线和 IO21、IO22，有没有插错排。修正后重启 |
| 串口打印 OLED found 但画面缺行或全黑 | 地址有应答也不能确认驱动型号。检查屏幕是否真为 128×64 的 SSD1306 四针 I²C 模块 |
| 器件发热、异味、反复掉线 | 立即拔 USB，检查电源接反、跨针或短路。回到无外设的 00，再逐项排查 |
