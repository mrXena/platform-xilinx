# platform-xilinx 文档

使用经典版 Vitis Standalone BSP。先核对 CPU0 的 `xparameters.h`、时钟和设备 ID。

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
