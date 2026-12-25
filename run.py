"""One-click entry point for extracting Xiaomi/MiIO device tokens.

Automatically installs lightweight dependencies and downloads the upstream
Xiaomi-cloud-tokens-extractor release (MIT) into ./vendor/ on first run.
"""

import io
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
VENDOR = BASE / "vendor" / "token_extractor"
UPSTREAM_URL = (
    "https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor/"
    "releases/latest/download/token_extractor.zip"
)
REQUIRED_MODULES = ["requests", "Crypto", "PIL", "colorama", "charset_normalizer"]


def ensure_dependencies() -> None:
    missing = []
    for module in REQUIRED_MODULES:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    if missing:
        print("Installing dependencies:", ", ".join(missing))
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(BASE / "requirements.txt")]
        )


def ensure_upstream() -> None:
    if (VENDOR / "token_extractor.py").is_file():
        return
    print("Downloading upstream Xiaomi-cloud-tokens-extractor...")
    VENDOR.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(UPSTREAM_URL, timeout=90) as response:
        archive = response.read()
    with zipfile.ZipFile(io.BytesIO(archive)) as zip_file:
        zip_file.extractall(VENDOR.parent)


def main() -> int:
    ensure_dependencies()
    ensure_upstream()
    raw_output = BASE / "miio_extractor_raw.json"
    subprocess.check_call(
        [sys.executable, str(VENDOR / "token_extractor.py"), "-o", str(raw_output)]
    )
    if not raw_output.is_file():
        print("No output file generated. Login or region selection may have failed.")
        return 1
    subprocess.check_call([sys.executable, str(BASE / "convert_extractor_output.py")])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
