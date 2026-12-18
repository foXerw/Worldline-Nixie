# 世界线跳跃

[V4 独立测试程序](WorldlineLogic/) 专用于 [WL-04-L 低压台架](../hardware/v4/)。[接收端模型](review/receiver.hpp) 仅在电脑上运行。两者均不可用于驱动真管。

[低压练习 00–03](../docs/practice/)使用 [WorldlineTrainer](WorldlineTrainer/) 中的程序。桌面和练习版共用一份 [display.hpp](WorldlineTrainer/display.hpp)，外层同名头文件只转发包含路径。

## 桌面演示

这个 C++17 模块只生成八个位置应选通的阴极脚号。用电脑终端就能看数字依次停稳，不需要电路板。代码没有 GPIO、高压使能或烧录功能。

从仓库根目录使用 C++17 编译器运行。

```sh
mkdir -p build
c++ -std=c++17 -Wall -Wextra -Werror -pthread firmware/demo.cpp -o build/worldline
./build/worldline
./build/worldline 0.571024
```

默认读数为 `1.048596`，终端下一行按 V1 至 V8 输出 `3 2 12 6 10 7 11 8`，便于对照[上板原理图](../docs/WL-001-D.pdf)。输入必须是一个数字、一个英文小数点和六个数字。前导零不会丢失。

| 函数 | 约定 |
|---|---|
| `worldline` | 生成固定读数。V2 固定选 2 脚，其余七管按数字选 3 至 12 脚 |
| `jump` | 传入目标读数与已过去的毫秒数。第 600 ms 开始逐位停稳，第 1680 ms 全部到位 |
| `clock_frame` | 24 小时时间，前两管熄灭，后六管分别显示时、分、秒 |
| `valid` | 检查每个位置的脚号。0 表示熄灭，不能按数字 0 处理 |

错误输入返回全灭帧。全灭帧只表达显示意图，不能代替独立的硬件高压关断。下板设计完成后还需要根据真实布线做驱动映射和低压假负载验证。

```sh
c++ -std=c++17 -Wall -Wextra -Werror tests/display.cpp -o build/test-display
./build/test-display
```

## 练习版模拟测试

以下命令把实际的 Arduino 草图和测试用的 GPIO、串口、Wire 替身一起编译到电脑上。覆盖按钮防抖、计时回绕、OLED 两个地址、无屏或掉线时的行为、位置顺序和自检。此测试不能验证开发板工具链、真实的信号时序、亮度、接触或供电。

```sh
mkdir -p build
c++ -std=c++17 -Wall -Wextra -Werror -Itests/trainer_stubs tests/trainer.cpp -o build/test-trainer
./build/test-trainer
```

<a id="esp32"></a>

## ESP32 目标编译与串口验证

实物上手请直接用[Arduino IDE 教程](../docs/practice/start.md#usb)。下列命令用于复查构建和模拟结果，不需要把测试文件拷进草图目录。

| 项目 | 验证条件与结果 |
|---|---|
| 工具链 | Arduino CLI 1.3.1，Arduino-ESP32 3.3.10，ESP-IDF 5.5.4，esptool 5.3.0 |
| 开发板 | 经典 ESP32 Dev Module，DIO，40 MHz，4 MB，默认分区 |
| 编译结果 | 本次构建使用 310,040 字节程序空间和 24,548 字节静态内存。esptool 确认应用镜像校验和及哈希有效 |
| 目标模拟 | 乐鑫 QEMU Xtensa 9.2.2（esp_develop_9.2.2_20250817），ESP32 虚拟机，无 OLED。验证上电、三次跳跃、状态查询、自定义读数、错误输入保留、自检和返回预设 |
| 实物 | 尚未接入设备。模拟器未验证实际 USB 串口、引脚电平、按键触点、OLED、数码管与供电 |

安装[乐鑫 Arduino 开发板包](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)后，在仓库根目录执行。若需要模拟启动，再安装[乐鑫版 QEMU](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/tools/qemu.html)，使用带 esp32 机型的 `qemu-system-xtensa`。

```sh
arduino-cli compile --fqbn esp32:esp32:esp32:FlashMode=dio,FlashFreq=40,FlashSize=4M --warnings all --output-dir build/esp32 firmware/WorldlineTrainer
python3 tests/esp32_boot.py build/esp32/WorldlineTrainer.ino.merged.bin
```

模拟器若不在 PATH 中，给第二条命令加 `--qemu /path/to/qemu-system-xtensa`。测试脚本在临时目录复制一份完整镜像，并用模拟串口校验每次 READY 前的读数。它不会打开物理串口或写入开发板。

**模拟器限制**　默认 QIO / 80 MHz 设置可以通过编译，但本次虚拟机在初始化闪存时报告 QIE 错误。DIO / 40 MHz 测试采用 `-icount 3`，未指定模拟时钟时也曾遇到一次启动缓存异常。不能由此推断实物开发板有同样的问题。

## 可选的离线页面测试

安装 Python Playwright 和 Chromium 后，在仓库根目录执行 `python3 tests/lab.py`。脚本把单文件 HTML 载入无头浏览器，检查跳跃、自检、自定义输入、错误接线、重新配对、不同窗口宽度和意外外部请求。页面只是练习工具，固件源文件以 [WorldlineTrainer](WorldlineTrainer/) 为准。
