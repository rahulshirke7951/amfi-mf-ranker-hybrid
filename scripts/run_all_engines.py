"""Run every enabled engine profile found in engine_configs/*.json.

New engines are discovered automatically by adding a JSON profile. Template files
ending in .template.json are intentionally ignored.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "engine_configs"
ENGINE_SCRIPT = ROOT / "scripts" / "run_engine.py"

def main():
    profiles = []
    seen_ids = set()
    for config_path in sorted(CONFIG_DIR.glob("*.json")):
        if config_path.name.endswith(".template.json"):
            print(f"⏭️ Skipping template: {config_path.name}")
            continue
        with config_path.open("r", encoding="utf-8") as handle:
            profile = json.load(handle)
        required = {"engine_id", "display_name", "input_file", "output_file", "filters", "column_map", "asset_class"}
        missing = required - set(profile)
        if missing:
            raise ValueError(f"{config_path.name} is missing keys: {sorted(missing)}")
        engine_id = profile["engine_id"]
        if engine_id in seen_ids:
            raise ValueError(f"Duplicate engine_id in configuration files: {engine_id}")
        seen_ids.add(engine_id)
        if profile.get("enabled", True):
            profiles.append(config_path)
        else:
            print(f"⏭️ Skipping disabled engine: {engine_id}")

    if not profiles:
        raise RuntimeError("No enabled engine profiles were found")
    print(f"Found {len(profiles)} enabled engine profile(s):")
    for config_path in profiles:
        print(f"▶️ {config_path.name}")
        subprocess.run(
            [sys.executable, str(ENGINE_SCRIPT), "--config", str(config_path)],
            cwd=ROOT,
            check=True,
        )
    print("✅ All enabled ranking engines completed successfully.")

if __name__ == "__main__":
    main()
