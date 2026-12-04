import os
D=os.path.dirname(os.path.abspath(__file__))+'/'
import json, re, collections
G = json.load(open(D+'games_raw.json'))
R = json.load(open(D+'rosters_final.json'))
DOM = {'dupanthers.com':'Davenport','gvsulakers.com':'Grand Valley State','lssulakers.com':'Lake Superior State','michigantechhuskies.com':'Michigan Tech',
       'nmuwildcats.com':'Northern Michigan','parksiderangers.com':'Wisconsin-Parkside','pnwathletics.com':'Purdue Northwest','rooseveltlakers.com':'Roosevelt',
       'svsucardinals.com':'Saginaw Valley State','wsuathletics.com':'Wayne State'}
ROSTER = {DOM[d]: v for d, v in R.items()}
def nkey(full):
    w = re.sub(r"[.'’]", '', full.lower()).split()
    w = [x for x in w if x not in ('ii','iii','iv','jr','sr')]
    return (w[-1] if w else '', w[0][:1] if w else '')
# pos join
miss = collections.Counter()
for g in G:
    for t in '12':
        tm = g['teams'][t]
        ro = ROSTER.get(tm['name'])
        if not ro: continue
        idx = collections.defaultdict(list)
        for p in ro: idx[nkey(p['name'])].append(p)
        for pl in tm['players']:
            k = nkey(pl['full_name'])
            c = idx.get(k) or []
            if not c:
                c = [p for p in ro if nkey(p['name'])[0] == k[0]]
            if len(c) >= 1: pl['pos'] = c[0]['pos']
            else: miss[(tm['name'], pl['full_name'])] += 1
print('pos missing', sum(miss.values()), list(miss.items())[:10])

def pct(a, b): return 100 * a / b if b else 0
def oreb_pct(t, o): return 100 * t['oreb'] / (t['oreb'] + o['dreb']) if (t['oreb'] + o['dreb']) else 0

def reco(g, tno):
    o = '2' if tno == '1' else '1'
    T, O = g['teams'][tno], g['teams'][o]
    t, ot = T['totals'], O['totals']; ff, off = T['four_factors'], O['four_factors']
    win = T['score'] > O['score']; mg = abs(T['score'] - O['score'])
    where = 'vs' if tno == '1' else 'at'
    factors = {
      'shooting efficiency (eFG%)': (ff['efg_pct'] - off['efg_pct']) * 0.40,
      'turnovers': (off['tov_pct'] - ff['tov_pct']) * 0.25,
      'offensive rebounding': (oreb_pct(t, ot) - oreb_pct(ot, t)) * 0.20,
      'free-throw rate': (ff['ft_rate'] - off['ft_rate']) * 0.15}
    srt = sorted(factors.items(), key=lambda x: -x[1])
    if win: dec = [k for k, v in srt if v > 0][:2]
    else: dec = [k for k, v in reversed(srt) if v < 0][:2]
    tight = 'a one-possession game' if mg <= 3 else ('a close game' if mg <= 8 else ('a comfortable result' if mg <= 15 else 'a blowout'))
    head = '%s %d-%d %s %s (%s), %s.' % ('Won' if win else 'Lost', T['score'], O['score'], where, O['name'], g['date'], tight)
    if dec: head += ' The deciding factors were %s.' % (' and '.join(dec))
    off_l, def_l, rot, keys = [], [], [], []
    # offense
    off_l.append('%d turnovers (%.1f%% of possessions) against %d forced; points off turnovers were %d for vs %d against.%s' % (
        t['tov'], ff['tov_pct'], ot['tov'], t['pts_off_tov'], ot['pts_off_tov'],
        ' Ball security is worth a film session.' if ff['tov_pct'] >= 18 else (' Ball security was a strength.' if ff['tov_pct'] <= 13 else '')))
    ftp = pct(t['ftm'], t['fta'])
    off_l.append('Free throws: %d-%d (%.0f%%) on a %.1f%% rate (FTA per FGA). %s' % (t['ftm'], t['fta'], ftp, ff['ft_rate'],
        'Missed free throws left points on the floor.' if (t['fta'] - t['ftm'] >= 6 and ftp < 70) else ('Converting at the line added to the margin.' if ftp >= 78 and t['fta'] >= 12 else 'Roughly in line with expectation.')))
    p3 = pct(t['p3m'], t['p3a'])
    top = sorted(T['players'], key=lambda p: -p['pts'])[:2]
    off_l.append('%d-%d from three (%.0f%%) with %.0f%% of field-goal attempts from deep; paint scoring %d vs %d allowed. Top scorers: %s.' % (
        t['p3m'], t['p3a'], p3, pct(t['p3a'], t['fga']), t['paint'], ot['paint'], ', '.join('%s (%d pts)' % (p['name'], p['pts']) for p in top)))
    # defense
    def_l.append('Opponent offensive rebounds: %d (%.1f%% of their misses recovered), producing %d second-chance points vs %d for us.' % (
        ot['oreb'], oreb_pct(ot, t), ot['secondchance'], t['secondchance']))
    def_l.append('Opponent shot %.1f%% eFG (%.0f%% on threes, %d points in the paint, %d fastbreak points); we forced %d turnovers and recorded %d steals and %d blocks.' % (
        off['efg_pct'], pct(ot['p3m'], ot['p3a']), ot['paint'], ot['fastbreak'], ot['tov'], t['stl'], t['blk']))
    def_l.append('Bench points allowed: %d (their bench) vs %d from ours.' % (ot['bench_pts'], t['bench_pts']))
    # rotation
    oo = g['onoff'][tno]
    big = [(n, d) for n, d in oo.items() if d['on_min'] >= 10]
    if big:
        best = max(big, key=lambda x: x[1]['on_net_per40']); worst = min(big, key=lambda x: x[1]['on_net_per40'])
        rot.append('%s was the best on/off mark (%+.1f net per 40 over %.1f minutes).' % (best[0], best[1]['on_net_per40'], best[1]['on_min']))
        if worst[0] != best[0]: rot.append('%s was the lowest (%+.1f net per 40 over %.1f minutes) — check matchups and fit before changing minutes.' % (worst[0], worst[1]['on_net_per40'], worst[1]['on_min']))
    lu = [l for l in g['lineups'][tno] if l['min'] >= 4]
    if lu:
        bl = max(lu, key=lambda l: l['net_per40']); wl = min(lu, key=lambda l: l['net_per40'])
        rot.append('Best five (min 4 min): %s at %+.1f per 40 (%.1f min); worst: %s at %+.1f per 40 (%.1f min).' % (
            ' / '.join(bl['players']), bl['net_per40'], bl['min'], ' / '.join(wl['players']), wl['net_per40'], wl['min']))
    # keys
    wk = sorted(factors.items(), key=lambda x: x[1])[:2]
    for k, v in wk:
        keys.append('%s — the weakest part of this game relative to %s (%+.1f weighted).' % (k[0].upper() + k[1:], O['name'], v))
    keys.append('Protect the ball and the defensive glass: %d turnovers and %d offensive rebounds allowed were the numbers to cut.' % (t['tov'], ot['oreb']))
    return {'headline': head, 'offense': off_l, 'defense': def_l, 'rotation': rot, 'keys_next_game': keys}

for g in G:
    g['recommendations'] = {tno: reco(g, tno) for tno in '12'}
json.dump(G, open(D+'games.json', 'w'), separators=(',', ':'), ensure_ascii=False)
json.dump(ROSTER, open(D+'roster_by_team.json', 'w'), ensure_ascii=False)
print(len(G), 'games written', len(json.dumps(G)) // 1024, 'KB')
print(G[0]['recommendations']['1']['headline'])
