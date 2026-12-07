# GLIAC Hub (auto-updating)

See `docs/` for the Synergy import guide, the possession-tagging system, and the Synergy research prompt.

Every hour GitHub runs `update.py`, which
1. reads each GLIAC team's 2026-27 schedule page and downloads any new box score (with play-by-play),
2. caches every parsed game in `data/games/` (finished games are never fetched twice),
3. rebuilds the Hub and publishes it with GitHub Pages.

No Claude involved. Run it by hand any time: GitHub > Actions > "Update GLIAC Hub" > Run workflow.

Notes
- Ferris State's own site blocks bots, so its games come from opponents' sites listed in `extra_sites.json`. Add an opponent's athletics domain there to pick up more Ferris games.
- Rosters, photos and past-season data (pipeline/*.json) are static snapshots. They do not refresh automatically.
- To test locally: `pip install -r requirements.txt && python update.py`, then open site/index.html.


## What the Scout page shows (all from box scores and play-by-play)
Opponent scouting report with auto-generated game plan, schedule and standings with previews, situation stats (clutch, runs, droughts, time leading, assisted shots, possession types), player compare and watch list, and play types (auto from play-by-play, plus optional Synergy imports and tagged possessions).
