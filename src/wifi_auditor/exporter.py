"""
exporter.py
-----------
Serialize a list of `WifiProfile` objects to CSV or JSON so scan results
can be archived, diffed over time, or handed to another tool.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import List

from .core import WifiProfile

FIELDS = ["ssid", "authentication", "cipher", "password", "connected", "security_rating"]


def _to_row(profile: WifiProfile) -> dict:
    return {
        "ssid": profile.ssid,
        "authentication": profile.authentication,
        "cipher": profile.cipher,
        "password": profile.password or "",
        "connected": profile.connected,
        "security_rating": profile.security_rating,
    }


def export_csv(profiles: List[WifiProfile], path: str) -> None:
    out = Path(path)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for profile in profiles:
            writer.writerow(_to_row(profile))


def export_json(profiles: List[WifiProfile], path: str) -> None:
    out = Path(path)
    rows = [_to_row(p) for p in profiles]
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")


def export(profiles: List[WifiProfile], path: str) -> None:
    """Pick CSV or JSON exporter based on the file extension."""
    if path.lower().endswith(".json"):
        export_json(profiles, path)
    elif path.lower().endswith(".csv"):
        export_csv(profiles, path)
    else:
        raise ValueError("Export path must end with .csv or .json")
