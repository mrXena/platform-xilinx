# platform-xilinx

<p align="left">
  <a href="https://github.com/mrXena/platform-xilinx/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-xilinx/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml"><img src="https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

简体中文 | [English](README_en.md)

在 Zynq-7000 Cortex-A9 CPU0 上使用 [mrX](https://github.com/mrXena/mrX) 的平台包。适用于 classic Vitis Standalone BSP，板级工程负责 PS 初始化和 MIO/EMIO 复用。当前不支持 SDT、AMP 或多核协同。

[支持范围](#支持范围) · [快速开始](#快速开始) · [外设指南](#外设指南) · [常见问题](#常见问题) · [本地验证与持续集成](#本地验证与持续集成)

## 架构概览

```text
Application -> mrX kernel / driver APIs
                      |
             zynq7000/platform/
             |-- port/       mr_port_*
             `-- drivers/    HardTree -> peripheral instances
                      |
             classic Vitis Standalone BSP / CPU0
```

## 目录结构

```text
platform-xilinx/
├── zynq7000/
│   ├── package.toml       # 安装清单
│   ├── README.md          # 随包安装的移植手册
│   ├── include/platform/  # Kconfig + mr_platform.h
│   └── platform/          # platform.c + port/ + drivers/
├── documents/             # 文档目录
├── ci/zynq7000/           # SDK 编译脚本与板级样例
└── ci/run.py              # 本地测试入口
```

## 支持范围

| 模块     | Zynq-7000                                                          |
|----------|--------------------------------------------------------------------|
| 中断     | GIC 统一管理 IRQ 异常入口；共享外设中断支持高电平与上升沿          |
| 时钟     | Cortex-A9 私有定时器产生 tick；全局定时器提供高分辨率时基与忙等    |
| 片上外设 | PS GPIO、UART、I2C、SPI、TTC、SCU 看门狗、XADC                     |
| 诊断     | 使用 BSP `STDOUT_BASEADDRESS` 指向的 PS UART，需为控制台保留该实例 |

具体可用资源由芯片型号、封装、SDK 和板级接线决定。可从这些编译样例开始：[zed](ci/zynq7000/zed.hts)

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
2. `MR_USE_ZYNQ7000` 自动选择 `MR_USE_IRQ`。核对 `MR_CFG_IRQ_TABLE_SIZE` 不小于 `XSCUGIC_MAX_NUM_INTR_INPUTS`。`xlnx,device-id` 要填 BSP 查找表的设备 ID，基址和中断号都不能代用。
3. PS 时钟和复用初始化后调用 `mr_user_init()`。将 GIC、私有定时器和已绑定的外设交给 mrX，避免 BSP 示例代码再次初始化这些资源。

### 3. 描述外设并构建

下面是 [zed.hts](ci/zynq7000/zed.hts) 中的 GPIO 节点。启用 `MR_USE_DRIVER_GPIO` 后，将节点加入 `board.hts` 的根节点内，按板级资源调整端口、掩码或回调。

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

[Zynq-7000 平台手册](zynq7000/README.md)列出了各外设的 HardTree 属性、资源占用和使用限制。

[片上驱动](zynq7000/README.md#片上驱动)

## 常见问题

- 控制台无输出：确认 BSP 标准输出选用了 PS UART，且该 UART 没有再次注册成通用串口。
- 时间不连续：全局定时器应保持零预分频，以 CPU 时钟的一半运行。检查其他代码是否重置计数器或修改时基。
- 切换平台前执行 `python scripts package uninstall xilinx,zynq7000`，并同步更新工程的依赖声明。

## 本地验证与持续集成

使用 ARM GCC 检查上述板级样例和平台源码能否与 SDK 一起编译。CI 只编译目标文件，固件链接、下载和实板运行需在应用工程验证。

在本仓库根目录执行。假设已将 mrX 的 `develop` 分支检出到相邻的 `../mrX`，并安装所需工具链：

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job zed
```

## 文档导航

- [包与接入文档](documents/README.md)
- [Zynq-7000 · 平台手册](zynq7000/README.md) · [Kconfig](zynq7000/include/platform/Kconfig) · [package.toml](zynq7000/package.toml)
- [mrX · 工程接入](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [平台移植契约](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md)
- [测试矩阵与工具链](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml)

## 许可证

[Apache-2.0](LICENSE)
