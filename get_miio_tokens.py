"""Fetch MiIO device tokens from the Xiaomi cloud using python-miio's CloudInterface.

Note: python-miio's cloud backend (micloud 0.6) uses the legacy password-only login
flow, which Xiaomi now protects with CAPTCHA / 2FA. If login fails with "Login failed",
use get_miio_tokens_qr.bat instead (QR code / CAPTCHA-capable extractor).

Usage:
    python get_miio_tokens.py [--username ACCOUNT] [--locale cn|all|...]

Credentials are prompted locally and never written to disk.
"""

import argparse
import csv
import json
import sys
from getpass import getpass
from pathlib import Path

try:
    from miio.cloud import CloudInterface
    from miio.exceptions import CloudException
except ModuleNotFoundError as exc:
    raise SystemExit(
        "python-miio is not installed in this interpreter.\n"
        "Install the 0.6.0.dev0+ line (netifaces is optional there):\n"
        '  pip install "git+https://github.com/rytilahti/python-miio.git"\n'
        "Or set MIIO_PYTHON to an interpreter that has python-miio installed.\n"
        "Tip: get_miio_tokens_qr.bat works without python-miio."
    ) from exc

OUT_DIR = Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch Xiaomi device tokens from the cloud")
    parser.add_argument("--username", default=None, help="Xiaomi account (phone/email)")
    parser.add_argument(
        "--locale",
        default="cn",
        help="Server region: cn / all / de / i2 / ru / sg / us (default: cn)",
    )
    args = parser.parse_args()

    username = args.username or input("Xiaomi account (phone/email): ").strip()
    password = getpass("Xiaomi password (hidden): ")

    print("\nLogging in to Xiaomi cloud...\n")
    try:
        ci = CloudInterface(username=username, password=password)
        devices = ci.get_devices(locale=args.locale)
    except CloudException as exc:
        print(f"[Failed] Cloud login or device query failed: {exc}", file=sys.stderr)
        print(
            "micloud 0.6 cannot solve Xiaomi's CAPTCHA / 2FA. "
            "Run get_miio_tokens_qr.bat (QR login) instead.",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"[Failed] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    if not devices:
        print(f"No devices found for locale {args.locale}.")
        return 0

    rows = []
    for dev in devices.values():
        row = {
            "name": dev.name,
            "model": dev.model,
            "token": dev.token,
            "ip": dev.ip,
            "mac": dev.mac,
            "did": dev.did,
            "locale": dev.locale,
            "description": dev.description,
            "is_online": dev.is_online,
            "ssid": dev.ssid,
            "bssid": dev.bssid,
            "rssi": dev.rssi,
            "parent_id": dev.parent_id,
            "parent_model": dev.parent_model,
            "is_child": dev.is_child,
        }
        rows.append(row)
        tag = "  [sub-device]" if dev.is_child else ""
        print(f"== {dev.name} ({dev.description}){tag} ==")
        print(f"    Model : {dev.model}")
        print(f"    Token : {dev.token}")
        print(f"    IP    : {dev.ip}  (MAC: {dev.mac})")
        print(f"    DID   : {dev.did}")
        print(f"    Locale: {dev.locale}   Online: {dev.is_online}")
        print()

    json_path = OUT_DIR / "miio_devices.json"
    csv_path = OUT_DIR / "miio_tokens.csv"
    json_path.write_text(
        json.dumps(
            [
                {**row, "raw": devices[f"{row['did']}_{row['locale']}"].raw_data}
                for row in rows
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Total: {len(rows)} device(s)")
    print(f"Saved: {json_path}")
    print(f"Saved: {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
