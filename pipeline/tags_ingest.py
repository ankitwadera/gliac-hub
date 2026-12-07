"""Read filled-in possession tag sheets (data/tag_sheets/*.csv) and total points per possession by play type, offense and defense."""
import csv, glob, os, json, collections

def ingest(tag_dir):
    off = collections.defaultdict(lambda: collections.defaultdict(lambda: {'poss': 0, 'pts': 0}))
    dfn = collections.defaultdict(lambda: collections.defaultdict(lambda: {'poss': 0, 'pts': 0}))
    cov = collections.defaultdict(lambda: collections.defaultdict(lambda: {'poss': 0, 'pts': 0}))
    tagged = 0; games = set()
    for f in sorted(glob.glob(os.path.join(tag_dir, '*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf8', newline='')):
            pt = (r.get('play_type') or '').strip()
            if not pt: continue
            try: pts = int(r.get('points') or 0)
            except ValueError: continue
            tagged += 1; games.add(r.get('game_id'))
            off[r['team']][pt]['poss'] += 1; off[r['team']][pt]['pts'] += pts
            dfn[r['opponent']][pt]['poss'] += 1; dfn[r['opponent']][pt]['pts'] += pts
            c = (r.get('coverage') or '').strip()
            if c: cov[r['opponent']][c]['poss'] += 1; cov[r['opponent']][c]['pts'] += pts
    cv = lambda d: {t: {k: dict(v) for k, v in m.items()} for t, m in d.items()}
    return {'tagged_poss': tagged, 'tagged_games': len(games), 'off': cv(off), 'def': cv(dfn), 'cov': cv(cov)}
