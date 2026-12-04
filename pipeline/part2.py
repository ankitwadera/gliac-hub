# ---------- conference / all-games toggle ----------
rep("const TEAM_MAP = allTeams();\nconst TEAM_NAMES = [...TEAM_MAP.keys()].sort();",
"""const isConf = g => !!(g.teams['1'].gliac && g.teams['2'].gliac);
let TEAM_MAP = allTeams();
let TEAM_NAMES = [...TEAM_MAP.keys()].sort();
const ALL_TEAM_NAMES = [...new Set(Object.keys(ROSTERS))].sort();
function rebuildTeamMap(){
  TEAM_MAP = allTeams(); TEAM_NAMES = [...TEAM_MAP.keys()].sort();
  if(!TEAM_MAP.has(state.team) && TEAM_NAMES.length){ state.team = TEAM_NAMES.includes('Lake Superior State') ? 'Lake Superior State' : TEAM_NAMES[0]; }
  if(TEAM_MAP.has(state.team)) initGi();
}""")
rep("  GAMES.forEach((g,gi)=>{\n    ['1','2'].forEach(tno=>{\n      if(!g.teams[tno].gliac) return;",
    "  GAMES.forEach((g,gi)=>{\n    if(state && state.confOnly && !isConf(g)) return;\n    ['1','2'].forEach(tno=>{\n      if(!g.teams[tno].gliac) return;")
rep("let state = { page:'team',", "var state = { confOnly:false, page:'team',")
# TEAM_MAP is built before state exists -> hoist: state declared via var, check at call time
rep("function allTeams(){", "var state;\nfunction allTeams(){")
rep("let TEAM_MAP = allTeams();", "let TEAM_MAP = allTeams();  /* state undefined here -> all games */")
# standings and league lineups respect filter
rep("  GAMES.map((g,gi)=>({g,gi})).sort(", "  GAMES.map((g,gi)=>({g,gi})).filter(({g})=>!(state.confOnly && !isConf(g))).sort(")
rep("  GAMES.forEach((g,gi)=>{ ['1','2'].forEach(tno=>{ if(g.teams[tno].gliac) all.push({gi,tno}); }); });",
    "  GAMES.forEach((g,gi)=>{ if(state.confOnly && !isConf(g)) return; ['1','2'].forEach(tno=>{ if(g.teams[tno].gliac) all.push({gi,tno}); }); });")
# header control
rep("        <select id=\"teamSelect\"></select>", "        <div class=\"scopebtns\" id=\"confBtns\"><button data-conf=\"all\">All games</button><button data-conf=\"conf\">GLIAC only</button></div>\n        <select id=\"teamSelect\"></select>")
rep("function buildControls(){\n", """function buildControls(){
  const cb = document.getElementById('confBtns');
  cb.style.display = (state.page==='roster'||state.page==='profile') ? 'none' : '';
  [...cb.querySelectorAll('button')].forEach(b=>{
    b.classList.toggle('active', (b.dataset.conf==='conf')===state.confOnly);
    b.onclick = ()=>{ state.confOnly = b.dataset.conf==='conf'; rebuildTeamMap(); render(); };
  });
""")
# banner when conference-only and few games
rep("function render(){\n  buildControls();\n  buildTabs();\n  const app = document.getElementById('app');",
"""function confBanner(){
  if(!state.confOnly) return '';
  const n = GAMES.filter(isConf).length;
  return `<div class="card" style="padding:10px 14px;margin-bottom:12px;"><div class="desc" style="margin:0">GLIAC-only view: ${n} conference game${n===1?'':'s'} played so far (box score + play-by-play). Non-conference games are hidden here; switch to All games for the full season.</div></div>`;
}
function render(){
  buildControls();
  buildTabs();
  const app = document.getElementById('app');
  if(state.confOnly && !TEAM_NAMES.length && ['team','rankings','players'].includes(state.page)){
    app.innerHTML = confBanner() + '<div class="card"><div class="desc">No GLIAC conference games have been loaded yet.</div></div>'; return;
  }""")
# ---------- player enrichment + profile ----------
rep("const PER_LEN = p =>", """function rosterKey(n){ const w=(n||'').toLowerCase().replace(/[.'’]/g,'').split(/\\s+/).filter(x=>x&&!['ii','iii','iv','jr','sr'].includes(x)); return (w[w.length-1]||'')+'|'+((w[0]||'').slice(0,3)); }
const ROSTER_IDX = {};
Object.entries(ROSTERS).forEach(([t,l])=>l.forEach(p=>{ ROSTER_IDX[t+'|'+rosterKey(p.name)] = p; }));
GAMES.forEach(g=>['1','2'].forEach(tno=>{ const T=g.teams[tno]; T.players.forEach(p=>{
  p.pkey = T.gliac ? T.name+'|'+rosterKey(p.full_name) : '';
  const r = ROSTER_IDX[p.pkey]; p.cls = r ? r.cls : ''; p.img = r ? r.img||'' : ''; if(r && r.pos && !p.pos) p.pos = r.pos;
}); }));
const PER_LEN = p =>""")
# classes + photo in tables
s_cols_old = "['pos','Pos']"
assert s.count(s_cols_old)>=5
s = s.replace("['pos','Pos']", "['pos','Pos'],['cls','Yr']")
rep("pos:p.pos, shirt:'', games:0,", "pos:p.pos, cls:p.cls||'', img:p.img||'', pkey:p.pkey||'', team:t.name, shirt:'', games:0,")
rep("""    const v = disp!==undefined ? disp : (r[k]!==undefined&&r[k]!==null?r[k]:'—');
    const title""", """    let v = disp!==undefined ? disp : (r[k]!==undefined&&r[k]!==null?r[k]:'—');
    if(k==='full_name'){
      if(r.pkey) v = `<a class="plink" data-pk="${escAttr(r.pkey)}">${v}</a>`;
      if(r.img) v = `<span class="pn"><img class="rostimg sm" src="${r.img}" alt="">${v}</span>`;
    }
    const title""")
rep("  .tlogo{", "  .rostimg.sm{ width:22px;height:22px;display:inline-block;vertical-align:middle;margin-right:7px; } .pn{ white-space:nowrap; } a.plink{ cursor:pointer; color:inherit; border-bottom:1px dotted var(--muted); }\n  .pfhead{ display:flex; gap:16px; align-items:center; flex-wrap:wrap; } .pfimg{ width:92px;height:92px;border-radius:14px;object-fit:cover;background:var(--surface-2); } .pfmeta{ display:flex; gap:6px 18px; flex-wrap:wrap; color:var(--muted); font-size:13px; margin-top:6px; } .pfmeta b{ color:var(--ink); }\n  .tlogo{")
rep("<button data-page=\"roster\">Roster</button>", "<button data-page=\"roster\">Roster</button>\n          <button data-page=\"profile\">Player Profiles</button>")
# roster names clickable
rep("<td style=\"text-align:left\"><b>${p.name}</b>${extra", "<td style=\"text-align:left\"><b><a class=\"plink\" data-pk=\"${escAttr(team+'|'+rosterKey(p.name))}\">${p.name}</a></b>${extra")
# profile controls
rep("  const onRoster = state.page==='roster';", "  const onRoster = state.page==='roster' || state.page==='profile';")
rep("  if(state.page==='roster'){ nav.style.display='none'; return; }", "  if(state.page==='roster' || state.page==='profile'){ nav.style.display='none'; return; }")
rep("  document.getElementById('teamSelect').style.display = hideTeamControls ? 'none' : '';", "  document.getElementById('teamSelect').style.display = (hideTeamControls || state.page==='profile') ? 'none' : '';")
# roster: team select should list all teams on roster page
rep("  teamSel.innerHTML = TEAM_NAMES.map(n=>", "  teamSel.innerHTML = (state.page==='roster' ? ALL_TEAM_NAMES : TEAM_NAMES).map(n=>")
rep("teamSel.onchange = ()=>{ state.team = teamSel.value; initGi(); state.tab='overview'; render(); };", "teamSel.onchange = ()=>{ state.team = teamSel.value; if(TEAM_MAP.get(state.team)&&TEAM_MAP.get(state.team).length) initGi(); state.tab='overview'; render(); };")
rep("function initGi(){\n  const entries = TEAM_MAP.get(state.team);\n  state.gi = entries[entries.length-1].gi;\n}", "function initGi(){\n  const entries = TEAM_MAP.get(state.team) || [];\n  if(entries.length) state.gi = entries[entries.length-1].gi;\n}")
profile = r"""
function pct1(a,b){ return b? (100*a/b).toFixed(1)+'%' : '—'; }
function statLine(o){ // o: totals
  const gp=o.gp||0; const f=v=>gp?(v/gp).toFixed(1):'—';
  const ts = (o.fga+0.44*o.fta)? (100*o.pts/(2*(o.fga+0.44*o.fta))).toFixed(1)+'%' : '—';
  return `<td>${gp}</td><td>${o.gs??'—'}</td><td>${gp&&o.min? (o.min/gp).toFixed(1):'—'}</td><td><b>${f(o.pts)}</b></td><td>${f(o.reb)}</td><td>${f(o.ast)}</td><td>${f(o.stl)}</td><td>${f(o.blk)}</td><td>${f(o.tov)}</td><td>${pct1(o.fgm,o.fga)}</td><td>${pct1(o.p3m,o.p3a)}</td><td>${pct1(o.ftm,o.fta)}</td><td>${ts}</td>`;
}
function playerTracked(team, rkey){
  const tot = {gp:0,gs:0,min:0,pts:0,reb:0,ast:0,stl:0,blk:0,tov:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0,oreb:0,dreb:0,pf:0}; const log=[];
  GAMES.forEach((g,gi)=>['1','2'].forEach(tno=>{
    const T=g.teams[tno]; if(T.name!==team) return;
    const p = T.players.find(x=>rosterKey(x.full_name)===rkey); if(!p) return;
    const O = g.teams[otherTno(tno)];
    const [m,s]=(p.min||'0:00').split(':').map(Number); const mn=m+(s||0)/60;
    if(mn>0) tot.gp++; if(p.starter) tot.gs++; tot.min+=mn;
    ['pts','reb','ast','stl','blk','tov','fgm','fga','p3m','p3a','ftm','fta','oreb','dreb','pf'].forEach(k=>tot[k]+=p[k]||0);
    log.push({gi,date:g.date,opp:O.name,home:tno==='1',res:(T.score>O.score?'W ':'L ')+T.score+'-'+O.score,p});
  }));
  return {tot,log,name:null};
}
function renderProfile(){
  // pick player
  const all = [];
  Object.entries(ROSTERS).forEach(([t,l])=>l.forEach(p=>all.push({team:t,name:p.name,pk:t+'|'+rosterKey(p.name),jersey:p.jersey})));
  // box-score-only players (e.g. Ferris State, transfers not on roster list)
  const seen = new Set(all.map(x=>x.pk));
  GAMES.forEach(g=>['1','2'].forEach(tno=>{ const T=g.teams[tno]; if(!T.gliac) return; T.players.forEach(p=>{ const pk=T.name+'|'+rosterKey(p.full_name); if(!seen.has(pk)){ seen.add(pk); all.push({team:T.name,name:p.full_name,pk,jersey:p.shirt}); } }); }));
  all.sort((a,b)=>a.team.localeCompare(b.team)||a.name.localeCompare(b.name));
  if(!state.player || !seen.has(state.player)){ const l = all.find(x=>x.team==='Lake Superior State'); state.player = (l||all[0]).pk; }
  const cur = all.find(x=>x.pk===state.player); const team = cur.team; const rk = state.player.split('|').slice(1).join('|');
  const r = ROSTER_IDX[state.player] || {name:cur.name, jersey:cur.jersey, pos:'', cls:'', height:'', weight:'', hometown:'', hs:'', img:'', hist:[], prior:'', bio:''};
  const tr = playerTracked(team, rk);
  const groups = {}; all.forEach(x=>{ (groups[x.team]=groups[x.team]||[]).push(x); });
  const opts = Object.keys(groups).sort().map(t=>`<optgroup label="${t}">${groups[t].map(x=>`<option value="${escAttr(x.pk)}" ${x.pk===state.player?'selected':''}>${x.name}${x.jersey?' (#'+x.jersey+')':''}</option>`).join('')}</optgroup>`).join('');
  const hist = (r.hist||[]);
  const ext = (r.ext||[]);
  const extLine = e=>{ const gp=e.gp||0; const f=v=>(v===null||v===undefined)?'—':v.toFixed(1); const pc=v=>(v===null||v===undefined)?'—':(100*v).toFixed(1)+'%';
    return `<td>${gp}</td><td>—</td><td>${gp&&e.min? (e.min/gp).toFixed(1):'—'}</td><td><b>${f(e.pts)}</b></td><td>${f(e.reb)}</td><td>${f(e.ast)}</td><td>${f(e.stl)}</td><td>${f(e.blk)}</td><td>${f(e.tov)}</td><td>${pc(e.fg)}</td><td>${pc(e.p3)}</td><td>${pc(e.ft)}</td><td>${pc(e.ts)}</td>`; };
  const lvl = {D1:'D1',D2:'D2',JUCO:'JUCO','U SPORTS':'U SPORTS'};
  const seasonRows = [...hist.map(h=>({s:h.season,html:`<tr><td style="text-align:left">${h.season}</td><td style="text-align:left">${logoImg(h.school)}${h.school}</td><td>D2</td>${statLine(h)}</tr>`})),
               ...ext.map(e=>({s:e.season,html:`<tr><td style="text-align:left">${e.season}</td><td style="text-align:left">${logoImg(e.school)}${e.school}</td><td>${lvl[e.level]||e.level}</td>${extLine(e)}</tr>`}))].sort((a,b)=>a.s.localeCompare(b.s));
  const rows = seasonRows.map(x=>x.html).join('');
  const trRow = tr.tot.gp ? `<tr style="background:var(--surface-2)"><td style="text-align:left"><b>2026-27</b> <span style="color:var(--muted);font-size:11px">(tracked games)</span></td><td style="text-align:left">${logoImg(team)}${team}</td><td>D2</td>${statLine(tr.tot)}</tr>` : '';
  const car = {gp:0,gs:0,min:0,pts:0,reb:0,ast:0,stl:0,blk:0,tov:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0};
  [...hist, tr.tot].forEach(h=>Object.keys(car).forEach(k=>car[k]+=(h[k]||0)));
  let carCells = statLine(car);
  if(ext.length){
    const c2={gp:car.gp,gs:car.gs,min:car.min,pts:car.pts,reb:car.reb,ast:car.ast,stl:car.stl,blk:car.blk,tov:car.tov};
    ext.forEach(e=>{ c2.gp+=e.gp||0; c2.min+=(e.min||0); ['pts','reb','ast','stl','blk','tov'].forEach(k=>{ c2[k]+=(e[k]||0)*(e.gp||0); }); });
    const g2=c2.gp, f=v=>g2?(v/g2).toFixed(1):'—';
    carCells = `<td>${g2}</td><td>—</td><td>${g2?(c2.min/g2).toFixed(1):'—'}</td><td><b>${f(c2.pts)}</b></td><td>${f(c2.reb)}</td><td>${f(c2.ast)}</td><td>${f(c2.stl)}</td><td>${f(c2.blk)}</td><td>${f(c2.tov)}</td><td>—</td><td>—</td><td>—</td><td>—</td>`;
  }
  const carRow = (hist.length||ext.length||tr.tot.gp) ? `<tr style="font-weight:700;border-top:2px solid var(--line)"><td style="text-align:left">Career (loaded)</td><td></td><td></td>${carCells}</tr>` : '';
  const extNote = ext.length ? `<div class="desc"><b>Before ${team}:</b> ${[...new Set(ext.map(e=>e.school+' ('+e.level+')'))].join(' → ')}. <span style="color:var(--muted)">Matched by name across D1, D2, JUCO and U SPORTS season data; verify for common names.</span></div>` : '';
  const prior = extNote ? (r.prior ? extNote + `<div class="desc"><b>School site:</b> ${r.prior}.</div>` : extNote) : r.prior ? `<div class="desc"><b>Before ${team}:</b> ${r.prior}. <span style="color:var(--muted)">Prior-school stats are not available for this player (D3, NAIA and pre-2023 JUCO/D2 seasons are not in the data).</span></div>` : (/\(|Community|College|Univ/i.test(r.hs||'') ? `<div class="desc"><b>Previous school(s):</b> ${r.hs}. <span style="color:var(--muted)">Prior-school stats are not loaded in this hub yet.</span></div>` : '');
  const logRows = tr.log.map(x=>`<tr><td style="text-align:left">${x.date}</td><td style="text-align:left">${x.home?'vs':'at'} ${x.opp}</td><td>${x.res}</td><td>${x.p.min}</td><td><b>${x.p.pts}</b></td><td>${x.p.reb}</td><td>${x.p.ast}</td><td>${x.p.stl}</td><td>${x.p.blk}</td><td>${x.p.tov}</td><td>${x.p.fgm}-${x.p.fga}</td><td>${x.p.p3m}-${x.p.p3a}</td><td>${x.p.ftm}-${x.p.fta}</td><td>${x.p.pm>0?'+':''}${x.p.pm}</td></tr>`).join('');
  const bioTxt = r.bio ? `<div class="card"><h2>Bio highlights</h2><div class="desc" style="line-height:1.6">${r.bio}${r.bio.length>=600?'…':''}</div></div>` : '';
  const head = ['Season','School','Lvl','GP','GS','MPG','PPG','RPG','APG','SPG','BPG','TOV','FG%','3P%','FT%','TS%'];
  return `<div class="card"><div class="no-print" style="margin-bottom:12px"><select id="profileSel" style="max-width:100%">${opts}</select></div>
    <div class="pfhead">${r.img?`<img class="pfimg" src="${r.img}" alt="">`:'<div class="pfimg"></div>'}
      <div><h2 style="margin:0">${r.name}</h2>
      <div class="pfmeta"><span>${logoImg(team)}<b>${team}</b></span><span>#<b>${r.jersey||cur.jersey||'—'}</b></span><span>Pos <b>${r.pos||'—'}</b></span><span>Class <b>${r.cls||'—'}</b></span>${r.height?`<span>Ht <b>${r.height}</b></span>`:''}${r.weight?`<span>Wt <b>${r.weight}</b></span>`:''}${r.hometown?`<span>Hometown <b>${r.hometown}</b></span>`:''}${r.hs?`<span>HS / previous <b>${r.hs}</b></span>`:''}</div></div></div>${prior?`<div style="margin-top:12px">${prior}</div>`:''}</div>
    <div class="card"><h2>Career &amp; Season Stats</h2><div class="desc">Per-game averages by season: GLIAC schools from their official site stats, earlier D1 / D2 / JUCO / U SPORTS seasons from season-level data (matched by name), plus 2026-27 from the box scores tracked here. GP counts games with minutes played.</div>
    <div class="tblwrap"><table class="stat"><thead><tr>${head.map((h,i)=>`<th style="${i<3?'text-align:left':''}">${h}</th>`).join('')}</tr></thead><tbody>${rows}${trRow}${carRow}${(rows||trRow)?'':`<tr><td colspan="16" style="text-align:left;color:var(--muted)">No college stats loaded for this player (freshman, or previous-school stats not available).</td></tr>`}</tbody></table></div></div>
    ${tr.log.length?`<div class="card"><h2>2026-27 Game Log</h2><div class="tblwrap"><table class="stat"><thead><tr><th style="text-align:left">Date</th><th style="text-align:left">Opponent</th><th>Result</th><th>MIN</th><th>PTS</th><th>REB</th><th>AST</th><th>STL</th><th>BLK</th><th>TOV</th><th>FG</th><th>3P</th><th>FT</th><th>+/-</th></tr></thead><tbody>${logRows}</tbody></table></div></div>`:''}
    ${bioTxt}`;
}
"""
rep("function confBanner(){", profile + "\nfunction confBanner(){")
rep("  if(state.page==='roster'){\n    app.innerHTML = renderRoster();", """  if(state.page==='profile'){
    app.innerHTML = renderProfile();
    const ps = document.getElementById('profileSel'); if(ps) ps.onchange = ()=>{ state.player = ps.value; render(); };
    document.getElementById('footnote').innerHTML = 'GLIAC-school seasons come from each school\\'s official stats pages; earlier D1, D2, JUCO and U SPORTS seasons (2016-17 onward for D1, 2023-24 onward for D2/JUCO) come from season-level data matched by player name and checked for class and timeline consistency; 2026-27 comes from the box scores tracked here. Ferris State\\'s own site could not be read.';
    return;
  }
  if(state.page==='roster'){\n    app.innerHTML = renderRoster();""")
rep("render();\n</script>", "document.addEventListener('click', e=>{ const a = e.target.closest && e.target.closest('a.plink'); if(a){ state.player = a.dataset.pk; state.page='profile'; render(); window.scrollTo(0,0); } });\nrender();\n</script>")

rep("  gameSel.style.display = state.scope==='game' ? '' : 'none';", "  gameSel.style.display = (state.scope==='game' && state.page!=='roster' && state.page!=='profile') ? '' : 'none';")
