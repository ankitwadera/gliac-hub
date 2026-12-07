# Possession tagging (the Claude-assisted system)

Every new game gets a **possession sheet** automatically: `data/tag_sheets/<game>.csv`. One row per possession, built from the play-by-play, with points, result, the auto type (Transition, Off turnover or Half court) and the play-by-play text. Three columns are blank for you: `play_type`, `coverage`, `notes`.

When `play_type` is filled in, **Scout > Play Types > Tagged possessions** shows points per possession by play type for offense and for the defense that faced it.

## What Claude can and cannot do
Claude cannot watch film and cannot log in to Synergy. It can:
- fill `play_type` from **written inputs you give it**: Synergy clip-list exports, your own timestamped notes, an assistant's film log;
- match clips to possessions by period and game clock;
- check the sheet for gaps, odd values and typos, and standardise names ("PNR BH", "ball screen", "P&R handler" all become one label);
- write scouting text from the finished numbers.

## Workflow A: clip list (fastest)
1. In Synergy, build a clip list for the game (for example all pick-and-roll possessions) and export it, or write your own with columns `period, clock, play_type` (clock is time left, like 14:32). Optional columns: `team`, `coverage`.
2. Run:
```
cd ~/Desktop/gleague_scouting/gliac-hub
python3 tools/apply_clip_list.py data/tag_sheets/<game>.csv clips.csv
```
3. It fills `play_type` for matching possessions and never overwrites a value that is already there.

## Workflow B: ask Claude to tag from notes
Paste the sheet (or its first 60 rows) and your notes into Claude with this prompt:

> Here is a possession sheet for one college basketball game (columns: possession, period, clock, team, points, result, pbp) and my film notes with timestamps. For each possession I have a note about, fill `play_type` using only this list: Transition, Pick and Roll Ball Handler, Pick and Roll Roll Man, Isolation, Post Up, Spot Up, Hand Off, Off Screen, Cut, Putback, Miscellaneous. Match notes to possessions by period and clock. Leave `play_type` blank when the notes do not clearly cover a possession. Do not guess. Return the full CSV with every original column unchanged, plus a list of notes you could not match.

## Workflow C: tag by hand
Open the CSV in Excel, filter `team` to the one you are scouting, and fill `play_type` while watching.

## Push it
```
git add data/tag_sheets
git commit -m "Tag possessions"
git push
gh workflow run "Update GLIAC Hub"
```
Tag sheets are never overwritten by the updater once they exist. Tag the same label spelling every time, since each spelling counts as its own play type.
