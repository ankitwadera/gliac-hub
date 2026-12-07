"""Fill the play_type column of a possession sheet from a clip list (for example a Synergy clip export or your own film notes).

Usage:   python tools/apply_clip_list.py data/tag_sheets/<game>.csv clips.csv

clips.csv needs these columns (names are flexible):  period, clock (time left, like 14:32), play_type  [optional: team, coverage]
A clip is matched to the possession whose start clock is at or before the clip time and before the next possession starts.
If a team column is given the clip only fills that team's possession. Existing play_type values are never overwritten."""
import csv, sys, re

def secs(c):
    m = re.match(r'(\d+):(\d+)', str(c).strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None

def pick(row, *names):
    low = {k.lower().strip(): v for k, v in row.items()}
    for n in names:
        if n in low and str(low[n]).strip() != '': return str(low[n]).strip()
    return ''

def main(sheet, clips):
    rows = list(csv.DictReader(open(sheet, encoding='utf8', newline='')))
    cl = list(csv.DictReader(open(clips, encoding='utf-8-sig', newline='')))
    filled = 0
    for c in cl:
        per = pick(c, 'period', 'half', 'per'); t = secs(pick(c, 'clock', 'time', 'game clock')); pt = pick(c, 'play_type', 'play type', 'playtype', 'play', 'type')
        team = pick(c, 'team').lower(); cov = pick(c, 'coverage')
        if not per or t is None or not pt: continue
        cands = [i for i, r in enumerate(rows) if str(r['period']) == str(per)]
        for j, i in enumerate(cands):
            start = secs(rows[i]['clock']); end = secs(rows[cands[j + 1]]['clock']) if j + 1 < len(cands) else -1
            if start is None: continue
            if end is None: end = -1
            if start >= t > end:
                # the clip may belong to either team's possession; prefer a team match when given
                pool = [k for k in cands if (secs(rows[k]['clock']) or 0) >= t and (secs(rows[k]['clock']) or 0) <= start + 0 and (not team or rows[k]['team'].lower().startswith(team[:6]))]
                k = pool[-1] if pool else i
                if not rows[k]['play_type']:
                    rows[k]['play_type'] = pt; filled += 1
                    if cov and not rows[k]['coverage']: rows[k]['coverage'] = cov
                break
    with open(sheet, 'w', encoding='utf8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f'filled {filled} of {len(cl)} clips into {sheet}')

if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
