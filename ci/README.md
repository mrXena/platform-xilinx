# platform-xilinx CI 说明

[![CI](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml/badge.svg)](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml)

`zynq7000/compile.py` 管理 embeddedsw 版本、BSP 头文件和 ARM GCC 编译参数，`zynq7000/zed.hts` 提供 ZedBoard CPU0 样例。仅编译平台对象，不链接固件。加 `--upstream-sdk` 可检查最新 embeddedsw。

## 测试矩阵

| 任务  | 入口                         | 检查重点                         |
|-------|------------------------------|----------------------------------|
| `zed` | [ZedBoard](zynq7000/zed.hts) | GPIO bank、TTC、SCU 看门狗、XADC |

若 `XPAR_*` 未定义，先检查当前工程生成的 `xparameters.h`，再对照 [编译配置](zynq7000/compile.py) 和节点中的设备 ID。该检查不会执行 PS 初始化，也无法验证 MIO/EMIO 布线、实际时钟或 IRQ 路由。

## 本地运行

从本仓库根目录执行，默认使用相邻的 `../mrX`，可用 `--mrx` 指定其他检出目录。需要 Python 3.11+、Git、框架 `scripts/requirements.txt` 和对应的编译器。测试读取本仓库的工作树，在独立框架快照中安装和构建，包含未提交的改动。

```bash
python ci/run.py --list
python ci/run.py --check
python ci/run.py --mrx ../mrX --job zed --dry-run
python ci/run.py --mrx ../mrX --job zed
python ci/run.py
```

## GitHub Actions 流水线

PR：`zed`。推送、手动和每日任务：`zed`。定时任务检查官方最新 SDK，其他任务默认固定 SDK，可手动选择 `upstream_sdk`。所有任务在启动时检出 mrX `develop` 的最新提交。复现时可按检出日志中的 SHA 准备框架，再用 `--mrx` 指定路径。工具链和缓存见 [mrX CI](https://github.com/mrXena/mrX/blob/develop/ci/README.md)。

## 排查失败

1. 先用 `--list` 确认任务名，再通过 `--dry-run` 核对框架路径和将要执行的命令。
2. 复现远程失败时，使用日志中的框架提交、工具链版本和同一任务。工作树包含本地修改，必要时同时核对两个仓库的 `git status`。
3. 如果只有每日检查失败，比较该次运行与普通推送使用的依赖版本。保留首条编译或测试错误及其上下文。

返回[文档目录](../documents/README.md) · [仓库首页](../README.md)。
