# Zynq-7000 平台适配

在 Zynq-7000 Cortex-A9 CPU0 上使用 [mrX](https://github.com/mrXena/mrX) 的平台包。适用于 classic Vitis Standalone BSP，板级工程负责 PS 初始化和 MIO/EMIO 复用。当前不支持 SDT、AMP 或多核协同。

[支持范围](#支持范围) · [快速开始](#快速开始) · [外设指南](#外设指南) · [常见问题](#常见问题) · [本地验证与持续集成](#本地验证与持续集成)

## 支持范围

| 模块     | Zynq-7000                                                          |
|----------|--------------------------------------------------------------------|
| 中断     | GIC 统一管理 IRQ 异常入口；共享外设中断支持高电平与上升沿          |
| 时钟     | Cortex-A9 私有定时器产生 tick；全局定时器提供高分辨率时基与忙等    |
| 片上外设 | PS GPIO、UART、I2C、SPI、TTC、SCU 看门狗、XADC                     |
| 诊断     | 使用 BSP `STDOUT_BASEADDRESS` 指向的 PS UART，需为控制台保留该实例 |

具体可用资源由芯片型号、封装、SDK 和板级接线决定。可从这些编译样例开始：[zed](https://github.com/mrXena/platform-xilinx/blob/main/ci/zynq7000/zed.hts)

## 快速开始

### 1. 安装平台包

准备 Python 3.11+、Git 和板级工程。在 mrX `develop` 根目录执行。一个工程只能安装一个平台，切换前先卸载原平台。

```bash
python -m pip install -r scripts/requirements.txt
python scripts package install https://github.com/mrXena/platform-xilinx.git --ref main --path zynq7000
python scripts package status xilinx,zynq7000 --check
python scripts kconfig
```

安装后可离线查阅 `platform/README.md`。团队工程可将以下依赖合并到 `packages.toml`，用已验证的提交 ID 替换 `main`，再执行 `python scripts package sync`。

```toml
[packages]
"xilinx,zynq7000" = { git = "https://github.com/mrXena/platform-xilinx.git", path = "zynq7000", ref = "main" }
```

### 2. 配置工程与资源归属

1. 用板级硬件描述生成 CPU0 的 classic BSP，保留启动代码、向量表、链接脚本、BSP 头文件和库。按需先配置 PL。
2. 为板上使用的外设添加 HardTree 节点。`xlnx,device-id` 要填 BSP 查找表的设备 ID，基址和中断号都不能代用。
3. PS 时钟和复用初始化后调用 `mr_user_init()`。将 GIC、私有定时器和已绑定的外设交给 mrX，避免 BSP 示例代码再次初始化这些资源。

同一外设的调用由上层串行化，链接时保留 BSP 的向量表和 mrX 注册段。

#### 启动与时钟

平台固定启用 `MR_USE_ZYNQ7000` 并选择 `MR_USE_IRQ`。Zynq 的 `MR_CFG_IRQ_TABLE_SIZE` 默认 96；旧配置若已显式设值，须确保表项数不小于 BSP 的 `XSCUGIC_MAX_NUM_INTR_INPUTS`。GIC 的共享外设中断（SPI）仅支持高电平和上升沿，SGI/PPI 的触发设置由硬件固定。

平台入口先初始化 GIC 和 BSP 全局定时器，再开启本地 IRQ。全局定时器须使用零预分频，以 CPU 时钟的一半运行；mrX 不清零该计数器。低分辨率时钟在内核初始化后注册私有定时器 IRQ 并启动，按 `MR_CFG_TICK_PER_SECOND` 更新；高分辨率时钟由 `MR_USE_CLOCK_HIRES` 启用，忙等同样使用全局定时器。运行期间不要重置、停用全局定时器或改变其时基。

#### 诊断输出与跟踪

`mr_port_output()` 仅使用 BSP 的 `STDOUT_BASEADDRESS` 指定的 PS UART（UART0 或 UART1），沿用 BSP 的串口配置。该 UART 不可再绑定为 mrX 通用 UART。未选用 PS UART 时，非空输出返回 `-MR_ENODEV`；FIFO 轮询到上限时返回短写计数，尚未写入任何字节时返回 `-MR_ETIMEDOUT`。断言先屏蔽本地 IRQ，再尝试输出并停机。

启用 `MR_USE_TRACE` 时，默认 `mr_port_trace()` 丢弃收到的跟踪事件。

### 3. 描述外设并构建

下面是 [zed.hts](https://github.com/mrXena/platform-xilinx/blob/main/ci/zynq7000/zed.hts) 中的 GPIO 节点。启用 `MR_USE_DRIVER_GPIO` 后，将节点加入 `board.hts` 的根节点内，按板级资源调整端口、掩码或回调。

```dts
gpio-0 {
    compatible = "xlnx,zynq7000-gpio";
    xlnx,bank = <0>;
};
```

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

把 `include/` 加入搜索路径，将框架和安装后 `platform/` 下的源码纳入同一工程。使用 GNU ld 时，对实际链接脚本执行 `python scripts sections -i <脚本路径>`，保留原有内存布局。

## 外设指南

### 片上驱动

只为板级工程实际提供的资源启用驱动并声明节点，不预设板卡、引脚、电气参数或设备 ID。

| Compatible              | HardTree 属性                                                       | 支持范围                                                                                                                                                                                                              |
|-------------------------|---------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `xlnx,zynq7000-uart`    | `xlnx,device-id`                                                    | 轮询收发，支持 `RX_READY` 和 `RX_ERROR`；6/7/8 位，无硬件流控。保留 BSP 控制台所用 UART。                                                                                                                             |
| `xlnx,zynq7000-gpio`    | `xlnx,bank`；可选 `exist-mask`、`invert-mask`                       | bank 0–3，bank 1 仅 22 位；MIO 7/8 仅输出。支持边沿及电平事件，电平事件触发后须显式重使能；GPIO 各 bank 共用一个控制器 IRQ。                                                                                          |
| `xlnx,zynq7000-ttc`     | `xlnx,device-id`                                                    | 每节点对应一个 TTC 计数器，周期单位 ns；支持周期及软件单次模式，单次模式在首次间隔 IRQ 停表。                                                                                                                         |
| `xlnx,zynq7000-scu-wdt` | 无 Zynq 专用属性                                                    | CPU0 的单一 SCU watchdog，支持启动、喂狗、停止；超时单位 ms，不支持喂狗窗口和预超时通知。不接管 BSP 已启动的 watchdog。                                                                                               |
| `xlnx,zynq7000-spi`     | `xlnx,device-id`                                                    | 主机轮询，8 位、MSB 优先，支持模式 0–3 和硬件片选 0–2；一组消息保持片选，缺少发送字节时发送 `0xff`。                                                                                                                  |
| `xlnx,zynq7000-i2c`     | `xlnx,device-id`                                                    | 主机轮询，7/10 位地址，最高请求速率 400 kHz。单条消息限一个 FIFO（16 字节）；支持写后重复起始与独立零长度写地址探测（地址 NACK 返回 `-MR_ENOENT`），不支持读消息维持 HOLD 或零长度读。`clock_rate = 0` 停用驱动传输。 |
| `xlnx,zynq7000-xadc`    | `xlnx,device-id`、`xlnx,dclk-hz`、`exist-mask`；可选 `ref-internal` | 12 位原始码、无过采样，样本按 16 位写入；支持 VP/VN、VAUX 和实现列出的内部监测通道。差分仅适用于外部输入；温度和内部电源原始码须按对应通道的 XADC 规则换算。                                                          |

外设的可用引脚、实际输入时钟和硬件片选布线由板级设计与 BSP 决定。平台没有提供上述驱动的 DMA/stream 后端。

## 常见问题

- 控制台无输出：确认 BSP 标准输出选用了 PS UART，且该 UART 没有再次注册成通用串口。
- 时间不连续：全局定时器应保持零预分频，以 CPU 时钟的一半运行。检查其他代码是否重置计数器或修改时基。
- 切换平台前执行 `python scripts package uninstall xilinx,zynq7000`，并同步更新工程的依赖声明。

## 本地验证与持续集成

CI 使用 AMD/Xilinx 发布的 ZedBoard CPU0 classic BSP 头文件检查平台编译（PR、push 与默认手动运行使用固定版本，每日定时与 `--upstream-sdk` 检查官方仓库默认分支最新 `HEAD`）；本地命令见 [CI 说明](https://github.com/mrXena/platform-xilinx/blob/main/ci/README.md)。

## 文档导航

- [平台仓库](https://github.com/mrXena/platform-xilinx) · [Kconfig](https://github.com/mrXena/platform-xilinx/blob/main/zynq7000/include/platform/Kconfig) · [package.toml](https://github.com/mrXena/platform-xilinx/blob/main/zynq7000/package.toml)
- [mrX · 工程接入](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [平台移植契约](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md)
- [测试矩阵与工具链](https://github.com/mrXena/platform-xilinx/blob/main/ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml)

### 目录结构

```text
platform-xilinx/
├── zynq7000/
│   ├── package.toml       安装清单
│   ├── README.md          随包安装的移植手册
│   ├── include/platform/  Kconfig + mr_platform.h
│   └── platform/          platform.c + port/ + drivers/
├── ci/zynq7000/           SDK 编译脚本与板级样例
└── ci/run.py              本地测试入口
```

## 许可证

[Apache-2.0](https://github.com/mrXena/platform-xilinx/blob/main/LICENSE)
