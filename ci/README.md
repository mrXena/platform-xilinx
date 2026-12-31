# platform-xilinx 本地验证与持续集成

[![CI](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml)

`zynq7000/compile.py` 管理 embeddedsw 版本、BSP 头文件和 ARM GCC 编译参数，`zynq7000/zed.hts` 提供 ZedBoard CPU0 样例。仅编译平台对象，不链接固件。加 `--upstream-sdk` 可检查最新 embeddedsw。

## 目录结构

- [ci/run.py](run.py)：将当前工作树传给 [mrX 集成测试入口](https://github.com/mrXena/mrX/blob/develop/ci/integration/run.py)。
- [SDK 编译脚本](zynq7000/compile.py) · [板级样例](zynq7000/zed.hts)
- [CI 工作流](../.github/workflows/ci.yml)：选择运行环境、触发条件与测试任务。

## GitHub Actions 流水线

| 触发条件 | 任务 |
|---|---|
| 目标分支为 `main`、`develop` 的 PR | `zed` |
| 推送到 `main`、`develop`，或手动运行 | `zed` |
| 每日 UTC 01:16 | 完整矩阵 |

任务在 `ubuntu-24.04` 上检出 mrX `develop`，通过 [setup-ci-python](https://github.com/mrXena/mrX/blob/develop/.github/actions/setup-ci-python/action.yml) 安装框架指定的 Python 和依赖。当前仓库检出到 `out/package/`，工作流从框架根目录调用 `python out/package/ci/run.py --mrx . --job zed`（以 `zed` 为例）。定时任务跟踪官方 SDK，推送和 PR 使用固定版本。手动运行时勾选 `upstream_sdk` 可检查上游版本。

复现时按检出日志中的 SHA 准备框架，用 `--mrx` 指向该目录。工具链和缓存见 [mrX CI](https://github.com/mrXena/mrX/blob/develop/ci/README.md)。

## 测试矩阵

| 任务  | 入口                         | 检查重点                         |
|-------|------------------------------|----------------------------------|
| `zed` | [ZedBoard](zynq7000/zed.hts) | GPIO bank、TTC、SCU 看门狗、XADC |

若 `XPAR_*` 未定义，先检查当前工程生成的 `xparameters.h`，再对照 [编译配置](zynq7000/compile.py) 和节点中的设备 ID。该检查不会执行 PS 初始化，也无法验证 MIO/EMIO 布线、实际时钟或 IRQ 路由。

## 本地运行指南

从本仓库根目录执行，默认使用相邻的 `../mrX`，可用 `--mrx` 指定其他检出目录。需要 Python 3.11+、Git、框架 `scripts/requirements.txt` 和对应的编译器。测试读取本仓库的工作树，在独立框架快照中安装和构建，包含未提交的改动。

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --check
python ci/run.py --mrx ../mrX --job zed --dry-run
python ci/run.py --mrx ../mrX --job zed
python ci/run.py
```

## 排查失败

1. 先用 `--list` 确认任务名，再通过 `--dry-run` 核对框架路径和将要执行的命令。
2. 复现远程失败时，使用日志中的框架提交、工具链版本和同一任务。工作树包含本地修改，必要时同时核对两个仓库的 `git status`。
3. 如果只有每日检查失败，比较该次运行与普通推送使用的依赖版本。保留首条编译或测试错误及其上下文。

返回[文档目录](../documents/README.md) · [仓库首页](../README.md)。
