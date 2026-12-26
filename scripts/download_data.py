"""Download and validate dashboard_data.xlsx from the Google Drive Apps Script endpoint."""

import base64
import os
import zipfile
from pathlib import Path

import requests

URL = os.environ.get(
    "AMFI_DRIVE_DOWNLOAD_URL",
    "https://script.google.com/macros/s/AKfycbxW7pMKo31XDwlIaAPCDvr6AogH8SoFDCjTHeL0T59k68PI4yiDmq0LjllY_HRNvx6S/exec",
)
TOKEN = os.environ.get("AMFI_DRIVE_UPLOAD_TOKEN")
OUTPUT = Path("dashboard_data.xlsx")


def download_file():
    if not TOKEN:
        raise RuntimeError("Missing GitHub secret: AMFI_DRIVE_UPLOAD_TOKEN")

    print("⬇️ Downloading dashboard_data.xlsx securely from Google Drive...")
    response = requests.post(
        URL,
        json={"action": "download_dashboard", "token": TOKEN},
        timeout=180,
    )
    response.raise_for_status()

    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError("Apps Script returned a non-JSON response.") from exc

    if (
        not payload.get("ok")
        or payload.get("filename") != OUTPUT.name
        or not payload.get("contentBase64")
    ):
        raise RuntimeError(
            "Unexpected Google Drive response: "
            + str({key: value for key, value in payload.items() if key != "contentBase64"})
        )

    try:
        raw = base64.b64decode(payload["contentBase64"], validate=True)
    except (ValueError, TypeError) as exc:
        raise RuntimeError("Google Drive returned invalid Base64 workbook data.") from exc

    expected_size = payload.get("sizeBytes")
    if expected_size is not None and len(raw) != int(expected_size):
        raise RuntimeError(
            f"Workbook size mismatch: expected {expected_size}, received {len(raw)}."
        )
    if len(raw) < 100:
        raise RuntimeError("Downloaded workbook is unexpectedly small.")

    temp_path = OUTPUT.with_suffix(".xlsx.tmp")
    temp_path.write_bytes(raw)
    try:
        with zipfile.ZipFile(temp_path) as workbook:
            bad_member = workbook.testzip()
            if bad_member:
                raise RuntimeError(f"Workbook integrity check failed at {bad_member}.")
        temp_path.replace(OUTPUT)
    finally:
        if temp_path.exists():
            temp_path.unlink()

    print(f"✅ Downloaded and verified {OUTPUT.name}: {len(raw):,} bytes")


if __name__ == "__main__":
    download_file()
