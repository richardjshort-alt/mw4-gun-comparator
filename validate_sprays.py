"""Do GGRanked's bare sprays agree with the owner's wall traces and CODMunity's wall captures?

Run: python3 validate_sprays.py
1. Scale: the owner traced five guns that GGRanked also has. Each gives wall slats per degree; they should agree.
2. Shape: sideways position against height, GGRanked against the same five traces.
3. Independent check: the other guns' height and drift against CODMunity's bare captures, which played no part in the scale.
   Captures longer than 30 shots are left out, because a spray stops there.
4. Attachments: the spray scaled by CODMunity's own listed builds against its recorded meta captures.
"""
import contextlib, io, json, sys, statistics as st
from pathlib import Path

sys.dont_write_bytecode = True
DATA = Path(__file__).resolve().parent / "data"
guns = {w["slug"]: w for w in json.loads((DATA / "weapons.dec2026.json").read_text(encoding="utf-8"))["weapons"] if w["mode"] == "mw4_wz"}
sprays = {slug: modes["mw4_wz"] for slug, modes in json.loads((DATA / "recoil_sprays.json").read_text(encoding="utf-8"))["guns"].items()}
SLAT_PCT = 1.26


def corr(a, b):
    A, B = st.mean(a), st.mean(b)
    return sum((x - A) * (y - B) for x, y in zip(a, b)) / (sum((x - A) ** 2 for x in a) * sum((y - B) ** 2 for y in b)) ** 0.5


def across(points, height):
    """Sideways position when the path first reaches this height"""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if y1 >= height > y0:
            return x0 + (x1 - x0) * (height - y0) / (y1 - y0)
    return points[0][0] if height <= points[0][1] else points[-1][0]


print("1-2. Against the owner's traces")
scales = {}
for slug, w in guns.items():
    trace = w["recoilPattern"].get("wallTrace")
    if not trace:
        continue
    b, spray = trace["base"], sprays[slug][:trace["base"]["bullets"]]
    scales[slug] = b["climbSlats"] / spray[-1][1]
    own = [(x, y) for x, y, _ in b["knots"]]
    heights = [i / 20 for i in range(1, 21)]
    mine = [across(own, h * own[-1][1]) for h in heights]
    theirs = [across(spray, h * spray[-1][1]) * 1.62 for h in heights]
    off = st.mean(abs(a - c) for a, c in zip(mine, theirs))
    print(f"  {slug:15} {scales[slug]:.2f} slats per degree over {b['bullets']} shots | sideways match {corr(mine, theirs):.2f}, off by {off:.2f} slats of {b['climbSlats']} climbed")
scale = st.mean(scales.values())
print(f"  scale {scale:.2f}, from {min(scales.values()):.2f} to {max(scales.values()):.2f}")

print("3. Against CODMunity's bare captures, in slats")
misses, drifts = [], []
for slug, w in guns.items():
    b = w["recoilPattern"].get("base")
    if slug in scales or not b or b["bullets"] > 30:
        continue
    x, y = (v * scale for v in sprays[slug][b["bullets"] - 1])
    climb, drift = b["climbPct"] / SLAT_PCT, b["driftPct"] / SLAT_PCT * (-1 if b["driftDir"] == "left" else 1)
    misses.append(y / climb - 1)
    drifts.append(abs(x - drift))
    print(f"  {slug:15} {b['bullets']} shots: climb {y:5.1f} against {climb:5.1f} ({misses[-1]:+.0%}) | drift {x:+.1f} against {drift:+.1f}")
print(f"  climb off by {st.mean(map(abs, misses)):.0%} on average ({st.mean(misses):+.0%} overall), drift by {st.mean(drifts):.1f} slats")

print("4. With attachments, against CODMunity's recorded builds, in slats")
with contextlib.redirect_stdout(io.StringIO()):
    from validate_recoil_method import G
names = {"OSPREY": "cronen-osprey", "SQUALL": "cronen-squall", "ODEN": "oden", "CSG-35": "csg-35", "STRIGA": "wz55-striga", "ISO": "iso-nightshade"}
misses = []
for name, slug in names.items():
    cuts, _, bare_climb, meta_climb = G[name][:4]
    shots = guns[slug]["recoilPattern"]["base"]["bullets"]
    got = sprays[slug][shots - 1][1] * scale * (1 + sum(cuts) / 100)
    misses.append(got / (meta_climb / SLAT_PCT) - 1)
    print(f"  {slug:15} listed {sum(cuts):+d}%: climb {got:5.1f} against {meta_climb / SLAT_PCT:5.1f} ({misses[-1]:+.0%})")
print(f"  off by {st.mean(map(abs, misses)):.0%} on average ({st.mean(misses):+.0%} overall)")
