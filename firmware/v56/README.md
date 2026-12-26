# V5.6 · Seeed Studio XIAO ESP32C3

[硬件与接线](../../hardware/v56/) · [工厂装配验收](../../hardware/v56/order.md) · [固件镜像](WL056-A.bin) · [校验值](SHA256SUMS)

只适用于 4 MB XIAO ESP32C3。预编译合并镜像包含引导程序、分区表、boot_app0 和应用。**烧录会覆盖已有程序和数据**，请用本项目专用空白板。先接好原厂天线，主控单独接电脑 USB-C 数据线。未接外设时也可试网页，按键输入内部上拉。无高压驱动。

## 工厂烧录

先核对 SHA256SUMS。使用 esptool 4.x，以下以 COM5 为例，换成实际设备端口。合并镜像写入 0x0，不能按单独应用写到 0x10000。烧录成功后按 RESET。如无法进入下载，按住 BOOT 接 USB 再松开，检查端口变化。烧录后复位，系统可能重新枚举串口。

```sh
python -m pip install "esptool>=4.5,<5"
python -m esptool --chip esp32c3 --port COM5 write_flash 0x0 WL056-A.bin
```

串口 115200，发送英文问号读取此板的 16 位热点密码，复制到私有交付卡。首次启动随机生成并保存于 NVS。重刷合并镜像会覆盖 NVS，重新读取密码。手机连接 Worldline-56，选择保持无互联网连接，访问 http://192.168.4.1/ 。网页无需另装，手机端约每 0.9 秒同步一次。仅限可信用户，热点内用户可以控制显示。多个控制器应逐台上电配置。

直接打开本目录 index.html 只运行离线 V5.5 风格模拟，滑条本地有效，不会连接硬件。设备网页亮度由实体旋钮控制，未接实际显示机芯。物理按键与网页共用同一个动画状态，最后收到的命令覆盖旧动画。

## 开发和复测

保留仓库目录结构，安装 PlatformIO Core，仓库根目录执行。若使用源码上传，无需再刷合并镜像。

```sh
pio run -d firmware/v56
pio run -d firmware/v56 -t upload
pio device monitor -b 115200
g++ -std=c++17 tests/v56.cpp -o /tmp/wl56 && /tmp/wl56
python tests/v55.py --v56
```

浏览器测试依赖 Python Playwright、Chromium、g++。软件测试覆盖去抖、计时回绕、正反转、非法跳变、八次音效触发、网页模拟请求、亮度和静音显示。ESP32 轮询输入，在网络阻塞或旋钮转得很快时可能漏步，音效时长也可能有偏差。需做实机测试。

[主程序](src/main.cpp) 提供 GET /state 和 POST /set。后者使用 X-Worldline 请求头值 56，表单参数 target 为一位数字加点加六位数字，instant 和 save 取 0 或 1。状态字段 target、seed、elapsed、light、mute。音效由 D10 的 LEDC 方波驱动，短促开关声与停位声，无音乐文件。

[Output](src/output.hpp) 接收完整八位逻辑帧，0 表示熄灭、第二管 2 表示点、3–11 表示数字 1–9、12 表示数字 0。当前只向 USB 串口输出。未来按厂家协议新增 Output 实现，转换编码、限制刷新率、保留末帧、加入亮度命令和确认机制。J3 未启用应用通信，网页状态不代表机芯回读。
