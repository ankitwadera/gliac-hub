"""Parse a Sidearm schedule page into rows: date, opponent, home/away/neutral, result or tip time."""
import re, datetime
from bs4 import BeautifulSoup

GLIAC_KEYS = {'grand valley': 'Grand Valley State', 'ferris state': 'Ferris State', 'parkside': 'Wisconsin-Parkside', 'davenport': 'Davenport',
              'michigan tech': 'Michigan Tech', 'purdue northwest': 'Purdue Northwest', 'purdue university northwest': 'Purdue Northwest', 'saginaw valley': 'Saginaw Valley State',
              'wayne state': 'Wayne State', 'roosevelt': 'Roosevelt', 'northern michigan': 'Northern Michigan', 'lake superior': 'Lake Superior State'}
MONTHS = {m: i for i, m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'], 1)}

def gliac_name(opp):
    o = opp.lower()
    if 'wayne state' in o and 'nebraska' in o: return None
    for k, v in GLIAC_KEYS.items():
        if k in o: return v
    return None

def parse(html, team, season_start=2026):
    s = BeautifulSoup(html, 'lxml'); rows = []; seen = set()
    for li in s.select('li.sidearm-schedule-game'):
        gid = li.get('data-game-id')
        if gid in seen: continue
        seen.add(gid)
        n = li.select_one('.sidearm-schedule-game-opponent-name'); a = n.select_one('a') if n else None
        opp = (a or n).get_text(' ', strip=True) if n else ''
        aria = (a.get('aria-label') if a else '') or ''
        d = li.select_one('.sidearm-schedule-game-opponent-date')
        dm = re.search(r'([A-Za-z]{3})[a-z]*\s+(\d+)', d.get_text(' ', strip=True)) if d else None
        if not dm or not opp: continue
        mon = MONTHS.get(dm.group(1).lower()[:3]); day = int(dm.group(2))
        if not mon: continue
        yr = season_start if mon >= 7 else season_start + 1
        iso = datetime.date(yr, mon, day).isoformat()
        tm = re.search(r'(\d{1,2}:\d{2}\s*[AP]M)', aria, re.I)
        cls = ' '.join(li.get('class', []))
        loc = 'away' if 'away-game' in cls else ('neutral' if 'neutral-game' in cls else 'home')
        res = li.select_one('.sidearm-schedule-game-result')
        rt = ' '.join(res.get_text(' ', strip=True).split()) if res else ''
        rm = re.match(r'([WLT]),?\s*(\d+)-(\d+)', rt)
        final = 'sidearm-schedule-game-completed' in cls and bool(rm)
        rows.append({'team': team, 'date': iso, 'opp': re.sub(r'^(vs\.?|at)\s+', '', opp), 'opp_gliac': gliac_name(opp), 'loc': loc,
                     'time': tm.group(1).upper() if tm else '', 'final': final,
                     'res': rm.group(1) if final else '', 'pf': int(rm.group(2)) if final else None, 'pa': int(rm.group(3)) if final else None})
    return rows
