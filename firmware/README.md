# 桌面验证　世界线跳跃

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
