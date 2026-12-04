PAST_JSON = open(D+'past.json').read()
rep("var state;\nfunction allTeams(){", "const PAST = " + PAST_JSON + ";\nvar state;\nfunction allTeams(){")
rep("  {id:'boxadv', label:'Box — Advanced'},\n  {id:'lineups', label:'Lineups'}, {id:'onoff', label:'On / Off'}, {id:'reco', label:'Recommendations'},\n];",
    "  {id:'boxadv', label:'Box — Advanced'},\n  {id:'history', label:'Past Seasons'},\n  {id:'lineups', label:'Lineups'}, {id:'onoff', label:'On / Off'}, {id:'reco', label:'Recommendations'},\n];")
rep("    else if(state.tab==='boxadv') html = renderSeasonBoxAdvanced();", "    else if(state.tab==='boxadv') html = renderSeasonBoxAdvanced();\n    else if(state.tab==='history') html = renderHistory();")
adv = r"""
/* ---------- advanced rates from raw totals (past seasons, profiles, rosters) ---------- */
function possOf(t){ return t.fga + 0.44*t.fta - t.oreb + t.tov; }
function advRates(p, T, O){
  // p: player totals {gp,min,fgm,fga,p3m,p3a,ftm,fta,pts,oreb,dreb,reb,ast,tov,stl,blk,pf}; T/O: team and opponent totals (T.min = team minutes)
  const o = {}; const m = p.min||0; const tm = T.min||0;
  const tsa = p.fga + 0.44*p.fta;
  o.ts = tsa>0 ? 100*p.pts/(2*tsa) : null;
  o.efg = p.fga>0 ? 100*(p.fgm+0.5*p.p3m)/p.fga : null;
  o.p3ar = p.fga>0 ? 100*p.p3a/p.fga : null;
  o.ftr = p.fga>0 ? 100*p.fta/p.fga : null;
  o.tov = (tsa+p.tov)>0 ? 100*p.tov/(tsa+p.tov) : null;
  o.asto = p.tov>0 ? p.ast/p.tov : null;
  const have = m>0 && tm>0, f = tm/5;
  const tposs = T.fga + 0.44*T.fta + T.tov;
  o.usg = have && tposs>0 ? 100*((tsa+p.tov)*f)/(m*tposs) : null;
  o.orb = have && (T.oreb+O.dreb)>0 ? 100*p.oreb*f/(m*(T.oreb+O.dreb)) : null;
  o.drb = have && (T.dreb+O.oreb)>0 ? 100*p.dreb*f/(m*(T.dreb+O.oreb)) : null;
  o.trb = have && (T.reb+O.reb)>0 ? 100*p.reb*f/(m*(T.reb+O.reb)) : null;
  const astDen = have ? (m/f)*T.fgm - p.fgm : 0;
  o.ast = astDen>0 ? 100*p.ast/astDen : null;
  const oposs = possOf(O);
  o.stl = have && oposs>0 ? 100*p.stl*f/(m*oposs) : null;
  o.blk = have && O.fga>0 ? 100*p.blk*f/(m*O.fga) : null;
  o.pts40 = m>0 ? 40*p.pts/m : null; o.reb40 = m>0 ? 40*p.reb/m : null; o.ast40 = m>0 ? 40*p.ast/m : null;
  const gs = p.pts + 0.4*p.fgm - 0.7*p.fga - 0.4*(p.fta-p.ftm) + 0.7*p.oreb + 0.3*p.dreb + p.stl + 0.7*p.ast + 0.7*p.blk - 0.4*p.pf - p.tov;
  o.gmsc = p.gp>0 ? gs/p.gp : null;
  o.mpg = p.gp>0 && m>0 ? m/p.gp : null;
  return o;
}
function fmtAdv(v, d, suf){ return (v===null||v===undefined||!isFinite(v)) ? '<span style="color:var(--muted)">—</span>' : v.toFixed(d===undefined?1:d)+(suf||''); }
const ADV_COLS = [['MPG','mpg',1,''],['TS%','ts',1,''],['eFG%','efg',1,''],['3PAr','p3ar',1,''],['FTr','ftr',1,''],['TOV%','tov',1,''],['USG%','usg',1,''],['ORB%','orb',1,''],['DRB%','drb',1,''],['AST%','ast',1,''],['STL%','stl',1,''],['BLK%','blk',1,''],['AST/TO','asto',2,''],['PTS/40','pts40',1,''],['REB/40','reb40',1,''],['GmSc','gmsc',1,'']];
function advCells(a){ return ADV_COLS.map(c=>`<td>${fmtAdv(a[c[1]],c[2],c[3])}</td>`).join(''); }
const ADV_HEAD = ADV_COLS.map(c=>`<th>${c[0]}</th>`).join('');

/* team + opponent totals for the 2026-27 tracked games (summed from player lines) */
function teamTracked(team){
  const mk = ()=>({gp:0,min:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0,pts:0,oreb:0,dreb:0,reb:0,ast:0,tov:0,stl:0,blk:0,pf:0});
  const T = mk(), O = mk(); let w=0,l=0,cw=0,cl=0;
  (TEAM_MAP.get(team)||[]).forEach(e=>{
    const g = GAMES[e.gi]; const A = g.teams[e.tno], B = g.teams[otherTno(e.tno)];
    [[T,A],[O,B]].forEach(([acc,X])=>{ X.players.forEach(p=>{ const [mm,ss]=(p.min||'0:00').split(':').map(Number); acc.min += mm+(ss||0)/60;
      ['fgm','fga','p3m','p3a','ftm','fta','pts','oreb','dreb','reb','ast','tov','stl','blk','pf'].forEach(k=>acc[k]+=p[k]||0); }); });
    T.gp++; O.gp++;
    if(A.score>B.score) w++; else l++;
    if(isConf(g)){ if(A.score>B.score) cw++; else cl++; }
  });
  return {T,O,w,l,cw,cl};
}
function teamRow(label, rec, T, O, extra){
  const gp = T.gp, poss = possOf(T), oposs = possOf(O);
  const pc=(a,b)=>b? (100*a/b).toFixed(1)+'%' : '—';
  const ef=t=>t.fga? (100*(t.fgm+0.5*t.p3m)/t.fga).toFixed(1)+'%':'—';
  const tov=t=>(t.fga+0.44*t.fta+t.tov)? (100*t.tov/(t.fga+0.44*t.fta+t.tov)).toFixed(1)+'%':'—';
  const orb=(a,b)=>(a.oreb+b.dreb)? (100*a.oreb/(a.oreb+b.dreb)).toFixed(1)+'%':'—';
  const ftr=t=>t.fga? (100*t.fta/t.fga).toFixed(1)+'%':'—';
  const ortg = poss? (100*T.pts/poss) : null, drtg = oposs? (100*O.pts/oposs) : null;
  const pace = gp&&T.min? ((poss+oposs)/2) / (T.min/5) * 40 : null;
  const pg=(v)=> gp? (v/gp).toFixed(1):'—';
  const net = ortg!==null&&drtg!==null ? (ortg-drtg) : null;
  return `<tr${extra||''}><td style="text-align:left"><b>${label}</b></td><td>${rec}</td><td>${gp}</td><td>${pg(T.pts)}</td><td>${pg(O.pts)}</td><td>${gp? ((T.pts-O.pts)/gp).toFixed(1):'—'}</td>
    <td>${pc(T.fgm,T.fga)}</td><td>${pc(T.p3m,T.p3a)}</td><td>${pc(T.ftm,T.fta)}</td><td>${ef(T)}</td><td>${ef(O)}</td><td>${tov(T)}</td><td>${tov(O)}</td><td>${orb(T,O)}</td><td>${orb(O,T)}</td><td>${ftr(T)}</td><td>${ftr(O)}</td>
    <td>${fmtAdv(ortg)}</td><td>${fmtAdv(drtg)}</td><td><b>${net===null?'—':(net>0?'+':'')+net.toFixed(1)}</b></td><td>${fmtAdv(pace)}</td></tr>`;
}
const HIST_HEAD = ['Season','W-L','GP','PPG','Opp PPG','Margin','FG%','3P%','FT%','eFG%','Opp eFG%','TOV%','Opp TOV%','ORB%','Opp ORB%','FTr','Opp FTr','ORtg','DRtg','Net','Pace'];
function recStr(r){ return r&&r.w!==undefined ? `${r.w}-${r.l}${r.cw!==undefined?` <span style="color:var(--muted)">(${r.cw}-${r.cl})</span>`:''}` : '—'; }
function renderHistory(){
  const team = state.team; const H = PAST[team]||{};
  const seasons = Object.keys(H).sort().reverse();
  const tt = teamTracked(team);
  const rows = [];
  if(tt.T.gp) rows.push(teamRow('2026-27 <span style="color:var(--muted);font-size:11px">(tracked'+(state.confOnly?', GLIAC only':'')+')</span>', `${tt.w}-${tt.l}${tt.cw+tt.cl?` <span style="color:var(--muted)">(${tt.cw}-${tt.cl})</span>`:''}`, tt.T, tt.O, ' style="background:var(--surface-2)"'));
  seasons.forEach(s=>{ const x=H[s]; rows.push(teamRow(s, recStr(x.rec), {...x.tot, gp:x.tot.gp}, {...x.opp, gp:x.tot.gp})); });
  if(!state.histSeason || !H[state.histSeason]) state.histSeason = seasons[0];
  const sel = state.histSeason, X = H[sel];
  let pl = '';
  if(X){
    const prow = X.players.filter(p=>p.gp>0).sort((a,b)=>b.min-a.min).map(p=>{
      const a = advRates(p, X.tot, X.opp);
      return `<tr><td style="text-align:left"><b><a class="plink" data-pk="${escAttr(team+'|'+rosterKey(p.name))}">${p.name}</a></b></td><td>${p.num}</td><td>${p.gp}</td><td>${p.gs}</td><td>${(p.pts/p.gp).toFixed(1)}</td><td>${(p.reb/p.gp).toFixed(1)}</td><td>${(p.ast/p.gp).toFixed(1)}</td>${advCells(a)}</tr>`; }).join('');
    pl = `<div class="card" style="margin-top:16px"><h2>${logoImg(team)}${team} ${sel} — Player Advanced</h2>
      <div class="no-print" style="margin-bottom:10px"><label style="font-size:12px;color:var(--muted)">Season <select id="histSel">${seasons.map(s=>`<option ${s===sel?'selected':''}>${s}</option>`).join('')}</select></label></div>
      <div class="desc">Rates use the team and opponent totals from that season's official stats page. Minutes are season totals, so USG%, ORB%, DRB%, AST%, STL% and BLK% are computed exactly as on the Player Stats page. Click a name to open the profile.</div>
      <div class="tblwrap"><table class="stat"><thead><tr><th style="text-align:left">Player</th><th>#</th><th>GP</th><th>GS</th><th>PPG</th><th>RPG</th><th>APG</th>${ADV_HEAD}</tr></thead><tbody>${prow}</tbody></table></div></div>`;
  }
  const gaps = Object.keys(H).length<7 ? `<div class="desc">Seasons not shown are not available on the school's site (${team==='Michigan Tech'?'Michigan Tech 2019-20 to 2021-22 have no stats table':team==='Roosevelt'?'Roosevelt 2022-23 page returned an error':'not retrievable'}).</div>` : '';
  return `<div class="card"><h2>${logoImg(team)}${team} — Past Seasons</h2>
    <div class="desc">Record (conference record in parentheses), scoring, shooting, four factors, efficiency and pace for every season back to 2019-20, from the school's official stats and schedule pages. ORtg/DRtg are points per 100 possessions (poss = FGA + 0.44·FTA − ORB + TOV). The 2026-27 row is built from the games tracked in this hub.</div>${gaps}
    ${team==='Ferris State' ? '<div class="desc">Ferris State\'s site blocks automated access, so no past seasons are available.</div>' : `<div class="tblwrap"><table class="stat"><thead><tr>${HIST_HEAD.map((h,i)=>`<th${i?'':' style="text-align:left"'}>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`}</div>${pl}`;
}
document.addEventListener('change', e=>{ if(e.target && e.target.id==='histSel'){ state.histSeason = e.target.value; render(); } });

/* roster: Basic / Advanced toggle */
const _renderRosterBasic = renderRoster;
renderRoster = function(){
  const view = state.rosterView || 'basic';
  const tog = `<div class="no-print" style="margin-bottom:12px;display:flex;gap:8px"><button class="btn${view==='basic'?' active':''}" data-rv="basic" style="padding:6px 12px;border:1px solid var(--line);border-radius:8px;background:${view==='basic'?'var(--accent,#2563eb)':'var(--surface)'};color:${view==='basic'?'#fff':'inherit'};cursor:pointer">Basic</button><button class="btn${view==='adv'?' active':''}" data-rv="adv" style="padding:6px 12px;border:1px solid var(--line);border-radius:8px;background:${view==='adv'?'var(--accent,#2563eb)':'var(--surface)'};color:${view==='adv'?'#fff':'inherit'};cursor:pointer">Advanced</button></div>`;
  if(view==='basic'){ return tog + _renderRosterBasic(); }
  const team = state.team, list = ROSTERS[team]||[]; const tt = teamTracked(team);
  const agg = {};
  (TEAM_MAP.get(team)||[]).forEach(e=>{ GAMES[e.gi].teams[e.tno].players.forEach(p=>{
    const k = rosterKey(p.full_name); const a = agg[k]||(agg[k]={name:p.full_name,shirt:p.shirt,gp:0,gs:0,min:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0,pts:0,oreb:0,dreb:0,reb:0,ast:0,tov:0,stl:0,blk:0,pf:0});
    const [mm,ss]=(p.min||'0:00').split(':').map(Number); const mn=mm+(ss||0)/60; if(mn>0) a.gp++; if(p.starter) a.gs++; a.min+=mn;
    ['fgm','fga','p3m','p3a','ftm','fta','pts','oreb','dreb','reb','ast','tov','stl','blk','pf'].forEach(f=>a[f]+=p[f]||0); }); });
  const used = new Set(); const rows = [];
  list.forEach(p=>{ const k=rosterKey(p.name); used.add(k); rows.push({p,a:agg[k]}); });
  Object.keys(agg).forEach(k=>{ if(!used.has(k)) rows.push({p:{name:agg[k].name,jersey:agg[k].shirt,pos:'',cls:'',img:''},a:agg[k]}); });
  rows.sort((x,y)=>((y.a?y.a.min:-1)-(x.a?x.a.min:-1)));
  const body = rows.map(({p,a})=>{
    const r = a&&a.gp? advRates(a, tt.T, tt.O) : null;
    const cells = r ? advCells(r) : ADV_COLS.map(()=>'<td><span style="color:var(--muted)">—</span></td>').join('');
    return `<tr><td>${p.img?`<img class="rostimg" src="${p.img}" alt="">`:'<div class="rostimg"></div>'}</td><td class="shirtcell">${p.jersey||''}</td><td style="text-align:left"><b><a class="plink" data-pk="${escAttr(team+'|'+rosterKey(p.name))}">${p.name}</a></b></td><td>${p.pos||'—'}</td><td>${p.cls||'—'}</td><td>${a?a.gp:0}</td><td>${a?a.gs:0}</td>${cells}</tr>`; }).join('');
  return tog + `<div class="card"><h2>${logoImg(team)}${team} — Roster Advanced</h2>
    <div class="desc">Advanced rates for the 2026-27 games tracked in this hub, ordered by minutes. Rates use this team's and its opponents' totals over the same games; they stabilise as the season goes on. Click a name for the full profile with every past season.</div>
    <div class="tblwrap"><table class="stat"><thead><tr><th></th><th class="shirtcell">#</th><th style="text-align:left">Player</th><th>Pos</th><th>Yr</th><th>GP</th><th>GS</th>${ADV_HEAD}</tr></thead><tbody>${body}</tbody></table></div></div>`;
};
document.addEventListener('click', e=>{ const b = e.target.closest && e.target.closest('[data-rv]'); if(b){ state.rosterView = b.dataset.rv; render(); } });

/* profile: advanced table across past seasons */
function profileAdvanced(team, r, tr){
  const rk = rosterKey(r.name); const rows = [];
  (r.hist||[]).forEach(h=>{
    const X = (PAST[h.school]||{})[h.season]; if(!X) return;
    const p = X.players.find(q=>rosterKey(q.name)===rk); if(!p||!p.gp) return;
    rows.push({s:h.season, school:h.school, a:advRates(p, X.tot, X.opp), gp:p.gp});
  });
  rows.sort((a,b)=>a.s.localeCompare(b.s));
  let html = rows.map(x=>`<tr><td style="text-align:left">${x.s}</td><td style="text-align:left">${logoImg(x.school)}${x.school}</td><td>${x.gp}</td>${advCells(x.a)}</tr>`).join('');
  if(tr && tr.tot.gp){ const tt = teamTracked(team); html += `<tr style="background:var(--surface-2)"><td style="text-align:left"><b>2026-27</b> <span style="color:var(--muted);font-size:11px">(tracked)</span></td><td style="text-align:left">${logoImg(team)}${team}</td><td>${tr.tot.gp}</td>${advCells(advRates(tr.tot, tt.T, tt.O))}</tr>`; }
  if(!html) return '';
  return `<div class="card"><h2>Advanced by Season</h2><div class="desc">TS%, eFG%, usage, rebound/assist/steal/block rates, TOV% and per-40 production for each season at a GLIAC school, plus Game Score per game (GmSc). Computed from the school's official season totals.</div>
    <div class="tblwrap"><table class="stat"><thead><tr><th style="text-align:left">Season</th><th style="text-align:left">School</th><th>GP</th>${ADV_HEAD}</tr></thead><tbody>${html}</tbody></table></div></div>`;
}
"""
rep("function confBanner(){", adv + "\nfunction confBanner(){")
# insert advanced card in profile: before the game log card
rep("    ${tr.log.length?`<div class=\"card\"><h2>2026-27 Game Log</h2>", "    ${profileAdvanced(team, r, tr)}\n    ${tr.log.length?`<div class=\"card\"><h2>2026-27 Game Log</h2>")
