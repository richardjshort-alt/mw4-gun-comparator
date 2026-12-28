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
3. **Accuracy & Recoil (no synthetic paths)**:
   - **Wall-spray summary**: CODMunity's captured net end-of-mag displacement (Climb %, Left/Right Drift %) plus a Spread % scatter circle, for both Base Weapon and Meta Loadout. This is a *summary vector, not a per-shot path*: no public source publishes per-bullet `(x, y)` pattern coordinates, so none are drawn.
   - **Gunsmith tab**: learnable view-kick (`ADS Vertical/Horizontal Recoil Control`, `°/s`) vs. random per-shot deviation (`ADS Gun Kick`, `°/s`, and Idle Sway `°`).
   - Bullet Velocity (`m/s`) with hitscan range = velocity / 20 (first 50 ms tick); travel delay is only added beyond that range.
4. **Damage / Clip & Sustain**:
   - Hit-zone adjusted Damage per Magazine, realistic Kills/Downs per Clip at configurable hit accuracy (`35%–100%`), Reload Time (`s`), and Sustained DPM.
5. **Base vs. Meta Loadout toggle**:
   - Every profile has two full stat snapshots: `base` (no attachments) and `build` (the current 5–6 attachment meta loadout, with slot, attachment name, unlock level, Apex flag and CODMunity build code).

## Data Sources & Audit (Dec 2026, Season 1 Reloaded)
| Data | Source |
|---|---|
| Damage profiles (8 zones, 2–4 range brackets), RPM, velocity, ADS/StF, movement, recoil/gun kick `°/s`, mag, reload | WZStats Gunsmith API (`app.wzstats.gg/wz2/loadout-builder/context`), recomputed with WZStats' own attachment-modifier engine and checked against WZStats' rendered stat pages |
| Wall-spray Climb / Drift / Spread | CODMunity weapon pages (`codmunity.gg/weapon/mw4/<slug>`) |
| Recoil & hitscan mechanics | Sym.gg + WZStats engine |

**Main fixes from the audit:** MP ADS speeds for LMGs and SMGs had been copied from Warzone and were too fast (LMGs are actually 368–469 ms with the build); PATRIOT XMR is a 4-shot MP kill at every range; KASTOV 762's 2nd MP range bracket is still a 4-shot kill; VEL 46 and X-58 NYX have 4 MP range brackets; ODEN headshot multiplier is now 1.48×; the WZStats Warzone `HYEON AUTO` conversion was missing its +23% fire-rate modifier and was cross-patched (flagged `verified_cross_patched`).

### Provenance flags (`provenance.recoilStatus`)
- `wall_captured` — 14 guns (8 ARs + all 6 SMGs): Base + Meta Loadout wall sprays.
- `loadout_captured_only` — HYEON BURST: only the Hyeon Auto conversion is captured; the base 3-round burst is not.
- `gunsmith_only` — FINN LMG, APOC-338, TYPE 73: no published wall-spray capture yet; only Gunsmith `°/s` values are shown.

## Complete MW4 Roster Included (18 Weapons × 2 Modes)
- **Assault Rifles (9)**: `AXION`, `CRONEN OSPREY`, `M4`, `HYEON BURST`, `KASTOV 762`, `PATRIOT XMR`, `ODEN`, `HAN 86`, `CRONEN SQUALL`
- **SMGs (6)**: `ISO NIGHTSHADE`, `VEL 46`, `CSG-35`, `PPSH-41`, `X-58 NYX`, `WZ.55 STRIGA`
- **LMGs (3)**: `FINN LMG`, `APOC-338`, `TYPE 73`

## Files
- `index.html` — Self-contained interactive web comparator (zero build step; open in any browser or serve via GitHub Pages).
- `data/weapons.dec2026.json` — Audited Season 1 Reloaded dataset (36 profiles, base + build, provenance).
- `data/weapons.dec2026.csv` — Flat spreadsheet export for Excel / Google Sheets / Python notebooks.
- `export_csv.py` — Schema validator and JSON-to-CSV exporter (`python3 export_csv.py`); asserts all 36 profiles, damage brackets, loadouts and provenance fields.
