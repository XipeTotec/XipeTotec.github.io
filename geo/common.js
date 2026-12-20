"use strict";
/* Shared helpers for the geography quiz games (Borderline, Higher or Lower, Capital Chain, River Run, Clock Hop, City Scramble, Manifest). Needs geo/data.js (the GEO array) loaded first. */
const $=id=>document.getElementById(id);
const fmt=n=>Math.round(n).toLocaleString("en-AU");
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[c]);
const reduced=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
const norm=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim();

const ICONS={
  help:'<circle cx="12" cy="12" r="9.5"/><path d="M9.5 9.3a2.6 2.6 0 0 1 5 .9c0 1.8-2.5 2.3-2.5 4"/><circle cx="12" cy="17.3" r=".6" fill="currentColor"/>',
  sliders:'<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2.3"/><circle cx="8" cy="17" r="2.3"/>',
  x:'<path d="M6 6l12 12M18 6L6 18"/>',
  back:'<path d="M15 5l-7 7 7 7"/>',
  flame:'<path d="M12 22c4 0 7-2.8 7-6.8 0-4.2-3.5-6.5-4.5-10.2-2.2 1.5-3.4 3.7-3.5 6-1-.8-1.7-2-2-3.3C7 9.6 5 12.3 5 15.2 5 19.2 8 22 12 22z"/>',
  trophy:'<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4zM7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3"/>',
  check:'<path d="M5 12.5l4.5 4.5L19 7"/>',
  next:'<path d="M5 12h14M13 6l6 6-6 6"/>',
  play:'<path d="M8 5l11 7-11 7z"/>',
  skip:'<path d="M5 5l9 7-9 7zM18 5v14"/>',
  bulb:'<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
  stop:'<rect x="6" y="6" width="12" height="12" rx="2"/>',
  share:'<path d="M12 15V3M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/>',
  globe:'<circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.6 2.6 3.9 5.8 3.9 9.5s-1.3 6.9-3.9 9.5c-2.6-2.6-3.9-5.8-3.9-9.5S9.4 5.1 12 2.5z"/>'
};
const svg=(n,cls="i")=>`<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[n]}</svg>`;
const flagUrl=(c,w=80)=>`https://flagcdn.com/w${w}/${c.toLowerCase()}.png`;
const flagImg=(c,w=40,px=24)=>`<img class="flag" src="${flagUrl(c,w)}" width="${px}" alt="" loading="lazy" onerror="this.style.visibility='hidden'">`;

/* ---------- countries ---------- */
const BY={};GEO.forEach(c=>BY[c.c]=c);
const ALIAS={US:["USA","United States of America","America"],GB:["UK","Britain","Great Britain","England","Scotland","Wales","Northern Ireland"],
  CZ:["Czech Republic"],CI:["Ivory Coast","Cote d'Ivoire"],CD:["Democratic Republic of the Congo","DRC","Congo-Kinshasa","Zaire"],CG:["Congo","Congo-Brazzaville"],
  SZ:["Swaziland"],MM:["Burma"],MK:["Macedonia"],TL:["East Timor"],CV:["Cabo Verde"],KR:["Korea","Republic of Korea"],KP:["DPRK"],AE:["UAE","Emirates"],
  NL:["Holland"],RU:["Russian Federation"],TR:["Türkiye","Turkiye"],LA:["Lao PDR"],VA:["Holy See","Vatican"],BA:["Bosnia"],PG:["PNG"],CF:["CAR"],ZA:["RSA"],
  BS:["The Bahamas"],GM:["The Gambia"],VN:["Viet Nam"],IR:["Persia"],LK:["Ceylon"],TW:["Republic of China"],FM:["Micronesia"],PS:["West Bank","Gaza"],
  DO:["Dominican Rep"],SA:["KSA"],NZ:["Aotearoa"],BN:["Brunei Darussalam"]};
GEO.forEach(c=>{c.keys=[c.n,...(ALIAS[c.c]||[])].map(norm)});
const SORTED=GEO.slice().sort((a,b)=>a.n.localeCompare(b.n));

function rng(seed){let t=seed>>>0;return()=>{t+=0x6D2B79F5;let r=Math.imul(t^t>>>15,1|t);r^=r+Math.imul(r^r>>>7,61|r);return((r^r>>>14)>>>0)/4294967296}}
const pick=a=>a[Math.floor(Math.random()*a.length)];
function shuffle(a){for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}

/* ---------- saved data ---------- */
function store(key,defaults){
  let v=defaults();
  try{const raw=JSON.parse(localStorage.getItem(key));if(raw)v=Object.assign(defaults(),raw)}catch(e){}
  v.save=()=>{try{const o=Object.assign({},v);delete o.save;localStorage.setItem(key,JSON.stringify(o))}catch(e){}};
  return v;
}
const PREFS=store("geo-prefs",()=>({theme:"auto",buzz:true}));
function applyLook(){const r=document.documentElement;if(PREFS.theme==="light"||PREFS.theme==="dark")r.dataset.theme=PREFS.theme;else delete r.dataset.theme}
applyLook();
const buzz=p=>{if(PREFS.buzz&&navigator.vibrate)try{navigator.vibrate(p)}catch(e){}};

/* ---------- shapes and maps ---------- */
function shapeSVG(c,cls="shape"){const[w,h]=c.sv,p=Math.max(w,h)*.04;
  return`<svg class="${cls}" viewBox="${-p} ${-p} ${w+2*p} ${h+2*p}" aria-hidden="true"><path fill-rule="evenodd" d="${c.sh}"/></svg>`}
const RAD=Math.PI/180;
function rings(c){if(c._g)return c._g;
  c._g=c.g.map(f=>{const p=[[f[0]/10,f[1]/10]];let x=f[0],y=f[1];for(let i=2;i<f.length;i+=2){x+=f[i];y+=f[i+1];p.push([x/10,y/10])}return p});return c._g}
const mainRings=c=>c.m?c.m.map(i=>rings(c)[i]):rings(c);
/* A small map framed on the given countries. cls maps a country code to a class for its path. */
function mapSVG(frame,cls={},label="Map"){
  const pts=[];for(const code of frame)for(const r of mainRings(BY[code]))for(const p of r)pts.push(p);
  let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;for(const[x,y]of pts){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
  const cx=(x0+x1)/2,cy=(y0+y1)/2,k=Math.cos(Math.max(-60,Math.min(60,cy))*RAD);
  let W=Math.max(8,(x1-x0)*1.35)*k,H=Math.max(5,(y1-y0)*1.35);if(W/H<1.6)W=H*1.6;else H=W/1.6;
  if(W>360*k){W=360*k;H=W/1.6}
  const vx=cx*k-W/2,vy=-cy-H/2,sw=(W/450).toFixed(3);
  const P=c=>{let d="";for(const r of rings(c)){if(r.length<2)continue;d+="M"+r.map(p=>(p[0]*k).toFixed(2)+" "+(-p[1]).toFixed(2)).join("L")+"Z"}return d};
  const vis=c=>{for(const r of rings(c))for(const p of r){const X=p[0]*k,Y=-p[1];if(X>vx-W*.2&&X<vx+W*1.2&&Y>vy-H*.2&&Y<vy+H*1.2)return true}return false};
  let body="",top="";
  for(const c of GEO){if(!vis(c))continue;const s=`<path data-c="${c.c}"${cls[c.c]?` class="${cls[c.c]}"`:""} d="${P(c)}"/>`;if(cls[c.c])top+=s;else body+=s}
  return`<svg class="map" viewBox="${vx.toFixed(2)} ${vy.toFixed(2)} ${W.toFixed(2)} ${H.toFixed(2)}" style="--sw:${sw}" role="img" aria-label="${esc(label)}">${body}${top}</svg>`;
}

/* ---------- country picker: a text box that suggests countries as you type ---------- */
function countryPicker(input,list,onPick,form){
  let hits=[],sel=0;
  function matches(text){
    const t=norm(text);if(!t)return[];const out=[];
    for(const c of SORTED){let best=9;
      for(const k of c.keys){if(k===t)best=Math.min(best,0);else if(k.startsWith(t))best=Math.min(best,1);else if(k.split(" ").some(w=>w.startsWith(t)))best=Math.min(best,2);else if(t.length>2&&k.includes(t))best=Math.min(best,3)}
      if(best<9)out.push([best,c])}
    return out.sort((a,b)=>a[0]-b[0]||(b[1].ans-a[1].ans)||a[1].n.localeCompare(b[1].n)).slice(0,6).map(x=>x[1]);
  }
  const hide=()=>{list.hidden=true;input.setAttribute("aria-expanded","false")};
  function show(){
    hits=matches(input.value);sel=0;
    if(!hits.length){hide();return}
    list.innerHTML=hits.map((c,i)=>`<li role="option" id="${list.id}${i}" data-c="${c.c}" class="${i===sel?"on":""}" aria-selected="${i===sel}">${flagImg(c.c)}<span>${esc(c.n)}</span></li>`).join("");
    list.hidden=false;input.setAttribute("aria-expanded","true");input.setAttribute("aria-activedescendant",list.id+"0");
  }
  function move(d){if(list.hidden)return;sel=(sel+d+hits.length)%hits.length;
    [...list.children].forEach((li,i)=>{li.classList.toggle("on",i===sel);li.setAttribute("aria-selected",i===sel)});
    input.setAttribute("aria-activedescendant",list.id+sel);list.children[sel].scrollIntoView({block:"nearest"})}
  function done(code){input.value="";hide();onPick(code)}
  input.addEventListener("input",show);
  input.addEventListener("blur",()=>setTimeout(hide,150));
  input.addEventListener("keydown",e=>{if(e.key==="ArrowDown"){e.preventDefault();move(1)}else if(e.key==="ArrowUp"){e.preventDefault();move(-1)}else if(e.key==="Escape")hide()});
  list.addEventListener("pointerdown",e=>{const li=e.target.closest("li");if(!li)return;e.preventDefault();done(li.dataset.c)});
  form.addEventListener("submit",e=>{e.preventDefault();
    if(!input.value.trim())return;
    const t=norm(input.value),exact=GEO.find(c=>c.keys.includes(t));
    const p=exact||(!list.hidden&&hits[sel])||(hits.length===1&&hits[0]);
    if(!p){toast("Pick a country from the list");shake(form);return}
    done(p.c);
  });
  return{clear(){input.value="";hide()}};
}
function shake(el){el.classList.remove("shake");void el.offsetWidth;el.classList.add("shake");setTimeout(()=>el.classList.remove("shake"),420);buzz(25)}

/* ---------- sheets, toasts, fx ---------- */
function openSheet(id){const v=$(id);v.classList.remove("closing");v.hidden=false;const f=v.querySelector(".btn,[data-close]");if(f)f.focus({preventScroll:true})}
function closeVeil(v){if(v.hidden||v.classList.contains("closing"))return;if(reduced()){v.hidden=true;v.dispatchEvent(new Event("closed"));return}
  v.classList.add("closing");setTimeout(()=>{v.hidden=true;v.classList.remove("closing");v.dispatchEvent(new Event("closed"))},190)}
function toast(msg,ms=1800){const t=document.createElement("div");t.className="toast";t.textContent=msg;t.style.animationDuration=ms+"ms";
  const box=$("toasts");while(box.children.length>2)box.lastChild.remove();box.prepend(t);setTimeout(()=>t.remove(),ms+100)}
function confetti(fromEl){
  if(reduced())return;
  const c=$("fx"),x=c.getContext&&c.getContext("2d");if(!x)return;
  const dpr=Math.min(2,devicePixelRatio||1),W=innerWidth,H=innerHeight;c.width=W*dpr;c.height=H*dpr;x.setTransform(dpr,0,0,dpr,0,0);
  const cs=getComputedStyle(document.documentElement),cols=["--hit","--near","--accent"].map(v=>cs.getPropertyValue(v).trim()).concat("#ffffff");
  const r=(fromEl||document.body).getBoundingClientRect(),P=[];
  for(let i=0;i<110;i++){const a=-Math.PI/2+(Math.random()-.5)*2.2,v=7+Math.random()*9;
    P.push({x:r.left+r.width*(.2+.6*Math.random()),y:Math.min(H*.8,r.top+r.height*.5),vx:Math.cos(a)*v,vy:Math.sin(a)*v,s:5+Math.random()*6,a:Math.random()*6,va:(Math.random()-.5)*.35,c:cols[i%cols.length]})}
  const t0=performance.now();
  (function f(t){const k=(t-t0)/1700;x.clearRect(0,0,W,H);if(k>=1)return;
    for(const p of P){p.vy+=.32;p.vx*=.985;p.x+=p.vx;p.y+=p.vy;p.a+=p.va;x.save();x.globalAlpha=Math.max(0,1-k*k);x.translate(p.x,p.y);x.rotate(p.a);x.fillStyle=p.c;x.fillRect(-p.s/2,-p.s/4,p.s,p.s/2);x.restore()}
    requestAnimationFrame(f)})(t0);
}

/* ---------- page furniture: header icons, settings sheet, links to the other geography games ---------- */
const GAMES=[["/outline.html","Outline"],["/borderline.html","Borderline"],["/higher-or-lower.html","Higher or Lower"],["/capital-chain.html","Capital Chain"],["/river-run.html","River Run"],["/clock-hop.html","Clock Hop"],["/city-scramble.html","City Scramble"],["/manifest.html","Manifest"]];
function setupPage(current){
  document.querySelectorAll("[data-icon]").forEach(el=>el.insertAdjacentHTML("afterbegin",svg(el.dataset.icon)));
  document.body.insertAdjacentHTML("beforeend",`<div class="veil" id="settings" hidden><div class="sheet" role="dialog" aria-labelledby="oT">
    <button class="ib close" data-close aria-label="Close">${svg("x")}</button>
    <h2 id="oT">Settings</h2>
    <div class="opt"><div><b>Theme</b></div><div class="seg" id="oTheme" role="radiogroup" aria-label="Theme"><button role="radio" data-v="auto">Auto</button><button role="radio" data-v="light">Light</button><button role="radio" data-v="dark">Dark</button></div></div>
    <div id="oExtra"></div>
    <div class="opt"><div><b>Vibration</b><span>A small buzz for right and wrong answers, on phones that support it.</span></div><button class="sw" id="oBuzz" role="switch" aria-label="Vibration"></button></div>
    <p class="foot">Theme and vibration apply to all the geography games. Scores are kept in this browser on this device.</p>
  </div></div>`);
  const render=()=>{$("oTheme").querySelectorAll("button").forEach(b=>b.setAttribute("aria-checked",b.dataset.v===PREFS.theme));$("oBuzz").setAttribute("aria-checked",PREFS.buzz);applyLook()};
  $("oTheme").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;PREFS.theme=b.dataset.v;PREFS.save();render()});
  $("oBuzz").onclick=()=>{PREFS.buzz=!PREFS.buzz;PREFS.save();render();buzz(15)};
  $("hSet").onclick=()=>{render();openSheet("settings")};
  $("hHelp").onclick=()=>openSheet("help");
  document.querySelectorAll(".veil").forEach(v=>v.addEventListener("click",e=>{if(e.target===v||e.target.closest("[data-close]"))closeVeil(v)}));
  document.addEventListener("keydown",e=>{if(e.key==="Escape"){const v=[...document.querySelectorAll(".veil:not([hidden])")].pop();if(v)closeVeil(v)}});
  const more=$("more");
  if(more)more.innerHTML=`<span class="sub">More geography</span><div>${GAMES.filter(g=>g[1]!==current).map(([h,n])=>`<a href="${h}">${svg("globe")}${n}</a>`).join("")}</div>`;
}
