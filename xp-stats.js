/* Reads each game's saved data on this device (localStorage) for the home page's Today panel and the Stats page.
   Read only: it never writes to any game's data. If a game changes how it saves, update the matching reader here. */
(function(){
"use strict";
const pad=n=>String(n).padStart(2,"0");
const keyOf=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
const todayKey=()=>keyOf(new Date());
const prevKey=k=>{const[y,m,d]=k.split("-").map(Number);return keyOf(new Date(y,m-1,d-1))};
const dayNum=(k,epoch)=>{const[y,m,d]=k.split("-").map(Number);return Math.round((Date.UTC(y,m-1,d)-epoch)/864e5)+1};
function read(k){try{const v=JSON.parse(localStorage.getItem(k));return v&&typeof v==="object"?v:null}catch(e){return null}}
const num=v=>Number.isFinite(+v)?+v:0;
const fmt=n=>Math.round(num(n)).toLocaleString("en-AU");
/* streak still alive if the last win was today or yesterday (games that store a day number) */
const liveNum=(D,day)=>D&&D.last!=null&&(D.last===day||D.last===day-1)?num(D.streak):0;
const liveKey=(last,streak,k)=>last===k||last===prevKey(k)?num(streak):0;
const pct=(won,played)=>played?Math.round(100*won/played)+"%":"–";

/* ---------- today's dailies ---------- */
/* state: "new" (not started), "started", "won", "lost" (done but not solved) */
function wordl(k){
  const s=read("wordl-v1")||{},n=dayNum(k,Date.UTC(2026,9,1)),g=s.daily&&s.daily.key===k?s.daily:null,h=s.hist?s.hist[n]:null,D=(s.stats&&s.stats.daily)||{};
  let state="new",note="New word";
  if(g&&g.done||h!=null){const tries=g&&g.done?(g.won?g.guesses.length:0):num(h);state=tries?"won":"lost";note=tries?`Solved in ${tries}`:"Not solved"}
  else if(g&&g.guesses&&g.guesses.length){state="started";note=`${g.guesses.length} of 6 guesses`}
  return{id:"wordl",name:"Wordl",href:"/wordl/",state,note,streak:liveNum(D,n),best:num(D.best),played:num(D.played),won:num(D.won)};
}
function rungs(k){
  const s=read("rungs-v2")||{},d=s.daily&&s.daily[k],st=s.stats||{};
  let state="new",note="New ladder";
  if(d&&d.done){state=d.gaveUp?"lost":"won";note=d.gaveUp?"Revealed":"★".repeat(d.stars||1)}
  else if(d&&d.ladder&&d.ladder.length>1){state="started";note="Climbing"}
  const days=s.daily?Object.values(s.daily).filter(x=>x&&x.done):[];
  return{id:"rungs",name:"Rungs",href:"/rungs.html",state,note,streak:liveKey(st.lastDaily,st.streak,k),best:num(st.maxStreak),played:days.length,won:days.filter(x=>!x.gaveUp).length};
}
/* Outline and Manifest save the same way */
function sixGuess(id,name,href,key,epoch,statsOf,fresh){return k=>{
  const s=read(key)||{},n=dayNum(k,epoch),g=s.daily&&s.daily.key===k?s.daily:null,D=statsOf(s)||{};
  let state="new",note=fresh;
  if(g&&g.done){state=g.won?"won":"lost";note=g.won?`Got it in ${g.guesses.length}`:"Not solved"}
  else if(g&&g.guesses&&g.guesses.length){state="started";note=`${g.guesses.length} of 6 guesses`}
  return{id,name,href,state,note,streak:liveNum(D,n),best:num(D.best),played:num(D.played),won:num(D.won)};
}}
const outline=sixGuess("outline","Outline","/outline.html","outline-v1",Date.UTC(2026,11,18),s=>s.stats&&s.stats.daily,"New shape");
const manifest=sixGuess("manifest","Manifest","/manifest.html","manifest-v1",Date.UTC(2026,11,20),s=>s.day,"New exports");
function meridian(k){
  const s=read("meridian_daily")||{},d=s.days&&s.days[k],days=s.days?Object.values(s.days):[];
  return{id:"meridian",name:"Meridian",href:"/meridian.html",state:d?"won":"new",note:d?`${num(d.correct)} of ${num(d.total)||10} right`:"10 questions",
    streak:liveKey(s.last,s.streak,k),best:num(s.best),played:days.length,won:days.length,noWinRate:1};
}
function bescaled(k){
  const s=read("bescaled-v1")||{},days=s.daily||{},d=days[k],cur=s.cur&&s.cur.daily;
  let state="new",note="25 casts";
  if(cur&&cur.date===k&&cur.casts>0){state="started";note=`${fmt(cur.score)} so far`}
  else if(d){state="won";note=`${fmt(d.best)} points`}
  let streak=0;for(let j=d?k:prevKey(k);days[j];j=prevKey(j))streak++;
  /* longest run of days in a row among the saved days (the game keeps about 60) */
  let best=0,run=0,last=null;Object.keys(days).sort().forEach(j=>{run=last&&prevKey(j)===last?run+1:1;best=Math.max(best,run);last=j});
  return{id:"bescaled",name:"Bescaled",href:"/bescaled.html",state,note,streak,best,played:Object.keys(days).length,won:Object.keys(days).length,noWinRate:1,
    top:Math.max(0,...Object.values(days).map(x=>num(x&&x.best)))};
}
const DAILIES=[wordl,rungs,outline,manifest,meridian,bescaled];
function today(){const k=todayKey();return DAILIES.map(f=>{try{return f(k)}catch(e){return null}}).filter(Boolean)}

/* ---------- best scores ---------- */
const BS_REGIONS=["Mangroves","The Jetty","Coral Reef","Blue Water","The Deep"];
const BS_LEVELS=[0,3,7,12,18,25,33,42,52,64,78];   // same as LEVELS in bescaled.html
function bescaledStats(){
  const s=read("bescaled-v1");if(!s)return null;
  const spots=s.spots||{},reg=BS_REGIONS.map(()=>0);let stars=0,points=0,bosses=0,cleared=0;
  for(let r=0;r<5;r++)for(let k=0;k<12;k++){const st=num((spots[`r${r}s${k}`]||{}).stars);
    reg[r]+=st;stars+=st;points+=st*(k===3||k===7||k===11?2:1);if(st)cleared++;if(k===11&&st)bosses++}
  points+=Math.floor(num(s.trips)/3);
  const level=BS_LEVELS.filter(v=>points>=v).length,days=Object.values(s.daily||{});
  return{stars,cleared,bosses,level,regions:BS_REGIONS.map((n,r)=>({name:n,stars:reg[r]})),
    bestDaily:Math.max(0,...days.map(x=>num(x&&x.best))),bestFree:num(s.bestFree),bestCast:num(s.bestCast),
    trips:num(s.trips),bounties:num(s.bounties),preds:num(s.preds),chests:num(s.chests),species:Object.keys(s.log||{}).length,
    weekly:Math.max(0,...Object.keys(spots).filter(k=>/^wk/.test(k)).map(k=>num(spots[k].best))),
    endDepth:num((s.endless||{}).depth),endFish:num((s.endless||{}).fish),endRuns:num((s.endless||{}).runs)};
}
/* a section is {name, href, rows:[[label, value]]}; sections with no saved data are left out */
function bests(){
  const out=[],add=(name,href,rows)=>{rows=rows.filter(r=>r&&r[1]!==""&&r[1]!=null);if(rows.length)out.push({name,href,rows})};
  const W=read("wordl-v1");if(W&&W.stats){const C=W.stats.classic||{},A=W.stats.all||{},xp=num(A.xp);let L=1;while(xp>=125*(L+1)*L)L++;
    const D={easy:"Easy",normal:"Normal",expert:"Expert"};
    add("Wordl","/wordl/",[["Level",A.xp!=null?`${L} (${fmt(xp)} XP)`:""],["Words solved",A.solved!=null?fmt(A.solved):""],
      ...Object.keys(D).filter(d=>C.bestRun&&num(C.bestRun[d])).map(d=>[`Classic ${D[d]}: best run`,`${num(C.bestRun[d])} words, ${fmt(C.bestScore&&C.bestScore[d])} points`])])}
  const R=read("rungs-v2");if(R&&R.stats){const st=R.stats,lens=[4,5,6],lv=R.levels||{};
    const stars=lens.reduce((a,n)=>a+Object.values(lv[n]||{}).reduce((b,l)=>b+num(l&&l.stars),0),0);
    add("Rungs","/rungs.html",[["Ladders climbed",fmt(st.solved)],["Level stars",stars?`${stars}★`:""],
      ...lens.filter(n=>num(st.bestRun&&st.bestRun[n])).map(n=>[`Endless, ${n} letters`,`best run ${num(st.bestRun[n])}`]),
      ...lens.filter(n=>num(st.sprintBest&&st.sprintBest[n])).map(n=>[`Sprint, ${n} letters`,`${num(st.sprintBest[n])} ladders`]),
      ...lens.filter(n=>num(st.bustBest&&st.bustBest[n])).map(n=>[`Par or Bust, ${n} letters`,`${num(st.bustBest[n])}`])])}
  const O=read("outline-v1");if(O&&O.stats){const P=O.stats.practice||{},b=P.best||{};
    add("Outline","/outline.html",[["Practice played",P.played?fmt(P.played):""],...Object.keys(b).filter(r=>num(b[r])).map(r=>[`Practice streak, ${r==="world"?"World":r}`,num(b[r])])])}
  const M=read("manifest-v1");if(M&&M.fr&&M.fr.played)add("Manifest","/manifest.html",[["Free play",`${fmt(M.fr.played)} played, ${pct(M.fr.won,M.fr.played)} won`],["Best free streak",num(M.fr.best)]]);
  {let top=0;try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^meridian_[A-Z]+_[A-Z]+/.test(k))top=Math.max(top,num(localStorage.getItem(k)))}}catch(e){}
    const c=read("meridian_counters")||{};add("Meridian","/meridian.html",[["Rounds played",c.rounds?fmt(c.rounds):""],["Perfect rounds",c.perfect?fmt(c.perfect):""],["Best round score",top||""]])}
  const geo=[["Borderline","/borderline.html","borderline-v1",{world:"World"},"points"],["Higher or Lower","/higher-or-lower.html","higherlower-v1",{p:"People",a:"Area",co:"Coastline"},"in a row"],
    ["Capital Chain","/capital-chain.html","capitalchain-v1",null,"capitals"],["River Run","/river-run.html","riverrun-v1",null,"points"],
    ["Clock Hop","/clock-hop.html","clockhop-v1",null,"points"],["City Scramble","/city-scramble.html","cityscramble-v1",{caps:"Capitals",all:"Capitals and big cities"},"points"]];
  for(const[name,href,key,labels,unit]of geo){const s=read(key);if(!s||!s.played)continue;
    const rows=[["Played",fmt(s.played)]];
    if(typeof s.best==="object"&&s.best)Object.keys(s.best).filter(m=>num(s.best[m])).forEach(m=>rows.push([key==="capitalchain-v1"?(m==="0"?"Best, no clock":`Best, ${m}s clock`):`Best, ${(labels&&labels[m])||m}`,`${fmt(s.best[m])} ${unit}`]));
    else if(num(s.best))rows.push(["Best",`${fmt(s.best)} ${unit}`]);
    add(name,href,rows)}
  {const T={when:"Guess the year",what:"Guess the event",mix:"Mixed",close:"Closest year"},E={all:"all eras",ancient:"before 1000",early:"1000–1799",c19:"1800s",modern:"1900 on"},
     P={all:"all topics",w:"wars",p:"politics",s:"science",x:"exploration",c:"culture",d:"disasters",a:"Australia"},V={1:"easy",2:"medium",3:"hard"},list=[];
    try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i),m=/^yby-best-([a-z]+)-([a-z0-9]+)-([a-z]+)-(\d)$/.exec(k);if(!m)continue;
      const v=String(localStorage.getItem(k)||""),[a,b]=v.split("/").map(Number);if(!Number.isFinite(a))continue;
      list.push({r:b?a/b:0,label:`${T[m[1]]||m[1]}, ${E[m[2]]||m[2]}, ${P[m[3]]||m[3]}, ${V[m[4]]||m[4]}`,v:b?`${a}/${b}`:`${a}/10`})}}catch(e){}
    list.sort((x,y)=>y.r-x.r);add("Year by Year","/history.html",list.slice(0,4).map(x=>[x.label,x.v]))}
  return out;
}

window.XPStats={today,bests,bescaled:bescaledStats,todayKey,prevKey,fmt,pct};
})();
