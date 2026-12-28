# platform-xilinx CI

[![CI](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml/badge.svg)](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml)

`zynq7000/compile.py` 管理 embeddedsw 版本、BSP 头文件和 ARM GCC 编译参数，
`zynq7000/zed.hts` 提供 ZedBoard CPU0 样例。仅编译平台对象，不链接固件。
加 `--upstream-sdk` 可检查最新 embeddedsw。

从本仓库根目录执行，默认使用相邻的 `../mrX`，可用 `--mrx` 指定其他检出目录。
需要 Python 3.11+、Git、框架 `scripts/requirements.txt` 和对应的编译器。
测试读取本仓库的工作树，在独立框架快照中安装和构建，包含未提交的改动。

```bash
python ci/run.py --list
python ci/run.py --mrx ../mrX --job zed --dry-run
python ci/run.py --mrx ../mrX --job zed
python ci/run.py
```

PR：`zed`。推送、手动和每日任务：`zed`。
定时使用官方最新 SDK，其他运行默认固定 SDK。组织变量 `MRX_CI_REF` 应设置为包含 `ci/integration/run.py` 的 mrX 完整提交 SHA；
未设置时使用工作流固定的 [`47cd2d2`](https://github.com/mrXena/mrX/commit/47cd2d298b54f0cd010b5d98990246eb10e4a3e6)。工具链和缓存见 [mrX CI](https://github.com/mrXena/mrX/blob/develop/ci/README.md)。
