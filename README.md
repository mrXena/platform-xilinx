# platform-xilinx

<p align="left">
  <a href="https://github.com/mrXena/platform-xilinx/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-xilinx/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/mrXena/platform-xilinx/ci.yml?branch=main&style=flat-square&label=CI" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

简体中文 | [English](README_en.md)

**platform-xilinx** 是面向 Zynq-7000 Cortex-A9（CPU0）的 [mrX](https://github.com/mrXena/mrX) 平台包，适用于经典版 Vitis Standalone BSP 裸机工程；板级工程负责 PS 初始化与 MIO/EMIO 复用，当前不支持 SDT、AMP 或多核协同。

## 架构概览

```text
  +-------------------------------------------------------------------+
  |          Your Zynq-7000 Application (Classic Vitis BSP / CPU0)    |
  +---------------------------------+---------------------------------+
                                    | Call API / mr_user_init()
                                    v
  +-------------------------------------------------------------------+
  |                      mrX Framework Core                           |
  |              kernel / libc / drivers / fs / components            |
  +---------------------------------+---------------------------------+
                                    | mr_port_* & driver ops
                                    v
  +-------------------------------------------------------------------+
  |              platform-xilinx (installed to platform/)             |
  |  +--------------------------+----------------------------------+  |
  |  | port/                    | drivers/                         |  |
  |  | GIC / Private & Global   | HardTree -> PS peripheral        |  |
  |  | Timer / UART Diag        | instances                        |  |
  |  +--------------------------+----------------------------------+  |
  +---------------------------------+---------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |            Classic Vitis Standalone BSP (CPU0 / Cortex-A9)        |
  +-------------------------------------------------------------------+
```

## 核心特性

- **中断管理**：通过 GIC 统一管理 IRQ 异常入口，共享外设中断（SPI）支持高电平与上升沿触发。
- **双定时器时基**：Cortex-A9 私有定时器产生系统 tick；全局定时器提供高分辨率时基与忙等延时。
- **片上外设驱动**：支持 PS GPIO、UART、I2C、SPI、TTC、SCU 看门狗与 XADC。
- **控制台诊断**：复用 BSP `STDOUT_BASEADDRESS` 指向的 PS UART（需为控制台保留该实例，避免重复注册为通用串口）。

## 目录结构

```text
platform-xilinx/
├── zynq7000/
│   ├── package.toml       # 安装清单（包名 xilinx,zynq7000）
│   ├── README.md          # 随包安装的 Zynq-7000 移植手册（安装后为 platform/README.md）
│   ├── include/platform/  # Kconfig、mr_platform.h
│   └── platform/          # platform.c、port/ 与片上外设驱动实现 drivers/
├── documents/             # 仓库文档入口
├── ci/                    # SDK 编译脚本、板级样例与本地验证入口
└── LICENSE                # Apache-2.0 许可证
```

## 快速开始

- **前置条件**：Python 3.11+、Git、经典版 Vitis Standalone BSP（CPU0）工程及 ARM GCC 工具链。
- **执行位置**：第 1～4 步在 **`mrX/` 根目录**执行；一个工程只能安装一个平台包，切换平台前先卸载原平台（`python scripts package uninstall <旧包名>`）。

### 1. 安装主机工具依赖

```bash
python -m pip install -r scripts/requirements.txt
```

### 2. 安装 Zynq-7000 平台包

```bash
python scripts package install https://github.com/mrXena/platform-xilinx.git --ref main --path zynq7000
```

> 团队或正式工程可将依赖写入 `packages.toml`（建议将 `main` 替换为已验证的提交 SHA），后续只需执行 `python scripts package sync`：
>
> ```toml
> [packages]
> "xilinx,zynq7000" = { git = "https://github.com/mrXena/platform-xilinx.git", path = "zynq7000", ref = "main" }
> ```

### 3. 配置 Kconfig

打开交互式配置并生成 `include/mrX/mr_config.h`：

```bash
python scripts kconfig
```

重点确认：

- `MR_USE_ZYNQ7000` 会自动选中 `MR_USE_IRQ`。
- 确保 `MR_CFG_IRQ_TABLE_SIZE` 不小于 `XSCUGIC_MAX_NUM_INTR_INPUTS`。
- 按需启用外设驱动（如 `MR_USE_DRIVER_GPIO`）。

### 4. 描述板级外设并生成头文件

在板级 `board.hts` 根节点下添加需要由 mrX 管理的外设节点（以 [zed.hts](ci/zynq7000/zed.hts) 为例；涉及设备 ID 时，`xlnx,device-id` 必须填写 BSP 查找表中的设备 ID）：

```dts
gpio-0 {
    /* 绑定 Zynq-7000 PS GPIO 驱动 */
    compatible = "xlnx,zynq7000-gpio";
    /* PS GPIO Bank 编号 */
    xlnx,bank = <0>;
};
```

编译硬件树并生成 `mr_hardgen.h`：

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

### 5. 纳入应用构建与链接段

- 保留 classic BSP 生成的启动代码、向量表、链接脚本、头文件与静态库；如使用 PL，按需在启动前完成配置。
- 将 `<mrX>/include` 加入头文件搜索路径，把框架及安装后 `platform/` 下的 `.c` 源码加入工程直接链接（不要先打成静态库，否则注册段会被丢弃）。
- 使用 **GNU ld** 时，对工程链接脚本执行：

```bash
python scripts sections -i <linker_script>.lds
```

### 6. 在应用中启动框架

完成 PS 时钟与 MIO/EMIO 复用初始化后调用一次 `mr_user_init()`，并将 GIC、私有定时器与已绑定外设交由 mrX 管理：

```c
#include <mrX.h>

int main(void) {
    /* 1. 完成 PS 时钟与 MIO/EMIO 复用初始化 */

    /* 2. 初始化 mrX 平台、内核服务与注册的 initcall */
    mr_user_init();

    /* 3. 进入应用主循环 */
    while (1) {
    }
}
```

## 常见问题

- **控制台无输出**：确认 BSP 标准输出已选定 PS UART，且该 UART 未重复注册为 mrX 通用串口。
- **时间不连续**：全局定时器需保持零预分频（以 CPU 时钟的一半运行），检查其他代码是否修改或重置了计数器。
- **切换平台失败**：先执行 `python scripts package uninstall xilinx,zynq7000`，并同步更新 `packages.toml`。

## 本地验证与 CI

在本仓库根目录执行（需已将 `mrX` 检出到相邻的 `../mrX` 并安装 ARM GCC 工具链）。CI 仅检查目标文件能否与 SDK 编译通过，完整链接与实板运行需在应用工程验证。

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job zed
```

## 文档导航

| 分类 | 文档 | 说明 |
|:---|:---|:---|
| **平台手册** | [Zynq-7000 平台手册](zynq7000/README.md) · [包文档入口](documents/README.md) | 随包安装的外设说明、属性与使用限制 |
| **外设章节** | [片上驱动](zynq7000/README.md#片上驱动) | PS GPIO、UART、I2C、SPI、TTC、WDT、XADC 说明 |
| **配置与清单** | [Kconfig](zynq7000/include/platform/Kconfig) · [package.toml](zynq7000/package.toml) | 平台配置项与安装文件映射 |
| **mrX 框架** | [工程接入](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [平台移植契约](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md) | 通用接入流程、包命令与 `mr_port_*` 契约 |
| **验证与 CI** | [测试矩阵与工具链](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml) | 编译任务列表、本地复现与 CI 状态 |

## 许可证

本项目基于 [Apache-2.0](LICENSE) 许可证开源。
