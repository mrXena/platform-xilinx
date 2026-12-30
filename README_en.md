# platform-xilinx

<p align="left">
  <a href="https://github.com/mrXena/platform-xilinx/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-xilinx/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml"><img src="https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

[简体中文](README.md) | English

This [mrX](https://github.com/mrXena/mrX) port targets Cortex-A9 CPU0 on
Zynq-7000 with a classic Vitis Standalone BSP. Board code initializes the PS and
MIO/EMIO routing. SDT, AMP and multicore coordination are outside this port’s
scope.

[Capabilities](#capabilities) · [Quick start](#quick-start) · [Peripheral guide](#peripheral-guide) · [Troubleshooting](#troubleshooting) · [Local checks and CI](#local-checks-and-ci)

## Architecture

```text
Application -> mrX kernel / driver APIs
                      |
             zynq7000/platform/
             |-- port/       mr_port_*
             `-- drivers/    HardTree -> peripheral instances
                      |
             classic Vitis Standalone BSP / CPU0
```

## Repository layout

```text
platform-xilinx/
├── zynq7000/
│   ├── package.toml       # Package manifest
│   ├── README.md          # Installed port guide
│   ├── include/platform/  # Kconfig + mr_platform.h
│   └── platform/          # platform.c + port/ + drivers/
├── documents/             # Documentation index
├── ci/zynq7000/           # SDK build checks and board examples
└── ci/run.py              # Local CI entry point
```

## Capabilities

| Area        | Zynq-7000                                                                                           |
|-------------|-----------------------------------------------------------------------------------------------------|
| Interrupts  | The GIC owns IRQ dispatch. Shared peripheral interrupts support high-level or rising-edge triggers. |
| Time        | The private timer generates ticks. The global timer drives high-resolution time and busy waits.     |
| Peripherals | PS GPIO, UART, I2C, SPI, TTC, SCU watchdog and XADC                                                 |
| Diagnostics | Reserve the PS UART selected by BSP `STDOUT_BASEADDRESS` for the console.                           |

Availability depends on the device, package, SDK and wiring. Start with a build
fixture: [zed](ci/zynq7000/zed.hts)

## Quick start

### 1. Install the port

Prepare Python 3.11+, Git and a board project. Run in the mrX `develop` root.
Uninstall any previous platform first.

```bash
python -m pip install -r scripts/requirements.txt
python scripts package install https://github.com/mrXena/platform-xilinx.git --ref main --path zynq7000
python scripts package status xilinx,zynq7000 --check
python scripts kconfig
```

The offline guide is at `platform/README.md`. For reproducible builds, merge
this entry into `packages.toml`, replace `main` with a tested commit ID and run
`python scripts package sync`.

```toml
[packages]
"xilinx,zynq7000" = { git = "https://github.com/mrXena/platform-xilinx.git", path = "zynq7000", ref = "main" }
```

### 2. Configure the board and assign resources

1. Generate a classic CPU0 BSP from the board design. Keep its startup code,
   vectors, linker script, headers and libraries. Configure the PL first if
   required.
2. `MR_USE_ZYNQ7000` selects `MR_USE_IRQ`. Check that `MR_CFG_IRQ_TABLE_SIZE`
   covers `XSCUGIC_MAX_NUM_INTR_INPUTS`. Use the BSP lookup ID for
   `xlnx,device-id`, never a base address or interrupt number.
3. Call `mr_user_init()` after PS clock and pin setup. Keep BSP example code
   from reinitializing the GIC, private timer or peripherals owned by mrX.

### 3. Describe peripherals and build

From [zed.hts](ci/zynq7000/zed.hts) — enable `MR_USE_DRIVER_GPIO`, place this
GPIO node inside the root of `board.hts` and adapt the port, masks or callbacks
to your board.

```dts
gpio-0 {
    compatible = "xlnx,zynq7000-gpio";
    xlnx,bank = <0>;
};
```

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

Add `include/` to the search path and compile the framework with the installed
`platform/` sources. For GNU ld, run
`python scripts sections -i <linker-script>` on the application script to retain
registration sections and the original memory layout.

## Peripheral guide

The [Zynq-7000 port guide](zynq7000/README.md) (Chinese) lists HardTree
properties, resource requirements and limits.

[PS peripherals](zynq7000/README.md#片上驱动)

## Troubleshooting

- No console output: check that BSP stdout uses a PS UART and that the same UART
  is not bound as an application device.
- Discontinuous time: keep the global timer running at half the CPU clock with
  zero prescaling. Check for code that resets it or changes its frequency.
- To remove this port, run `python scripts package uninstall xilinx,zynq7000`
  and update the project dependency list.

## Local checks and CI

ARM GCC compiles the platform against the SDK using the board fixtures above.
Linking, flashing and hardware validation belong to the application project.

Run from this repository with the mrX `develop` checkout at `../mrX` and the
required toolchain on PATH:

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job zed
```

## Documentation

- [Package and documentation index](documents/README.md)
- [Zynq-7000 · Port guide (Chinese)](zynq7000/README.md) · [Kconfig](zynq7000/include/platform/Kconfig) · [package.toml](zynq7000/package.toml)
- [mrX · Integration](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [Packages](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [Port API](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md)
- [Test matrix and tools](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml)

## License

[Apache-2.0](LICENSE)
