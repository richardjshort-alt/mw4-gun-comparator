# Handoff

Read this first; update it last. The owner switches between AI agents, and only one edits at a time.

## Before you start
1. Run `git status` and `git fetch`. Treat uncommitted changes as another agent's unfinished work: don't discard, stash or overwrite them.
2. Run `python3 sync_page.py --check`. It should say the page matches the data.

## Rules that are easy to break
- `data/weapons.dec2026.json` is the source of truth. After editing it, run `python3 export_csv.py && python3 sync_page.py`.
- Don't hand-edit the `_RAW_PACKED` data or the `TAILWIND` block in `index.html`; both are generated.
- After using a Tailwind class the page didn't have before, run `python3 sync_page.py --styles`, or it will have no effect.
- If `sync_page.py` stops on an unknown field, add it to the keep or omit list there. Don't bypass it: burst timing was once lost from the page this way.
- There is no automated test suite. Open the page and check both modes and both loadout views.

## Owner's decisions (Dec 29, 2026)
- **Recoil source:** the owner's wall patterns take priority, then CODMunity. The page must always show which is used.
- **Accuracy score:** keep the two formulas (wall trace for 5 ARs, Gunsmith °/s for 13 guns) and show a warning.
- **Simulator misses:** shots inside the aiming circle but off the body are drawn as misses and count as wasted shots.
- **Custom guns:** default to no wall pattern, and keep their own stats when one is inherited.
- **Stage 2 simulator:** scale spread by gun kick and sway; the shape of the recoil path must count too; 80% recoil control by default; spread grows with range; wall traces recorded at 110° FOV; keep the Stage 1 version behind a switch.
- **Delivery:** once checks pass, push finished work to the working branch and straight to `main` (owner's choice, 2026-12-29). No pull request unless asked.
- **Questions:** put choices in a page with buttons and a recommended option, where the agent can.

## Current state
- Done: Hyeon Burst timing restored, page/data sync and check, built-in styles, CODMunity fallback with labels, custom gun fix, accuracy warning, README corrections, simulator misses and redesigned kill-time chart.
- Done and merged into `main`: Stage 2 simulator. Don't retune `AIM_MODEL` / `getWander` without asking the owner.
- `WZ.55 STRIGA` base vertical gun kick (298.3 °/s, about 5x any other gun) matches what other stat sites list, checked 2026-12-29 through search summaries only (the sites can't be opened from the cloud session, and may share one source). Not checked in game. Keep the value. The simulator caps kick at 60 °/s: that predicts a wall spread of 1.95% against CODMunity's measured 1.9%, while uncapped predicts 4.9%.
- Recoil control was rebuilt at the owner's request (`simulateAimPaths`): steady hold against the average direction ±15°, delayed corrections, reaction and precision sliders. The owner called those hit rates "about right", then asked for the player to adjust their hold mid-spray, which raised most SMGs (AXION 25 m stayed 72%, ISO NIGHTSHADE 24% to 42%). The owner hasn't judged the new rates yet. The Average/Good/Pro buttons are estimates. Ask before retuning.
  - Fixed after the owner spotted it: corrections used to chase where the gun was one reaction ago, which left M4 sideways swings bigger than no correction at all, whatever the skill. The player now follows the gun's drift, scaled by Precision. Good, 25 m Warzone: AXION 75%, M4 69%, ISO NIGHTSHADE 48%. The owner hasn't judged these rates yet.
  - Then, at the owner's request (direction changes must cost accuracy, vertical guns must be easiest): reversals take one extra reaction to believe (`trustReactions`), sideways error below the gun's own random spread is ignored, swings repeat past the traced shots, and untraced guns get an estimated swing (marked `~`). This replaces the rates above. Good, 25 m Warzone: AXION 76%, M4 68%, KASTOV 762 69%, HAN 86 67%, ISO NIGHTSHADE 36%, X-58 NYX 37%. The ignore-small-error rule was picked from seven variants partly because it matches the owner's experience; it isn't measured.
  - The M4 still loses about 10 points to swing at 25 m, because its trace hooks left then right within the first 10 shots. The owner has been asked to check that against the game.
  - Latest (replaces the rates above): the owner asked what the random spread came from. It was an assumed scatter on every bullet, so it was replaced by a smooth per-spray wander sized from the wall bands (`getWander`, `wanderScale`), and the old spread setting became first-shot aim, which the skill buttons set. The owner confirmed that the M4's early left-right hook is real but says pulling straight down still hits, so the player now corrects sideways only once the sights leave the chest. Good, 25 m Warzone: AXION 91%, M4 84%, HAN 86 95%, ISO NIGHTSHADE 51%. Not judged by the owner yet.
  - The owner then confirmed the traces were recorded while aiming (iron sights or a 1x optic) with ADS FOV set to Independent, so `metresPerSlat` now uses an 80° horizontal view while aiming instead of 110° with a guessed 1.35x zoom. The 80° comes from settings guides for earlier Call of Duty games, not a measurement in MW4. This replaces the rates above. Good, 25 m Warzone: HAN 86 97%, KASTOV 762 96%, AXION 95%, M4 91%, PATRIOT XMR 91%, ISO NIGHTSHADE 62%. Not judged by the owner yet.
  - The owner then said the M4 should be the most accurate traced AR after recoil control. Two faults were fixed: the player started each spray knowing the gun's exact sideways drift (now they pull straight down and must notice drift), and accuracy was only counted up to the kill, which hid the late pattern of hard hitters (the range table now scores a 30-shot spray, `sprayPct`). Good, 30-shot spray, 25 m Warzone meta builds: AXION 92%, M4 89%, PATRIOT XMR 84%, HAN 86 81%, KASTOV 762 57%.
  - The AXION still beats the M4, against the owner's experience. It isn't the aiming: removing the M4's swing completely left it behind (93% to 95%), because it fires faster and climbs a little more per spray, and its swing is as wide as the AXION's over the first 20 shots. All traces are of bare guns and scaled to the meta build by listed recoil. No M4-only bonus was added. The owner has been asked for meta-build traces of both.
  - How attachments change a traced path is **assumed, not established**: the bare trace is shrunk by the listed vertical and horizontal recoil. CODMunity can't settle it. Its currently listed Warzone builds differ from ours (search summaries, 2026-12-29), so comparing our builds with its captures (correlation 0.73, 13 points average miss) wasn't a fair test. With its own listed builds, listed against recorded climb kept is AXION 52% / 45%, HAN 86 74% / 59%, PATRIOT XMR 66% / 54%, KASTOV 762 73% / 80%. The captures are from November and may use older builds, some builds have a 4x optic, and the figures are % of screen, so zoom may distort them.
  - Public research, 2026-12-29:
    - **Listed percentages add up (they don't multiply).** All 72 build readings are whole percentages of the bare gun. M4 (30+6+10), HAN 86 (30+6+10) and PATRIOT XMR (30+6+18) give 54%, 54% and 46% of bare recoil, matching exactly; multiplying would give 59%, 59% and 54%. The readings come from WZStats, whose bare M4 figures match the game.
    - 32 of 36 builds cut horizontal and vertical recoil equally.
    - Not found for MW4: how a listed cut changes the path on the wall. In fan analysis of much older games (Denkirson forum, seen only through search), each shot kicks at a random speed between a minimum and maximum while a separate centering force pulls back. If MW4 works that way and attachments cut only the kick, the climb would fall by more than listed. sym.gg (older Warzone) says some attachments change recoil only for the first or later shots.
    - The official December Season 1 Reloaded notes cut full-auto firing sway by about 30% (seen through search). CODMunity's November captures are older than that, so don't tune to them. The owner's traces are dated 2026-12-28.
  - The owner called this the basis of the whole analysis. Proposed test, down to 10 magazines: 5 sprays each with a 30-round magazine, same wall and distance as the bare traces. M4 + Locus PX3 Canted, FSS IS300, 16" Highmark, Demo HVR2 Stock: predicted climb 6.5 slats, width 0.8. AXION + Locus, IS300, Dc-Forge 40, TA Harrow Stock: 5.9 and 1.1. Don't tune the attachment scaling before the results.
  - The owner approved a cloud environment named `mw4-gun-comparator` with `sym.gg` and three other sites added. callofduty.com, the Denkirson forum and the CoD wiki still refuse automated visits; don't work around it.
  - CODMunity's recoil pages say each capture is four magazines averaged into one curve, with bare and meta captured separately on Warzone tuning. The dataset only holds the end points. The curves would show how the wobble changes. The site blocks automated visits, so the owner has been asked for screenshots.
  - The owner chose to keep the estimated swing (`~`) for untraced guns, and will send AXION Gunsmith screenshots to fill in attachment numbers.
- Later, agreed with the owner: fit the sliders to their own controlled sprays (three full magazines with one traced gun).
- Done: build optimizer (the "Build optimizer" tab in `index.html`). It ships with no per-attachment numbers; the owner enters them, starting with one trial gun (AXION suggested). It never guesses: a build that needs a missing number can't be saved.
  - Stacking rules, worked out from the 36 base/meta pairs: percentages **add**, except bullet velocity and damage range, which **multiply**. Weakest evidence: ADS idle sway (too coarsely rounded to prove).
  - It starts from the meta build's exact totals or the bare gun, whichever needs fewer numbers. HYEON BURST's Apex changes damage and fire mode, so it stays fixed.
  - Entries are stored in the browser, or in the artifact's private database (`attachment_effects`, `builds`) when opened as an artifact. They aren't in the dataset or this repo.
  - Saved builds are left out of `getScoringPool()`, so they don't shift other guns' scores.
- Don't bulk-collect attachment data from the stat sites. WZStats' terms ban scraping and bulk export, CODMunity blocks automated readers, and MW4.GG bars bulk harvesting and lists AXION attachments as "TBC". No open dataset was found.
- Open: 13 guns have no owner wall pattern. The 3 LMGs have no CODMunity capture either.
