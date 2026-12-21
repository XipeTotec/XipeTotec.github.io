/* Site colours. Loaded first in <head> on every page that uses the Tide chart look.
   Choice is kept in localStorage "xp-colours": "auto" (follow the phone), "mangrove" or "night". */
(function(){
  var KEY="xp-colours", NAMES={mangrove:"Mangrove",night:"Night water"}, BG={mangrove:"#eef1e8",night:"#0f1b24"};
  var r=document.documentElement, mq=window.matchMedia?matchMedia("(prefers-color-scheme: dark)"):null;
  var p=location.pathname;
  var page=/\/(outline|borderline|higher-or-lower|capital-chain|river-run|clock-hop|city-scramble|manifest)\.html$/.test(p)?"geo"
    :/\/wordl\//.test(p)?"wordl":/bescaled\.html$/.test(p)?"bescaled":/history\.html$/.test(p)?"history":/rungs\.html$/.test(p)?"rungs":"site";
  function choice(){var c;try{c=localStorage.getItem(KEY)}catch(e){}return c==="mangrove"||c==="night"?c:"auto"}
  function resolved(){var c=choice();return c!=="auto"?c:(mq&&mq.matches?"night":"mangrove")}
  function apply(){
    var c=resolved(), t=c==="night"?"dark":"light";
    if(r.dataset.colour!==c)r.dataset.colour=c;
    if(r.dataset.theme!==t)r.dataset.theme=t;
    var m=document.querySelectorAll('meta[name="theme-color"]');
    for(var i=0;i<m.length;i++){m[i].setAttribute("content",BG[c]);m[i].removeAttribute("media")}
  }
  r.dataset.page=page;
  apply();
  // Pages have their own light/dark switch; keep it matching the site colours.
  if(window.MutationObserver)new MutationObserver(function(){var t=resolved()==="night"?"dark":"light";if(r.dataset.theme!==t)r.dataset.theme=t}).observe(r,{attributes:true,attributeFilter:["data-theme"]});
  if(mq){var f=function(){if(choice()==="auto")apply()};mq.addEventListener?mq.addEventListener("change",f):mq.addListener(f)}
  window.addEventListener("storage",function(e){if(e.key===KEY)apply()});
  // In each game's own settings, swap the old Theme row for a link to the site settings.
  function linkRow(){
    var seg=document.getElementById("oTheme")||document.getElementById("themeSeg");
    if(!seg)return;
    var row=seg.closest(".opt,.setrow");
    if(!row||(row.nextElementSibling&&row.nextElementSibling.classList.contains("xp-colours")))return;
    var d=document.createElement("div");
    d.className=row.className+" xp-colours";
    d.innerHTML='<div><b>Colours</b></div><a href="/settings.html">'+(choice()==="auto"?"Match my phone":NAMES[choice()])+' \u203a</a>';
    row.parentNode.insertBefore(d,row.nextSibling);
  }
  function watch(){linkRow();if(window.MutationObserver)new MutationObserver(linkRow).observe(document.body,{childList:true,subtree:true})}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",watch);else watch();
  window.XPColours={KEY:KEY,choice:choice,resolved:resolved,apply:apply,names:NAMES};
})();
