# mrX-platform-xilinx

[Zynq-7000 平台适配](zynq7000/README.md) · [package.toml](zynq7000/package.toml)

在支持 `package` 命令的 [mrX](https://github.com/Mac-Rsh/mrX) 根目录执行：

```bash
python scripts package install https://github.com/Mac-Rsh/mrX-platform-xilinx.git --ref v1.0.0 --path zynq7000
python scripts package status xilinx,zynq7000 --check
```

切换平台前，先执行 `python scripts package uninstall xilinx,zynq7000`。
