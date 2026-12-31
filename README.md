# Rail2 · 双通道直流功耗记录板

**双 INA226 · Raspberry Pi Pico · MicroPython · Rev A**

主板和低电流外设各用一条支路，可以分别观察电流、负载侧电压和功率。Rail2 将两路数据写入同一份时间戳日志，用梯形积分计算电量（mAh）和能量（mWh），支持离线复算和 CSV 导出。

[完整工程包](Rail2_INA226_Engineering.zip) · [可编辑工程](Rail2.epro2) · [原理图](Rail2_Schematic.pdf) · [台架手册](Rail2_Guide.pdf) · [校验值](SHA256SUMS.txt)

> **样机状态**　AI 辅助设计和编写，尚未打样、未实测。板图是 CAD 预览，曲线来自模拟数据。
> 仅用于 1–12 V 限流直流、共地非隔离台架。每组 IN 与 OUT 都在正极通路上，严禁跨接电源正负极。

![Rail2 双通道分流器与正极接线 CAD 预览](Rail2_Board.png)

## 先用模拟数据核对功耗

1. 解压完整工程包，在桌面版 Chrome 或 Edge 中打开 `Rail2/03_Software/Rail2.html`。也可以单独下载 [Rail2.html](Rail2.html) 在本地打开。
2. 选择「模拟演示」或导入 [Rail2_SIMULATED.csv](Rail2_SIMULATED.csv)，保持默认换算参数，无需连接硬件。
3. 第一帧 A 路为 592.5 mA、5.0125 V，相乘得到 **2969.90625 mW**。示例共 401 帧，从 0 到 80 秒共有 400 个积分区间。

| 支路 | 分流电阻 | 设计电流上限 | 模拟电量 | 模拟能量 |
| --- | ---: | ---: | ---: | ---: |
| A · 主板 | 50 mΩ | 1 A | 6.34751 mAh | 31.73749 mWh |
| B · 外设 | 1 Ω | 60 mA | 0.32209 mAh | 1.06324 mWh |

![模拟数据的双通道功率曲线，纵轴刻度不同](Rail2_Demo.png)

相邻两帧的平均功率乘以时间差就是该段能量。功率用 mW、时间差用 ms 时，再除以 3,600,000 得到 mWh。遇到坏帧或时间间隔超过 600 ms，记录页跳过缺失区间。程序约 200 ms 输出一帧，不宜据此判断快速浪涌峰值。

## 文件导航

| 用途 | 入口 |
| --- | --- |
| 原理图与 PCB | 在嘉立创 EDA 专业版中导入 [Rail2.epro2](Rail2.epro2)，或保留完整工程包的目录结构打开 `04_EDA/Rail2/Rail2.eprj3` |
| 核对物料和方向 | [器件清单](Rail2_Parts.csv) · [接线图](Rail2_Wiring.png) · [装配定位页](Rail2_Assembly.html)（下载后本地打开） |
| Pico 程序 | [总线扫描](scan.py) · [INA226 驱动](driver.py) · [采集入口](main.py) |
| 软件校验 | 在仓库根目录用 Python 3 运行 [verify_demo.py](verify_demo.py)，从原始码复算两路电压、电流、电量和能量 |
| 制造参考 | 工程包中 `05_Fab` 含 Gerber、BOM、坐标、贴片清单与 STEP，`01_Docs` 含空白测试表 |

## 试制前

板框约 38.10 × 33.02 mm，板上没有主控。请先阅读接线图和完整包的 `00_先读.txt`。逻辑侧使用 3.3 V。Pico 例程用 GP4 作 SDA、GP5 作 SCL，预期 I²C 地址分别为 `0x40`、`0x41`。两路分流电阻不同，应分别校准，并用独立点复查误差和温升。

独立图面检查有 23 项提示，涉及导线端点和符号栅格。原理图与 PCB 网表已逐脚比对，试制前仍须复查端点、分流器封装、端子方向和制造规则。本版没有实物精度或量产结论。

[TI INA226 数据手册](https://www.ti.com/lit/ds/symlink/ina226.pdf)
