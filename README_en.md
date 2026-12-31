# platform-xilinx

<p align="left">
  <a href="https://github.com/mrXena/platform-xilinx/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-xilinx/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-xilinx?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/mrXena/platform-xilinx/ci.yml?branch=main&style=flat-square&label=CI" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

[简体中文](README.md) | English

**platform-xilinx** is the [mrX](https://github.com/mrXena/mrX) platform package for Zynq-7000 Cortex-A9 (CPU0) bare-metal projects using the classic Vitis Standalone BSP. Your board project handles PS initialization and MIO/EMIO muxing; SDT, AMP, and SMP are not supported.

## Architecture Overview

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

## Key Features

- **Interrupt Management**: Unified IRQ dispatch through the GIC; shared peripheral interrupts (SPIs) support high-level and rising-edge triggers.
- **Dual-Timer Timebase**: Cortex-A9 private timer generates the system tick; global timer provides high-resolution timing and busy-wait delays.
- **On-Chip Peripheral Drivers**: Covers PS GPIO, UART, I2C, SPI, TTC, SCU Watchdog, and XADC.
- **Console Diagnostics**: Uses the PS UART pointed to by BSP `STDOUT_BASEADDRESS` (reserve that instance for the console).

## Directory Structure

```text
platform-xilinx/
├── zynq7000/
│   ├── package.toml       # Install manifest (package xilinx,zynq7000)
│   ├── README.md          # Installed Zynq-7000 manual (platform/README.md)
│   ├── include/platform/  # Kconfig, mr_platform.h
│   └── platform/          # platform.c, port/, and on-chip drivers/
├── documents/             # Documentation index
├── ci/                    # SDK build scripts, board samples, and CI runner
└── LICENSE                # Apache-2.0 license
```

## Quick Start

- **Prerequisites**: Python 3.11+, Git, a classic Vitis Standalone BSP (CPU0) project, and the ARM GCC toolchain.
- **Working directory**: Run steps 1–4 from the **`mrX/` root directory**. Only one platform package can be installed per project; uninstall the previous one before switching (`python scripts package uninstall <old-pkg>`).

### 1. Install Host Tool Dependencies

```bash
python -m pip install -r scripts/requirements.txt
```

### 2. Install the Zynq-7000 Platform Package

```bash
python scripts package install https://github.com/mrXena/platform-xilinx.git --ref main --path zynq7000
```

> For reproducible team projects, declare the dependency in `packages.toml` (replace `main` with a verified commit SHA) and run `python scripts package sync`:
>
> ```toml
> [packages]
> "xilinx,zynq7000" = { git = "https://github.com/mrXena/platform-xilinx.git", path = "zynq7000", ref = "main" }
> ```

### 3. Configure Kconfig

Open menuconfig and generate `include/mrX/mr_config.h`:

```bash
python scripts kconfig
```

Check these key options:

- `MR_USE_ZYNQ7000` automatically selects `MR_USE_IRQ`.
- Ensure `MR_CFG_IRQ_TABLE_SIZE` is at least `XSCUGIC_MAX_NUM_INTR_INPUTS`.
- Enable the peripheral drivers you need (e.g., `MR_USE_DRIVER_GPIO`).

### 4. Describe Peripherals and Generate Headers

Add the peripherals managed by mrX under the root node of `board.hts` (example from [zed.hts](ci/zynq7000/zed.hts); when required, `xlnx,device-id` must be the BSP lookup table device ID):

```dts
gpio-0 {
    /* Bind Zynq-7000 PS GPIO backend */
    compatible = "xlnx,zynq7000-gpio";
    /* PS GPIO bank index */
    xlnx,bank = <0>;
};
```

Compile the hardware tree to generate `mr_hardgen.h`:

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

### 5. Add to Your Build and Linker Script

- Keep the startup code, vector table, linker script, headers, and libraries generated by the classic BSP. Configure PL before startup if needed.
- Add `<mrX>/include` to your include paths and compile the framework and installed `platform/` `.c` sources directly into the link (do not archive them into a static library first, or linker-section registrations will be dropped).
- For **GNU ld**, patch your linker script:

```bash
python scripts sections -i <linker_script>.lds
```

### 6. Initialize the Framework in Your Application

Call `mr_user_init()` once after PS clocks and MIO/EMIO muxing are configured, leaving the GIC, private timer, and bound peripherals under mrX control:

```c
#include <mrX.h>

int main(void) {
    /* 1. Complete PS clock and MIO/EMIO mux initialization */

    /* 2. Initialize mrX platform, kernel services, and registered initcalls */
    mr_user_init();

    /* 3. Enter application main loop */
    while (1) {
    }
}
```

## Troubleshooting

- **No console output**: Confirm BSP stdout uses a PS UART and that the same UART is not also registered as a general mrX UART.
- **Discontinuous timebase**: Keep the global timer prescaler at zero (running at half the CPU clock) and ensure no other code resets the counter.
- **Switching platforms**: Run `python scripts package uninstall xilinx,zynq7000` first and update `packages.toml`.

## Local Verification & CI

Run from this repository root with `mrX` checked out at `../mrX` and ARM GCC installed. CI verifies object compilation against the SDK; linking, flashing, and hardware testing must be done in your application project.

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job zed
```

## Documentation Navigation

| Category | Documents | Description |
|:---|:---|:---|
| **Platform Manual** | [Zynq-7000 Manual](zynq7000/README.md) · [Docs Index](documents/README.md) | Installed peripheral manual, properties, and limits (Chinese) |
| **Peripherals** | [On-Chip Drivers](zynq7000/README.md#片上驱动) | PS GPIO, UART, I2C, SPI, TTC, WDT, and XADC notes |
| **Config & Manifest** | [Kconfig](zynq7000/include/platform/Kconfig) · [package.toml](zynq7000/package.toml) | Platform options and install file mapping |
| **mrX Framework** | [Usage Guide](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [Package Management](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [Platform Layer](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md) | General integration, package commands, and `mr_port_*` contract |
| **Verification & CI** | [CI Matrix & Toolchains](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-xilinx/actions/workflows/ci.yml) | Build matrix, local reproduction, and CI status |

## License

This project is licensed under the [Apache-2.0](LICENSE) License.
