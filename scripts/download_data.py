"""Securely download dashboard_data.xlsx from the Google Drive Apps Script endpoint."""
import base64, os, zipfile
from pathlib import Path
import requests

URL = os.environ["AMFI_DRIVE_DOWNLOAD_URL"]
TOKEN = os.environ["AMFI_DRIVE_UPLOAD_TOKEN"]
OUTPUT = Path("dashboard_data.xlsx")

def main():
    response = requests.post(URL, json={"action": "download_dashboard", "token": TOKEN}, timeout=180)
    response.raise_for_status()
    payload = response.json()
    if not payload.get("ok") or payload.get("filename") != OUTPUT.name or not payload.get("contentBase64"):
        raise RuntimeError(f"Unexpected Google Drive download response: {payload}")
    raw = base64.b64decode(payload["contentBase64"], validate=True)
    expected = payload.get("sizeBytes")
    if expected is not None and len(raw) != int(expected):
        raise RuntimeError(f"Size mismatch: expected {expected}, received {len(raw)}")
    if len(raw) < 100:
        raise RuntimeError("Downloaded workbook is unexpectedly small")
    OUTPUT.write_bytes(raw)
    with zipfile.ZipFile(OUTPUT) as zf:
        bad = zf.testzip()
        if bad:
            raise RuntimeError(f"Workbook validation failed at {bad}")
    print(f"Downloaded and verified {OUTPUT.name}: {len(raw):,} bytes")

if __name__ == "__main__":
    main()
