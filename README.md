# Modern Warfare 4 Weapon Comparator (`cod-gun-compare`)

Interactive **Call of Duty: Modern Warfare 4** weapon comparison tool and December 2026 Season 1 Reloaded telemetry dataset covering **all 18 MW4 Assault Rifles (9), SMGs (6), and LMGs (3)** across **MW4 Multiplayer (`100 HP`)** and **Warzone Battle Royale (`300 HP`)**.

## Core Comparison Pillars

**Pages:** tabs at the top switch between Guns (picking guns, winners and scores), Kill time, Aim, Recoil, Magazine and All stats. The build optimizer adds a Build page and uses the same others. Settings such as health, range, skill and hit mix sit on every page they affect and keep one shared value. On-page text stays short; [METHOD.md](METHOD.md) has the full explanation.

1. **Time-to-Kill (TTK), 8-Zone Mix Default & Monte Carlo Aiming-Circle Variability**:
   - Range drop-off TTK curves (`0–55m` Multiplayer / `0–80m` Warzone BR), defaulting to **`8-Zone Mix`** across exact per-zone integer damages (`P(K = k)` exact expected shots-to-kill, with explanations tucked into compact tap-to-open dropdowns).
   - **Monte Carlo Kill-Time Simulator (`5,000` fights/gun)**: Aims at the **Mid-Upper Chest** and shows how often each kill time happens, shots fired, average, and the typical (`P10–P90`) range. A switch picks the aim model:
     - **Each gun's own aim** (default): *Spread* is how much one spray strays from the usual pattern: a smooth wander sized from the wall band (bare gun's capture, narrowed by 0.45 of the build's recoil cut). There is no per-bullet scatter. *Recoil path* follows GGRanked's spray, split into steady *pull* and side-to-side *wobble*. The player pulls straight down (**Recoil control** = share of the exact climb rate, default 80%; direction off by up to ±15° each fight) and counters part of the sideways pattern from memory (**Pattern knowledge**, default 40%, 0% for Untrained). Visible error is corrected in bursts: the first after a **Reaction** delay (default 200 ms), later ones from a view 0.65 of a reaction old, at most one every 1.5 reactions, and only when the sights are off the chest or about to leave it. **Precision** (default 80%) sets how much of the error each burst fixes and how much the stick strays. Players expect half of the movement they see to carry on (assumed). A table shows each gun's hit rate over a 30-shot spray and shots lost to recoil at 10–50 m. Error grows with range, shots off the body miss, and empty magazines reload. Each gun shows hit rate, spread, pull, wobble and the time its path costs. The timing comes from studies of hand and joystick tracking, not shooters; the Untrained, Average, Good and Pro settings are estimates. Past the last traced shot the swing repeats. The table shows the points lost to swings.
     - **Same aim for all**: identical shots inside the aiming circle for every gun. Off-body shots inside the circle miss; shots outside it are redrawn.
     - **This is a model, not measured hit rates.** Assumed: recoil control, reaction time, `0.45 m` target circle, `80°` horizontal view while aiming (iron sights or a 1x optic, ADS FOV Independent), a 5-shot wander length. Shot timing isn't assumed: GGRanked's sprays have a point for every shot. Only the user's own traces, when switched on, need it (height grows with shots^0.8).
   - **Aim point**: *Head*, *Upper torso*, *Middle* (mid chest, the default), *Low* (stomach) or *Best for each gun*, which tries about 45 points on 400 fights per gun and distance and keeps the fastest average kill. Applies to the target, kill times, distance chart, hold table and optimizer.
   - **Kill time by distance**: the same simulator at every distance (800 fights each, worked out in the background). *Spread* stands an upright bar at each distance for the middle 8 in 10 kills, *Kill time* draws the averages, and *Gap to fastest* shows how far behind each gun is. Press a gun in the list for its full shape. One **Range** setting drives the chart marker, the list of averages and the shots-to-kill bars; pressing the chart sets it too. The scale stops at about 3.5 times the fastest kill. It also compares builds in the optimizer.
   - **User-Provided Data Priority (noted per gun)**: Six ARs (`HAN 86`, `M4`, `KASTOV 762`, `PATRIOT XMR`, `AXION`, `CRONEN SQUALL`) have direct in-game Gunsmith data. In **Warzone** their `RPM`, range brackets and 8-zone damages are all user data. In **Multiplayer** only `RPM` and recoil are user data; ranges and damages come from WZStats. The other 12 guns use WZStats / CODMunity. Every gun card and matrix row shows which applies.
2. **Full Gunsmith Mobility (7 Speeds) & Handling (5 Timings)**:
   - *Bars* or *Radar* on the All stats page. Each radar spoke shows a gun as a share of the best one in the picked classes, all on the same scale; further out is better, and pressing a gun shows its numbers.
   - Normalized `0–100` score incorporating `Sprint Speed`, `Tactical Sprint Speed (+ Duration)`, `Base Move Speed`, `ADS Move Speed`, `Firing Move Speed`, `Hip Strafe Speed`, `Crouch Speed`, `ADS In Speed`, `ADS Out Speed`, `Sprint-to-Fire`, and `Raise + Drop Swap Speed`.
3. **Accuracy, Ballistics & Wall-Grid Recoil**:
   - **Which pattern a gun uses**: all 18 guns use GGRanked's 30-shot spray of the bare gun (`data/recoil_sprays.json`, separate for Warzone and Multiplayer), the owner's choice on 2027-01-01. It is turned into wall slats (1.62 per degree, from the user's five wall traces) and changed by the build's recoil stats. The band width comes from the user's traces (`AXION`, `M4`, `KASTOV 762`, `HAN 86`, `PATRIOT XMR`), CODMunity's bare captures, or gun kick and sway for the 3 LMGs. Switching *GGRanked patterns* off shows the five traces instead. Checked with `validate_sprays.py`. CODMunity's end points remain in the matrix for comparison.
   - **How attachments change a pattern**: one rule for every gun and mode. The bare pattern is multiplied by what the build's own recoil stats keep: up-down by Vertical Recoil, side-to-side by Horizontal Recoil. The spread band shrinks less: 0.55 + 0.45 × the recoil kept. CODMunity's separate meta-build captures aren't used for this (they used other builds), except for `HYEON BURST`, which has no bare capture. Checked with `validate_recoil_method.py` against CODMunity's bare and meta captures of 13 guns: climb correlation 0.92, average miss 7 points; sideways drift misses by about 17 points; spread by about 16. For the `AXION`, CODMunity's full curves were also compared: the build makes the same turns as the bare gun, only smaller. The other guns' swings haven't been compared.
   - **Views**: *Together* draws every picked gun on one wall, *Separate* gives each its own small wall on the same scale, *Gunsmith °/s* shows the raw recoil stats.
   - **Accuracy score**: all 18 guns are scored from a wall pattern plus Gunsmith sway, bob, flinch and hipfire, so the scores are comparable. Before 2027-01-01 only the 5 traced ARs were.
   - **Full Gunsmith ADS & Hip Accuracy**: `ADS Vertical/Horizontal Recoil Control` (`°/s`), `ADS Vertical/Horizontal Gun Kick` (`°/s`), `ADS Idle Sway` (`°/s`), `ADS Gun Bob` (`°`), `Hip Recoil & Gun Kick` (`°/s`), `Flinch Received` (`x`), `Muzzle Velocity` (`m/s`, hitscan = `velocity / 20`), and `Bullet Penetration` (`in`).
4. **Damage / Clip, Reserves & Loadout Sustain**:
   - Hit-zone adjusted Damage per Magazine, `Reserves` & **Total Loadout Damage (`Mag + Reserves`)**, realistic Kills/Downs per Clip (`35%–100%` hit rate), `Reload Speed` (`s`), `Sustained DPM`, and `Flinch Infliction` (`x`).
5. **Base vs. Meta Loadout (Up to 6 Guns) & Bar Charts / Table Matrix**:
   - Every profile has two full 36-stat snapshots: `base` (verified in-game 0-attachment Gunsmith) and `build` (attachment-recomputed 5–6 attachment meta loadout). Compare up to 6 weapons simultaneously (including a 1-click **5 ARs** preset).
   - **All stats** groups start closed; press one, or *Open all*. It toggles between **Bar Charts** (default visual comparison) and **Table** (raw numbers).
6. **Build Optimizer**:
   - Pick a gun, choose up to 5 attachments plus an Apex, and compare the bare gun, the meta build, your build and your saved builds (up to 6) on the same charts as the gun comparison. **Attachment adjustments** lists what each attachment changes and the build's total. **All stats by build** has a row per stat and a column per build. Pointing at an attachment shows the stats it changes; on a touch screen they're listed under its name. Save adds the build to the gun comparison. On the Guns page, *Your builds* adds or removes saved builds, and *Build a gun* or a gun's *Edit* opens the same attachment picker there. Optimize checks every legal combination, drops those that another build matches or beats on every stat, and simulates the rest.
   - Attachment numbers (`data/attachments.dec2026.json`, 18 guns) come from COD Central's build maker. Five it lacks come from COD Loadout, which republishes CODMunity's numbers; they are marked in the file. They are multiplayer values, corrected where a Warzone meta build showed a difference. 19 barrels on the HAN 86, M4, HYEON BURST and KASTOV 762 use Warzone numbers read from the owner's in-game video. Nine AXION, five M4, three HAN 86, five PATRIOT XMR, six KASTOV 762, seven CRONEN OSPREY, four HYEON BURST, five CRONEN SQUALL, six ODEN and four CSG-35 attachments, and most changed FINN LMG, APOC-338, TYPE 73, PPSH-41, VEL 46, WZ55 STRIGA, X-58 NYX and ISO NIGHTSHADE ones, use Warzone numbers from the CODMunity app. Warzone barrels that couldn't be checked are marked "multiplayer number". The editor for these numbers was removed on 2027-01-01; an attachment that isn't listed can still be added with its own numbers. Everything else was compared with GGRanked's Warzone gun pages on 2027-01-01, and 231 numbers on 153 attachments were corrected from them.
   - **Popular builds**: the three most used Warzone builds per gun on GGRanked (`data/popular_builds.json`) can be opened in the optimizer, compared, and picked on a gun's card. Builds with a part this project has no numbers for are passed over (KASTOV 762's #1; TYPE 73 has none).
   - Percentages add up, except bullet velocity and damage range, which multiply. This was worked out from the dataset's base and meta totals.

## Data Sources & Audit (Dec 29, 2026, Season 1 Reloaded)
| Data | Source |
|---|---|
| Multi-clip base recoil S-curves & spread ribbons | Direct firing-range 4–5 clip wall-spray screenshots calibrated to horizontal wall slats & vertical seam (`data/input/traced_ar_wall_recoil.csv`) |
| Base Gunsmith 36-field telemetry & 8-zone mannequin | Direct in-game Season 1 Reloaded Gunsmith screenshots (`HAN 86`, `M4`, `KASTOV 762`, `PATRIOT XMR`, `AXION`, `CRONEN SQUALL`) + WZStats Gunsmith API & CODMunity live mirror |
| Wall-spray Climb / Drift / Spread & 3-rd Burst timing | CODMunity weapon pages (`codmunity.gg/weapon/mw4/<slug>`) |
| Attachment modifiers, recoil & hitscan mechanics | WZStats `Calc` Gunsmith modifier engine + Sym.gg |

**Main fixes from the audit:** In-game AR screenshots caught post-Dec-3 Season 1 Reloaded updates missed by WZStats (`AXION` Warzone velocity `880 → 900 m/s`, ADS recoil `13.7/48.9 → 9.6/45.3 °/s`, gun kick `2.8/17.6 → 1.0/16.8 °/s`; `PATRIOT XMR` ADS recoil `14.4/52.6 → 7.8/51.2 °/s`, horiz gun kick `2.7 → 1.8 °/s`, and `SO 898F 19"` `-18%` recoil buff; `CRONEN SQUALL` Warzone mid/long base brackets `34` @ `38–62m` & `29` @ `62+m`; Warzone AR `Flinch Infliction` `0.71x` / `0.77x` & `Flinch Received` `0.21x`), plus Dec 14–15 `CRONEN OSPREY` MP range buff (`30.2m / 44.8m`) and `HAN 86` MP `1.35×` headshot buff, real MP LMG/SMG ADS speeds, and base `HYEON BURST` 3-round burst timing (`144 ms` MP / `701 ms` WZ).

### Provenance flags (`provenance.recoilStatus`)
- `user_wall_traced` — 5 ARs (`AXION`, `M4`, `KASTOV 762`, `HAN 86`, `PATRIOT XMR`): 16-knot firing-range wall-slat S-curves & spread ribbons scaled by exact Gunsmith attachment modifiers.
- `wall_captured` — 9 guns (3 ARs + all 6 SMGs): CODMunity Base + Meta Loadout net end-of-mag vectors.
- `loadout_captured_only` — `HYEON BURST`: only the `Hyeon Auto` conversion is wall-captured; the base 3-round burst is not.
- `gunsmith_only` — `FINN LMG`, `APOC-338`, `TYPE 73`: no published wall-spray capture yet; only Gunsmith `°/s` values are shown.

## Complete MW4 Roster Included (18 Weapons × 2 Modes)
- **Assault Rifles (9)**: `AXION`, `CRONEN OSPREY`, `M4`, `HYEON BURST`, `KASTOV 762`, `PATRIOT XMR`, `ODEN`, `HAN 86`, `CRONEN SQUALL`
- **SMGs (6)**: `ISO NIGHTSHADE`, `VEL 46`, `CSG-35`, `PPSH-41`, `X-58 NYX`, `WZ.55 STRIGA`
- **LMGs (3)**: `FINN LMG`, `APOC-338`, `TYPE 73`

## Files
- `index.html` — Self-contained interactive web comparator (open in any browser or serve via GitHub Pages; no outside files needed). Its gun data and Tailwind CSS are generated by `sync_page.py`, so don't edit those blocks by hand.
- `data/weapons.dec2026.json` — Audited Season 1 Reloaded dataset (36 profiles, base + build, provenance). **The source of truth: edit this one.**
- `data/weapons.dec2026.csv` — Flat spreadsheet export for Excel / Google Sheets / Python notebooks.
- `data/input/` — Reference copies of the user wall traces, and a template for recording new ones. Not read by any code.
- `sync_page.py` — Copies the JSON into `index.html`; `--check` reports whether they match; `--styles` rebuilds the CSS (needs Node/npm).
- `check_warzone.py` — After a game patch, compares the Warzone attachment numbers with GGRanked's and lists the differences; `--apply` takes them, `--keep` keeps ours.
- `validate_sprays.py` — Checks GGRanked's sprays against the user's traces and CODMunity's captures.
- `validate_recoil_method.py` — Scores rules for turning a bare recoil pattern into a build's pattern against CODMunity's captures.
- `export_csv.py` — Schema validator and JSON-to-CSV exporter (`python3 export_csv.py`); asserts all 36 profiles, damage brackets, loadouts and provenance fields.
- `HANDOFF.md` — Current state for whoever works on the repo next.

After changing the JSON: `python3 export_csv.py && python3 sync_page.py`
