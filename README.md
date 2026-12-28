# Modern Warfare 4 Weapon Comparator (`cod-gun-compare`)

Interactive **Call of Duty: Modern Warfare 4** weapon comparison tool and December 2026 Season 1 Reloaded telemetry dataset covering **all 18 MW4 Assault Rifles (9), SMGs (6), and LMGs (3)** across **MW4 Multiplayer (`100 HP`)** and **Warzone Battle Royale (`300 HP`)**.

## Core Comparison Pillars
1. **Time-to-Kill (TTK) & Body-Zone Hit-Mix**:
   - Range drop-off TTK curves (`0–55m` Multiplayer / `0–80m` Warzone BR).
   - Interactive **Body-Zone Hit-Mix** presets (`100% Chest`, `1 Headshot + Chest`, `Realistic 15/55/30`, `100% Head`, `100% Limbs`) plus linked percentage sliders (`Head %`, `Chest %`, `Limbs %`).
   - Automatic **1-Headshot Breakpoint** savings calculation (highlighting rifles like the `ODEN`, `KASTOV 762`, and `CRONEN SQUALL` where a single headshot drops Shots-to-Kill).
   - Optional `+ ADS Time` and `+ Bullet Travel Time` toggles.
2. **Mobility & Handling**:
   - Normalized `0–100` Mobility score combining Sprint Speed (`m/s`), ADS Strafe Speed (`m/s`), ADS Speed (`ms`), and Sprint-to-Fire (`ms`).
3. **Accuracy & Recoil Vector**:
   - Normalized `0–100` Accuracy score plus a 1.5-second uncompensated vertical climb vs. horizontal drift trajectory plot (`°/s` + Gun Kick) and Bullet Velocity (`m/s`).
4. **Damage / Clip & Sustain**:
   - Hit-zone adjusted Damage per Magazine, realistic Kills/Downs per Clip at configurable hit accuracy (`35%–100%`), Reload Time (`s`), and Sustained DPM.

## Complete MW4 Roster Included (18 Weapons × 2 Modes)
- **Assault Rifles (9)**: `AXION`, `CRONEN OSPREY`, `M4`, `HYEON BURST`, `KASTOV 762`, `PATRIOT XMR`, `ODEN`, `HAN 86`, `CRONEN SQUALL`
- **SMGs (6)**: `ISO NIGHTSHADE`, `VEL 46`, `CSG-35`, `PPSH-41`, `X-58 NYX`, `WZ.55 STRIGA`
- **LMGs (3)**: `FINN LMG`, `APOC-338`, `TYPE 73`

## Files
- `index.html` — Self-contained interactive web comparator (zero build step; open in any browser or serve via GitHub Pages).
- `data/weapons.dec2026.json` — Structured Season 1 Reloaded (Dec 25–27, 2026) telemetry dataset.
- `data/weapons.dec2026.csv` — Flat spreadsheet export for Excel / Google Sheets / Python notebooks.
- `export_csv.py` — Schema validator and JSON-to-CSV exporter (`python3 export_csv.py`).
