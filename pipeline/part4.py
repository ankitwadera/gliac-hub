import json as _json
rep("var state;\nfunction allTeams(){", "const SCHED = " + open(D+'schedule.json').read() + ";\nconst SYN = " + open(D+'syn.json').read() + ";\nconst TAGS = " + open(D+'tags.json').read() + ";\nvar state;\nfunction allTeams(){")
rep('<button data-page="roster">Roster</button>', '<button data-page="roster">Roster</button>\n          <button data-page="scout">Scout</button>')
scout = r"""
/* ================= SCOUT: opponent reports, schedule/standings, situations, compare, play types ================= */
const SCOUT_TABS = [{id:'report',label:'Scouting Report'},{id:'sched',label:'Schedule & Standings'},{id:'sit',label:'Situations'},{id:'compare',label:'Compare & Watch List'},{id:'play',label:'Play Types'}];
const FOCUS = 'Lake Superior State';
function nz(x){ return (x===null||x===undefined||!isFinite(x)) ? null : x; }
function pc(a,b){ return b>0 ? 100*a/b : null; }
function f1(v,d){ return nz(v)===null ? '<span style="color:var(--muted)">—</span>' : v.toFixed(d===undefined?1:d); }
function minOf(p){ const [m,s]=(p.min||'0:00').split(':').map(Number); return m+(s||0)/60; }
const TKEYS = ['pts','fgm','fga','p3m','p3a','ftm','fta','oreb','dreb','reb','ast','stl','blk','tov','pf','paint','fastbreak','secondchance','pts_off_tov','bench_pts'];
function emptyT(){ const o={}; TKEYS.forEach(k=>o[k]=0); return o; }
function scoutGames(team){
  const out=[];
  GAMES.forEach(g=>['1','2'].forEach(tno=>{ if(g.teams[tno].name!==team) return; const o=tno==='1'?'2':'1';
    out.push({g, tno, o, T:g.teams[tno], O:g.teams[o], ex:(g.extras&&g.extras[tno])||null, exo:(g.extras&&g.extras[o])||null}); }));
  return out.sort((a,b)=>a.g.iso.localeCompare(b.g.iso));
}
function sumShots(list, who){ const s={}; list.forEach(x=>{ const e = who==='o'? x.exo : x.ex; if(!e||!e.shots) return; Object.entries(e.shots).forEach(([k,v])=>{ const a=s[k]||(s[k]=[0,0]); a[0]+=v[0]; a[1]+=v[1]; }); }); return s; }
function sumAuto(list, who){ const s={}; list.forEach(x=>{ const e = who==='o'? x.exo : x.ex; if(!e||!e.auto) return; Object.entries(e.auto).forEach(([k,v])=>{ const a=s[k]||(s[k]={poss:0,pts:0}); a.poss+=v.poss; a.pts+=v.pts; }); }); return s; }
function profile(team){
  const L = scoutGames(team); const n=L.length;
  const T=emptyT(), O=emptyT(); let mins=0, ot=0;
  L.forEach(x=>{ TKEYS.forEach(k=>{ T[k]+=x.T.totals[k]||0; O[k]+=x.O.totals[k]||0; }); mins += 40 + 5*Math.max(0,(x.g.periods||2)-2); });
  const poss = T.fga+0.44*T.fta-T.oreb+T.tov, oposs = O.fga+0.44*O.fta-O.oreb+O.tov;
  const P = {team, n, L, T, O, poss, oposs};
  if(!n) return P;
  P.ortg=100*T.pts/poss; P.drtg=100*O.pts/oposs; P.net=P.ortg-P.drtg; P.pace=((poss+oposs)/2)/mins*40;
  P.efg=pc(T.fgm+0.5*T.p3m,T.fga); P.oefg=pc(O.fgm+0.5*O.p3m,O.fga);
  P.tov=100*T.tov/poss; P.otov=100*O.tov/oposs;
  P.orb=pc(T.oreb,T.oreb+O.dreb); P.orbA=pc(O.oreb,O.oreb+T.dreb); P.drb=100-P.orbA;
  P.ftr=pc(T.fta,T.fga); P.oftr=pc(O.fta,O.fga);
  P.p3ar=pc(T.p3a,T.fga); P.p3pct=pc(T.p3m,T.p3a); P.op3ar=pc(O.p3a,O.fga); P.op3pct=pc(O.p3m,O.p3a); P.ftpct=pc(T.ftm,T.fta);
  P.paintShare=pc(T.paint,T.pts); P.opaintShare=pc(O.paint,O.pts);
  P.fbpg=T.fastbreak/n; P.ofbpg=O.fastbreak/n; P.scpg=T.secondchance/n; P.oscpg=O.secondchance/n; P.offto=T.pts_off_tov/n; P.ooffto=O.pts_off_tov/n;
  P.benchpg=T.bench_pts/n; P.ppg=T.pts/n; P.oppg=O.pts/n; P.astPct=pc(T.ast,T.fgm); P.stlPct=100*T.stl/oposs; P.blkPct=pc(T.blk,O.fga-O.p3a);
  P.shots=sumShots(L,'t'); P.oshots=sumShots(L,'o'); P.auto=sumAuto(L,'t'); P.oauto=sumAuto(L,'o');
  let af=0, a3=0, m3=0, mf=0, lead=0, trail=0, tie=0, dr=0, drn=0, cl=0, close=[0,0], br=0;
  L.forEach(x=>{ const e=x.ex; if(e){ af+=e.ast_fg||0; a3+=e.ast_3||0; lead+=e.lead_sec||0; trail+=e.trail_sec||0; tie+=e.tie_sec||0; if(e.longest_drought!==undefined){ dr+=e.longest_drought; drn++; } }
    br += x.T.totals.biggest_run||0; const mg=Math.abs(x.T.score-x.O.score); if(mg<=5){ close[x.T.score>x.O.score?0:1]++; } });
  P.astFgPct = pc(af, T.fgm); P.ast3Pct = pc(a3, T.p3m); P.leadPct = (lead+trail+tie)? 100*lead/(lead+trail+tie) : null; P.drought = drn? dr/drn : null; P.bestRun = br/n; P.close=close;
  const cl2={pts:0,fga:0,fgm:0,fta:0,ftm:0,tov:0,opts:0}; L.forEach(x=>{ if(x.ex&&x.ex.clutch){ Object.keys(cl2).forEach(k=>{ if(k!=='opts') cl2[k]+=x.ex.clutch[k]||0; }); } if(x.exo&&x.exo.clutch) cl2.opts += x.exo.clutch.pts||0; });
  P.clutch=cl2;
  return P;
}
let _LG=null, _LGsig='';
function league(){
  const sig = GAMES.length+'|'+(GAMES[GAMES.length-1]||{}).game_id;
  if(_LG && _LGsig===sig) return _LG;
  const m={}; ALL_TEAM_NAMES.forEach(t=>{ const p=profile(t); if(p.n) m[t]=p; });
  _LG=m; _LGsig=sig; return m;
}
function rankOf(team, key, high){ const LG=league(); const arr=Object.values(LG).filter(p=>nz(p[key])!==null); if(!LG[team]||nz(LG[team][key])===null) return null;
  const v=LG[team][key]; const better = arr.filter(p=> high? p[key]>v : p[key]<v).length; return better+1; }
function rkTxt(team,key,high){ const r=rankOf(team,key,high); const n=Object.values(league()).filter(p=>nz(p[key])!==null).length; if(r===null) return '—'; const col = r<=Math.ceil(n/4)?'var(--good,#1f8a4c)': (r>n-Math.ceil(n/4)?'var(--bad,#c0392b)':'inherit'); return `<span style="color:${col};font-weight:600">#${r}</span><span style="color:var(--muted);font-size:11px">/${n}</span>`; }

/* ---- results from schedules (complete even where a box score is missing) ---- */
function teamRows(team){
  let rows = SCHED.filter(r=>r.team===team);
  if(team==='Ferris State'){ // Ferris's own site is blocked: rebuild its results from opponents' schedules
    rows = SCHED.filter(r=>r.opp_gliac==='Ferris State').map(r=>({team:team, date:r.date, opp:r.team, opp_gliac:r.team, loc: r.loc==='home'?'away':(r.loc==='away'?'home':'neutral'), time:r.time, final:r.final, res: r.final? (r.res==='W'?'L':(r.res==='L'?'W':'T')):'', pf:r.pa, pa:r.pf}));
  }
  return rows.sort((a,b)=>a.date.localeCompare(b.date));
}
function standingsRow(team){
  const rows=teamRows(team).filter(r=>r.final); let w=0,l=0,cw=0,cl=0,pf=0,pa=0; const form=[];
  rows.forEach(r=>{ const win=r.res==='W'; if(win) w++; else l++; if(r.opp_gliac){ if(win) cw++; else cl++; } pf+=r.pf; pa+=r.pa; form.push(win?'W':'L'); });
  const n=rows.length; return {team,w,l,cw,cl,pf,pa,n,form:form.slice(-5).join(''), partial: team==='Ferris State'};
}
function nextGames(team, k){ const today=new Date().toISOString().slice(0,10); return teamRows(team).filter(r=>!r.final && r.date>=today).slice(0,k||3); }
function defaultOpp(){
  const up = nextGames(FOCUS, 12).find(r=>r.opp_gliac); if(up) return up.opp_gliac;
  const any = nextGames(FOCUS,1)[0]; return (any&&any.opp_gliac) || ALL_TEAM_NAMES.find(t=>t!==FOCUS);
}
function fmtDate(iso){ const d=new Date(iso+'T12:00:00'); return d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}); }
function tbl(head, rows, opts){ opts=opts||{}; return `<div class="tblwrap"><table class="stat"><thead><tr>${head.map((h,i)=>`<th${i===0&&!opts.num0?' style="text-align:left"':''}>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`; }
function teamSelectHtml(id, val){ return `<select id="${id}">${ALL_TEAM_NAMES.map(t=>`<option ${t===val?'selected':''}>${t}</option>`).join('')}</select>`; }

/* ---- player aggregation (independent of conference toggle) ---- */
function playerAgg(team){
  const L=scoutGames(team); const T={min:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0,pts:0,oreb:0,dreb:0,reb:0,ast:0,tov:0,stl:0,blk:0,pf:0}, O={...T};
  const pl={};
  L.forEach(x=>{ const gm=[x.T.players, x.O.players];
    gm[0].forEach(p=>{ const mn=minOf(p); T.min+=mn; ['fgm','fga','p3m','p3a','ftm','fta','pts','oreb','dreb','reb','ast','tov','stl','blk','pf'].forEach(k=>T[k]+=p[k]||0);
      const a=pl[p.full_name]||(pl[p.full_name]={name:p.full_name,team,pos:p.pos,gp:0,gs:0,min:0,fgm:0,fga:0,p3m:0,p3a:0,ftm:0,fta:0,pts:0,oreb:0,dreb:0,reb:0,ast:0,tov:0,stl:0,blk:0,pf:0,log:[]});
      if(mn>0){ a.gp++; if(p.starter) a.gs++; a.min+=mn; ['fgm','fga','p3m','p3a','ftm','fta','pts','oreb','dreb','reb','ast','tov','stl','blk','pf'].forEach(k=>a[k]+=p[k]||0);
        a.log.push({iso:x.g.iso,min:mn,pts:p.pts,reb:p.reb,ast:p.ast,fga:p.fga,fta:p.fta,fgm:p.fgm,ftm:p.ftm,oreb:p.oreb,dreb:p.dreb,stl:p.stl,blk:p.blk,pf:p.pf,tov:p.tov}); } });
    gm[1].forEach(p=>{ ['fgm','fga','p3m','p3a','ftm','fta','pts','oreb','dreb','reb','ast','tov','stl','blk','pf'].forEach(k=>O[k]+=p[k]||0); });
  });
  Object.values(pl).forEach(a=>{ a.pshots={}; L.forEach(x=>{ const ps=x.ex&&x.ex.pshots&&x.ex.pshots[a.name]; if(ps) Object.entries(ps).forEach(([k,v])=>{ const s=a.pshots[k]||(a.pshots[k]=[0,0]); s[0]+=v[0]; s[1]+=v[1]; }); }); });
  return {pl:Object.values(pl), T, O};
}
let _PL=null, _PLsig='';
function allPlayers(){
  const sig=GAMES.length+'|'+(GAMES[GAMES.length-1]||{}).game_id; if(_PL&&_PLsig===sig) return _PL;
  const rows=[]; ALL_TEAM_NAMES.forEach(t=>{ const {pl,T,O}=playerAgg(t); pl.forEach(p=>{ if(p.gp<1) return; p.adv=advRates(p,T,O); p.cls=(ROSTER_IDX[t+'|'+rosterKey(p.name)]||{}).cls||''; p.img=(ROSTER_IDX[t+'|'+rosterKey(p.name)]||{}).img||''; rows.push(p); }); });
  _PL=rows; _PLsig=sig; return rows;
}
function pctile(arr, v){ const a=arr.filter(x=>nz(x)!==null); if(!a.length||nz(v)===null) return null; return Math.round(100*a.filter(x=>x<v).length/a.length + 50*a.filter(x=>x===v).length/a.length); }

/* ---- report text rules ---- */
function planBullets(opp){
  const LG=league(), A=LG[FOCUS], B=LG[opp]; const out=[]; if(!A||!B) return out;
  const rk=(k,h)=>rankOf(opp,k,h), n=Object.keys(LG).length, top=Math.ceil(n/3), low=n-top+1;
  const add=(good,txt)=>out.push({good,txt});
  const r=(k,h)=>rk(k,h);
  if(r('ortg',true)<=top) add(false,`Efficient offense: ${B.ortg.toFixed(1)} points per 100 possessions (#${r('ortg',true)} of ${n}).`);
  if(r('ortg',true)>=low) add(true,`Struggling offense: ${B.ortg.toFixed(1)} per 100 (#${r('ortg',true)} of ${n}). Make them score in the half court.`);
  if(r('drtg',false)<=top) add(false,`Stingy defense: allows ${B.drtg.toFixed(1)} per 100 (#${r('drtg',false)} of ${n}).`);
  if(r('drtg',false)>=low) add(true,`Soft defense: allows ${B.drtg.toFixed(1)} per 100 (#${r('drtg',false)} of ${n}). Attack early.`);
  if(r('pace',true)<=top) add(false,`Plays fast (${B.pace.toFixed(1)} possessions per 40). Get back and control transition; their fastbreak points per game are ${B.fbpg.toFixed(1)}.`);
  if(r('pace',true)>=low) add(false,`Slow, deliberate pace (${B.pace.toFixed(1)} per 40). Expect long possessions; protect the ball and make every one count.`);
  if(r('otov',true)<=top) add(false,`Their defense forces turnovers (opponents turn it over on ${B.otov.toFixed(1)}% of possessions, #${r('otov',true)}). Value the ball; against pressure take care in transition.`);
  if(r('tov',false)>=low) add(true,`Careless with the ball: ${B.tov.toFixed(1)}% turnover rate (#${r('tov',false)} of ${n}). Pressure and gamble where it fits.`);
  if(r('orb',true)<=top) add(false,`Strong offensive rebounding (${B.orb.toFixed(1)}%). Box out and send bodies to the glass.`);
  if(r('drb',true)>=low) add(true,`Allows offensive rebounds (their defensive rebound rate is ${B.drb.toFixed(1)}%, #${r('drb',true)}). Crash the offensive glass.`);
  if(r('p3ar',true)<=top) add(false,`Live by the three: ${B.p3ar.toFixed(0)}% of shots are threes, hitting ${B.p3pct.toFixed(1)}%. Run them off the line and close out under control.`);
  if(r('op3pct',true)<=top && B.n>=3) add(true,`Opponents shoot ${B.op3pct.toFixed(1)}% from three against them (#${r('op3pct',true)} worst). Space the floor.`);
  if(r('opaintShare',false)>=low) add(true,`Opponents score ${B.opaintShare.toFixed(0)}% of their points in the paint against them. Drive and play inside-out.`);
  if(r('paintShare',true)<=top) add(false,`${B.paintShare.toFixed(0)}% of their points come in the paint. Wall up and keep the ball out of the lane.`);
  if(r('ftr',true)<=top) add(false,`Gets to the line (free-throw rate ${B.ftr.toFixed(0)}). Stay disciplined; avoid cheap fouls.`);
  if(r('oftr',false)>=low) add(true,`Fouls a lot: opponents have a ${B.oftr.toFixed(0)} free-throw rate. Attack to draw fouls.`);
  if(r('fbpg',true)<=top) add(false,`${B.fbpg.toFixed(1)} fastbreak points per game. Sprint back after shots.`);
  if(r('offto',true)<=top) add(false,`${B.offto.toFixed(1)} points per game off turnovers (#${r('offto',true)}).`);
  if(B.drought!==null && B.n>=3) add(false,`Longest scoring drought averages ${Math.round(B.drought/60*10)/10} minutes per game. Look for stretches to build a lead.`);
  return out;
}

/* ---- tab: report ---- */
function renderReport(){
  const LG=league(); if(!state.scoutTeam || !LG[state.scoutTeam]) state.scoutTeam = (LG[defaultOpp()]? defaultOpp() : Object.keys(LG)[0]);
  const opp=state.scoutTeam, B=LG[opp], A=LG[FOCUS]; if(!B) return '<div class="card"><div class="desc">No games for this team yet.</div></div>';
  const st=standingsRow(opp), up=nextGames(opp,1)[0], nxt = nextGames(FOCUS,12).find(r=>r.opp_gliac===opp);
  const metrics=[['Offensive rating (pts/100)','ortg',true,1],['Defensive rating (pts/100)','drtg',false,1],['Net rating','net',true,1],['Pace (poss/40)','pace',true,1],
    ['eFG%','efg',true,1],['Opp eFG%','oefg',false,1],['Turnover %','tov',false,1],['Opp turnover % (forced)','otov',true,1],['Off. rebound %','orb',true,1],['Def. rebound %','drb',true,1],
    ['Free-throw rate','ftr',true,1],['Opp free-throw rate','oftr',false,1],['3-pt attempt rate','p3ar',true,1],['3P%','p3pct',true,1],['Opp 3P%','op3pct',false,1],['Paint pts share %','paintShare',true,1],
    ['Fastbreak pts/g','fbpg',true,1],['2nd-chance pts/g','scpg',true,1],['Pts off turnovers/g','offto',true,1],['Bench pts/g','benchpg',true,1]];
  const mrows=metrics.map(([lab,k,h,d])=>`<tr><td style="text-align:left">${lab}</td><td><b>${f1(B[k],d)}</b></td><td>${rkTxt(opp,k,h)}</td><td>${A?f1(A[k],d):'—'}</td><td>${A?rkTxt(FOCUS,k,h):'—'}</td></tr>`);
  const bul=planBullets(opp);
  const att=bul.filter(b=>b.good).map(b=>`<li>${b.txt}</li>`).join('')||'<li style="color:var(--muted)">No clear league-wide weakness yet.</li>';
  const gua=bul.filter(b=>!b.good).map(b=>`<li>${b.txt}</li>`).join('')||'<li style="color:var(--muted)">No standout strength yet.</li>';
  const mix=(S)=>{ const tot=['layup','dunk','tip','jumper','3pt'].reduce((a,k)=>a+((S[k]||[0,0])[1]),0);
    return ['layup','dunk','tip','jumper','3pt'].filter(k=>S[k]&&S[k][1]).map(k=>{ const [m,a]=S[k]; return `<tr><td style="text-align:left">${{layup:'Layups',dunk:'Dunks',tip:'Tip-ins',jumper:'2-pt jumpers',  '3pt':'Threes'}[k]}</td><td>${a}</td><td>${f1(pc(a,tot),0)}%</td><td>${f1(pc(m,a))}%</td></tr>`; }); };
  const au=(S)=>['Transition','Off turnover','Half court'].filter(k=>S[k]).map(k=>`<tr><td style="text-align:left">${k}</td><td>${S[k].poss}</td><td>${f1(S[k].poss/Math.max(1,Object.values(S).reduce((a,v)=>a+v.poss,0))*100,0)}%</td><td><b>${(S[k].pts/S[k].poss).toFixed(2)}</b></td></tr>`);
  const pa=playerAgg(opp); const tt=pa.T;
  const prow=pa.pl.filter(p=>p.gp>0).sort((a,b)=>b.min-a.min).slice(0,9).map(p=>{ const a=advRates(p,pa.T,pa.O), sh=p.pshots||{}; const tot=Object.values(sh).reduce((s,v)=>s+v[1],0); const th=(sh['3pt']||[0,0])[1], rim=((sh.layup||[0,0])[1]+(sh.dunk||[0,0])[1]+(sh.tip||[0,0])[1]);
    const ri=ROSTER_IDX[opp+'|'+rosterKey(p.name)]||{};
    return `<tr><td style="text-align:left"><b><a class="plink" data-pk="${escAttr(opp+'|'+rosterKey(p.name))}">${p.name}</a></b> <span style="color:var(--muted);font-size:11px">${ri.pos||p.pos||''} ${ri.cls||''}</span></td><td>${p.gp}</td><td>${(p.min/p.gp).toFixed(1)}</td><td><b>${(p.pts/p.gp).toFixed(1)}</b></td><td>${(p.reb/p.gp).toFixed(1)}</td><td>${(p.ast/p.gp).toFixed(1)}</td><td>${f1(a.ts)}</td><td>${f1(a.usg)}</td><td>${f1(pc(p.p3m,p.p3a))}</td><td>${tot? f1(100*rim/tot,0)+'% rim · '+f1(100*th/tot,0)+'% three':'—'}</td></tr>`; });
  const form=B.L.slice(-6).reverse().map(x=>{ const win=x.T.score>x.O.score; const ff=x.T.four_factors, of=x.O.four_factors;
    return `<tr><td style="text-align:left">${x.g.date}</td><td style="text-align:left">${x.tno==='1'?'vs':'at'} ${x.O.name}${x.O.gliac?'':''}</td><td style="color:${win?'var(--good,#1f8a4c)':'var(--bad,#c0392b)'};font-weight:700">${win?'W':'L'} ${x.T.score}-${x.O.score}</td><td>${f1(ff.ortg)}</td><td>${f1(ff.drtg)}</td><td>${f1(ff.efg_pct)}</td></tr>`; });
  return `<div class="card">
    <div class="no-print" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:12px"><label style="font-size:12px;color:var(--muted)">Opponent ${teamSelectHtml('scoutTeamSel',opp)}</label><button id="scoutPrint" class="btn" style="padding:6px 12px;border:1px solid var(--line);border-radius:8px;cursor:pointer;background:var(--surface)">Print / save PDF</button>
      ${nxt?`<span style="font-size:12px;color:var(--muted)">LSSU plays them ${fmtDate(nxt.date)} ${nxt.loc==='home'?'(home)':nxt.loc==='away'?'(away)':'(neutral)'} ${nxt.time||''}</span>`:''}</div>
    <h2>${logoImg(opp)}${opp} — Scouting Report</h2>
    <div class="desc">${st.w}-${st.l} overall${st.cw+st.cl?` · ${st.cw}-${st.cl} GLIAC`:''}${st.partial?' (partial: Ferris State\'s own site is blocked)':''} · last 5: ${st.form||'—'} · ${B.n} games with play-by-play · ${B.ppg.toFixed(1)} PPG, ${B.oppg.toFixed(1)} allowed. Ranks are among the ${Object.keys(league()).length} GLIAC teams with data; green = top quarter, red = bottom quarter.</div></div>
  <div class="grid2" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin-top:16px">
    <div class="card"><h2>How to attack them</h2><ul style="line-height:1.6;margin:8px 0 0 18px">${att}</ul></div>
    <div class="card"><h2>What to guard against</h2><ul style="line-height:1.6;margin:8px 0 0 18px">${gua}</ul></div></div>
  <div class="card" style="margin-top:16px"><h2>Team profile vs LSSU</h2>${tbl(['Metric',opp,'Rank','LSSU','Rank'],mrows)}</div>
  <div class="grid2" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin-top:16px">
    <div class="card"><h2>Their shot profile</h2><div class="desc">Field-goal attempts by type, from the play-by-play.</div>${tbl(['Shot type','FGA','% of FGA','FG%'],mix(B.shots))}</div>
    <div class="card"><h2>Shots they allow</h2><div class="desc">What opponents take and make against them.</div>${tbl(['Shot type','FGA','% of FGA','FG%'],mix(B.oshots))}</div>
    <div class="card"><h2>Their offense by situation</h2><div class="desc">Points per possession by how the possession started (from play-by-play, not film).</div>${tbl(['Type','Poss','Share','PPP'],au(B.auto))}</div>
    <div class="card"><h2>Their defense by situation</h2>${tbl(['Type','Poss','Share','PPP allowed'],au(B.oauto))}</div></div>
  <div class="card" style="margin-top:16px"><h2>Key players</h2>${tbl(['Player','GP','MPG','PPG','RPG','APG','TS%','USG%','3P%','Shot diet'],prow)}</div>
  <div class="card" style="margin-top:16px"><h2>Recent games</h2>${tbl(['Date','Opponent','Result','ORtg','DRtg','eFG%'],form)}</div>`;
}

/* ---- tab: schedule & standings ---- */
function renderSched(){
  const LG=league(); const srows=ALL_TEAM_NAMES.map(standingsRow).filter(r=>r.n);
  srows.sort((a,b)=> (b.cw-b.cl)-(a.cw-a.cl) || (b.cw+b.cl? b.cw/(b.cw+b.cl):0)-(a.cw+a.cl? a.cw/(a.cw+a.cl):0) || (b.w-b.l)-(a.w-a.l));
  const wp=r=>r.w+r.l? r.w/(r.w+r.l):0;
  const sos=t=>{ const o=teamRows(t).filter(r=>r.final&&r.opp_gliac); if(!o.length) return null; return 100*o.reduce((a,r)=>{ const s=srows.find(x=>x.team===r.opp_gliac); return a+(s?wp(s):0.5); },0)/o.length; };
  const strow=srows.map((r,i)=>`<tr><td style="text-align:left">${i+1}. ${logoImg(r.team)}<b>${r.team}</b>${r.partial?'*':''}</td><td>${r.cw}-${r.cl}</td><td>${r.w}-${r.l}</td><td>${r.n? (r.pf/r.n).toFixed(1):'—'}</td><td>${r.n? (r.pa/r.n).toFixed(1):'—'}</td><td>${r.n? ((r.pf-r.pa)/r.n).toFixed(1):'—'}</td><td>${r.form}</td><td>${LG[r.team]?f1(LG[r.team].net):'—'}</td><td>${f1(sos(r.team),0)}</td></tr>`);
  const up=nextGames(FOCUS,6).map(r=>{ const o=r.opp_gliac; const P=o&&LG[o], S=o&&srows.find(x=>x.team===o); const h2h=o? GAMES.filter(g=>['1','2'].some(t=>g.teams[t].name===FOCUS)&&['1','2'].some(t=>g.teams[t].name===o)).map(g=>`${g.date}: ${g.teams['1'].name} ${g.teams['1'].score}-${g.teams['2'].score} ${g.teams['2'].name}`).join('; '):'';
    let edge=''; if(P&&LG[FOCUS]){ const d=LG[FOCUS].net-P.net + (r.loc==='home'?3:(r.loc==='away'?-3:0)); edge=`Net-rating model: LSSU ${d>=0?'+':''}${d.toFixed(1)} (${r.loc==='home'?'home +3':r.loc==='away'?'road -3':'neutral'}). Small samples: treat as a rough guide.`; }
    return `<tr><td style="text-align:left">${fmtDate(r.date)} ${r.time||''}</td><td style="text-align:left">${r.loc==='home'?'vs':r.loc==='away'?'at':'neutral:'} <b>${r.opp}</b>${o?` <a class="scoutgo" data-team="${escAttr(o)}" style="color:var(--a);cursor:pointer">scouting report</a>`:''}</td><td>${S?`${S.w}-${S.l}${S.cw+S.cl?` (${S.cw}-${S.cl})`:''} · ${S.form}`:'—'}</td><td style="text-align:left;font-size:12px">${edge}${h2h?`<br><span style="color:var(--muted)">Met before: ${h2h}</span>`:''}</td></tr>`; });
  const seen=new Set(), lg=[]; SCHED.filter(r=>!r.final && r.opp_gliac && r.team<r.opp_gliac).forEach(r=>{ const k=r.date+'|'+r.team+'|'+r.opp_gliac; if(seen.has(k)) return; seen.add(k); lg.push(r); });
  lg.sort((a,b)=>a.date.localeCompare(b.date));
  const today=new Date().toISOString().slice(0,10);
  const lrow=lg.filter(r=>r.date>=today).slice(0,16).map(r=>{ const A=LG[r.team], B=LG[r.opp_gliac]; const home = r.loc==='home'? r.team : (r.loc==='away'? r.opp_gliac : null);
    let pick='—'; if(A&&B){ const d=A.net-B.net + (home===r.team?3:(home===r.opp_gliac?-3:0)); pick = `${d>=0?r.team:r.opp_gliac} by ${Math.abs(d).toFixed(1)}`; }
    return `<tr><td style="text-align:left">${fmtDate(r.date)} ${r.time||''}</td><td style="text-align:left">${r.loc==='away'?r.opp_gliac+' hosts '+r.team: r.team+' hosts '+r.opp_gliac}</td><td>${pick}</td></tr>`; });
  const res=teamRows(FOCUS).filter(r=>r.final).slice(-8).reverse().map(r=>`<tr><td style="text-align:left">${fmtDate(r.date)}</td><td style="text-align:left">${r.loc==='home'?'vs':r.loc==='away'?'at':'neutral'} ${r.opp}</td><td style="font-weight:700;color:${r.res==='W'?'var(--good,#1f8a4c)':'var(--bad,#c0392b)'}">${r.res} ${r.pf}-${r.pa}</td></tr>`);
  return `<div class="card"><h2>GLIAC Standings</h2><div class="desc">Records come from each school's schedule page, so they include games without box scores. Net rating comes from play-by-play games. SOS = average win% of GLIAC opponents played. ${'*Ferris State: record rebuilt from opponents\' schedules (its own site is blocked), so non-GLIAC games are missing.'}</div>
    ${tbl(['Team','GLIAC','Overall','PPG','Opp PPG','Margin','Last 5','Net rtg','SOS %'],strow)}</div>
  <div class="card" style="margin-top:16px"><h2>LSSU — Upcoming games</h2>${tbl(['Date','Opponent','Opp record · form','Preview'],up)}</div>
  <div class="grid2" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin-top:16px">
    <div class="card"><h2>GLIAC games coming up</h2><div class="desc">Simple net-rating pick with a 3-point home edge. A rough guide, not a prediction.</div>${tbl(['Date','Game','Model pick'],lrow)}</div>
    <div class="card"><h2>LSSU — Recent results</h2>${tbl(['Date','Opponent','Result'],res)}</div></div>`;
}

/* ---- tab: situations ---- */
function renderSit(){
  const LG=league(); const team=state.scoutTeam2||FOCUS; const P=LG[team];
  const lrows=Object.values(LG).map(p=>{ const hc=p.auto['Half court'], tr=p.auto['Transition'], ot=p.auto['Off turnover']; const ppp=x=>x&&x.poss? (x.pts/x.poss):null;
    const oh=p.oauto['Half court']; return {t:p.team, ast:p.astFgPct, a3:p.ast3Pct, lead:p.leadPct, dr:p.drought, cl:p.close, run:p.bestRun, tr:ppp(tr), ot:ppp(ot), hc:ppp(hc), ohc:ppp(oh), otr:ppp(p.oauto['Transition']), cn:(p.clutch.pts-p.clutch.opts), cp:p.clutch.pts}; });
  lrows.sort((a,b)=>(b.hc||0)-(a.hc||0));
  const L2=lrows.map(r=>`<tr><td style="text-align:left">${logoImg(r.t)}<b>${r.t}</b></td><td>${f1(r.ast)}</td><td>${f1(r.a3)}</td><td>${f1(r.lead)}</td><td>${nz(r.dr)===null?'—':(r.dr/60).toFixed(1)}</td><td>${r.cl[0]}-${r.cl[1]}</td><td>${f1(r.run)}</td><td>${f1(r.tr,2)}</td><td>${f1(r.ot,2)}</td><td>${f1(r.hc,2)}</td><td>${f1(r.otr,2)}</td><td>${f1(r.ohc,2)}</td><td>${r.cn>0?'+':''}${r.cn}</td></tr>`);
  let one='';
  if(P){ const cs=P.clutch; const sh=(S)=>Object.entries(S).filter(([k])=>k!=='paint').map(([k,[m,a]])=>`${k}: ${m}/${a}`).join(' · ');
    one=`<div class="card" style="margin-top:16px"><h2>${logoImg(team)}${team} — Situations</h2>
      <div class="no-print" style="margin-bottom:10px"><label style="font-size:12px;color:var(--muted)">Team ${teamSelectHtml('sitTeamSel',team)}</label></div>
      ${tbl(['Situation','Value','Detail'],[
        `<tr><td style="text-align:left">Close games (final margin 5 or less)</td><td><b>${P.close[0]}-${P.close[1]}</b></td><td style="text-align:left">Wins-losses in games decided by 5 points or fewer</td></tr>`,
        `<tr><td style="text-align:left">Clutch (last 5:00 of 2nd half and OT, margin 5 or less)</td><td><b>${cs.pts} pts</b></td><td style="text-align:left">${cs.fgm}/${cs.fga} FG · ${cs.ftm}/${cs.fta} FT · ${cs.tov} turnovers; opponents scored ${cs.opts}</td></tr>`,
        `<tr><td style="text-align:left">Time leading</td><td><b>${f1(P.leadPct)}%</b></td><td style="text-align:left">Share of game time with the lead (ties count against it)</td></tr>`,
        `<tr><td style="text-align:left">Longest scoring drought</td><td><b>${nz(P.drought)===null?'—':(P.drought/60).toFixed(1)} min</b></td><td style="text-align:left">Average per game, minutes without scoring</td></tr>`,
        `<tr><td style="text-align:left">Biggest run</td><td><b>${f1(P.bestRun)}</b></td><td style="text-align:left">Average of each game's longest unanswered run</td></tr>`,
        `<tr><td style="text-align:left">Assisted field goals</td><td><b>${f1(P.astFgPct)}%</b></td><td style="text-align:left">Assisted threes: ${f1(P.ast3Pct)}%</td></tr>`,
        `<tr><td style="text-align:left">Offense, Transition / Off turnover / Half court (PPP)</td><td colspan="2" style="text-align:left"><b>${(P.auto['Transition']&&(P.auto['Transition'].pts/P.auto['Transition'].poss).toFixed(2))||'—'}</b> / <b>${(P.auto['Off turnover']&&(P.auto['Off turnover'].pts/P.auto['Off turnover'].poss).toFixed(2))||'—'}</b> / <b>${(P.auto['Half court']&&(P.auto['Half court'].pts/P.auto['Half court'].poss).toFixed(2))||'—'}</b></td></tr>`,
        `<tr><td style="text-align:left">Defense, Transition / Off turnover / Half court (PPP allowed)</td><td colspan="2" style="text-align:left"><b>${(P.oauto['Transition']&&(P.oauto['Transition'].pts/P.oauto['Transition'].poss).toFixed(2))||'—'}</b> / <b>${(P.oauto['Off turnover']&&(P.oauto['Off turnover'].pts/P.oauto['Off turnover'].poss).toFixed(2))||'—'}</b> / <b>${(P.oauto['Half court']&&(P.oauto['Half court'].pts/P.oauto['Half court'].poss).toFixed(2))||'—'}</b></td></tr>`,
        `<tr><td style="text-align:left">Points per possession after an offensive rebound</td><td colspan="2" style="text-align:left">${(()=>{ let p=0,q=0; P.L.forEach(x=>{ if(x.ex&&x.ex.oreb_poss){ p+=x.ex.oreb_poss.pts; q+=x.ex.oreb_poss.poss; } }); return q? `<b>${(p/q).toFixed(2)}</b> on ${q} possessions`:'—'; })()}</td></tr>`],{num0:false})}</div>`; }
  return `<div class="card"><h2>Situations — League View</h2><div class="desc">How every team plays in specific situations, all derived from the play-by-play. PPP = points per possession. Possessions are classified by how they started: Transition = first shot was a fastbreak; Off turnover = began after the other team's turnover; Half court = everything else. Clutch margin = clutch points scored minus allowed.</div>
    ${tbl(['Team','Ast FG%','Ast 3%','Time lead%','Drought (min)','Close W-L','Best run','Trans PPP','Off TO PPP','Half-ct PPP','Trans PPP allowed','Half-ct PPP allowed','Clutch +/-'],L2)}</div>${one}`;
}

/* ---- tab: compare & watch list ---- */
const CMP = [['PPG',p=>p.pts/p.gp,true],['RPG',p=>p.reb/p.gp,true],['APG',p=>p.ast/p.gp,true],['SPG',p=>p.stl/p.gp,true],['BPG',p=>p.blk/p.gp,true],['TOV/G',p=>p.tov/p.gp,false],
  ['FG%',p=>pc(p.fgm,p.fga),true],['3P%',p=>pc(p.p3m,p.p3a),true],['FT%',p=>pc(p.ftm,p.fta),true],['TS%',p=>p.adv.ts,true],['eFG%',p=>p.adv.efg,true],['USG%',p=>p.adv.usg,true],['AST%',p=>p.adv.ast,true],
  ['ORB%',p=>p.adv.orb,true],['DRB%',p=>p.adv.drb,true],['STL%',p=>p.adv.stl,true],['BLK%',p=>p.adv.blk,true],['TOV%',p=>p.adv.tov,false],['PTS/40',p=>p.adv.pts40,true],['Game Score/G',p=>p.adv.gmsc,true]];
function renderCompare(){
  const all=allPlayers(); const qual=all.filter(p=>p.min>=60);
  const opts=(sel)=>ALL_TEAM_NAMES.map(t=>`<optgroup label="${t}">${all.filter(p=>p.team===t).sort((a,b)=>b.min-a.min).map(p=>`<option value="${escAttr(p.team+'|'+p.name)}" ${sel===p.team+'|'+p.name?'selected':''}>${p.name}</option>`).join('')}</optgroup>`).join('');
  const def=[...qual].sort((a,b)=>b.pts/b.gp-a.pts/a.gp);
  if(!state.cmpA) state.cmpA=(all.find(p=>p.team===FOCUS)||def[0]).team+'|'+(all.filter(p=>p.team===FOCUS).sort((a,b)=>b.min-a.min)[0]||def[0]).name;
  if(!state.cmpB) state.cmpB=def[0].team+'|'+def[0].name;
  const find=k=>all.find(p=>p.team+'|'+p.name===k);
  const A=find(state.cmpA), B=find(state.cmpB);
  const bar=(v,arr)=>{ const p=pctile(arr,v); return p===null?'':`<div style="height:6px;background:var(--surface-2);border-radius:3px;margin-top:3px"><div style="height:6px;width:${p}%;background:var(--a);border-radius:3px"></div></div><span style="font-size:10px;color:var(--muted)">${p}th pct</span>`; };
  let cmp='';
  if(A&&B){ const rows=CMP.map(([lab,fn,hi])=>{ const va=nz(fn(A)), vb=nz(fn(B)); const pa=qual.map(fn).map(nz), pb=pa; const better=va!==null&&vb!==null&&va!==vb? ((va>vb)===hi?'a':'b'):'';
      const cell=(v,side)=>`<td style="${better===side?'font-weight:700;color:var(--good,#1f8a4c)':''}">${f1(v,1)}${v===null?'':bar(v,pa.map(x=>hi?x:(x===null?null:-x)).map((x,i)=>x)) }</td>`;
      const barOf=(v)=>{ if(v===null) return ''; const arr=qual.map(fn).filter(x=>nz(x)!==null); let p=Math.round(100*arr.filter(x=>hi? x<v : x>v).length/arr.length); return `<div style="height:6px;background:var(--surface-2);border-radius:3px;margin-top:3px"><div style="height:6px;width:${p}%;background:var(--a);border-radius:3px"></div></div><span style="font-size:10px;color:var(--muted)">${p}th pct</span>`; };
      return `<tr><td style="text-align:left">${lab}</td><td style="${better==='a'?'font-weight:700;color:var(--good,#1f8a4c)':''}">${f1(va,1)}${barOf(va)}</td><td style="${better==='b'?'font-weight:700;color:var(--good,#1f8a4c)':''}">${f1(vb,1)}${barOf(vb)}</td></tr>`; });
    cmp=tbl(['',`${A.name} (${A.team})`,`${B.name} (${B.team})`],rows)+`<div class="desc">Percentiles compare against ${qual.length} players with 60+ minutes. For turnover measures lower is better, so a higher percentile means fewer.</div>`; }
  // watch list
  const hot=all.filter(p=>p.gp>=4&&p.min/p.gp>=12).map(p=>{ const last=p.log.slice(-3); const ppl=last.reduce((a,x)=>a+x.pts,0)/last.length; const gm=l=>l.pts+0.4*l.fgm-0.7*l.fga-0.4*(l.fta-l.ftm)+0.7*l.oreb+0.3*l.dreb+l.stl+0.7*l.ast+0.7*l.blk-0.4*l.pf-l.tov; const gl=last.reduce((a,x)=>a+gm(x),0)/last.length; return {p,ppl,diff:ppl-p.pts/p.gp,gl}; });
  const row=(r,extra)=>`<tr><td style="text-align:left"><b><a class="plink" data-pk="${escAttr(r.p.team+'|'+rosterKey(r.p.name))}">${r.p.name}</a></b> <span style="color:var(--muted);font-size:11px">${r.p.cls||''} ${r.p.pos||''}</span></td><td style="text-align:left">${logoImg(r.p.team)}${r.p.team}</td><td>${r.p.gp}</td><td>${(r.p.pts/r.p.gp).toFixed(1)}</td>${extra}</tr>`;
  const heat=[...hot].sort((a,b)=>b.diff-a.diff).slice(0,10).map(r=>row(r,`<td>${r.ppl.toFixed(1)}</td><td>${r.diff>0?'+':''}${r.diff.toFixed(1)}</td><td>${r.gl.toFixed(1)}</td>`));
  const cold=[...hot].sort((a,b)=>a.diff-b.diff).slice(0,6).map(r=>row(r,`<td>${r.ppl.toFixed(1)}</td><td>${r.diff>0?'+':''}${r.diff.toFixed(1)}</td><td>${r.gl.toFixed(1)}</td>`));
  const eff=all.filter(p=>p.fga+0.44*p.fta>=40).sort((a,b)=>b.adv.ts-a.adv.ts).slice(0,10).map(p=>row({p},`<td>${f1(p.adv.ts)}</td><td>${f1(p.adv.usg)}</td><td>${f1(p.adv.gmsc)}</td>`));
  const star=[...qual].sort((a,b)=>b.adv.gmsc-a.adv.gmsc).slice(0,10).map(p=>row({p},`<td>${f1(p.adv.gmsc)}</td><td>${f1(p.adv.ts)}</td><td>${f1(p.adv.usg)}</td>`));
  const yng=all.filter(p=>/^(Fr|So)/i.test(p.cls)&&p.min/p.gp>=12).sort((a,b)=>b.adv.gmsc-a.adv.gmsc).slice(0,8).map(p=>row({p},`<td>${p.cls}</td><td>${f1(p.adv.gmsc)}</td><td>${f1(p.adv.ts)}</td>`));
  return `<div class="card"><h2>Player Compare</h2><div class="no-print" style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px"><select id="cmpA" style="max-width:260px">${opts(state.cmpA)}</select><span style="align-self:center">vs</span><select id="cmpB" style="max-width:260px">${opts(state.cmpB)}</select></div>${cmp}</div>
  <div class="grid2" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin-top:16px">
    <div class="card"><h2>Heating up</h2><div class="desc">Last 3 games vs season scoring. Min 4 games and 12 MPG.</div>${tbl(['Player','Team','GP','PPG','L3 PPG','vs season','L3 GmSc'],heat)}</div>
    <div class="card"><h2>Cooling off</h2>${tbl(['Player','Team','GP','PPG','L3 PPG','vs season','L3 GmSc'],cold)}</div>
    <div class="card"><h2>League's best by Game Score</h2><div class="desc">Players with 60+ minutes.</div>${tbl(['Player','Team','GP','PPG','GmSc','TS%','USG%'],star)}</div>
    <div class="card"><h2>Most efficient scorers</h2><div class="desc">True shooting, min 40 shot attempts.</div>${tbl(['Player','Team','GP','PPG','TS%','USG%','GmSc'],eff)}</div>
    <div class="card"><h2>Young players to watch</h2><div class="desc">Freshmen and sophomores playing real minutes, ranked by Game Score.</div>${tbl(['Player','Team','GP','PPG','Class','GmSc','TS%'],yng)}</div></div>`;
}

/* ---- tab: play types ---- */
function renderPlay(){
  const LG=league(); const team=state.playTeam||FOCUS;
  const rows=Object.values(LG).map(p=>{ const ppp=x=>x&&x.poss? x.pts/x.poss:null; const fr=(S,k)=>{ const tot=Object.values(S).reduce((a,v)=>a+v.poss,0); return S[k]&&tot? 100*S[k].poss/tot:null; };
    return `<tr><td style="text-align:left">${logoImg(p.team)}<b>${p.team}</b></td>${['Transition','Off turnover','Half court'].map(k=>`<td>${f1(fr(p.auto,k),0)}%</td><td><b>${f1(ppp(p.auto[k]),2)}</b></td><td style="color:var(--muted)">${f1(ppp(p.oauto[k]),2)}</td>`).join('')}</tr>`; });
  const sy=SYN.rows||[]; const tg=TAGS.tagged_poss||0;
  const synT = sy.filter(r=>r.team===team);
  const synBox = sy.length? `<div class="no-print" style="margin-bottom:10px"><label style="font-size:12px;color:var(--muted)">Team ${teamSelectHtml('playTeamSel',team)}</label></div>`+
    (synT.length? ['offense','defense'].map(side=>{ const r=synT.filter(x=>x.side===side&&!x.player); return r.length? `<h3 style="margin:12px 0 4px">${side==='offense'?'Offense':'Defense'}</h3>`+tbl(['Play type','Poss','Freq %','PPP','FG%','TO%','Score%','Percentile'],r.sort((a,b)=>(b.poss||0)-(a.poss||0)).map(x=>`<tr><td style="text-align:left">${x.play}</td><td>${f1(x.poss,0)}</td><td>${f1(x.freq)}</td><td><b>${f1(x.ppp,2)}</b></td><td>${f1(x.fg)}</td><td>${f1(x.tov)}</td><td>${f1(x.score)}</td><td>${f1(x.pctile,0)}</td></tr>`)):''; }).join('') + (synT.some(x=>x.player)? `<h3 style="margin:12px 0 4px">Players</h3>`+tbl(['Player','Side','Play type','Poss','PPP','Percentile'],synT.filter(x=>x.player).sort((a,b)=>(b.poss||0)-(a.poss||0)).slice(0,60).map(x=>`<tr><td style="text-align:left">${x.player}</td><td>${x.side}</td><td>${x.play}</td><td>${f1(x.poss,0)}</td><td><b>${f1(x.ppp,2)}</b></td><td>${f1(x.pctile,0)}</td></tr>`)):'') : '<div class="desc">No Synergy rows for this team in the imported files.</div>')+`<div class="desc">Files imported: ${(SYN.files||[]).join(', ')}</div>`
    : `<div class="desc"><b>No Synergy data imported yet.</b> Export team or player play-type tables from Synergy as CSV or Excel and drop them into the project's <code>data/synergy</code> folder (put "def" in the file name for defense tables, "player" for player tables). The next hourly update shows them here. See <code>docs/SYNERGY_IMPORT.md</code>.</div>`;
  const tagBox = tg? (()=>{ const o=(TAGS.off||{})[team]||{}, d=(TAGS.def||{})[team]||{}; const fmt=(m)=>Object.entries(m).sort((a,b)=>b[1].poss-a[1].poss).map(([k,v])=>`<tr><td style="text-align:left">${k}</td><td>${v.poss}</td><td><b>${(v.pts/v.poss).toFixed(2)}</b></td></tr>`);
      return `<div class="desc">${tg} possessions tagged across ${TAGS.tagged_games} games.</div><div class="grid2" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px"><div><h3 style="margin:8px 0 4px">${team} offense</h3>${tbl(['Play type','Poss','PPP'],fmt(o))}</div><div><h3 style="margin:8px 0 4px">${team} defense (allowed)</h3>${tbl(['Play type','Poss','PPP'],fmt(d))}</div></div>`; })()
    : `<div class="desc"><b>No possessions tagged yet.</b> Every new game gets a possession sheet in <code>data/tag_sheets</code>. Fill the <code>play_type</code> column (pick-and-roll, isolation, spot-up, post-up, etc.), push it, and play-type points per possession appear here. See <code>docs/TAGGING_WITH_CLAUDE.md</code>.</div>`;
  return `<div class="card"><h2>Play types from play-by-play</h2><div class="desc">Automatic, no film needed: every possession is classified by how it started. Each cell shows share of possessions, then offensive points per possession (bold) and defensive points per possession allowed (grey).</div>
    ${tbl(['Team','Trans share','Trans PPP','Trans PPP allowed','Off-TO share','Off-TO PPP','Off-TO PPP allowed','Half-court share','Half-court PPP','Half-court PPP allowed'],rows)}</div>
  <div class="card" style="margin-top:16px"><h2>Synergy imports</h2>${synBox}</div>
  <div class="card" style="margin-top:16px"><h2>Tagged possessions</h2>${tagBox}</div>`;
}

function renderScout(){
  const tab=state.scoutTab||'report';
  return tab==='report'? renderReport() : tab==='sched'? renderSched() : tab==='sit'? renderSit() : tab==='compare'? renderCompare() : renderPlay();
}
function wireScout(app){
  const on=(id,fn)=>{ const e=app.querySelector('#'+id); if(e) e.onchange=()=>fn(e.value); };
  on('scoutTeamSel',v=>{ state.scoutTeam=v; render(); }); on('sitTeamSel',v=>{ state.scoutTeam2=v; render(); }); on('playTeamSel',v=>{ state.playTeam=v; render(); });
  on('cmpA',v=>{ state.cmpA=v; render(); }); on('cmpB',v=>{ state.cmpB=v; render(); });
  const pr=app.querySelector('#scoutPrint'); if(pr) pr.onclick=()=>window.print();
  app.querySelectorAll('a.scoutgo').forEach(a=>{ a.onclick=()=>{ state.scoutTeam=a.dataset.team; state.scoutTab='report'; render(); window.scrollTo(0,0); }; });
}
"""
rep("function confBanner(){", scout + "\nfunction confBanner(){")
# header controls
rep("  if(onRankings){\n    document.getElementById('brandName').textContent = 'League Rankings';",
"""  if(state.page==='scout'){
    ['teamSelect','scopeBtns','gameSelect','confBtns'].forEach(id=>document.getElementById(id).style.display='none');
    document.getElementById('brandName').textContent = 'Scouting Center';
    document.getElementById('brandMark').classList.remove('logo'); document.getElementById('brandMark').textContent = 'SC';
    return;
  }
  if(onRankings){
    document.getElementById('brandName').textContent = 'League Rankings';""")
rep("function buildTabs(){\n  const nav = document.getElementById('tabs');", """function buildTabs(){
  const nav = document.getElementById('tabs');
  if(state.page==='scout'){
    nav.style.display = '';
    nav.innerHTML = SCOUT_TABS.map(t=>`<button data-tab="${t.id}" class="${t.id===(state.scoutTab||'report')?'active':''}">${t.label}</button>`).join('');
    [...nav.querySelectorAll('button')].forEach(b=>{ b.onclick = ()=>{ state.scoutTab=b.dataset.tab; render(); }; });
    return;
  }""")
rep("  if(state.page==='profile'){\n    app.innerHTML = renderProfile();", """  if(state.page==='scout'){
    app.innerHTML = renderScout(); wireScout(app);
    document.getElementById('footnote').innerHTML = 'Scouting Center: everything here is computed from box scores and play-by-play on school sites; no film or Synergy data unless you add an export. Rankings are among GLIAC teams with data. The page rebuilds hourly.';
    return;
  }
  if(state.page==='profile'){
    app.innerHTML = renderProfile();""")
