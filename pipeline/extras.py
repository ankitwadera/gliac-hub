"""Extra per-game scouting detail derived from the play-by-play (shot types, assisted shots, clutch, runs, droughts,
time leading/trailing, and PBP-derived 'auto play types'). Called from assemble.build()."""
import collections

def _start(p): return 0 if p == 1 else (1200 if p == 2 else 2400 + (p - 3) * 300)
def _plen(p): return 1200 if p <= 2 else 300

TYPES = {'LAYUP': 'layup', 'JUMPER': 'jumper', 'DUNK': 'dunk', 'TIPIN': 'tip'}

def compute(r):
    evs = r['evs']; nper = r['nper']; nm = r['nm']
    total = 2400 + 300 * (nper - 2)
    out = {}
    shots = {t: collections.defaultdict(lambda: [0, 0]) for t in '12'}        # type -> [made, att]
    pshots = {t: collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])) for t in '12'}  # player -> type -> [m,a]
    ast_fg = {t: 0 for t in '12'}; ast_3 = {t: 0 for t in '12'}
    fb = {t: {'fga': 0, 'fgm': 0, 'pts': 0, 'tov': 0} for t in '12'}           # fastbreak attempts / points
    sec = {t: {'oreb': 0, 'pts': 0} for t in '12'}                             # second-chance
    clutch = {t: {'pts': 0, 'fga': 0, 'fgm': 0, 'fta': 0, 'ftm': 0, 'tov': 0} for t in '12'}
    clutch_on = False; clutch_sec = 0
    score = {'1': 0, '2': 0}
    last_score_el = {'1': 0, '2': 0}; drought = {'1': 0, '2': 0}
    lead_sec = {'1': 0, '2': 0, 'tie': 0}
    last_el = 0; prev_good = None
    owner_flags = {'1': set(), '2': set()}
    tov_off = {t: {'tov': 0, 'pts': 0} for t in '12'}
    pending_to = None
    for i, e in enumerate(evs):
        p = e['p']; el = _start(p) + (_plen(p) - e['rem'])
        dt = max(0, el - last_el)
        if dt:
            mg = score['1'] - score['2']
            lead_sec['1' if mg > 0 else ('2' if mg < 0 else 'tie')] += dt
            if clutch_on: clutch_sec += dt
        last_el = el
        k = e['k']; t = e['tno']
        mg = score['1'] - score['2']
        clutch_on = (p >= 3 or (p == 2 and e['rem'] <= 300)) and abs(mg) <= 5
        if k in ('good', 'miss') and t:
            typ = e['typ']; made = k == 'good'
            if typ == 'FT':
                if clutch_on: clutch[t]['fta'] += 1; clutch[t]['ftm'] += 1 if made else 0
            else:
                key = '3pt' if typ.startswith('3PT') else TYPES.get(typ, 'other')
                shots[t][key][1] += 1; shots[t][key][0] += 1 if made else 0
                if e.get('paint'): shots[t]['paint'][1] += 1; shots[t]['paint'][0] += 1 if made else 0
                pl = nm.get((t, e.get('who')))
                if pl is not None:
                    ps = pshots[t][pl['full']]; ps[key][1] += 1; ps[key][0] += 1 if made else 0
                if e.get('fb'):
                    fb[t]['fga'] += 1; fb[t]['fgm'] += 1 if made else 0
                if clutch_on: clutch[t]['fga'] += 1; clutch[t]['fgm'] += 1 if made else 0
            if made:
                pts = 1 if typ == 'FT' else (3 if typ.startswith('3PT') else 2)
                score[t] += pts
                if clutch_on: clutch[t]['pts'] += pts
                if e.get('fb'): fb[t]['pts'] += pts
                drought[t] = max(drought[t], el - last_score_el[t]); last_score_el[t] = el
                if typ != 'FT': prev_good = (i, t, typ)
        elif k == 'assist' and prev_good and prev_good[0] == i - 1 and t == prev_good[1]:
            ast_fg[t] += 1
            if prev_good[2].startswith('3PT'): ast_3[t] += 1
        elif k == 'turnover' and t:
            if clutch_on: clutch[t]['tov'] += 1
    for t in '12':
        drought[t] = max(drought[t], total - last_score_el[t])
    for t in '12':
        o = '2' if t == '1' else '1'
        out[t] = {
            'shots': {k: v for k, v in shots[t].items()},
            'pshots': {pn: {k: v for k, v in d.items()} for pn, d in pshots[t].items()},
            'ast_fg': ast_fg[t], 'ast_3': ast_3[t],
            'fb': fb[t], 'clutch': clutch[t], 'longest_drought': int(drought[t]),
            'lead_sec': int(lead_sec[t]), 'trail_sec': int(lead_sec[o]), 'tie_sec': int(lead_sec['tie']),
        }
    at, sc2 = auto_types(r)
    for t in '12':
        out[t]['auto'] = at[t]; out[t]['oreb_poss'] = sc2[t]
    out['clutch_sec'] = int(clutch_sec)
    out['final_margin'] = abs(score['1'] - score['2'])
    return out


def possessions(r):
    """Segment the PBP into possessions. Each: team, period, clock (start), points, result, text lines, flags.
    A possession ends on a made field goal (plus any and-one free throw), a turnover, a defensive rebound, or the end of a period."""
    evs = r['evs']; out = []; cur = None
    def close(res):
        nonlocal cur
        if cur is not None:
            cur['result'] = res; out.append(cur); cur = None
    prev_to_team = None
    for i, e in enumerate(evs):
        k = e['k']; t = e['tno']
        if cur is not None and e['p'] != cur['p']:
            close('end of period')
        if k in ('sub_in', 'sub_out', 'timeout', 'foul', 'steal', 'block', 'assist', 'other', 'rebound_deadb'):
            if cur is not None and k == 'assist': cur['lines'].append(e['text'])
            continue
        if k == 'rebound_def':
            if cur is not None and cur['team'] != t: close('missed shot, defensive rebound')
            elif cur is not None and cur['team'] == t: close('missed shot, defensive rebound')
            continue
        if k == 'rebound_off':
            if cur is not None and cur['team'] == t: cur['oreb'] = True; cur['lines'].append(e['text'])
            continue
        if k in ('good', 'miss', 'turnover'):
            if cur is not None and cur['team'] != t:
                close('made shot' if cur['pts'] else 'ended')
            if cur is None:
                cur = {'p': e['p'], 'clock': e['clock'], 'team': t, 'pts': 0, 'lines': [], 'fb': False, 'oreb': False,
                       'after_to': prev_to_team is not None and prev_to_team != t, 'shots': 0}
                prev_to_team = None
            cur['lines'].append(e['text'])
            if k == 'turnover':
                prev_to_team = t; close('turnover'); continue
            if e['typ'] != 'FT':
                cur['shots'] += 1
                if e.get('fb') and cur['shots'] == 1: cur['fb'] = True
            if k == 'good':
                cur['pts'] += 1 if e['typ'] == 'FT' else (3 if e['typ'].startswith('3PT') else 2)
                nxt = evs[i + 1] if i + 1 < len(evs) else None
                nn = [x for x in evs[i + 1:i + 4] if x['k'] not in ('assist', 'sub_in', 'sub_out', 'foul', 'timeout')][:1]
                if e['typ'] != 'FT' and not (nn and nn[0]['k'] in ('good', 'miss') and nn[0]['typ'] == 'FT' and nn[0]['tno'] == t):
                    close('made shot')
                elif e['typ'] == 'FT':
                    nn2 = [x for x in evs[i + 1:i + 4] if x['k'] not in ('sub_in', 'sub_out', 'foul', 'timeout')][:1]
                    if not (nn2 and nn2[0]['k'] in ('good', 'miss') and nn2[0]['typ'] == 'FT' and nn2[0]['tno'] == t):
                        # last free throw of the trip made (or next event is another team's)
                        close('made free throws')
    close('end of game')
    for n, p in enumerate(out, 1):
        p['id'] = n
        p['auto'] = 'Transition' if p['fb'] else ('Off turnover' if p['after_to'] else 'Half court')
    return out

def auto_types(r):
    """Points per possession by auto play type (Transition / Off turnover / Half court) and second-chance counts."""
    res = {t: {} for t in '12'}
    sec = {t: {'poss': 0, 'pts': 0} for t in '12'}
    for p in possessions(r):
        d = res[p['team']].setdefault(p['auto'], {'poss': 0, 'pts': 0}); d['poss'] += 1; d['pts'] += p['pts']
        if p['oreb']: sec[p['team']]['poss'] += 1; sec[p['team']]['pts'] += p['pts']
    return res, sec


def sheet_rows(r, game_id, date_iso, canon_name):
    """Rows for a possession-tagging sheet. Columns after 'auto_type' are left blank for staff (or Claude) to fill."""
    names = {t: canon_name(r['T'][t]['name']) for t in '12'}
    rows = []
    for p in possessions(r):
        o = '2' if p['team'] == '1' else '1'
        rows.append({'game_id': game_id, 'date': date_iso, 'possession': p['id'], 'period': p['p'], 'clock': p['clock'],
                     'team': names[p['team']], 'opponent': names[o], 'points': p['pts'], 'result': p['result'],
                     'auto_type': p['auto'], 'pbp': ' | '.join(p['lines'])[:400],
                     'play_type': '', 'coverage': '', 'notes': ''})
    return rows
