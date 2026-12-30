"""Build a local macOS app launcher using the active virtual environment."""

import argparse
import json
import plistlib
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--applications-dir", type=Path, default=Path.home() / "Applications")
    args = parser.parse_args()
    if sys.platform != "darwin" or sys.prefix == sys.base_prefix:
        parser.error("Run the installer with the project's macOS virtual-environment Python.")

    root = Path(__file__).resolve().parents[2]
    destination = args.applications_dir.expanduser()
    bundle_name = "Video Subtitle Remover Source"
    bundle = destination / f"{bundle_name}.app"
    if bundle.exists():
        parser.error(f"Destination already exists: {bundle}")

    destination.mkdir(parents=True, exist_ok=True)
    for directory in ("logs", "tmp", "cache/matplotlib"):
        (root / directory).mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination, prefix=".vsr-") as staging:
        staged_bundle = Path(staging) / bundle.name
        contents = staged_bundle / "Contents"
        binary = contents / "MacOS" / "launch-vsr"
        binary.parent.mkdir(parents=True)
        plist = {
            "CFBundleIdentifier": "local.vsr.source-launcher",
            "CFBundleName": bundle_name,
            "CFBundleExecutable": binary.name,
            "CFBundlePackageType": "APPL",
            "CFBundleVersion": "1",
        }
        with (contents / "Info.plist").open("wb") as output:
            plistlib.dump(plist, output)
        subprocess.run(
            ["clang", "-O2", "-Wall", "-Wextra",
             f"-DVSR_ROOT={json.dumps(str(root), ensure_ascii=False)}",
             f"-DVSR_PYTHON={json.dumps(sys.executable, ensure_ascii=False)}",
             str(Path(__file__).with_name("launcher.c")), "-o", str(binary)],
            check=True,
        )
        subprocess.run(["codesign", "--force", "--sign", "-", str(staged_bundle)], check=True)
        subprocess.run(["codesign", "--verify", "--strict", str(staged_bundle)], check=True)
        staged_bundle.rename(bundle)
    print(bundle)


if __name__ == "__main__":
    main()
