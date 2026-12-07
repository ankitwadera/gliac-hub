# Research prompt: how should we process Synergy data in the GLIAC Hub?

Paste everything below the line into a research-capable Claude session (web search on), or into Deep Research.

---

You are researching how a small college basketball staff should get Synergy Sports data into an automated analytics website, and how to use it well. Search the web, read Synergy's own help and product pages, and cite sources for every factual claim (link and date). Separate what you verified from what you infer. If something can't be confirmed, say so rather than guessing.

## Context
- I am an associate head coach building the "GLIAC Hub", a scouting site for NCAA Division II GLIAC men's basketball (11 teams, Lake Superior State is our team). It is a static web page rebuilt hourly by a GitHub Actions job (Python).
- It already ingests box scores and play-by-play from each school's Sidearm Sports site automatically. From play-by-play it derives shot types (layup, dunk, tip, jumper, three), assisted shots, paint and fastbreak scoring, clutch stats, runs, and possession types (transition, off turnover, half court).
- It cannot see play types (pick-and-roll, isolation, post-up, spot-up, off-screen, handoff, cut, putback), shot locations, or defensive coverages. Synergy has those.
- I have (or can get) a Synergy login with Division II men's basketball access. I do NOT want Claude or any script to log in to Synergy and scrape pages, and I do not want to violate Synergy's terms. I want the cleanest legitimate path.
- Staff time is limited: the ideal is a few minutes per week.

## Questions to answer
1. **Export options.** What does Synergy let a coach export today (CSV, Excel, PDF, clip lists, video downloads, API or data feed)? For each: which reports (team play types, player play types, shot quality or location, defensive coverage, game logs, lineups), exact column names, whether it can be filtered by game, date range, offense/defense and play type, and which subscription tiers include it. Is DII data exported the same way as DI?
2. **Terms of service and licensing.** What do Synergy's terms, license and acceptable-use rules say about automated access, scraping, bots, sharing data with people outside the program, publishing it on a website, and feeding it to AI tools? Is there an official API or enterprise data license, who offers it, what does it cost, and how do you ask? What is the safe way to show Synergy-derived numbers on a page that only staff can open (a login-protected page, for example)? Note: the GitHub Pages site is public, so say what must be kept off it.
3. **Data model.** Document the standard Synergy play-type taxonomy for college basketball (names and definitions, including how Synergy handles transition, pick-and-roll ball handler vs roll man, isolation, post-up, spot-up, hand-off, cut, off-screen, putbacks, miscellaneous). List the metrics Synergy reports per play type (possessions, frequency, points per possession, FG%, eFG%, turnover %, free-throw %, score %, and-one %, percentile) and how percentiles are computed (against which population, with what minimum possessions).
4. **Joining it with box scores and play-by-play.** Recommend keys and rules for matching Synergy teams and players to ours (name variants, jersey numbers, transfers, mid-season roster changes) and for reconciling possession counts. Give pitfalls (Synergy possession definitions differ from ours; garbage-time handling; small samples) and sample-size thresholds below which a play-type PPP should be flagged as unreliable.
5. **Workflow design.** Compare three ways to get data into the site and recommend one: (a) manual export to CSV or Excel dropped into a repo folder on a schedule, (b) clip-list export matched to our possession sheets by period and game clock, (c) an official data feed or API if one exists. For each: effort per week, what it unlocks, failure modes, cost.
6. **What Claude can and cannot do.** Given that Claude cannot watch video or log in to Synergy for me, list which steps Claude can automate if I give it exported files or screenshots (cleaning, mapping names, validating, summarising, writing scouting text) and which steps need a human. Include how to handle a PDF or screenshot export when no CSV exists.
7. **Analysis worth doing.** Suggest the 10 most useful scouting views built from Synergy play-type data combined with our play-by-play data (for example opponent's top three play types by frequency and PPP, how their defense ranks against each play type our team runs, transition defense vs transition offense matchup, player-level play-type profiles for scouting reports). Say which need Synergy and which do not.
8. **Risks and checks.** Data quality checks to run on every import, how to detect a changed export format, and how to keep a record of where each number came from.

## Deliverable
A concise report (about 3 to 5 pages) with: a one-paragraph recommendation first; a table of export options with columns (report, export format, filters, tier, source link); the exact column list I should expect in each export; a step-by-step weekly workflow for a coach with 15 minutes; a short list of questions to email Synergy support or my sales rep; and a list of anything you could not verify. Put sources at the end.
