#!/usr/bin/env python3
"""Compare this project's Warzone attachment numbers with GGRanked's. Run it after a game patch.

  python3 check_warzone.py                read the 18 gun pages and list what differs; changes nothing
  python3 check_warzone.py --apply        also write GGRanked's numbers for everything listed
  python3 check_warzone.py --keep         instead remember everything listed as looked at, and keep our numbers
  python3 check_warzone.py --builds       refresh the three most used builds per gun in data/popular_builds.json
  python3 check_warzone.py --sprays       refresh the bare 30-shot sprays in data/recoil_sprays.json
  python3 check_warzone.py --only m4,oden limit any of these to some guns
  python3 check_warzone.py --pages DIR    use (or save) the pages in DIR, so a second run needs no download

After --apply, --builds or --sprays run: python3 sync_page.py
Applied numbers go in "fromGGRanked" on the attachment, in data/attachments.dec2026.json. A difference that was kept is
listed again only when GGRanked's number changes. Numbers from the owner's own game are never replaced. GGRanked's terms need permission for commercial use.
"""

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
POPULAR_PATH = BASE_DIR / "data" / "popular_builds.json"
SPRAY_PATH = BASE_DIR / "data" / "recoil_sprays.json"
ATT_PATH = BASE_DIR / "data" / "attachments.dec2026.json"
WEAPON_PATH = BASE_DIR / "data" / "weapons.dec2026.json"
URL = "https://ggranked.com/games/call-of-duty-warzone/meta/weapons/"
PAUSE_S = 2

# our stat -> (GGRanked's name for it, smallest difference worth listing in percentage points)
STATS = {
    "vertRecoil": ("recoil_vertical", 0.6), "horizRecoil": ("recoil_horizontal", 0.6),
    "vertKick": ("gun_kick_vertical", 0.6), "horizKick": ("gun_kick_horizontal", 0.6),
    "velocity": ("velocity", 0.6), "range": ("ranges_m", 0.6), "sway": ("idle_sway", 1.6),
    "ads": ("ads", 0.9), "adsOut": ("adsOutSpeed", 0.9), "stf": ("stf", 0.9),
    "move": ("walk_speed", 0.9), "adsMove": ("ads_move_speed", 0.9), "fireMove": ("hipFireSpeed", 0.9),
    "crouch": ("crouch_speed", 0.9), "sprint": ("sprint_speed", 0.9),
    "tacSprint": ("tac_sprint_speed", 0.9),
    "hipVertRecoil": ("hip_recoil_vertical", 1.6), "hipHorizRecoil": ("hip_recoil_horizontal", 1.6),
    "hipSway": ("hipIdleSway", 1.6), "hipBob": ("hipGunBob", 1.6),
}  # left out: flinch and ADS gun bob, which GGRanked measures differently, and reload, which it doesn't list.
   # Hipfire gun kick and strafe speed are out too: there CODMunity's published Warzone builds disagree with GGRanked.
TIMES = {"ads": "adsMs", "adsOut": "adsOutMs", "stf": "sprintToFireMs"}
SPEEDS = {"move": "moveSpeedMps", "adsMove": "adsMoveSpeedMps", "fireMove": "firingMoveSpeedMps", "crouch": "crouchSpeedMps", "sprint": "sprintSpeedMps", "tacSprint": "tacSprintSpeedMps"}


def tidy(value):
    value = round(value, 1)
    return int(value) if value == int(value) else value


def plain(name):
    return re.sub(r"(BARREL|ST0CK|GRIP|MAG|762)$", "", re.sub(r"[^A-Z0-9]", "", name.upper()).replace("O", "0"))


def read_page(text, slug):
    """{plain name: {"mp": {stat: text}, "wz": {stat: text}}}"""
    text = re.sub(r"\$R\[\d+\]=?", "", text)
    found = {}
    starts = list(re.finditer(r'\{id:"[^"]+",slot:"[^"]+",name:"((?:[^"\\]|\\.)*)"', text))
    for m, after in zip(starts, starts[1:] + [None]):
        part = text[m.start():after.start() if after else m.start() + 15000]
        sets = {}
        for key, name in (("chips", "mp"), ("chipsDmz", "wz")):
            chips = re.search(r"[,{]" + key + r":\[(.*?)\]", part)
            if chips:
                sets[name] = dict(re.findall(r's:"([^"]*)",value:"([^"]*)"', chips[1]))
        if "wz" in sets:
            found[plain(m[1].replace('\\"', '"'))] = sets
    if len(found) < 15:
        sys.exit(f"{slug}: only {len(found)} attachments found. GGRanked's page layout has probably changed; nothing was written.")
    return found


def read_builds(text, slug, gun, meta):
    """The three most used builds this project can work out, best first, and why any were passed over."""
    text = re.sub(r"\$R\[\d+\]=?", "", text)
    names = {m[0]: (m[1], m[2].replace('\\"', '"')) for m in re.findall(r'\{id:"([^"]+)",slot:"([^"]+)",name:"((?:[^"\\]|\\.)*)"', text)}
    found = re.search(r",builds:\[(.*?)\],attachments:\{computedAt:\d+,windowFrom:\d+,windowTo:(\d+)", text)
    if not found:
        sys.exit(f"{slug}: no build list found. GGRanked's page layout has probably changed; nothing was written.")
    ours = {plain(a["name"]): a for a in gun["attachments"] if a.get("effect") is not None}
    apex = next((a for a in meta if a["slot"] == "Apex"), None)
    builds, skipped = [], []
    for rank, ids, share in re.findall(r"\{rank:(\d+),attachments:\[([^\]]*)\],kills:[\d.]+,killShare:([\d.]+)", found[1]):
        parts, unknown = [], []
        for part in re.findall(r'"([^"]+)"', ids):
            slot, name = names.get(part, ("?", part))
            if slot == "apex" and apex and plain(name) == plain(apex["name"]):
                parts.append({"slot": "Apex", "name": apex["name"]})
            elif slot != "apex" and plain(name) in ours:
                parts.append({"slot": ours[plain(name)]["slot"], "name": ours[plain(name)]["name"]})
            else:
                unknown.append(name)
        if unknown:
            skipped.append(f"#{rank} ({', '.join(unknown)})")
        else:
            builds.append({"rank": int(rank), "killSharePct": round(float(share) * 100, 1), "attachments": parts})
        if len(builds) == 3:
            break
    return builds, skipped, int(found[2])


def read_sprays(text, slug):
    """Where the bare gun points at each of 30 shots, [right, up] in degrees from the first. Attachments aren't in it."""
    text = re.sub(r"\$R\[\d+\]=?", "", text)
    sprays = {}
    for mode, key in (("mw4_wz", "baseSprayDmz"), ("mw4_mp", "baseSpray")):
        found = re.search(r"[,{]" + key + r":(\[\[.*?\]\])", text)
        spray = json.loads(re.sub(r"(?<![\d])\.", "0.", found[1])) if found else []
        if len(spray) != 30 or spray[-1][1] < 2:
            sys.exit(f"{slug}: no 30-shot spray found. GGRanked's page layout has probably changed; nothing was written.")
        sprays[mode] = spray
    return sprays


def percent(value, stat, base):
    """GGRanked's text as a percentage change of the bare Warzone gun."""
    total = 0.0
    for number, unit in re.findall(r"(x?[-+]?[\d.]+)\s*(ms|m/s|%)?", value):
        if number[0] == "x":
            total += (float(number[1:]) - 1) * 100
        elif unit == "ms":
            total += float(number) / base[TIMES[stat]] * 100
        elif unit == "m/s":
            total += float(number) / base[SPEEDS[stat]] * 100
        elif stat in ("ads", "adsOut"):  # written as speed: +6% is 6% faster, so less time
            total += (1 / (1 + float(number) / 100) - 1) * 100
        else:
            total += float(number)
    return total


def our_percent(att, change, stat, wz_base, mp_base):
    """Our Warzone number, by the same rules as listedEffects in index.html."""
    for source in (change.get("fromGGRanked", {}), change.get("effect", {})):
        if stat in source:
            return source[stat] / wz_base[TIMES[stat]] * 100 if stat in TIMES else source[stat]
    value = (att.get("effect") or {}).get(stat, 0)
    if stat in TIMES:
        return value / (mp_base if value < 0 else wz_base)[TIMES[stat]] * 100
    return value


def write_json(doc):
    """Same layout as before: one attachment a line."""
    text = ATT_PATH.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    line = lambda v: json.dumps(v, ensure_ascii=False).replace('{"', '{ "').replace("}", " }").replace("{ }", "{}")
    for slug, gun in doc["guns"].items():
        at = text.index('"warzone": {', text.index(f'"{slug}": {{'))
        at = text.index('"changes": ', at) + len('"changes": ')
        _, end = decoder.raw_decode(text, at)
        barrels = text.index('"checkedBarrels": ', text.index('"warzone": {', text.index(f'"{slug}": {{'))) + len('"checkedBarrels": ')
        _, barrels_end = decoder.raw_decode(text, barrels)
        new_barrels = json.dumps(gun["warzone"]["checkedBarrels"], ensure_ascii=False)
        text = text[:barrels] + new_barrels + text[barrels_end:]
        at, end = (v + len(new_barrels) - (barrels_end - barrels) if barrels < at else v for v in (at, end))
        rows = ",\n".join("     " + line(c) for c in gun["warzone"]["changes"])
        text = text[:at] + (f"[\n{rows}\n    ]" if rows else "[]") + text[end:]
        key = '"keptOverGGRanked": '
        gun_start = text.index(f'"{slug}": {{')
        gun_end = gun_start + len(f'"{slug}": ')
        _, gun_end = decoder.raw_decode(text, gun_end)
        old = text.find(key, gun_start, gun_end)
        kept = gun["warzone"].get("keptOverGGRanked")
        if old >= 0:
            _, end = decoder.raw_decode(text, old + len(key))
            text = text[:old] + key + line(kept or {}) + text[end:]
        elif kept:
            at = text.index('"changes": ', text.index('"warzone": {', gun_start))
            text = text[:at] + key + line(kept) + ",\n    " + text[at:]
    if json.loads(text) != doc:
        sys.exit("The file would not have been written correctly, so it was left alone.")
    ATT_PATH.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--apply", action="store_true")
    action.add_argument("--keep", action="store_true")
    action.add_argument("--builds", action="store_true")
    action.add_argument("--sprays", action="store_true")
    parser.add_argument("--only", default="")
    parser.add_argument("--pages", type=Path)
    args = parser.parse_args()

    doc = json.loads(ATT_PATH.read_text(encoding="utf-8"))
    weapons = json.loads(WEAPON_PATH.read_text(encoding="utf-8"))["weapons"]
    base = {(w["slug"], w["mode"]): w["base"] for w in weapons}
    meta = {w["slug"]: w["loadout"]["attachments"] for w in weapons if w["mode"] == "mw4_wz"}
    popular = json.loads(POPULAR_PATH.read_text(encoding="utf-8")) if POPULAR_PATH.exists() else {"guns": {}}
    sprays = json.loads(SPRAY_PATH.read_text(encoding="utf-8"))["guns"] if SPRAY_PATH.exists() else {}
    only = [s for s in args.only.split(",") if s]
    unknown = [s for s in only if s not in doc["guns"]]
    if unknown:
        sys.exit(f"Unknown gun: {', '.join(unknown)}. Known: {', '.join(doc['guns'])}")
    if args.pages:
        args.pages.mkdir(parents=True, exist_ok=True)

    listed = compared = 0
    for slug in only or doc["guns"]:
        saved = args.pages and args.pages / f"{slug}.html"
        if saved and saved.exists():
            text = saved.read_text(encoding="utf-8")
        else:
            try:
                request = urllib.request.Request(URL + slug, headers={"User-Agent": "gun-number-check/1.0"})
                with urllib.request.urlopen(request, timeout=40) as reply:
                    text = reply.read().decode("utf-8")
            except OSError as error:
                sys.exit(f"{slug}: could not read GGRanked ({error}). Nothing was written.")
            if saved:
                saved.write_text(text, encoding="utf-8")
            time.sleep(PAUSE_S)
        if args.sprays:
            sprays[slug] = read_sprays(text, slug)
            continue
        page, gun = read_page(text, slug), doc["guns"][slug]
        if args.builds:
            builds, skipped, until = read_builds(text, slug, gun, meta[slug])
            popular["guns"][slug] = builds
            popular["until"] = time.strftime("%Y-%m-%d", time.gmtime(until))
            print(f"{slug:15} {len(builds)} builds" + (f", passed over {'; '.join(skipped)}" if skipped else ""))
            continue
        wz_base, mp_base = base[slug, "mw4_wz"], base[slug, "mw4_mp"]
        changes = {c["name"]: c for c in gun["warzone"]["changes"]}
        kept = gun["warzone"].get("keptOverGGRanked", {})
        missing = []
        for att in gun["attachments"]:
            name = att["name"]
            if att["slot"] in ("Apex", "Ammunition") or att.get("effect") is None:
                continue
            theirs = page.get(plain(name))
            change = changes.get(name, {})
            if args.apply and att["slot"] == "Barrel" and theirs and theirs["wz"] and name not in gun["warzone"]["checkedBarrels"]:
                gun["warzone"]["checkedBarrels"].append(name)
            if not theirs or not theirs["wz"]:
                if att["effect"]:
                    missing.append(name)
                continue
            for stat, (key, tolerance) in STATS.items():
                value = theirs["wz"].get(key)
                # Missing from both of its sets while we have a number: it just doesn't list that one
                if value is None and key not in theirs["mp"]:
                    continue
                new = percent(value, stat, wz_base) if value else 0
                old = our_percent(att, change, stat, wz_base, mp_base)
                compared += 1
                seen = kept.get(name, {})
                if abs(new - old) <= tolerance or (stat in seen and abs(seen[stat] - new) <= tolerance):
                    continue
                listed += 1
                in_game = change.get("fromOwner") and stat in change["effect"]
                print(f"{slug:15} {name:28} {stat:14} ours {old:+6.1f}%   GGRanked {new:+6.1f}%{'   (ours is from your game)' if in_game else ''}")
                if args.keep:
                    gun["warzone"].setdefault("keptOverGGRanked", kept).setdefault(name, {})[stat] = tidy(new)
                if args.apply and not in_game:
                    if not change:
                        change = changes[name] = {"name": name, "effect": {}}
                        gun["warzone"]["changes"].append(change)
                    exact = new / 100 * wz_base[TIMES[stat]] if stat in TIMES else new
                    change.setdefault("fromGGRanked", {})[stat] = round(exact) if stat in TIMES else tidy(exact)
                    change["effect"].pop(stat, None)
                    seen.pop(stat, None)
        if missing:
            print(f"{slug:15} no Warzone numbers on GGRanked: {', '.join(missing)}")

    if args.sprays:
        rows = ",\n".join(f'  {json.dumps(slug)}: {{\n' + ",\n".join(f'   "{mode}": {json.dumps(spray)}' for mode, spray in modes.items()) + "\n  }" for slug, modes in sprays.items())
        about = json.dumps("Bare gun, 30 shots, [right, up] in degrees from the first shot. Checked with validate_sprays.py.")
        SPRAY_PATH.write_text(f'{{\n "source": {json.dumps(URL)},\n "about": {about},\n "readOn": "{time.strftime("%Y-%m-%d", time.gmtime())}",\n "guns": {{\n{rows}\n }}\n}}\n', encoding="utf-8")
        print(f"{len(sprays)} guns written; now run python3 sync_page.py")
        return
    if args.builds:
        popular = {"source": URL, "about": "Most used Warzone builds over the 7 days before 'until' (UTC). killSharePct is the share of that gun's kills.",
                   "until": popular["until"], "guns": popular["guns"]}
        text = json.dumps(popular, ensure_ascii=False, indent=1)
        text = re.sub(r"\{\s+\"slot\": (.*?),\s+\"name\": (.*?)\s+\}", r'{ "slot": \1, "name": \2 }', text)
        POPULAR_PATH.write_text(text + "\n", encoding="utf-8")
        print("\nWritten; now run python3 sync_page.py")
        return
    if args.apply or args.keep:
        write_json(doc)
    done = " Written; now run python3 sync_page.py" if args.apply else " Remembered." if args.keep else ""
    print(f"\n{compared} numbers compared, {listed} differ.{done if listed else ''}")


if __name__ == "__main__":
    main()
