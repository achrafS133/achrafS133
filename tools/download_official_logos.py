"""Download PNG brand logos into assets/logos/official/ (run once when refreshing)."""
from __future__ import annotations

import io
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "logos" / "official"

SOURCES: dict[str, str] = {
    "databricks": "https://raw.githubusercontent.com/walkxcode/dashboard-icons/main/png/databricks.png",
    "powerbi": "https://raw.githubusercontent.com/walkxcode/dashboard-icons/main/png/powerbi.png",
    "salesforce": "https://raw.githubusercontent.com/walkxcode/dashboard-icons/main/png/salesforce.png",
    "sap": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/59/SAP_2011_logo.svg/330px-SAP_2011_logo.svg.png",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "achrafS133-profile-asset-builder/1.0"}
    for name, url in SOURCES.items():
        path = OUT / f"{name}.png"
        try:
            r = requests.get(url, timeout=30, headers=headers)
            r.raise_for_status()
            if "svg" in r.headers.get("content-type", ""):
                raise ValueError("SVG not supported")
            img = Image.open(io.BytesIO(r.content)).convert("RGBA")
            img.save(path, optimize=True)
            print(f"OK {name} -> {path}")
        except Exception as exc:
            print(f"SKIP {name}: {exc}")


if __name__ == "__main__":
    main()