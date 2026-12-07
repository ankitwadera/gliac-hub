import sys, json, glob, re, datetime, collections
import os; D=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,D)
from proc import *
import extras

CANON = {  # box name -> (canonical, code)
 'Lake Superior St.':('Lake Superior State','LSSU'), 'Grand Valley St.':('Grand Valley State','GVSU'), 'Ferris St.':('Ferris State','FSU'),
 'Wis.-Parkside':('Wisconsin-Parkside','UWP'), 'Davenport':('Davenport','DU'), 'Michigan Tech':('Michigan Tech','MTU'),
 'Purdue Northwest':('Purdue Northwest','PNW'), 'Saginaw Valley':('Saginaw Valley State','SVSU'), 'Wayne St. (MI)':('Wayne State','WSU'),
 'Roosevelt':('Roosevelt','RU'), 'Northern Mich.':('Northern Michigan','NMU'),
}
GLIAC = [v[0] for v in CANON.values()]
def canon(name):
    n = (name or '').strip()
    if n in CANON: return CANON[n]
    # tolerate prefixes/suffixes such as "S Ferris St." or "SUP Lake Superior St."
    for k in sorted(CANON, key=len, reverse=True):
        if re.search(r'(^|\s)' + re.escape(k) + r'(\s|$)', n): return CANON[k]
    return None
r1 = lambda x: round(x + 1e-9, 1)
def div(a, b): return a / b if b else 0.0

def four(t, o, extra_poss=None):
    poss = t['fga'] + 0.44 * t['fta'] - t['oreb'] + t['tov']
    oposs = o['fga'] + 0.44 * o['fta'] - o['oreb'] + o['tov']
    return {'poss': r1(poss), 'efg_pct': r1(100 * div(t['fgm'] + 0.5 * t['p3m'], t['fga'])), 'tov_pct': r1(100 * div(t['tov'], poss)),
            'ft_rate': r1(100 * div(t['fta'], t['fga'])), 'ortg': r1(100 * div(t['pts'], poss)), 'pts': t['pts'], 'fgm': t['fgm'], 'fga': t['fga'],
            '3pm': t['p3m'], '3pa': t['p3a'], 'ftm': t['ftm'], 'fta': t['fta'], 'oreb': t['oreb'], 'dreb': t['dreb'], 'ast': t['ast'], 'tov': t['tov'],
            'stl': t['stl'], 'blk': t['blk'], 'pf': t['pf'], 'drtg': r1(100 * div(o['pts'], oposs))}

def build(path):
    g = parse_game(path); r = process(g)
    T = r['T']; nper = r['nper']
    teams = {}
    for tno, tm in T.items():
        nm_ = canon(tm['name'])
        teams[tno] = {'name': nm_[0] if nm_ else tm['name'], 'code': nm_[1] if nm_ else tm['code'], 'gliac': bool(nm_)}
    tot = {t: dict(T[t]['tot']) for t in '12'}
    # fix team totals using box totals (authoritative)
    tmin = (2400 + 300 * (nper - 2)) * 5 / 60.0
    pie_den = 0
    def pie_raw(p): return p['pts'] + p['fgm'] + p['ftm'] - p['fga'] - p['fta'] + p['dreb'] + 0.5 * p['oreb'] + p['ast'] + p['stl'] + 0.5 * p['blk'] - p['pf'] - p['tov']
    # use team box totals for pie denominator
    pie_den = sum(pie_raw(tot[t]) for t in '12')
    out_teams = {}
    for tno in '12':
        o = '2' if tno == '1' else '1'
        tm = T[tno]; t = tot[tno]; ot = tot[o]
        poss = t['fga'] + 0.44 * t['fta'] - t['oreb'] + t['tov']; oposs = ot['fga'] + 0.44 * ot['fta'] - ot['oreb'] + ot['tov']
        players = []
        for p in tm['players']:
            sec = r['sec_on'].get((tno, p['key']), 0.0)
            mins = sec / 60.0
            if abs(mins - p['boxmin']) > 1.5: mins = float(p['boxmin']) if p['boxmin'] else mins; sec = mins * 60
            if p['boxmin'] == 0 and p['pts'] == 0 and p['fga'] == 0 and p['fta'] == 0 and p['reb'] == 0 and p['ast'] == 0 and p['tov'] == 0 and p['pf'] == 0 and p['stl'] == 0 and p['blk'] == 0 and sec == 0:
                continue
            pmv = r['pm'].get((tno, p['key']), [0, 0])
            pl = {'name': p['short'], 'full_name': p['full'], 'pos': '', 'shirt': p['shirt'], 'starter': p['starter'], 'min': mmss(sec),
                  'pts': p['pts'], 'fgm': p['fgm'], 'fga': p['fga'], 'p3m': p['p3m'], 'p3a': p['p3a'], 'ftm': p['ftm'], 'fta': p['fta'],
                  'oreb': p['oreb'], 'dreb': p['dreb'], 'reb': p['reb'], 'ast': p['ast'], 'stl': p['stl'], 'blk': p['blk'], 'tov': p['tov'], 'pf': p['pf'],
                  'pm': pmv[0] - pmv[1], 'paint': r['pl_paint'].get((tno, p['key']), 0), 'fastbreak': r['pl_fb'].get((tno, p['key']), 0),
                  'secondchance': r['pl_sc'].get((tno, p['key']), 0)}
            m = max(mins, 0.01)
            tp = poss
            ts = 100 * div(p['pts'], 2 * (p['fga'] + 0.44 * p['fta']))
            efg = 100 * div(p['fgm'] + 0.5 * p['p3m'], p['fga'])
            tovp = 100 * div(p['tov'], p['fga'] + 0.44 * p['fta'] + p['tov'])
            tuse = t['fga'] + 0.44 * t['fta'] + t['tov']
            usg = 100 * div((p['fga'] + 0.44 * p['fta'] + p['tov']) * (tmin / 5), m * tuse)
            gs = p['pts'] + 0.4 * p['fgm'] - 0.7 * p['fga'] - 0.4 * (p['fta'] - p['ftm']) + 0.7 * p['oreb'] + 0.3 * p['dreb'] + p['stl'] + 0.7 * p['ast'] + 0.7 * p['blk'] - 0.4 * p['pf'] - p['tov']
            pl['adv'] = {'ts_pct': r1(ts), 'efg_pct': r1(efg), 'tov_pct': r1(tovp), 'usg_pct': r1(usg), 'game_score': r1(gs), 'min_frac': r1(mins),
                'oreb_pct': r1(100 * div(p['oreb'] * (tmin / 5), m * (t['oreb'] + ot['dreb']))),
                'dreb_pct': r1(100 * div(p['dreb'] * (tmin / 5), m * (t['dreb'] + ot['oreb']))),
                'treb_pct': r1(100 * div(p['reb'] * (tmin / 5), m * (t['reb'] + ot['reb']))),
                'ast_pct': r1(100 * div(p['ast'], (m / (tmin / 5)) * t['fgm'] - p['fgm'])),
                'stl_pct': r1(100 * div(p['stl'] * (tmin / 5), m * oposs)),
                'blk_pct': r1(100 * div(p['blk'] * (tmin / 5), m * ot['fga'])),
                'pie': r1(100 * div(pie_raw(p), pie_den))}
            players.append(pl)
        ex = tm['extra']
        bench = ex.get('Bench Points', sum(p['pts'] for p in players if not p['starter']))
        totals = {'pts': t['pts'], 'fgm': t['fgm'], 'fga': t['fga'], 'p3m': t['p3m'], 'p3a': t['p3a'], 'ftm': t['ftm'], 'fta': t['fta'], 'oreb': t['oreb'], 'dreb': t['dreb'], 'reb': t['reb'],
                  'ast': t['ast'], 'stl': t['stl'], 'blk': t['blk'], 'tov': t['tov'], 'pf': t['pf'], 'bench_pts': bench,
                  'paint': ex.get('Points in the Paint', r['sc']['paint'][tno]), 'fastbreak': ex.get('Fast Break Points', r['sc']['fb'][tno]),
                  'secondchance': ex.get('Second Chance Points', r['sc']['sc2'][tno]), 'pts_off_tov': ex.get('Points off Turnovers', r['sc']['tov'][tno]),
                  'biggest_lead': r['biggest_lead'][tno], 'biggest_run': r['best_run'][tno],
                  'lead_changes': ex.get('Lead Changed', r['lead_changes']), 'times_tied': ex.get('Scores Tied', 0)}
        ps = {i + 1: 0 for i in range(nper)}
        for i in range(nper): ps[i + 1] = r['qt'][(i + 1, tno)]['pts']
        out_teams[tno] = {'name': teams[tno]['name'], 'code': teams[tno]['code'], 'gliac': teams[tno]['gliac'], 'coach': '', 'score': tm['score'],
                          'players': players, 'totals': totals, 'four_factors': four(t, ot), 'period_scores': ps}
    # quarters
    quarters = {}
    for p in range(1, nper + 1):
        qd = {'period_scores': {tno: r['qt'][(p, tno)]['pts'] for tno in '12'}, 'teams': {}}
        for tno in '12':
            o = '2' if tno == '1' else '1'
            a, b = r['qt'][(p, tno)], r['qt'][(p, o)]
            tt = {k: a[k] for k in ['pts', 'fgm', 'fga', 'p3m', 'p3a', 'ftm', 'fta', 'oreb', 'dreb', 'ast', 'tov', 'stl', 'blk', 'pf']}
            ot = {k: b[k] for k in tt}
            qd['teams'][tno] = four(tt, ot)
        quarters[p] = qd
    # lineups
    names = {tno: {p['key']: p['short'] for p in T[tno]['players']} for tno in '12'}
    lineups = {}
    for tno in '12':
        rows = []
        for (tn, fs), d in r['lu'].items():
            if tn != tno: continue
            if d['sec'] < 1: continue
            pl_ = sorted(names[tno].get(k, k) for k in fs)
            mins = d['sec'] / 60
            pf, pa = int(d['pf']), int(d['pa'])
            pf_ = d['fga'] + 0.44 * d['fta'] - d['oreb'] + d['tov']; pa_ = d['opp_fga'] + 0.44 * d['opp_fta'] - d['opp_oreb'] + d['opp_tov']
            row = {'players': pl_, 'min': r1(mins), 'pf': pf, 'pa': pa, 'net': pf - pa, 'net_per40': r1(div((pf - pa) * 40, mins)),
                   'poss_for': r1(pf_), 'poss_against': r1(pa_), 'ortg': r1(100 * div(pf, pf_)), 'drtg': r1(100 * div(pa, pa_)),
                   'netrtg': r1(100 * div(pf, pf_) - 100 * div(pa, pa_)),
                   'fgm': int(d['fgm']), 'fga': int(d['fga']), '3pm': int(d['p3m']), '3pa': int(d['p3a']), 'ftm': int(d['ftm']), 'fta': int(d['fta']),
                   'oreb': int(d['oreb']), 'dreb': int(d['dreb']), 'reb': int(d['reb']), 'ast': int(d['ast']), 'tov': int(d['tov']), 'stl': int(d['stl']), 'blk': int(d['blk']),
                   'pfouls': int(d['pfouls']), 'efg_pct': r1(100 * div(d['fgm'] + 0.5 * d['p3m'], d['fga'])),
                   'opp_fgm': int(d['opp_fgm']), 'opp_fga': int(d['opp_fga']), 'opp_3pm': int(d['opp_p3m']), 'opp_3pa': int(d['opp_p3a']),
                   'opp_ftm': int(d['opp_ftm']), 'opp_fta': int(d['opp_fta']), 'opp_efg_pct': r1(100 * div(d['opp_fgm'] + 0.5 * d['opp_p3m'], d['opp_fga'])),
                   'opp_tov': int(d['opp_tov']), 'opp_oreb': int(d['opp_oreb']), 'opp_dreb': int(d['opp_dreb']), 'opp_reb': int(d['opp_reb']),
                   'opp_ast': int(d['opp_ast']), 'opp_stl': int(d['opp_stl']), 'opp_blk': int(d['opp_blk']), 'opp_pf': int(d['opp_pf']),
                   'paint': int(d['paint']), 'fastbreak': int(d['fastbreak']), 'secondchance': int(d['secondchance']),
                   'opp_paint': int(d['opp_paint']), 'opp_fastbreak': int(d['opp_fastbreak']), 'opp_secondchance': int(d['opp_secondchance'])}
            rows.append(row)
        rows.sort(key=lambda x: -x['min'])
        lineups[tno] = rows
    onoff = {}
    for tno in '12':
        onoff[tno] = {}
        for p in T[tno]['players']:
            d = r['onoff'].get((tno, p['key']))
            if not d or d['sec'] < 1: continue
            mins = d['sec'] / 60; net = d['f'] - d['a']
            onoff[tno][p['short']] = {'on_min': r1(mins), 'on_net': net, 'on_net_per40': r1(div(net * 40, mins))}
    qplayer = {}
    for p in range(1, nper + 1):
        qplayer[p] = {}
        for tno in '12':
            dd = {}
            for pl in T[tno]['players']:
                st = r['qp'].get((p, tno, pl['key']))
                if not st: continue
                d2 = {}
                for k, v in st.items():
                    if k in ('paint', 'fastbreak', 'secondchance', 'offtov'): continue
                    d2[{'p3m': '3pm', 'p3a': '3pa'}.get(k, k)] = v
                dd[pl['short']] = d2
            qplayer[p][tno] = dd
    # scoring log with short names already; margin timeline
    slog = {p: [] for p in range(1, nper + 1)}
    for p, L_ in r['log'].items():
        for e in L_:
            e = dict(e); e.pop('paint'); e.pop('fb')
            slog[p].append(e)
    # timeline: margin every 15s
    pts_ev = []
    for p in range(1, nper + 1):
        for e in r['log'].get(p, []):
            m = re.match(r'(\d+):(\d+)', e['gt']); rem = int(m.group(1)) * 60 + int(m.group(2))
            st = 0 if p == 1 else (1200 if p == 2 else 2400 + (p - 3) * 300)
            pts_ev.append((st + plen_p(p) - rem, e['s1'] - e['s2']))
    total_sec = 2400 + 300 * (nper - 2)
    tl = []; j = 0; cur = 0
    for t_ in range(0, total_sec + 1, 15):
        while j < len(pts_ev) and pts_ev[j][0] <= t_: cur = pts_ev[j][1]; j += 1
        tl.append(cur)
    pace = r1((out_teams['1']['four_factors']['poss'] + out_teams['2']['four_factors']['poss']) / 2)
    d = g['date']
    gid = re.sub(r'^.*raw/', '', path).replace('.html', '')
    return {'game_id': gid, 'date': d.strftime('%b %-d, %Y') if d else '', 'iso': d.isoformat() if d else '', 'venue': g['site'], 'periods': nper,
            'teams': out_teams, 'quarters': quarters, 'lineups': lineups, 'onoff': onoff, 'quarter_player': qplayer, 'scoring_log': slog,
            'pace': pace, 'margin_timeline': tl, 'recommendations': {}, 'extras': extras.compute(r)}

def plen_p(p): return 1200 if p <= 2 else 300

if __name__ == '__main__':
    games = {}
    for f in sorted(glob.glob(D+'raw/*.html')):
        gm = build(f)
        key = (gm['iso'], tuple(sorted((gm['teams']['1']['name'], gm['teams']['2']['name']))), gm['teams']['1']['score'], gm['teams']['2']['score'])
        if key in games:
            print('dup', f, games[key]['game_id']); continue
        games[key] = gm
    G = sorted(games.values(), key=lambda x: (x['iso'], x['game_id']))
    json.dump(G, open(D+'games_raw.json', 'w'), separators=(',', ':'))
    print(len(G), 'games')
    ct = collections.Counter()
    for gm in G:
        for t in '12':
            if gm['teams'][t]['gliac']: ct[gm['teams'][t]['name']] += 1
    print(ct)
