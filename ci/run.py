"""Run this checkout's tests using the shared mrX CI tools."""

import argparse
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--mrx", type=Path, default=root.parent / "mrX")
    args, flags = parser.parse_known_args()
    framework = args.mrx.resolve()
    entry = framework / "ci/integration/run.py"
    if not entry.is_file():
        parser.error("use --mrx DIR to select a framework with ci/integration/run.py")
    return subprocess.call([sys.executable, "-B", str(entry), "platform-xilinx",
                            "--source", str(root), *flags], cwd=framework)


if __name__ == "__main__":
    raise SystemExit(main())
