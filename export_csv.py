#!/usr/bin/env python3
"""Validate MW4-only AR, SMG & LMG telemetry JSON and export flat CSV."""

import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "data" / "weapons.dec2026.json"
CSV_PATH = BASE_DIR / "data" / "weapons.dec2026.csv"

REQUIRED_FIELDS = [
    "id",
    "mode",
    "name",
    "origin",
    "category",
    "classRank",
    "tier",
    "role",
    "rpm",
    "preFireDelayMs",
    "magSize",
    "maxDamagePerMag",
    "headMult",
    "limbMult",
    "ttkCloseMs",
    "ttkMidMs",
    "ttkLongMs",
    "bulletVelocityMps",
    "hitscanRangeM",
    "effectiveRangeM",
    "adsMs",
    "sprintToFireMs",
    "reloadMs",
    "sprintSpeedMps",
    "adsMoveSpeedMps",
    "gunKickDegPerSec",
    "vertRecoilDegPerSec",
    "horizRecoilDegPerSec",
    "buildNote",
]


def export_and_validate() -> None:
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    weapons = payload["weapons"]
    assert len(weapons) == 36, f"Expected 36 MW4 profiles (18 MP + 18 WZ), got {len(weapons)}"

    seen_ids = set()
    counts = {("mw4_mp", "AR"): 0, ("mw4_mp", "SMG"): 0, ("mw4_mp", "LMG"): 0,
              ("mw4_wz", "AR"): 0, ("mw4_wz", "SMG"): 0, ("mw4_wz", "LMG"): 0}

    for w in weapons:
        for field in REQUIRED_FIELDS:
            assert field in w, f"Missing {field} on {w.get('id')}"
        assert w["origin"] == "MW4", f"Non-MW4 weapon found: {w['id']} ({w['origin']})"
        assert w["category"] in {"AR", "SMG", "LMG"}, f"Unexpected category: {w['category']}"
        assert w["id"] not in seen_ids, f"Duplicate ID: {w['id']}"
        seen_ids.add(w["id"])
        counts[(w["mode"], w["category"])] += 1

    assert counts == {
        ("mw4_mp", "AR"): 9, ("mw4_mp", "SMG"): 6, ("mw4_mp", "LMG"): 3,
        ("mw4_wz", "AR"): 9, ("mw4_wz", "SMG"): 6, ("mw4_wz", "LMG"): 3,
    }, f"Class count mismatch: {counts}"

    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=REQUIRED_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(weapons)

    print(f"Validated all 18 MW4 weapons x 2 modes (36 profiles): {counts}")
    print(f"Wrote CSV -> {CSV_PATH}")


if __name__ == "__main__":
    export_and_validate()
