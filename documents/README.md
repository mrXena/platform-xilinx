# platform-xilinx 文档

使用经典版 Vitis Standalone BSP。先核对 CPU0 的 `xparameters.h`、时钟和设备 ID。

## 从哪里开始

| 任务 | 阅读入口 |
|---|---|
| 准备 CPU0 的 Standalone BSP 和设备 ID | [核心特性](../README.md#核心特性) · [快速开始](../README.md#快速开始) |
| 核对 MIO、EMIO 和中断资源 | [使用说明](../README.md#外设指南) · [常见问题](../README.md#常见问题) |
| 复现 `zed` 任务 | [板级样例](../ci/zynq7000/zed.hts) · [测试矩阵](../ci/README.md#测试矩阵) · [本地运行](../ci/README.md#本地运行指南) |

## 包与接入指南

| 包名 | 包目录 | 安装后的说明 |
|---|---|---|
| [xilinx,zynq7000](../zynq7000/README.md) | `zynq7000` | `platform/README.md` |

## 安装与验证

在 mrX 根目录执行。示例使用 `main`，可复现构建请将它替换为完整提交 SHA。

```bash
python scripts package install https://github.com/mrXena/platform-xilinx.git --ref main --path zynq7000
python scripts package status xilinx,zynq7000 --check
```

从源码仓库运行测试，参见 [CI 说明](../ci/README.md)。更多命令见 [mrX 包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md)。
