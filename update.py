"""GLIAC Hub auto-updater.
Fetches new 2026-27 box scores from each team's athletics site, caches each parsed game in data/games/,
then rebuilds site/index.html. Safe to re-run: finished games are never fetched twice, and if a site is
unreachable the last good data is used."""
import os, re, sys, json, glob, time, subprocess, datetime, tempfile, shutil
import requests
ROOT = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.join(ROOT, 'pipeline'); CACHE = os.path.join(ROOT, 'data', 'games'); SITE = os.path.join(ROOT, 'site')
sys.path.insert(0, PIPE)
import assemble, sched, synergy_ingest, tags_ingest, extras, proc
import csv
DOMTEAM = {'dupanthers.com':'Davenport','gvsulakers.com':'Grand Valley State','lssulakers.com':'Lake Superior State','michigantechhuskies.com':'Michigan Tech','nmuwildcats.com':'Northern Michigan','parksiderangers.com':'Wisconsin-Parkside','pnwathletics.com':'Purdue Northwest','rooseveltlakers.com':'Roosevelt','svsucardinals.com':'Saginaw Valley State','wsuathletics.com':'Wayne State'}
SCHEDULE = []

SEASON = '2026-27'
GLIAC_SITES = ['dupanthers.com','gvsulakers.com','lssulakers.com','michigantechhuskies.com','nmuwildcats.com',
               'parksiderangers.com','pnwathletics.com','rooseveltlakers.com','svsucardinals.com','wsuathletics.com']
# Ferris State's own site blocks bots, so its games are picked up from opponents' sites. Add opponents here
# (any Sidearm-style athletics domain). Games with no GLIAC team are ignored automatically.
EXTRA_SITES = json.load(open(os.path.join(ROOT, 'extra_sites.json')))
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}

def fetch(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=40)
            if r.status_code == 200 and r.text: return r.text
            if r.status_code in (403, 404): return None
        except Exception as e:
            pass
        time.sleep(2 * (i + 1))
    return None

def box_links(dom):
    h = fetch(f'https://{dom}/sports/mens-basketball/schedule/{SEASON}')
    if not h: print('  schedule unavailable:', dom); return []
    if dom in DOMTEAM:
        try: SCHEDULE.extend(sched.parse(h, DOMTEAM[dom]))
        except Exception as e: print('  schedule parse failed:', dom, repr(e)[:100])
    paths = set(re.findall(r'href="([^"]*/stats/%s/[^"]*/boxscore/\d+)"' % SEASON, h))
    return sorted('https://%s%s' % (dom, p) for p in paths)

def write_tag_sheet(fp, gid, g):
    """Create a blank possession-tagging sheet for a new game (never overwrites one that staff already filled in)."""
    out = os.path.join(ROOT, 'data', 'tag_sheets', gid + '.csv')
    if os.path.exists(out): return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    r = proc.process(proc.parse_game(fp))
    rows = extras.sheet_rows(r, gid, g['iso'], lambda n: (assemble.canon(n) or (n,))[0])
    with open(out, 'w', encoding='utf8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def main():
    os.makedirs(CACHE, exist_ok=True); os.makedirs(SITE, exist_ok=True)
    new = 0
    for dom in GLIAC_SITES + EXTRA_SITES:
        links = box_links(dom)
        print(dom, len(links), 'box score links')
        for u in links:
            gid = '%s_%s' % (dom.split('.')[0], u.rsplit('/', 1)[1])
            jp = os.path.join(CACHE, gid + '.json'); sp = os.path.join(CACHE, gid + '.skip')
            if os.path.exists(jp):
                try:
                    cj = json.load(open(jp)); d0 = datetime.date.fromisoformat(cj['iso'])
                    if 'extras' in cj and (datetime.date.today() - d0).days > 4: continue   # old game: final, never re-fetch
                except Exception:
                    continue
            if os.path.exists(sp):
                # A skipped game (no GLIAC team found) is re-checked for 14 days, in case the school posted
                # the box score before it was final or with placeholder team names.
                try:
                    t0 = datetime.datetime.fromisoformat(json.load(open(sp))['t'])
                    if (datetime.datetime.now(datetime.timezone.utc) - t0).days >= 14: continue
                except Exception:
                    pass  # old-format skip file: re-check once and rewrite it
            html = fetch(u)
            if not html or 'play-by-play' not in html: print('  not ready:', u); continue
            tmp = tempfile.mkdtemp(); os.makedirs(tmp + '/raw')
            fp = f'{tmp}/raw/{gid}.html'; open(fp, 'w', encoding='utf8').write(html)
            try:
                g = assemble.build(fp)
            except Exception as e:
                print('  parse failed:', u, repr(e)[:120]); shutil.rmtree(tmp); continue
            if not any(g['teams'][t]['gliac'] for t in '12'):
                shutil.rmtree(tmp)
                json.dump({'u': u, 'n': [g['teams'][t]['name'] for t in '12'], 't': datetime.datetime.now(datetime.timezone.utc).isoformat()}, open(sp, 'w'))
                print('  skipped (no GLIAC team):', u, [g['teams'][t]['name'] for t in '12']); continue
            if os.path.exists(sp): os.remove(sp)
            try: write_tag_sheet(fp, gid, g)
            except Exception as e: print('  tag sheet failed:', gid, repr(e)[:100])
            shutil.rmtree(tmp)
            old_txt = open(jp).read() if os.path.exists(jp) else ''
            txt = json.dumps(g, separators=(',', ':'))
            if txt != old_txt:
                open(jp, 'w').write(txt); new += 1; print('  + new/updated game', gid, g['date'])
            time.sleep(1)
    # combine cached games, dedupe games that appear on both teams' sites
    games = {}
    for f in sorted(glob.glob(CACHE + '/*.json')):
        g = json.load(open(f))
        k = (g['iso'], tuple(sorted((g['teams']['1']['name'], g['teams']['2']['name']))), g['teams']['1']['score'], g['teams']['2']['score'])
        games.setdefault(k, g)
    G = sorted(games.values(), key=lambda x: (x['iso'], x['game_id']))
    json.dump(G, open(os.path.join(PIPE, 'games_raw.json'), 'w'), separators=(',', ':'))
    print(len(G), 'games total,', new, 'new')
    # schedule, Synergy exports and filled tag sheets -> small JSON files embedded in the page
    seen = set(); sch = []
    for r_ in SCHEDULE:
        k = (r_['team'], r_['date'], r_['opp'])
        if k not in seen: seen.add(k); sch.append(r_)
    old_sch = os.path.join(PIPE, 'schedule.json')
    if sch or not os.path.exists(old_sch): json.dump(sch, open(old_sch, 'w'), separators=(',', ':'))
    os.makedirs(os.path.join(ROOT, 'data', 'synergy'), exist_ok=True)
    json.dump(synergy_ingest.ingest(os.path.join(ROOT, 'data', 'synergy'), sched.gliac_name), open(os.path.join(PIPE, 'syn.json'), 'w'), separators=(',', ':'))
    json.dump(tags_ingest.ingest(os.path.join(ROOT, 'data', 'tag_sheets')), open(os.path.join(PIPE, 'tags.json'), 'w'), separators=(',', ':'))
    subprocess.check_call([sys.executable, os.path.join(PIPE, 'finalize.py')])
    subprocess.check_call([sys.executable, os.path.join(PIPE, 'patch.py')])
    page = open(os.path.join(PIPE, 'app_full.html'), encoding='utf8').read()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%b %-d, %Y %H:%M UTC')
    out = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           + page + f'<div style="text-align:center;font:11px sans-serif;color:#888;padding:10px">Auto-updated {stamp} · {len(G)} games</div></body></html>')
    open(os.path.join(SITE, 'index.html'), 'w', encoding='utf8').write(out)
    print('wrote site/index.html', len(out) // 1024, 'KB')

if __name__ == '__main__':
    main()
