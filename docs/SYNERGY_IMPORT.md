# Importing Synergy exports

The site never logs in to Synergy. You export tables from Synergy yourself, drop the files in `data/synergy/`, and the next hourly update shows them in **Scout > Play Types**.

## 1. Export
In Synergy, open a team or player play-type report (offense or defense), choose the team and date range, and export to CSV or Excel. Export one table per file.

## 2. Name the file
- Include `def` in the name for defense tables. Anything else is treated as offense.
- Include the team name in the file or have a Team column. For example `lssu_offense_team.csv`, `gvsu_def_team.csv`, `gvsu_offense_player.csv`.
- One Excel workbook can hold several tabs. Name each tab with the team name if the sheet has no Team column.

## 3. Columns it understands
Names are matched loosely, so small differences are fine.

| We look for | Accepted headings |
|---|---|
| Team | Team, Team Name, School |
| Player (player tables) | Player, Player Name, Name |
| Play type (required) | Play Type, Playtype, Play, Type, Category |
| Possessions | Poss, Possessions, #Poss |
| Points per possession | PPP, Points Per Possession |
| Frequency | Freq, Freq %, %Poss |
| Others | Pts, FG%, eFG%, TO%, FT%, Score%, SF%, Percentile, GP |

Rows without a play type or with an unrecognised team are skipped. Unrecognised columns are ignored.

## 4. Push it
```
cd ~/Desktop/gleague_scouting/gliac-hub
git add data/synergy
git commit -m "Add Synergy export"
git push
gh workflow run "Update GLIAC Hub"
```

## Privacy
The GitHub Pages site is public. Synergy data is licensed content. Check your Synergy agreement before publishing it on a public page. If it is not allowed, make the repo private and put the site behind a login (the research prompt in `SYNERGY_RESEARCH_PROMPT.md` asks Synergy this exact question).
