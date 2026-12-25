"""Convert Xiaomi-cloud-tokens-extractor output into miio_devices.json / miio_tokens.csv."""

import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAW_PATH = BASE / "miio_extractor_raw.json"

if not RAW_PATH.is_file():
    raise SystemExit(f"Missing {RAW_PATH}. Run get_miio_tokens_qr.bat first.")

sections = json.loads(RAW_PATH.read_text(encoding="utf-8"))
rows = []
for section in sections:
    server = section.get("server", "")
    for home in section.get("homes", []):
        for dev in home.get("devices", []):
            rows.append(
                {
                    "name": dev.get("name", ""),
                    "model": dev.get("model", ""),
                    "token": dev.get("token", ""),
                    "ip": dev.get("localip", ""),
                    "mac": dev.get("mac", ""),
                    "did": dev.get("did", ""),
                    "locale": server,
                    "ble_key": dev.get("BLE_DATA", {}).get("beaconkey", ""),
                    "home_id": home.get("home_id", ""),
                    "description": dev.get("desc", ""),
                    "is_online": dev.get("isOnline", ""),
                    "raw": dev,
                }
            )

if not rows:
    raise SystemExit("No devices parsed. Check the selected server region.")

(BASE / "miio_devices.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
)
csv_rows = [{k: v for k, v in row.items() if k != "raw"} for row in rows]
with (BASE / "miio_tokens.csv").open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=list(csv_rows[0].keys()))
    writer.writeheader()
    writer.writerows(csv_rows)

print(f"\nExtracted {len(rows)} device(s):")
for row in rows:
    print(f"  {row['name']} | {row['model']} | {row['ip']} | {row['token']}")
print(f"\nSaved: {BASE / 'miio_devices.json'}")
print(f"Saved: {BASE / 'miio_tokens.csv'}")
