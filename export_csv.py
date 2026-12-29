#!/usr/bin/env python3
"""Validate source-audited MW4 AR, SMG & LMG telemetry JSON and export flat CSV."""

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
    "fireMode",
    "preFireDelayMs",
    "magSize",
    "reserves",
    "totalAmmo",
    "maxDamagePerMag",
    "maxTotalLoadoutDamage",
    "bulletPenetrationIn",
    "flinchInfliction",
    "flinchReceived",
    "headMult",
    "limbMult",
    "ttkCloseMs",
    "ttkMidMs",
    "ttkLongMs",
    "bulletVelocityMps",
    "hitscanRangeM",
    "effectiveRangeM",
    "adsMs",
    "adsOutMs",
    "sprintToFireMs",
    "raiseMs",
    "dropMs",
    "swapMs",
    "reloadMs",
    "moveSpeedMps",
    "adsMoveSpeedMps",
    "firingMoveSpeedMps",
    "strafeSpeedMps",
    "crouchSpeedMps",
    "sprintSpeedMps",
    "tacSprintSpeedMps",
    "tacSprintDurationSec",
    "vertRecoilDegPerSec",
    "horizRecoilDegPerSec",
    "vertGunKickDegPerSec",
    "horizGunKickDegPerSec",
    "idleSwayDeg",
    "gunBobDeg",
    "hipVertRecoilDegPerSec",
    "hipHorizRecoilDegPerSec",
    "hipVertGunKickDegPerSec",
    "hipHorizGunKickDegPerSec",
    "buildNote",
]

CSV_COLUMNS = REQUIRED_FIELDS + [
    "baseAdsMs",
    "baseMagSize",
    "baseReserves",
    "baseBulletVelocityMps",
    "baseVertRecoilDegPerSec",
    "baseHorizRecoilDegPerSec",
    "baseVertGunKickDegPerSec",
    "baseHorizGunKickDegPerSec",
    "recoilPatternStatus",
    "baseClimbPct",
    "baseDriftDir",
    "baseDriftPct",
    "baseSpreadPct",
    "loadoutClimbPct",
    "loadoutDriftDir",
    "loadoutDriftPct",
    "loadoutSpreadPct",
    "baseWallClimbSlats",
    "baseWallDriftSlats",
    "loadoutWallClimbSlats",
    "loadoutWallDriftSlats",
    "provenanceStatus",
    "statsSourceUrl",
    "recoilSourceUrl",
]


def export_and_validate() -> None:
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    weapons = payload["weapons"]
    assert len(weapons) == 36, f"Expected 36 MW4 profiles (18 MP + 18 WZ), got {len(weapons)}"

    seen_ids = set()
    counts = {
        ("mw4_mp", "AR"): 0, ("mw4_mp", "SMG"): 0, ("mw4_mp", "LMG"): 0,
        ("mw4_wz", "AR"): 0, ("mw4_wz", "SMG"): 0, ("mw4_wz", "LMG"): 0,
    }
    flat_rows = []

    for w in weapons:
        for field in REQUIRED_FIELDS:
            assert field in w, f"Missing {field} on {w.get('id')}"
        for nested in ("damageProfile", "base", "build", "loadout", "recoilPattern", "provenance"):
            assert nested in w, f"Missing nested object {nested} on {w.get('id')}"
        assert len(w["damageProfile"]) >= 2, f"Expected >=2 damage brackets on {w['id']}"
        assert len(w["loadout"]["attachments"]) >= 5, f"Expected >=5 real attachments on {w['id']}"
        assert w["provenance"]["status"] in {"user_ingame_primary", "verified", "verified_cross_patched"}, (
            f"Unexpected provenance status on {w['id']}: {w['provenance']['status']}"
        )
        assert w["origin"] == "MW4", f"Non-MW4 weapon found: {w['id']} ({w['origin']})"
        assert w["category"] in {"AR", "SMG", "LMG"}, f"Unexpected category: {w['category']}"
        assert w["id"] not in seen_ids, f"Duplicate ID: {w['id']}"
        seen_ids.add(w["id"])
        counts[(w["mode"], w["category"])] += 1

        rp = w["recoilPattern"]
        rp_base = rp.get("base") or {}
        rp_lo = rp.get("loadout") or {}
        wt = rp.get("wallTrace") or {}
        wt_b = wt.get("base") or {}
        wt_l = wt.get("loadout") or {}
        row = {k: w[k] for k in REQUIRED_FIELDS}
        row.update({
            "baseAdsMs": w["base"]["adsMs"],
            "baseMagSize": w["base"]["magSize"],
            "baseReserves": w["base"].get("reserves", ""),
            "baseBulletVelocityMps": w["base"]["bulletVelocityMps"],
            "baseVertRecoilDegPerSec": w["base"]["vertRecoilDegPerSec"],
            "baseHorizRecoilDegPerSec": w["base"]["horizRecoilDegPerSec"],
            "baseVertGunKickDegPerSec": w["base"].get("vertGunKickDegPerSec", ""),
            "baseHorizGunKickDegPerSec": w["base"].get("horizGunKickDegPerSec", ""),
            "recoilPatternStatus": rp["status"],
            "baseClimbPct": rp_base.get("climbPct", ""),
            "baseDriftDir": rp_base.get("driftDir", ""),
            "baseDriftPct": rp_base.get("driftPct", ""),
            "baseSpreadPct": rp_base.get("spreadPct", ""),
            "loadoutClimbPct": rp_lo.get("climbPct", ""),
            "loadoutDriftDir": rp_lo.get("driftDir", ""),
            "loadoutDriftPct": rp_lo.get("driftPct", ""),
            "loadoutSpreadPct": rp_lo.get("spreadPct", ""),
            "baseWallClimbSlats": wt_b.get("climbSlats", ""),
            "baseWallDriftSlats": wt_b.get("driftSlats", ""),
            "loadoutWallClimbSlats": wt_l.get("climbSlats", ""),
            "loadoutWallDriftSlats": wt_l.get("driftSlats", ""),
            "provenanceStatus": w["provenance"]["status"],
            "statsSourceUrl": w["provenance"]["statsSourceUrl"],
            "recoilSourceUrl": w["provenance"]["recoilSourceUrl"],
        })
        flat_rows.append(row)

    assert counts == {
        ("mw4_mp", "AR"): 9, ("mw4_mp", "SMG"): 6, ("mw4_mp", "LMG"): 3,
        ("mw4_wz", "AR"): 9, ("mw4_wz", "SMG"): 6, ("mw4_wz", "LMG"): 3,
    }, f"Class count mismatch: {counts}"

    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(flat_rows)

    print(f"Validated all 18 MW4 weapons x 2 modes (36 profiles): {counts}")
    print(f"Wrote CSV -> {CSV_PATH}")


if __name__ == "__main__":
    export_and_validate()
