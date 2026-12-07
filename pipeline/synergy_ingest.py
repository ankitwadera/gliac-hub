"""Normalise Synergy exports (CSV or XLSX) dropped into data/synergy/ into one table the hub can show.
Works from column NAMES, so small differences in Synergy's export layout are tolerated. Unknown columns are kept as extras.
Filename hints: include 'def' (defense) or 'off' (offense) in the file name; include 'player' for player tables."""
import csv, glob, os, re

ALIAS = {
    'team': ['team', 'team name', 'school'], 'player': ['player', 'player name', 'name'],
    'play': ['play type', 'playtype', 'play', 'type', 'category', 'action'],
    'poss': ['poss', 'possessions', 'poss.', '#poss', 'plays', 'total poss'],
    'ppp': ['ppp', 'points per possession', 'pts/poss', 'pts per poss'],
    'freq': ['freq', 'freq%', 'freq %', 'frequency %', 'freq. %', '%poss', '% poss', 'frequency', 'poss %', 'time %', 'time%'],
    'pts': ['pts', 'points'], 'fg': ['fg%', 'fg %'], 'efg': ['efg%', 'efg %', 'efg'], 'tov': ['to%', 'tov%', 'to %', 'tov %', 'turnover %'],
    'ft': ['ft%', 'ft %'], 'score': ['score%', 'score %'], 'sf': ['sf%', 'sf %'], 'pctile': ['%tile', 'percentile', 'pctile', 'rank %', 'pct'],
    'gp': ['gp', 'games', 'g'], 'side': ['side', 'offense/defense', 'o/d', 'type of poss'],
}
LOOK = {a: k for k, v in ALIAS.items() for a in v}

def _num(x):
    if x is None: return None
    s = str(x).strip().replace('%', '').replace(',', '')
    try: return float(s)
    except ValueError: return None

def _rows(path):
    if path.lower().endswith(('.xlsx', '.xlsm')):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            it = ws.iter_rows(values_only=True)
            hdr = next(it, None)
            while hdr is not None and not any(hdr): hdr = next(it, None)
            if not hdr: continue
            for r in it:
                if any(v is not None for v in r): yield ws.title, dict(zip([str(h or '') for h in hdr], r))
    else:
        with open(path, encoding='utf-8-sig', newline='') as fh:
            for r in csv.DictReader(fh): yield '', r

def ingest(syn_dir, canon_team):
    rows = []; files = []
    for f in sorted(glob.glob(os.path.join(syn_dir, '*.csv')) + glob.glob(os.path.join(syn_dir, '*.xlsx'))):
        name = os.path.basename(f).lower(); files.append(os.path.basename(f))
        side_hint = 'defense' if 'def' in name else 'offense'
        for sheet, r in _rows(f):
            m = {}; extra = {}
            for k, v in r.items():
                key = LOOK.get(re.sub(r'\s+', ' ', str(k).strip().lower()))
                if key: m[key] = v
                elif v not in (None, ''): extra[str(k)] = v
            if not m.get('play'): continue
            team = canon_team(str(m.get('team') or sheet or ''))
            if not team: continue
            side = str(m.get('side') or '').lower()
            side = 'defense' if side.startswith('d') else ('offense' if side.startswith('o') else side_hint)
            row = {'team': team, 'player': (str(m['player']).strip() if m.get('player') else ''), 'play': str(m['play']).strip(), 'side': side}
            for k in ('poss', 'ppp', 'freq', 'pts', 'fg', 'efg', 'tov', 'ft', 'score', 'sf', 'pctile', 'gp'):
                if k in m and _num(m[k]) is not None: row[k] = _num(m[k])
            rows.append(row)
    return {'files': files, 'rows': rows}
