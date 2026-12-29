# Modern Warfare 4 Weapon Comparator (`cod-gun-compare`)

Interactive **Call of Duty: Modern Warfare 4** weapon comparison tool and December 2026 Season 1 Reloaded telemetry dataset covering **all 18 MW4 Assault Rifles (9), SMGs (6), and LMGs (3)** across **MW4 Multiplayer (`100 HP`)** and **Warzone Battle Royale (`300 HP`)**.

## Core Comparison Pillars
1. **Time-to-Kill (TTK) & Body-Zone Hit-Mix**:
   - Range drop-off TTK curves (`0–55m` Multiplayer / `0–80m` Warzone BR), defaulting to **`100% Upper Chest`** (matching published CODMunity & WZStats baselines).
   - Interactive **Body-Zone Hit-Mix** presets (`100% Upper Chest`, `Estimated 8-Zone Mix` [clearly labeled as an illustrative estimate], `1 Head + Chest`, `100% Head`, `100% Limbs`) plus linked percentage sliders (`Head %`, `Chest %`, `Limbs %`).
   - Exact **per-shot probability distribution (`P(K = k)`)** expected TTK & Shots-to-Kill (including exact multi-round burst timing `836 RPM` intra-burst + `207 ms` burst delay on base `HYEON BURST`), avoiding false breakpoint cliffs from naive damage averaging.
   - Automatic **1-Headshot Breakpoint** savings calculation and optional `+ ADS Time` and `+ Bullet Travel Time` toggles.
2. **Mobility & Handling**:
   - Normalized `0–100` Mobility score combining Sprint Speed (`m/s`), ADS Strafe Speed (`m/s`), ADS Speed (`ms`), and Sprint-to-Fire (`ms`).
3. **Accuracy & Recoil (no synthetic paths)**:
   - **Wall-spray summary**: CODMunity's captured net end-of-mag displacement (Climb %, Left/Right Drift %) plus a Spread % scatter circle, for both Base Weapon and Meta Loadout. This is a *summary vector, not a per-shot path*: no public source publishes per-bullet `(x, y)` pattern coordinates, so none are drawn.
   - **Gunsmith tab**: learnable view-kick (`ADS Vertical/Horizontal Recoil Control`, `°/s`) vs. random per-shot deviation (`ADS Gun Kick`, `°/s`, and Idle Sway `°`).
   - Bullet Velocity (`m/s`) with hitscan range = velocity / 20 (first 50 ms tick); travel delay is only added beyond that range.
4. **Damage / Clip & Sustain**:
   - Hit-zone adjusted Damage per Magazine, realistic Kills/Downs per Clip at configurable hit accuracy (`35%–100%`), Reload Time (`s`), and Sustained DPM.
5. **Base vs. Meta Loadout & Bar Charts / Table Matrix**:
   - Every profile has two full stat snapshots: `base` (no attachments) and `build` (the current 5–6 attachment meta loadout, with slot, attachment name, unlock level, Apex flag and CODMunity build code).
   - The Head-to-Head Telemetry Matrix toggles between **Bar Charts** (default visual comparison) and **Table** (raw numbers).

## Data Sources & Audit (Dec 2026, Season 1 Reloaded)
| Data | Source |
|---|---|
| Damage profiles (8 zones, 2–4 range brackets), RPM, velocity, ADS/StF, movement, recoil/gun kick `°/s`, mag, reload | WZStats Gunsmith API (`app.wzstats.gg/wz2/loadout-builder/context`), recomputed with WZStats' own attachment-modifier engine and cross-checked against CODMunity |
| Wall-spray Climb / Drift / Spread & 3-rd Burst timing | CODMunity weapon pages (`codmunity.gg/weapon/mw4/<slug>`) |
| Recoil & hitscan mechanics | Sym.gg + WZStats engine |

**Main fixes from the audit:** MP ADS speeds for LMGs and SMGs had been copied from Warzone and were too fast (LMGs are actually 368–469 ms with the build); PATRIOT XMR is a 4-shot MP kill (`279 ms`) at every range and a 7-shot Warzone chest kill (`558 ms`); KASTOV 762's 2nd MP range bracket is still a 4-shot kill; VEL 46 and X-58 NYX have 4 MP range brackets; ODEN headshot multiplier is now 1.48×; base `HYEON BURST` uses real 3-round burst timing (`836 RPM` intra-burst, `207 ms` burst delay, `513` effective RPM → `144 ms` MP / `701 ms` WZ) rather than WZStats' `375 RPM` placeholder; and WZStats' Warzone `HYEON AUTO` conversion was patched with its missing +23% fire-rate modifier (`649 ms` WZ / `260 ms` MP, flagged `verified_cross_patched`).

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
