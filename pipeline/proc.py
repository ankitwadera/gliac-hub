import re, json, glob, sys, collections
from bs4 import BeautifulSoup

def tx(e): return e.get_text(' ', strip=True)
def ii(s):
    try: return int(re.sub(r'[^\d-]', '', s) or 0)
    except: return 0
def pair(s):
    m = re.match(r'(\d+)-(\d+)', s.strip())
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

def norm_key(n):  # "Last, First" or "LAST,FIRST" -> "LAST,FIRST"
    n = re.sub(r'^\d+\s+', '', n.strip())
    return re.sub(r'\s*,\s*', ',', n).upper().replace('.', '').replace("'", '').replace('  ', ' ').strip()

def short_full(n):
    n = re.sub(r'^\d+\s+', '', n.strip())
    if ',' in n:
        last, first = [x.strip() for x in n.split(',', 1)]
    else:
        parts = n.split(); first, last = parts[0], ' '.join(parts[1:])
    cap = lambda s: ' '.join(w[:1].upper() + w[1:] if w.upper() != w or len(w) < 2 else w.title() for w in s.split())
    first, last = cap(first), cap(last)
    last = ' '.join(w.upper() if w.lower() in ('ii','iii','iv','v') else w for w in last.split())
    return (first[:1] + '. ' + last if first else last), (first + ' ' + last).strip()

def mmss(sec):
    sec = int(round(sec)); return '%d:%02d' % (sec // 60, sec % 60)

def parse_game(path):
    soup = BeautifulSoup(open(path, encoding='utf8', errors='ignore').read(), 'lxml')
    title = soup.title.string.strip() if soup.title else ''
    dl = tx(soup.select_one('dl')) if soup.select_one('dl') else ''
    md = re.search(r'Date\s+(\d+)/(\d+)/(\d+)', dl)
    date = None
    if md:
        import datetime
        date = datetime.date(2000 + int(md.group(3)), int(md.group(1)), int(md.group(2)))
    site = re.search(r'Site\s+(.*?)\s+Referees', dl); site = site.group(1) if site else ''
    box = soup.select_one('#box-score')
    tabs = box.select('table.sidearm-table')
    # linescore
    ls = [[tx(c) for c in tr.select('th,td')] for tr in tabs[0].select('tr')][1:]
    teams = []
    for r in ls:
        name = re.sub(r'^Winner\s+', '', r[0])
        code = name.split(' ')[0]
        full = name[len(code):].strip()
        teams.append({'code': code, 'name': full, 'winner': r[0].startswith('Winner'), 'score': int(r[-2]) if re.match(r'\d+$', r[-2]) else 0,
                      'record': r[-1], 'half_scores': [ii(x) for x in r[1:-2]]})
    # player tables and extras
    players_tabs = []
    cur = None
    out = []
    for t in tabs[1:]:
        hdr = [tx(c) for c in t.select('tr')[0].select('th,td')]
        if hdr[:2] == ['##', 'Player']:
            cur = {'rows': [[tx(c) for c in tr.select('th,td')] for tr in t.select('tr')][1:], 'extra': {}}
            out.append(cur)
        elif cur is not None:
            for tr in t.select('tr'):
                for c in tr.select('th,td'):
                    m = re.match(r'([A-Za-z ]+):\s*(\d+)', tx(c))
                    if m: cur['extra'][m.group(1).strip()] = int(m.group(2))
    assert len(out) == 2, (path, len(out))
    # tables order: away first (as in linescore)
    for tm, o in zip(teams, out):
        pl = []; tot = None; teamrow = None
        for r in o['rows']:
            if r[1].startswith('TM') or r[0] == 'TM': teamrow = r; continue
            if r[1] == 'Totals': tot = r; continue
            if len(r) < 15: continue
            fgm, fga = pair(r[4]); p3m, p3a = pair(r[5]); ftm, fta = pair(r[6]); orb, drb = pair(r[7])
            pl.append({'raw': r[1], 'key': norm_key(r[1]), 'shirt': r[0].lstrip('0') or '0', 'starter': r[2].strip() == '*',
                       'boxmin': ii(r[3]), 'pts': ii(r[14]), 'fgm': fgm, 'fga': fga, 'p3m': p3m, 'p3a': p3a, 'ftm': ftm, 'fta': fta,
                       'oreb': orb, 'dreb': drb, 'reb': ii(r[8]), 'pf': ii(r[9]), 'ast': ii(r[10]), 'tov': ii(r[11]),
                       'blk': ii(r[12]), 'stl': ii(r[13])})
        fgm, fga = pair(tot[4]); p3m, p3a = pair(tot[5]); ftm, fta = pair(tot[6]); orb, drb = pair(tot[7])
        tm['players'] = pl
        tm['tot'] = {'pts': ii(tot[14]), 'fgm': fgm, 'fga': fga, 'p3m': p3m, 'p3a': p3a, 'ftm': ftm, 'fta': fta, 'oreb': orb, 'dreb': drb,
                     'reb': ii(tot[8]), 'ast': ii(tot[10]), 'tov': ii(tot[11]), 'blk': ii(tot[12]), 'stl': ii(tot[13]), 'pf': ii(tot[9])}
        tm['extra'] = o['extra']
        tm['teamrow'] = {'tov': ii(teamrow[11]) if teamrow else 0, 'reb': ii(teamrow[8]) if teamrow else 0}
    # PBP
    pbp = []
    ptabs = soup.select('table.play-by-play')
    th = [tx(x) for x in ptabs[0].select('thead th')]
    away_code, home_code = th[1], th[5]
    for pi, t in enumerate(ptabs, 1):
        last = None
        for tr in t.select('tbody tr'):
            c = [tx(x) for x in tr.select('td,th')]
            if len(c) < 9: continue
            if c[0] != '--': last = c[0]
            side = 'a' if c[1] else ('h' if c[5] else None)
            text = c[1] or c[5]
            if not text: continue
            m = re.match(r'(\d+):(\d+)', last or '')
            rem = int(m.group(1)) * 60 + int(m.group(2)) if m else 0
            pbp.append({'p': pi, 'rem': rem, 'side': side, 'text': text, 'clock': last})
    return {'title': title, 'date': date, 'site': site, 'teams': teams, 'pbp': pbp, 'away_code': away_code, 'home_code': home_code, 'path': path}

EVT = re.compile(r'^(GOOD|MISS)\s+(\w+)\s+by\s+([^()]*?)\s*(\(.*)?$')
def parse_evt(text):
    t = text.strip()
    m = EVT.match(t)
    if m:
        kind, typ, who, tags = m.groups(); tags = tags or ''
        return {'k': kind.lower(), 'typ': typ, 'who': norm_key(who), 'paint': 'in the paint' in tags, 'fb': 'fastbreak' in tags}
    m = re.match(r'^(SUB IN|SUB OUT|REBOUND DEF|REBOUND OFF|REBOUND DEADB|TURNOVER|FOUL|ASSIST|STEAL|BLOCK|TIMEOUT)\s*(\w*)\s*by\s+(.*)$', t)
    if m:
        k = m.group(1).lower().replace(' ', '_')
        w = m.group(3).strip(); w = re.sub(r'\(.*', '', w).strip()
        return {'k': k, 'sub': m.group(2), 'who': norm_key(w) if w.upper() != 'TEAM' else 'TEAM'}
    return {'k': 'other', 'who': None}

def process(g):
    """returns Hub-schema dict. tno '1' = home, '2' = away"""
    away, home = g['teams'][0], g['teams'][1]
    T = {'1': home, '2': away}
    side_t = {'h': '1', 'a': '2'}
    nper = max(e['p'] for e in g['pbp'])
    plen = lambda p: 1200 if p <= 2 else 300
    # name map
    nm = {}
    for tno, tm in T.items():
        for p in tm['players']:
            nm[(tno, p['key'])] = p
            p['short'], p['full'] = short_full(p['raw'])
            # fall back key variants
        keys = {p['key'] for p in tm['players']}
    def lookup(tno, key):
        if key in (None, 'TEAM'): return None
        p = nm.get((tno, key))
        if p: return p
        # fuzzy: same last name & first initial
        last = key.split(',')[0]
        c = [pp for (t2, k), pp in nm.items() if t2 == tno and k.split(',')[0] == last]
        if len(c) == 1: return c[0]
        c = [pp for (t2, k), pp in nm.items() if t2 == tno and k.split(',')[0] == last and k[len(last):len(last) + 2] == key[len(last):len(last) + 2]]
        if len(c) == 1: return c[0]
        import difflib
        ks = [k for (t2, k) in nm if t2 == tno]
        mm = difflib.get_close_matches(key, ks, n=1, cutoff=0.85)
        if mm: return nm[(tno, mm[0])]
        return None
    evs = []
    unmapped = collections.Counter()
    for e in g['pbp']:
        pe = parse_evt(e['text']); pe.update(p=e['p'], rem=e['rem'], side=e['side'], clock=e['clock'], text=e['text'])
        pe['tno'] = side_t.get(e['side'])
        evs.append(pe)
    # determine team for events with side==None? (all have side)
    # starters per period
    start = {}
    for p in range(1, nper + 1):
        for tno in '12':
            seen = []; subbed_in = set(); first = {}
            for e in evs:
                if e['p'] != p or e['tno'] != tno: continue
                pl = lookup(tno, e.get('who'))
                if pl is None: continue
                k = e['k']
                if pl['key'] in first: continue
                first[pl['key']] = k
            on = [k for k, v in first.items() if v != 'sub_in']
            start[(p, tno)] = on
    # prior-period carry to fill up to 5
    cur = {'1': [], '2': []}
    sec_on = collections.defaultdict(float)
    onoff = collections.defaultdict(lambda: {'sec': 0.0, 'f': 0, 'a': 0})
    pm = collections.defaultdict(lambda: [0, 0])
    stat_p = collections.defaultdict(lambda: collections.defaultdict(int))  # (tno,key)-> stats (game)
    qp = collections.defaultdict(lambda: collections.defaultdict(int))  # (p,tno,key)->stats
    qt = collections.defaultdict(lambda: collections.defaultdict(int))  # (p,tno)->stats
    lu = {}  # (tno, frozenset) -> stats
    luk = lambda tno: (tno, frozenset(cur[tno]))
    score = {'1': 0, '2': 0}
    log = collections.defaultdict(list)
    margin_samples = []  # (elapsed_sec, margin)
    own = collections.defaultdict(int)  # per team game-level counters from PBP
    sc = {'paint': {'1': 0, '2': 0}, 'fb': {'1': 0, '2': 0}, 'sc2': {'1': 0, '2': 0}, 'tov': {'1': 0, '2': 0}}
    pl_paint = collections.defaultdict(int); pl_fb = collections.defaultdict(int); pl_sc = collections.defaultdict(int)
    biggest_lead = {'1': 0, '2': 0}
    runs = {'1': 0, '2': 0}; best_run = {'1': 0, '2': 0}; last_scorer = None
    owner = None; flags = set(); ctx = None
    elapsed_prev = 0
    base = {1: 0, 2: 1200}
    def base_of(p): return 0 if p == 1 else 1200 + (p - 2 - 1) * 300 + 0 if p == 2 else 2400 + (p - 3) * 300
    def start_of(p): return 0 if p == 1 else (1200 if p == 2 else 2400 + (p - 3) * 300)
    def L(tno): return lu.setdefault(luk(tno), collections.defaultdict(float))
    timeline_pts = []
    lead_changes = 0; ties = 0; prev_sign = 0
    cur_period = 0
    last_el = 0
    flow = []
    lineup_ok = True
    def close_period():
        dt = start_of(cur_period) + plen(cur_period) - last_el
        if dt > 0:
            for tno in '12':
                for k in cur[tno]:
                    sec_on[(tno, k)] += dt; onoff[(tno, k)]['sec'] += dt
                L(tno)['sec'] += dt
    for e in evs:
        p = e['p']
        if p != cur_period:
            if cur_period: close_period()
            # close previous period time, set new lineups
            cur_period = p
            for tno in '12':
                st = list(start[(p, tno)])
                # fill from previous lineup if short
                if len(st) < 5:
                    for k in cur[tno]:
                        if k not in st and len(st) < 5: st.append(k)
                cur[tno] = st[:5]
            last_el = start_of(p)
            owner = None; flags = set(); ctx = None
        el = start_of(p) + (plen(p) - e['rem'])
        dt = max(0, el - last_el)
        if dt:
            for tno in '12':
                for k in cur[tno]:
                    sec_on[(tno, k)] += dt
                    onoff[(tno, k)]['sec'] += dt
                L(tno)['sec'] += dt
        last_el = el
        k = e['k']; tno = e['tno']; opp = '2' if tno == '1' else '1'
        pl = lookup(tno, e.get('who')) if tno else None
        if e.get('who') not in (None, 'TEAM') and pl is None and k not in ('other',):
            unmapped[(tno, e['who'])] += 1
        key = pl['key'] if pl else None
        def add(stat, n=1, tn=tno, kk=key):
            qt[(p, tn)][stat] += n
            if kk: qp[(p, tn, kk)][stat] += n; stat_p[(tn, kk)][stat] += n
            ls_ = 'pfouls' if stat == 'pf' else stat
            lt = L(tn); lt[ls_] += n
            lo = L('2' if tn == '1' else '1'); lo['opp_' + stat] += n
        if k == 'sub_out':
            if key in cur[tno]: cur[tno].remove(key)
            continue
        if k == 'sub_in':
            if key and key not in cur[tno]:
                if len(cur[tno]) >= 5: pass
                cur[tno].append(key)
            continue
        if k in ('good', 'miss'):
            typ = e['typ']
            is3 = typ.startswith('3PT') or typ == '3PTR'
            isft = typ == 'FT'
            if not isft and owner != tno and not (ctx and ctx[0] == tno):
                owner = tno; flags = set()
            if isft and owner != tno and not (ctx and ctx[0] == tno):
                owner = tno; flags = set()
            if isft:
                add('fta');
                if k == 'good': add('ftm')
            else:
                add('fga');
                if is3: add('p3a')
                if k == 'good':
                    add('fgm');
                    if is3: add('p3m')
            if k == 'good':
                pts = 1 if isft else (3 if is3 else 2)
                fl = flags
                if ctx and ctx[0] == tno and isft: fl = ctx[1]
                add('pts', pts)
                if not isft:
                    # mark paint/fb
                    pass
                if e['paint']: sc['paint'][tno] += pts; pl_paint[(tno, key)] += pts; add('paint', pts)
                if e['fb']: sc['fb'][tno] += pts; pl_fb[(tno, key)] += pts; add('fastbreak', pts)
                if 'oreb' in fl: sc['sc2'][tno] += pts; pl_sc[(tno, key)] += pts; add('secondchance', pts)
                if 'to' in fl: sc['tov'][tno] += pts; add('offtov', pts)
                score[tno] += pts
                for kk in cur[tno]:
                    pm[(tno, kk)][0] += pts; onoff[(tno, kk)]['f'] += pts
                for kk in cur[opp]:
                    pm[(opp, kk)][1] += pts; onoff[(opp, kk)]['a'] += pts
                L(tno)['pf'] += pts; L(opp)['pa'] += pts
                mg = score['1'] - score['2']
                sign = (mg > 0) - (mg < 0)
                if sign != 0 and prev_sign != 0 and sign != prev_sign: lead_changes += 1
                if sign == 0 and prev_sign != 0 or (sign == 0 and not flow and False): ties += 1
                if sign != 0: prev_sign = sign
                elif prev_sign == 0: pass
                prev_sign = sign if sign != 0 else prev_sign
                if mg > biggest_lead['1']: biggest_lead['1'] = mg
                if -mg > biggest_lead['2']: biggest_lead['2'] = -mg
                if last_scorer == tno: runs[tno] += pts
                else:
                    runs = {'1': 0, '2': 0}; runs[tno] = pts
                last_scorer = tno
                best_run[tno] = max(best_run[tno], runs[tno])
                sub = 'FT' if isft else typ.lower()
                log[p].append({'gt': e['clock'].rjust(5, '0') if e['clock'] and len(e['clock']) == 4 else e['clock'], 'tno': tno, 'player': pl['short'] if pl else '?',
                               'type': 'freethrow' if isft else ('3pt' if is3 else '2pt'), 'sub': ('1of1' if isft else ({'layup': 'layup', 'jumper': 'jumpshot', 'dunk': 'dunk', 'tipin': 'tip-in'}.get(typ.lower(), typ.lower()))),
                               'pts': pts, 's1': score['1'], 's2': score['2'], 'paint': e['paint'], 'fb': e['fb']})
                if not isft:
                    ctx = (tno, set(flags)); owner = opp; flags = set()
                else:
                    pass
            else:
                if not isft: ctx = None
            continue
        if k == 'rebound_off':
            add('oreb'); add('reb')
            if pl is None and e.get('who') == 'TEAM': qt[(p, tno)]['teamreb'] += 1
            owner = tno; flags = set(flags) | {'oreb'}; ctx = None
            continue
        if k == 'rebound_def':
            add('dreb'); add('reb')
            owner = tno; flags = set(); ctx = None
            continue
        if k == 'rebound_deadb':
            ctx = None; continue
        if k == 'turnover':
            add('tov')
            owner = opp; flags = {'to'}; ctx = None
            continue
        if k == 'steal': add('stl'); continue
        if k == 'block': add('blk'); continue
        if k == 'assist': add('ast'); continue
        if k == 'foul':
            add('pf')
            continue
        if k == 'timeout': continue
    close_period()
    # ---- consolidate
    return dict(evs=evs, start=start, sec_on=sec_on, onoff=onoff, pm=pm, stat_p=stat_p, qp=qp, qt=qt, lu=lu, score=score, log=log, sc=sc,
                pl_paint=pl_paint, pl_fb=pl_fb, pl_sc=pl_sc, biggest_lead=biggest_lead, best_run=best_run, lead_changes=lead_changes,
                nper=nper, unmapped=unmapped, nm=nm, T=T)

if __name__ == '__main__':
    f = sys.argv[1]
    g = parse_game(f)
    r = process(g)
    print(g['title'], g['date'], g['site'])
    for tno, tm in r['T'].items():
        print(tno, tm['code'], tm['score'], tm['extra'])
        print('  PBP sc2', r['sc']['sc2'][tno], 'tov', r['sc']['tov'][tno], 'paint', r['sc']['paint'][tno], 'fb', r['sc']['fb'][tno])
    print('score', r['score'], 'unmapped', dict(r['unmapped']))
