import os
D=os.path.dirname(os.path.abspath(__file__))+'/'
import json, base64
s = open(D+'hub_template.html').read()
def rep(old, new, count=1):
    global s
    assert s.count(old) >= 1, old[:80]
    if count == 1: assert s.count(old) == 1, ('multi', old[:80], s.count(old))
    s = s.replace(old, new)

rep('<title>Rabbits Hub</title>', '<title>GLIAC Hub</title>')
rep('<div class="mark" id="brandMark">SR</div>', '<div class="mark" id="brandMark">LSSU</div>')
rep('<div class="sub">Scouting &amp; Analytics</div>', '<div class="sub">GLIAC Men\'s Basketball &middot; 2026-27</div>')
rep('<button data-page="team">Team Hub</button>', '<button data-page="team">Team Hub</button>\n          <button data-page="roster">Roster</button>')
rep("  .brand .sub{", "  .brand .mark.logo{ background:#fff; padding:3px; } .brand .mark img{ width:100%; height:100%; object-fit:contain; }\n  .rostimg{ width:36px;height:36px;border-radius:50%;object-fit:cover;background:var(--surface-2);display:block; }\n  .tlogo{ width:18px;height:18px;object-fit:contain;vertical-align:-4px;margin-right:6px; }\n  .brand .sub{")
# only GLIAC teams selectable
rep("      const name = g.teams[tno].name;\n      if(!map.has(name)) map.set(name, []);", "      if(!g.teams[tno].gliac) return;\n      const name = g.teams[tno].name;\n      if(!map.has(name)) map.set(name, []);")
rep("team: TEAM_NAMES.includes('Svendborg Rabbits') ? 'Svendborg Rabbits' : TEAM_NAMES[0],", "team: TEAM_NAMES.includes('Lake Superior State') ? 'Lake Superior State' : TEAM_NAMES[0],")
rep("  GAMES.forEach((g,gi)=>{ ['1','2'].forEach(tno=>all.push({gi,tno})); });", "  GAMES.forEach((g,gi)=>{ ['1','2'].forEach(tno=>{ if(g.teams[tno].gliac) all.push({gi,tno}); }); });")
rep("const TEAM_NAMES = [...TEAM_MAP.keys()];", "const TEAM_NAMES = [...TEAM_MAP.keys()].sort();")
# standings guard
rep("      const r = rec[t.name], won = t.score>o.score;", "      const r = rec[t.name]; if(!r) return; const won = t.score>o.score;")
rep("/* Team \"1\" in the FIBA feed is the home side (confirmed against basketligaen.dk game-info). */", "/* Team \"1\" is the home side (second team listed in the Sidearm box score). Standings cover the 11 GLIAC schools; their non-conference games count toward overall records. */")
# logos
logos = {}
import os
for n in ['Grand Valley State','Ferris State','Wisconsin-Parkside','Davenport','Michigan Tech','Purdue Northwest','Lake Superior State','Saginaw Valley State','Wayne State','Roosevelt','Northern Michigan']:
    logos[n] = 'data:image/png;base64,' + base64.b64encode(open(D+'logos/' + n.replace(' ', '_') + '.png', 'rb').read()).decode()
roster = json.load(open(D+'roster_full2.json'))
for t in roster:
    for p in roster[t]: p.pop('photo', None)
rep("const GAMES = __GAME_DATA__;", "const GAMES = __GAME_DATA__;\nconst LOGOS = " + json.dumps(logos) + ";\nconst ROSTERS = " + json.dumps(roster, ensure_ascii=False) + ";\nconst PER_LEN = p => p<=2 ? 20 : 5;\nfunction periodsOf(g){ return Object.keys(g.quarters).map(Number).sort((a,b)=>a-b); }\nfunction plabel(p, g){ if(p===1) return 'H1'; if(p===2) return 'H2'; const n = periodsOf(g).length-2; return n>1 ? 'OT'+(p-2) : 'OT'; }\nfunction logoImg(n){ return LOGOS[n] ? `<img class=\"tlogo\" src=\"${LOGOS[n]}\" alt=\"\">` : ''; }")
# brand mark
rep("  document.getElementById('brandMark').textContent = state.team.split(' ').map(w=>w[0]).join('').slice(0,3).toUpperCase();",
    "  { const bm = document.getElementById('brandMark'); if(LOGOS[state.team]){ bm.classList.add('logo'); bm.innerHTML = `<img src=\"${LOGOS[state.team]}\" alt=\"\">`; } else { bm.classList.remove('logo'); bm.textContent = state.team.split(' ').map(w=>w[0]).join('').slice(0,3).toUpperCase(); } }")
rep("    document.getElementById('brandMark').textContent = 'RK';", "    document.getElementById('brandMark').classList.remove('logo'); document.getElementById('brandMark').textContent = 'RK';")
rep("    document.getElementById('brandMark').textContent = 'PL';", "    document.getElementById('brandMark').classList.remove('logo'); document.getElementById('brandMark').textContent = 'PL';")
# roster page controls
rep("  const onPlayers = state.page==='players';\n  const hideTeamControls = onRankings || onPlayers;\n  document.getElementById('teamSelect').style.display = hideTeamControls ? 'none' : '';\n  document.getElementById('scopeBtns').style.display = hideTeamControls ? 'none' : '';\n  document.getElementById('gameSelect').style.display = (hideTeamControls || state.scope!=='game') ? 'none' : '';",
    "  const onPlayers = state.page==='players';\n  const onRoster = state.page==='roster';\n  const hideTeamControls = onRankings || onPlayers;\n  document.getElementById('teamSelect').style.display = hideTeamControls ? 'none' : '';\n  document.getElementById('scopeBtns').style.display = (hideTeamControls || onRoster) ? 'none' : '';\n  document.getElementById('gameSelect').style.display = (hideTeamControls || onRoster || state.scope!=='game') ? 'none' : '';")
rep("  const tabs = state.scope==='game' ? GAME_TABS : SEASON_TABS;\n  nav.innerHTML", "  if(state.page==='roster'){ nav.style.display='none'; return; }\n  nav.style.display = '';\n  const tabs = state.scope==='game' ? GAME_TABS : SEASON_TABS;\n  nav.innerHTML")
# periods dynamic: overview
rep("  const periods=[1,2,3,4];\n", "  const periods=periodsOf(g);\n")
rep("${periods.map(p=>`<th>Q${p}</th>`).join('')}", "${periods.map(p=>`<th>${plabel(p,g)}</th>`).join('')}")
# quarters
rep("  for(let p=1;p<=4;p++){\n    const q=g.quarters[p], a=q.teams[aTno], b=q.teams[bTno];", "  for(const p of periodsOf(g)){\n    const q=g.quarters[p], a=q.teams[aTno], b=q.teams[bTno];")
rep('<div class="qn">Q${p}</div>', '<div class="qn">${plabel(p,g)}</div>')
rep("    for(let q=1;q<=4;q++){\n      const qs=(g.quarter_player", "    for(const q of periodsOf(g)){\n      const qs=(g.quarter_player")
rep("<th>Q1</th><th>Q2</th><th>Q3</th><th>Q4</th><th>Total</th>", "${periodsOf(g).map(p=>`<th>${plabel(p,g)}</th>`).join('')}<th>Total</th>")
rep("<h2>Quarter-by-Quarter</h2>", "<h2>Half-by-Half</h2>")
rep("<h2>Player Scoring by Quarter</h2>", "<h2>Player Scoring by Half</h2>")
rep("  .qgrid{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }", "  .qgrid{ display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:10px; }")
rep("  {id:'quarters', label:'Quarters'}", "  {id:'quarters', label:'Halves'}")
# flow
rep("  const qlines = [1,2,3].map(q=>{ const x=pad+(q/4)*(w-2*pad);", "  const pers = periodsOf(g); const totMin = pers.reduce((a,p)=>a+PER_LEN(p),0); let cum=0;\n  const qlines = pers.slice(0,-1).map(p=>{ cum+=PER_LEN(p); const x=pad+(cum/totMin)*(w-2*pad);")
rep("  for(let q=1;q<=4;q++){\n    const plays=(g.scoring_log[q]||[]);", "  for(const q of pers){\n    const plays=(g.scoring_log[q]||[]);")
rep("${q===4?'open':''}>", "${q===pers[pers.length-1]?'open':''}>")
rep("<summary>Q${q} scoring plays (${plays.length})</summary>", "<summary>${plabel(q,g)} scoring plays (${plays.length})</summary>")
rep("Dashed lines mark quarter breaks.", "Dashed lines mark the end of each half.")
rep("Every made shot and free throw, by quarter, with the running score.", "Every made shot and free throw, by half, with the running score (home score first).")
rep("Score, eFG%, TOV%, and offensive rating by period.", "Score, eFG%, TOV%, and offensive rating by half (overtime shown separately).")
# footnotes
i = s.index("    'Source: FIBA LiveStats play-by-play")
j = s.index("';", i) + 2
s = s[:i] + "    'Source: official GLIAC school-site box scores and play-by-play (Sidearm Sports), reprocessed event-by-event (possessions, substitutions, scoring plays) for lineup, on/off and per-player splits. Team totals, paint, fastbreak, second-chance and turnover points are the official box-score figures. Rate stats from small samples (single games, short lineup stints) are noisy — read them alongside minutes played. Ferris State has 3 games missing (its site blocks automated access) and Grand Valley State\\'s Nov 20 game vs Schoolcraft has no box score.';" + s[j:]
rep("'Standings and rankings are computed only from the games tracked in this hub (additive across all tracked games per team), so a team that has played more games than are loaded here will show a s", "'Standings and rankings cover the 11 GLIAC teams and are computed only from the games tracked in this hub (non-conference games included, additive across all tracked games per team), so a team that has played more games than are loaded here will show a s")
# standings: logos
rep("${r.rank}</span>${r.team}`;", "${r.rank}</span>${logoImg(r.team)}${r.team}`;")
# roster page render
rosterfn = r"""
function renderRoster(){
  const team = state.team, list = ROSTERS[team] || [];
  const agg = {};
  (TEAM_MAP.get(team)||[]).forEach(e=>{
    const t = GAMES[e.gi].teams[e.tno];
    t.players.forEach(p=>{
      const k = rosterKey(p.full_name); const a = agg[k] || (agg[k]={gp:0,sec:0,pts:0,reb:0,ast:0,stl:0,blk:0,gs:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0,name:p.full_name,shirt:p.shirt,pos:p.pos});
      const [m,sc] = (p.min||'0:00').split(':').map(Number); const sec = m*60+(sc||0);
      if(sec>0){ a.gp++; a.sec+=sec; }
      ['pts','reb','ast','stl','blk','fgm','fga','p3m','p3a','ftm','fta'].forEach(f=>a[f]+=p[f]); if(p.starter) a.gs++;
    });
  });
  const used = new Set();
  const rows = list.map(p=>{
    const k = rosterKey(p.name); used.add(k); const a = agg[k];
    return {p, a};
  });
  Object.keys(agg).forEach(k=>{ if(!used.has(k)) rows.push({p:{name:agg[k].name, jersey:agg[k].shirt, pos:agg[k].pos||'', cls:'', height:'', weight:'', hometown:'', hs:'', img:''}, a:agg[k], extra:true}); });
  const f1 = v=>v.toFixed(1);
  const body = rows.map(({p,a,extra})=>{
    const gp = a? a.gp:0;
    const cell = (v)=> gp? v : '<span style="color:var(--muted)">—</span>';
    return `<tr><td>${p.img?`<img class="rostimg" src="${p.img}" alt="">`:'<div class="rostimg"></div>'}</td>
      <td class="shirtcell">${p.jersey||''}</td><td style="text-align:left"><b>${p.name}</b>${extra?' <span style="color:var(--muted);font-size:11px">(box score only)</span>':''}</td><td>${p.pos||'—'}</td><td>${p.cls||''}</td><td>${p.height||''}</td><td>${p.weight||''}</td>
      <td style="text-align:left">${p.hometown||''}</td><td style="text-align:left">${p.hs||''}</td>
      <td>${gp||'—'}</td><td>${cell(a?a.gs:0)}</td><td>${cell(a? f1(a.sec/60/gp):0)}</td><td>${cell(a? f1(a.pts/gp):0)}</td><td>${cell(a? f1(a.reb/gp):0)}</td><td>${cell(a? f1(a.ast/gp):0)}</td>
      <td>${cell(a&&a.fga? (100*a.fgm/a.fga).toFixed(1)+'%':'—')}</td><td>${cell(a&&a.p3a? (100*a.p3m/a.p3a).toFixed(1)+'%':'—')}</td></tr>`;
  }).join('');
  const missing = !list.some(p=>!p.boxonly) ? `<div class="desc">No roster page could be retrieved for ${team} (its site blocks automated access). Players below come from box scores.</div>` : '';
  return `<div class="card"><h2>${logoImg(team)}${team} — Roster</h2>
    <div class="desc">2026-27 roster from the school's official site, with season averages from the games tracked in this hub (GP = games played).</div>${missing}
    <div class="tblwrap"><table class="stat"><thead><tr><th></th><th class="shirtcell">#</th><th style="text-align:left">Player</th><th>Pos</th><th>Yr</th><th>Ht</th><th>Wt</th><th style="text-align:left">Hometown</th><th style="text-align:left">High school / previous</th><th>GP</th><th>GS</th><th>MPG</th><th>PPG</th><th>RPG</th><th>APG</th><th>FG%</th><th>3P%</th></tr></thead><tbody>${body}</tbody></table></div></div>`;
}
"""
rep("/* ---------- render ---------- */\nfunction render(){", rosterfn + "\n/* ---------- render ---------- */\nfunction render(){")
rep("  if(state.page==='players'){\n    app.innerHTML = state.playersTab", "  if(state.page==='roster'){\n    app.innerHTML = renderRoster();\n    document.getElementById('footnote').innerHTML = 'Rosters are from each school\\'s official men\\'s basketball roster page (Ferris State\\'s site could not be retrieved).';\n    return;\n  }\n  if(state.page==='players'){\n    app.innerHTML = state.playersTab")
exec(open(D+'part2.py').read())
exec(open(D+'part3.py').read())
exec(open(D+'part4.py').read())
G = open(D+'games.json').read()
assert 'let ' not in '' 
out = s.replace('__GAME_DATA__', G)
open(D+'app_full.html', 'w').write(out)
print(len(out) // 1024, 'KB')
