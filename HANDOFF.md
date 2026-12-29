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
- **Delivery:** push to the working branch for the owner to review, not to `main`, unless the owner approves that merge.
- **Questions:** put choices in a page with buttons and a recommended option, where the agent can.

## Current state
- Done: Hyeon Burst timing restored, page/data sync and check, built-in styles, CODMunity fallback with labels, custom gun fix, accuracy warning, README corrections, simulator misses and redesigned kill-time chart.
- Done and pushed to the working branch only: Stage 2 simulator. Everything before it is in `main`.
- Next: the owner's view on how realistic the hit rates are (tune `AIM_MODEL` / `relativeSpread` in `index.html`), and approval to merge.
- Check in game: `WZ.55 STRIGA` base vertical gun kick is 298.3 °/s in the data, about 5x any other gun. The simulator caps kick at 60 °/s.
- Open: 13 guns have no owner wall pattern. The 3 LMGs have no CODMunity capture either.
