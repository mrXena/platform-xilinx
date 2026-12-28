from pathlib import Path

ROOT = Path.cwd()
# AMD/Xilinx embeddedsw release xilinx_v2023.2.
ZYNQ_REVISION = "c9a0ee31b2a14cbcfcb56ca369037319b4ad4847"


def checkout_headers(directory, url, revision, includes):
    """Materialize selected SDK headers from the shared verified cache."""
    from ci.common.sdk_cache import headers

    headers(directory, url, revision, tuple(includes))
    return [directory / path for path in includes]


def zynq_setup(work, upstream):
    standalone = "lib/bsp/standalone/src"
    drivers = "XilinxProcessorIPLib/drivers"
    includes = checkout_headers(work / "embeddedsw",
                                "https://github.com/Xilinx/embeddedsw.git",
                                "HEAD" if upstream else ZYNQ_REVISION, (
                                    "lib/sw_apps/zynq_fsbl/misc/zed",
                                    f"{standalone}/common",
                                    f"{standalone}/arm/cortexa9",
                                    f"{standalone}/arm/common",
                                    f"{standalone}/arm/common/gcc",
                                    *(f"{drivers}/{name}/src" for name in
                                      ("common", "scugic", "scutimer", "uartps",
                                       "gpiops", "ttcps", "scuwdt", "xadcps")),
                                ))
    flags = ["-mcpu=cortex-a9", "-marm", "-mfpu=vfpv3", "-mfloat-abi=hard"]
    driver_sources = ("gpio/gpio", "tmr/tmr", "wdt/wdt", "adc/adc")
    enabled = ["TRACE"]
    return includes, flags, driver_sources, enabled


def compile_platform(target, cc, work, upstream, jobs=None):
    from ci.common.build import compile_board

    return compile_board(ROOT, Path(__file__).resolve().parent, target, cc, work,
                         jobs, "ZYNQ7000", zynq_setup(work, upstream))
